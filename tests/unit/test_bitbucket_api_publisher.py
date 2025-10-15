import json
from types import SimpleNamespace

import pytest

from contracts.models import Summary, SummaryMeta, RiskItem, InlineComment, FullReport, ReportSection
from services.publisher.bitbucket_api import BitbucketAPIPublisher


class DummyResp:
    def __init__(self, status_code=200):
        self.status_code = status_code

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise Exception(f"HTTP {self.status_code}")


def test_bitbucket_api_publisher_builds_requests(monkeypatch):
    monkeypatch.setenv("BITBUCKET_WORKSPACE", "ws")
    monkeypatch.setenv("BITBUCKET_REPO_SLUG", "repo")
    monkeypatch.setenv("BITBUCKET_TOKEN", "t")

    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
        return DummyResp(200)

    monkeypatch.setattr("services.publisher.bitbucket_api.requests.post", fake_post)

    pub = BitbucketAPIPublisher()

    summary = Summary(key_changes=["X"], top_risks=[RiskItem(title="Y", why_it_matters="Z", severity="info")], quick_wins=["W"], meta=SummaryMeta(files=1, changed_loc=2))
    inline = [InlineComment(file="a.txt", line=1, body="hello")]
    report = FullReport(overview="o", sections=[ReportSection(title="t", items=["i"])], appendix={})

    pub.post_summary("1", summary)
    pub.post_inline("1", inline)
    pub.attach_report("1", report)

    assert len(calls) == 1 + len(inline) + 1
    # Basic check on payload shape
    assert "content" in calls[0]["json"]
    assert "inline" in calls[1]["json"]

