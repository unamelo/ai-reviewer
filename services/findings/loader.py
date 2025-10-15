from __future__ import annotations

import json
from pathlib import Path
from typing import List

from contracts.models import Finding
from .normalizers import normalize_eslint, normalize_phpcs, normalize_semgrep


def load_fixtures_findings(base_dir: str | Path = "tests/fixtures/findings") -> List[Finding]:
    """
    Load and normalize sample findings from fixture JSON files.
    Gracefully skips missing files; returns a combined list.
    """
    base = Path(base_dir)
    all_findings: List[Finding] = []

    eslint_path = base / "eslint.json"
    if eslint_path.exists():
        data = json.loads(eslint_path.read_text(encoding="utf-8"))
        all_findings.extend(normalize_eslint(data))

    phpcs_path = base / "phpcs.json"
    if phpcs_path.exists():
        data = json.loads(phpcs_path.read_text(encoding="utf-8"))
        all_findings.extend(normalize_phpcs(data))

    semgrep_path = base / "semgrep.json"
    if semgrep_path.exists():
        data = json.loads(semgrep_path.read_text(encoding="utf-8"))
        all_findings.extend(normalize_semgrep(data))

    return all_findings


def findings_loader_for_orchestrator(_job) -> List[Finding]:
    """
    Orchestrator-compatible callable that loads fixture findings.
    Ignores the job for now since this is a demo loader.
    """
    return load_fixtures_findings()

