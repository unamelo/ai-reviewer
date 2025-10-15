from __future__ import annotations

from typing import Optional

from contracts.models import Finding, InlineComment


def generate_inline_comment(finding: Finding, suggested_patch: Optional[str] = None) -> InlineComment:
    body = finding.message
    return InlineComment(file=finding.file, line=finding.start, body=body, suggested_patch=suggested_patch)

