from services.publisher.bitbucket import BitbucketPublisher
from contracts.models import InlineComment, Summary, SummaryMeta, RiskItem, FullReport, ReportSection


def test_publisher_records_calls():
    pub = BitbucketPublisher()

    summary = Summary(
        key_changes=["X"],
        top_risks=[RiskItem(title="Y", why_it_matters="Z", severity="info")],
        quick_wins=["W"],
        meta=SummaryMeta(files=1, changed_loc=2),
    )
    inline = [InlineComment(file="a.txt", line=1, body="test")]
    report = FullReport(overview="o", sections=[ReportSection(title="t", items=["i"])], appendix={})

    pub.post_summary("1", summary)
    pub.post_inline("1", inline)
    pub.attach_report("1", report)

    assert pub.last_summary() == summary
    assert pub.last_inline() == inline
    assert pub.last_report() == report

