from contracts.models import Finding
from agent.tools.policy_lookup import policy_lookup
from agent.tools.generate_inline_comment import generate_inline_comment


def test_policy_lookup_known_and_unknown():
    assert "prepared statements" in policy_lookup("semgrep:php.sql.injection").lower()
    assert policy_lookup("unknown:rule") == "Policy not found"


def test_generate_inline_comment_from_finding():
    finding = Finding(
        id="F-1",
        rule_id="eslint:no-unused-vars",
        severity="low",
        file="a.js",
        start=3,
        end=3,
        message="'x' is defined but never used.",
    )
    comment = generate_inline_comment(finding)
    assert comment.file == "a.js"
    assert comment.line == 3
    assert "never used" in comment.body

