from __future__ import annotations

from typing import Any, Dict, List

from contracts.models import Finding


def normalize_eslint(eslint_json: List[Dict[str, Any]]) -> List[Finding]:
    findings: List[Finding] = []
    for file_idx, file_result in enumerate(eslint_json):
        file_path = file_result.get("filePath") or file_result.get("file") or "unknown"
        for msg_idx, m in enumerate(file_result.get("messages", [])):
            rule_id = m.get("ruleId") or "eslint:unknown"
            sev_num = int(m.get("severity") or 0)
            severity = "high" if sev_num == 2 else "low" if sev_num == 1 else "info"
            line = int(m.get("line") or 1)
            end_line = int(m.get("endLine") or line)
            message = str(m.get("message") or rule_id)
            fid = f"eslint:{file_idx}:{msg_idx}:{rule_id}:{line}"
            findings.append(
                Finding(
                    id=fid,
                    rule_id=str(rule_id),
                    severity=severity,  # type: ignore[arg-type]
                    confidence=None,
                    file=str(file_path),
                    start=line,
                    end=end_line,
                    message=message,
                    evidence=None,
                )
            )
    return findings


def normalize_phpcs(phpcs_json: Dict[str, Any]) -> List[Finding]:
    findings: List[Finding] = []
    files = phpcs_json.get("files", {})
    for file_path, info in files.items():
        for idx, m in enumerate(info.get("messages", [])):
            rule_id = str(m.get("source") or "phpcs:unknown")
            type_ = str(m.get("type") or "WARNING").upper()
            severity = "high" if type_ == "ERROR" else "low"
            line = int(m.get("line") or 1)
            end_line = int(m.get("endLine") or line)
            message = str(m.get("message") or rule_id)
            fid = f"phpcs:{file_path}:{idx}:{rule_id}:{line}"
            findings.append(
                Finding(
                    id=fid,
                    rule_id=rule_id,
                    severity=severity,  # type: ignore[arg-type]
                    confidence=None,
                    file=str(file_path),
                    start=line,
                    end=end_line,
                    message=message,
                    evidence=None,
                )
            )
    return findings


def normalize_semgrep(semgrep_json: Dict[str, Any]) -> List[Finding]:
    findings: List[Finding] = []
    for idx, res in enumerate(semgrep_json.get("results", [])):
        rule_id = str(res.get("check_id") or "semgrep:unknown")
        extra = res.get("extra", {})
        sev = str(extra.get("severity") or "INFO").upper()
        severity_map = {"ERROR": "high", "CRITICAL": "critical", "HIGH": "high", "MEDIUM": "medium", "LOW": "low", "INFO": "info"}
        severity = severity_map.get(sev, "info")
        path = str(res.get("path") or "unknown")
        start = int((res.get("start") or {}).get("line") or 1)
        end = int((res.get("end") or {}).get("line") or start)
        message = str(extra.get("message") or rule_id)
        fid = f"semgrep:{path}:{idx}:{rule_id}:{start}"
        findings.append(
            Finding(
                id=fid,
                rule_id=rule_id,
                severity=severity,  # type: ignore[arg-type]
                confidence=None,
                file=path,
                start=start,
                end=end,
                message=message,
                evidence=None,
            )
        )
    return findings

