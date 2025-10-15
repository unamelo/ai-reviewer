from __future__ import annotations

from typing import List, Protocol, TypedDict

from contracts.models import FullReport, InlineComment, Summary


class ReviewerOutput(TypedDict):
    summary: Summary
    inline_comments: List[InlineComment]
    report: FullReport


class AgentProvider(Protocol):
    def run_reviewer(self, context: dict) -> ReviewerOutput:
        """
        Produce summary, inline comments, and a full report given a compact PR context.
        Implementations must be deterministic for identical inputs.
        """
        ...

