from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from contracts.models import FullReport, InlineComment, Summary


@dataclass
class PublishedRecord:
    kind: str
    content: object


class BitbucketPublisher:
    """
    Stub publisher for Bitbucket that records calls in memory.
    In later milestones, replace these with real API calls.
    """

    def __init__(self) -> None:
        self.records: List[PublishedRecord] = []

    def post_summary(self, pr_id: str, summary: Summary) -> None:
        self.records.append(PublishedRecord(kind="summary", content=summary))

    def post_inline(self, pr_id: str, comments: List[InlineComment]) -> None:
        self.records.append(PublishedRecord(kind="inline", content=comments))

    def attach_report(self, pr_id: str, report: FullReport) -> None:
        self.records.append(PublishedRecord(kind="report", content=report))

    # Helpers for tests/introspection
    def last_summary(self) -> Optional[Summary]:
        for rec in reversed(self.records):
            if rec.kind == "summary":
                return rec.content  # type: ignore[return-value]
        return None

    def last_inline(self) -> Optional[List[InlineComment]]:
        for rec in reversed(self.records):
            if rec.kind == "inline":
                return rec.content  # type: ignore[return-value]
        return None

    def last_report(self) -> Optional[FullReport]:
        for rec in reversed(self.records):
            if rec.kind == "report":
                return rec.content  # type: ignore[return-value]
        return None

