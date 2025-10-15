import json
from pathlib import Path

from services.findings.normalizers import normalize_eslint, normalize_phpcs, normalize_semgrep


FIX = Path("tests/fixtures/findings")


def test_normalize_eslint():
    data = json.loads((FIX / "eslint.json").read_text(encoding="utf-8"))
    findings = normalize_eslint(data)
    assert len(findings) == 2
    assert findings[0].file.endswith("assets/js/app.js")
    assert findings[0].severity in ("high", "low", "info")
    assert findings[1].severity in ("high", "low", "info")


def test_normalize_phpcs():
    data = json.loads((FIX / "phpcs.json").read_text(encoding="utf-8"))
    findings = normalize_phpcs(data)
    assert len(findings) == 2
    severities = {f.severity for f in findings}
    assert "high" in severities  # ERROR mapped to high
    assert any(f.file.endswith("UserController.php") for f in findings)


def test_normalize_semgrep():
    data = json.loads((FIX / "semgrep.json").read_text(encoding="utf-8"))
    findings = normalize_semgrep(data)
    assert len(findings) == 1
    f = findings[0]
    assert f.rule_id.startswith("php.lang.security.injection")
    assert f.severity in ("critical", "high", "medium", "low", "info")

