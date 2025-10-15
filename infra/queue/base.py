from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, Protocol


@dataclass(frozen=True)
class Job:
    pr_id: str
    sha: str
    repo: str
    event_type: str
    attempt: int = 0
    payload: Optional[dict[str, Any]] = None


class Queue(Protocol):
    def enqueue(self, job: Job, *, debounce_key: Optional[str] = None, debounce_ttl_s: Optional[int] = None) -> bool:
        """
        Enqueue a job. If debounce_key and debounce_ttl_s are provided, suppress enqueue when a recent
        job with the same key was enqueued within TTL. Returns True if enqueued, False if suppressed.
        """

    def dequeue(self, timeout_s: Optional[float] = None) -> Optional[Job]:
        """Dequeue a job, or None if timeout expires (or queue empty and no timeout)."""

    def size(self) -> int:
        """Approximate queue size (best effort)."""

