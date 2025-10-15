from infra.queue.inmemory import InMemoryQueue
from infra.queue.base import Job
from services.publisher.bitbucket import BitbucketPublisher
from services.orchestrator import Orchestrator


def test_orchestrator_processes_job_and_publishes():
    q = InMemoryQueue()
    pub = BitbucketPublisher()
    orch = Orchestrator(queue=q, publisher=pub)

    job = Job(pr_id="123", sha="abc", repo="team/repo", event_type="pullrequest:updated", payload={})
    q.enqueue(job)

    processed = orch.process_once()
    assert processed is True

    # Summary and report should be published; inline may be empty in stub
    assert pub.last_summary() is not None
    assert pub.last_report() is not None

