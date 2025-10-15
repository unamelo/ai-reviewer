from __future__ import annotations

import time
from collections import deque
from threading import Condition, Lock
from typing import Optional

from .base import Job, Queue


class InMemoryQueue(Queue):
    def __init__(self) -> None:
        self._q: deque[Job] = deque()
        self._cv = Condition(Lock())
        self._debounce: dict[str, float] = {}
        self._dlock = Lock()

    def enqueue(self, job: Job, *, debounce_key: Optional[str] = None, debounce_ttl_s: Optional[int] = None) -> bool:
        # Debounce check
        if debounce_key and debounce_ttl_s and debounce_ttl_s > 0:
            now = time.time()
            with self._dlock:
                last = self._debounce.get(debounce_key)
                if last is not None and (now - last) < debounce_ttl_s:
                    return False
                self._debounce[debounce_key] = now

        with self._cv:
            self._q.append(job)
            self._cv.notify(1)
        return True

    def dequeue(self, timeout_s: Optional[float] = None) -> Optional[Job]:
        with self._cv:
            if self._q:
                return self._q.popleft()
            if timeout_s is None or timeout_s <= 0:
                return None
            # Wait for a notify or timeout
            waited = self._cv.wait(timeout=timeout_s)
            if not waited:
                return None
            return self._q.popleft() if self._q else None

    def size(self) -> int:
        with self._cv:
            return len(self._q)

