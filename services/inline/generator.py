from __future__ import annotations

from typing import Iterable, List

from contracts.models import InlineComment, Finding
from agent.tools.generate_inline_comment import generate_inline_comment


_SEV_ORDER = {
    "critical": 5,
    "high": 4,
    "medium": 3,
    "low": 2,
    "info": 1,
}


def rank_findings(findings: Iterable[Finding]) -> List[Finding]:
    return sorted(findings, key=lambda f: (_SEV_ORDER.get(f.severity, 0), f.id), reverse=True)


def generate_top_inline(findings: Iterable[Finding], limit: int = 5) -> List[InlineComment]:
    ranked = rank_findings(findings)
    comments: List[InlineComment] = []
    for f in ranked[:limit]:
        comments.append(generate_inline_comment(f))
    return comments

