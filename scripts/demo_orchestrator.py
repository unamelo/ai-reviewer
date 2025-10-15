from __future__ import annotations

import json
from pathlib import Path

import sys
from pathlib import Path as _Path

# Ensure repo root is on sys.path for direct script execution
_ROOT = _Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from infra.queue.inmemory import InMemoryQueue
from infra.queue.base import Job
from services.publisher.bitbucket import BitbucketPublisher
from services.orchestrator import Orchestrator
from services.findings.loader import findings_loader_for_orchestrator


def main() -> None:
    # Set up in-memory components
    queue = InMemoryQueue()
    publisher = BitbucketPublisher()
    orch = Orchestrator(queue=queue, publisher=publisher, findings_loader=findings_loader_for_orchestrator)

    # Use the webhook fixture as a fake payload
    payload_path = Path("tests/fixtures/webhooks/pullrequest_updated.json")
    payload = json.loads(payload_path.read_text(encoding="utf-8")) if payload_path.exists() else {}

    # Enqueue a demo job
    job = Job(pr_id="123", sha="abcdef123456", repo="team/repo", event_type="pullrequest:updated", payload=payload)
    queue.enqueue(job)

    # Process once
    processed = orch.process_once()
    print(f"Processed: {processed}")

    # Introspect what would have been published
    summary = publisher.last_summary()
    report = publisher.last_report()
    inline = publisher.last_inline() or []

    print("\n=== Published Summary ===")
    if summary:
        # Pydantic v2 prefers model_dump_json; fallback to .json for v1
        try:
            print(summary.model_dump_json(indent=2))
        except Exception:
            print(summary.json())
    else:
        print("<none>")

    print("\n=== Published Inline Comments (count) ===")
    print(len(inline))

    print("\n=== Published Report Overview ===")
    print(report.overview if report else "<none>")


if __name__ == "__main__":
    main()
