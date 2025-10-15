from __future__ import annotations

from typing import List

from contracts.models import FullReport, InlineComment, ReportSection, RiskItem, Summary, SummaryMeta
from .provider_base import AgentProvider, ReviewerOutput


class OpenAIProviderStub(AgentProvider):
    """
    Stub provider returning fixed but schema-valid outputs.
    Replace with real API calls in M2.
    """

    def run_reviewer(self, context: dict) -> ReviewerOutput:
        # Derive minimal info for output flavoring
        pr_id = str(context.get("pr_id", "unknown"))
        files = int(context.get("files", 1))
        changed_loc = int(context.get("changed_loc", 10))

        summary = Summary(
            key_changes=["Prototype reviewer pipeline wired"],
            top_risks=[RiskItem(title="None (stub)", why_it_matters="N/A", severity="info")],
            quick_wins=["Integrate static findings next"],
            meta=SummaryMeta(files=files, changed_loc=changed_loc),
        )

        inline: List[InlineComment] = []

        report = FullReport(
            overview=f"Stubbed review for PR {pr_id}",
            sections=[
                ReportSection(title="Notes", items=["This is a stub provider output."])
            ],
            appendix={"tool_versions": {"provider": "openai-stub"}},
        )

        return {"summary": summary, "inline_comments": inline, "report": report}

