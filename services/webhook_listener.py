from __future__ import annotations

import hashlib
import hmac
import os
from typing import Any, Dict, Optional

from fastapi import FastAPI, Header, HTTPException, Request

from infra.queue.base import Job
from infra.queue.inmemory import InMemoryQueue
from services.findings.loader import findings_loader_for_orchestrator
from services.orchestrator import Orchestrator


APP = FastAPI(title="AI Reviewer Webhook")
_QUEUE: InMemoryQueue = InMemoryQueue()


def get_queue() -> InMemoryQueue:
    return _QUEUE


def set_queue(q: InMemoryQueue) -> None:
    global _QUEUE
    _QUEUE = q


def _compute_sig(secret: str, body: bytes) -> str:
    mac = hmac.new(secret.encode("utf-8"), body, hashlib.sha256)
    return mac.hexdigest()


def _match_signature(provided: Optional[str], expected_hex: str) -> bool:
    if not provided:
        return False
    # Accept raw hex or prefixes like "sha256=<hex>"
    token = provided
    if "=" in token:
        token = token.split("=", 1)[1]
    try:
        return hmac.compare_digest(token, expected_hex)
    except Exception:
        return False


@APP.post("/bitbucket/webhook")
async def bitbucket_webhook(
    request: Request,
    x_event_key: Optional[str] = Header(default=None, alias="X-Event-Key"),
    x_hub_signature: Optional[str] = Header(default=None, alias="X-Hub-Signature"),
    x_hub_signature_256: Optional[str] = Header(default=None, alias="X-Hub-Signature-256"),
):
    secret = os.getenv("BITBUCKET_WEBHOOK_SECRET")
    body = await request.body()

    # Verify HMAC if secret is configured
    if secret:
        expected = _compute_sig(secret, body)
        provided = x_hub_signature_256 or x_hub_signature
        if not _match_signature(provided, expected):
            raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload: Dict[str, Any] = await request.json()
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {exc}")

    # Minimal Bitbucket PR event extraction
    if x_event_key is None:
        x_event_key = payload.get("eventKey")  # fallback if present

    pr = payload.get("pullrequest") or payload.get("pullRequest") or {}
    repo = (payload.get("repository") or {}).get("full_name") or (payload.get("repository") or {}).get("name") or "unknown"
    pr_id = str(pr.get("id") or pr.get("id") or pr.get("id")) if pr else "unknown"
    # Extract last commit hash if available
    sha = "unknown"
    if pr:
        source = pr.get("source") or {}
        commit = source.get("commit") or {}
        sha = commit.get("hash") or sha

    event_type = x_event_key or "pullrequest:updated"

    job = Job(pr_id=pr_id, sha=sha, repo=str(repo), event_type=str(event_type), attempt=0, payload=payload)
    # Debounce bursts per PR SHA for 45s
    key = f"{repo}:{pr_id}:{sha}:{event_type}"
    enqueued = get_queue().enqueue(job, debounce_key=key, debounce_ttl_s=45)

    return {"status": "ok", "enqueued": enqueued}


@APP.get("/demo/review")
async def demo_review():
    """
    Run a one-off demo review using fixture findings and return outputs as JSON.
    Useful to "show something on screen" without SCM integration.
    """
    # Fresh in-memory queue and publisher per request to keep responses isolated
    from services.publisher.bitbucket import BitbucketPublisher

    q = InMemoryQueue()
    pub = BitbucketPublisher()
    orch = Orchestrator(queue=q, publisher=pub, findings_loader=findings_loader_for_orchestrator)

    # Minimal payload; webhook fixture is not strictly needed here
    job = Job(pr_id="demo-123", sha="fixture-sha", repo="demo/repo", event_type="pullrequest:updated", payload={})
    q.enqueue(job)
    processed = orch.process_once()

    summary = pub.last_summary()
    report = pub.last_report()
    inline = pub.last_inline() or []

    return {
        "processed": processed,
        "summary": summary.model_dump() if summary else None,
        "inline_count": len(inline),
        "report_overview": report.overview if report else None,
    }
