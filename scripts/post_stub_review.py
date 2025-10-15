from __future__ import annotations

import os
from typing import List

from contracts.models import Summary, SummaryMeta, RiskItem, FullReport, ReportSection
from services.findings.loader import load_fixtures_findings
from services.inline.generator import generate_top_inline
from services.publisher.bitbucket_api import BitbucketAPIPublisher


def main() -> None:
    pr_id = os.getenv("PR_ID") or os.getenv("BITBUCKET_PR_ID")
    if not pr_id:
        raise SystemExit("Set PR_ID or BITBUCKET_PR_ID to target a pull request")

    findings = load_fixtures_findings()
    inline = generate_top_inline(findings, limit=5)

    summary = Summary(
        key_changes=["Prototype reviewer run (stub)"],
        top_risks=[RiskItem(title="Stub run", why_it_matters="Demo only", severity="info")],
        quick_wins=["Wire static findings into agent next"],
        meta=SummaryMeta(files=3, changed_loc=120),
    )
    report = FullReport(overview="Stub report for demo", sections=[ReportSection(title="Notes", items=["Fixture-based demo"])], appendix={})

    pub = BitbucketAPIPublisher()
    pub.post_summary(pr_id, summary)
    if inline:
        pub.post_inline(pr_id, inline)
    pub.attach_report(pr_id, report)

    print(f"Posted stub review to PR {pr_id} with {len(inline)} inline comments.")


if __name__ == "__main__":
    main()

