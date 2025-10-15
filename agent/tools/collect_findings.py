from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from contracts.models import Finding


def collect_findings_from_file(path: str | Path) -> List[Finding]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):  # allow single finding object
        data = [data]
    return [Finding(**item) for item in data]


def collect_findings(items: Iterable[dict]) -> List[Finding]:
    return [Finding(**item) for item in items]

