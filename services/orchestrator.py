from __future__ import annotations

from typing import Optional

from agent.provider_anthropic import AnthropicProviderStub
from agent.provider_base import AgentProvider
from agent.provider_openai import OpenAIProviderStub
from contracts.models import FullReport, InlineComment, Summary
from infra.queue.base import Job, Queue
from services.publisher.bitbucket import BitbucketPublisher
from services.inline.generator import generate_top_inline


class Orchestrator:
    def __init__(
        self,
        queue: Queue,
        publisher: BitbucketPublisher,
        provider: Optional[AgentProvider] = None,
        findings_loader: Optional[callable] = None,
    ) -> None:
        self.queue = queue
        self.publisher = publisher
        self.provider: AgentProvider = provider or OpenAIProviderStub()
        self.findings_loader = findings_loader

    def _select_provider(self) -> AgentProvider:
        # In M0, provider injected or defaults to OpenAI stub.
        return self.provider

    def _build_context(self, job: Job) -> dict:
        payload = job.payload or {}
        # Minimal context stub; later: add findings, diff, repo metadata.
        ctx = {
            "pr_id": job.pr_id,
            "repo": job.repo,
            "sha": job.sha,
            "event_type": job.event_type,
            # placeholders for later milestones
            "files": payload.get("diffstat", {}).get("files", 1),
            "changed_loc": payload.get("diffstat", {}).get("changed", 10),
        }
        if self.findings_loader:
            try:
                findings = self.findings_loader(job) or []
                # Ensure JSON-serializable dicts
                ctx["findings"] = [f.dict() for f in findings]
            except Exception:
                ctx["findings"] = []
        return ctx

    def process_once(self) -> bool:
        job = self.queue.dequeue()
        if not job:
            return False
        provider = self._select_provider()
        ctx = self._build_context(job)
        output = provider.run_reviewer(ctx)
        summary: Summary = output["summary"]
        inline: list[InlineComment] = output["inline_comments"]
        # If findings present and no inline produced by provider, generate a few deterministic comments
        if not inline and ctx.get("findings"):
            from contracts.models import Finding

            try:
                findings = [Finding(**f) for f in ctx["findings"]]
                inline = generate_top_inline(findings, limit=5)
            except Exception:
                inline = []
        report: FullReport = output["report"]
        self.publisher.post_summary(job.pr_id, summary)
        if inline:
            self.publisher.post_inline(job.pr_id, inline)
        self.publisher.attach_report(job.pr_id, report)
        return True
