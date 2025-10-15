from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, conint, confloat


Severity = Literal["critical", "high", "medium", "low", "info"]


class Finding(BaseModel):
    id: str
    rule_id: str
    severity: Severity
    confidence: Optional[confloat(ge=0, le=1)] = None
    file: str
    start: conint(ge=1)
    end: conint(ge=1)
    message: str
    evidence: Optional[str] = None


class InlineComment(BaseModel):
    file: str
    line: conint(ge=1)
    body: str
    suggested_patch: Optional[str] = Field(
        default=None, description="unified diff payload if a small fix is proposed"
    )


class RiskItem(BaseModel):
    title: str
    why_it_matters: str
    severity: Severity


class SummaryMeta(BaseModel):
    files: conint(ge=0)
    changed_loc: conint(ge=0)


class Summary(BaseModel):
    key_changes: List[str]
    top_risks: List[RiskItem]
    quick_wins: List[str]
    meta: SummaryMeta


class ReportSection(BaseModel):
    title: str
    items: List[str]


class FullReport(BaseModel):
    overview: str
    sections: List[ReportSection]
    appendix: Dict[str, Dict[str, str]] | Dict[str, object]


__all__ = [
    "Severity",
    "Finding",
    "InlineComment",
    "RiskItem",
    "SummaryMeta",
    "Summary",
    "ReportSection",
    "FullReport",
]

