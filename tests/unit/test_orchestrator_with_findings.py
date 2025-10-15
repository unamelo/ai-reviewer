from typing import List

from contracts.models import Finding
from infra.queue.base import Job
from infra.queue.inmemory import InMemoryQueue
from services.orchestrator import Orchestrator
from services.publisher.bitbucket import BitbucketPublisher


class CapturingProvider:
    def __init__(self):
        self.last_context = None

    def run_reviewer(self, context: dict):
        self.last_context = context
        # Return a minimal valid output
        from contracts.models import Summary, SummaryMeta, FullReport, ReportSection

        summary = Summary(key_changes=[], top_risks=[], quick_wins=[], meta=SummaryMeta(files=0, changed_loc=0))
        report = FullReport(overview="o", sections=[ReportSection(title="t", items=["i"])], appendix={})
        return {"summary": summary, "inline_comments": [], "report": report}


def test_orchestrator_passes_findings_into_context():
    q = InMemoryQueue()
    pub = BitbucketPublisher()
    provider = CapturingProvider()

    def fake_loader(job: Job) -> List[Finding]:
        return [Finding(id="X", rule_id="eslint:no-undef", severity="low", file="a.js", start=1, end=1, message="x")]

    orch = Orchestrator(queue=q, publisher=pub, provider=provider, findings_loader=fake_loader)
    job = Job(pr_id="1", sha="abc", repo="team/repo", event_type="pullrequest:updated", payload={})
    q.enqueue(job)
    assert orch.process_once() is True
    assert provider.last_context is not None
    assert isinstance(provider.last_context.get("findings"), list)
    assert provider.last_context["findings"][0]["rule_id"] == "eslint:no-undef"

