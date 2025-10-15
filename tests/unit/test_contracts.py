import json
from pathlib import Path

import pytest

from contracts.models import (
    Finding,
    FullReport,
    InlineComment,
    Summary,
)
from pydantic import ValidationError


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "contracts"


def load_json(name: str):
    with open(FIXTURES_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


def test_finding_valid():
    data = load_json("finding_valid.json")
    model = Finding(**data)
    assert model.id == "F-0001"
    assert model.severity in ("critical", "high", "medium", "low", "info")


def test_inline_comment_valid():
    data = load_json("inline_comment_valid.json")
    model = InlineComment(**data)
    assert model.line >= 1
    assert model.body


def test_summary_valid():
    data = load_json("summary_valid.json")
    model = Summary(**data)
    assert model.meta.files >= 0
    assert 0 <= len(model.key_changes) <= 100


def test_full_report_valid():
    data = load_json("full_report_valid.json")
    model = FullReport(**data)
    assert model.sections
    assert model.overview


def test_finding_invalid_severity():
    data = load_json("finding_valid.json")
    data["severity"] = "urgent"  # not allowed
    with pytest.raises(ValidationError):
        Finding(**data)


def test_finding_confidence_bounds():
    data = load_json("finding_valid.json")
    data["confidence"] = 1.1
    with pytest.raises(ValidationError):
        Finding(**data)
    data["confidence"] = -0.1
    with pytest.raises(ValidationError):
        Finding(**data)

