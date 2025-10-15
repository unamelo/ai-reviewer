from pathlib import Path

from agent.tools.collect_findings import collect_findings_from_file, collect_findings


def test_collect_findings_from_file():
    path = Path("tests/fixtures/findings/sample_findings.json")
    findings = collect_findings_from_file(str(path))
    assert len(findings) == 2
    assert findings[0].rule_id.startswith("semgrep:")


def test_collect_findings_from_items():
    items = [
        {
            "id": "F-1",
            "rule_id": "eslint:no-undef",
            "severity": "medium",
            "file": "a.js",
            "start": 1,
            "end": 1,
            "message": "x is not defined",
        }
    ]
    findings = collect_findings(items)
    assert findings[0].rule_id == "eslint:no-undef"

