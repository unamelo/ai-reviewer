from __future__ import annotations

import difflib
from typing import Optional


def _count_changes(a: str, b: str) -> int:
    diff = difflib.ndiff(a.splitlines(), b.splitlines())
    changed = 0
    for line in diff:
        if line.startswith("+") or line.startswith("-"):
            # exclude the diff markers for context '?'
            if not line.startswith("?"):
                changed += 1
    return changed


def suggest_patch(
    file_path: str,
    original: str,
    modified: str,
    *,
    context_lines: int = 3,
    max_changed_lines: int = 10,
) -> Optional[str]:
    """
    Produce a unified diff for a small, localized change.
    Returns a diff string or None if change exceeds max_changed_lines.
    Deterministic for identical inputs.
    """
    changed = _count_changes(original, modified)
    if changed > max_changed_lines:
        return None
    diff = difflib.unified_diff(
        original.splitlines(),
        modified.splitlines(),
        fromfile=f"a/{file_path}",
        tofile=f"b/{file_path}",
        n=context_lines,
        lineterm="",
    )
    return "\n".join(diff)

