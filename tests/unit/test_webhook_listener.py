import hmac
import hashlib
import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from infra.queue.inmemory import InMemoryQueue
from services.webhook_listener import APP, set_queue, get_queue


FIXTURE = Path(__file__).parent.parent / "fixtures" / "webhooks" / "pullrequest_updated.json"


def sign(secret: str, body: bytes) -> str:
    mac = hmac.new(secret.encode("utf-8"), body, hashlib.sha256)
    return f"sha256={mac.hexdigest()}"


def test_webhook_enqueues_job_with_valid_signature(monkeypatch):
    secret = "test_secret"
    monkeypatch.setenv("BITBUCKET_WEBHOOK_SECRET", secret)

    q = InMemoryQueue()
    set_queue(q)

    client = TestClient(APP)
    body = FIXTURE.read_bytes()
    headers = {
        "X-Event-Key": "pullrequest:updated",
        "X-Hub-Signature-256": sign(secret, body),
    }

    resp = client.post("/bitbucket/webhook", data=body, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["enqueued"] is True
    # One job should be dequeued
    job = get_queue().dequeue()
    assert job is not None
    assert job.pr_id == "123"
    assert job.repo == "team/repo"


def test_webhook_rejects_bad_signature(monkeypatch):
    secret = "test_secret"
    monkeypatch.setenv("BITBUCKET_WEBHOOK_SECRET", secret)

    q = InMemoryQueue()
    set_queue(q)

    client = TestClient(APP)
    body = FIXTURE.read_bytes()
    headers = {
        "X-Event-Key": "pullrequest:updated",
        "X-Hub-Signature-256": "sha256=badsignature",
    }

    resp = client.post("/bitbucket/webhook", data=body, headers=headers)
    assert resp.status_code == 401

