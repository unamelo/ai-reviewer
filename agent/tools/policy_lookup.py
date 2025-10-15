from __future__ import annotations

from typing import Dict


_POLICIES: Dict[str, str] = {
    # Minimal example policies; expand later
    "semgrep:php.sql.injection": (
        "Avoid string interpolation in SQL. Use prepared statements with placeholders "
        "and bound parameters (e.g., PDO prepare/bind/execute)."
    ),
    "eslint:no-unused-vars": "Remove or use unused variables; configure ignore patterns if intentional.",
}


def policy_lookup(rule_id: str) -> str:
    return _POLICIES.get(rule_id, "Policy not found")

