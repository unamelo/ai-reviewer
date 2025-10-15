from infra.queue.base import Job
from infra.queue.inmemory import InMemoryQueue
import time


def test_enqueue_dequeue_order_and_size():
    q = InMemoryQueue()
    assert q.size() == 0
    j1 = Job(pr_id="1", sha="a", repo="r/test", event_type="pullrequest:updated")
    j2 = Job(pr_id="2", sha="b", repo="r/test", event_type="pullrequest:updated")
    assert q.enqueue(j1) is True
    assert q.enqueue(j2) is True
    assert q.size() == 2
    out1 = q.dequeue()
    out2 = q.dequeue()
    assert out1 == j1
    assert out2 == j2
    assert q.dequeue() is None


def test_debounce_suppresses_within_ttl():
    q = InMemoryQueue()
    job = Job(pr_id="1", sha="abc", repo="r/test", event_type="pullrequest:updated")
    key = "r/test:1:abc:pullrequest:updated"
    assert q.enqueue(job, debounce_key=key, debounce_ttl_s=2) is True
    assert q.enqueue(job, debounce_key=key, debounce_ttl_s=2) is False
    # After TTL, it should enqueue again
    time.sleep(2.1)
    assert q.enqueue(job, debounce_key=key, debounce_ttl_s=2) is True

