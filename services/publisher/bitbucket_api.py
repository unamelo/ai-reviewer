from __future__ import annotations

import base64
import os
from typing import List, Optional

import requests

from contracts.models import FullReport, InlineComment, Summary


class BitbucketAPIPublisher:
    """
    Minimal Bitbucket Cloud publisher using REST API v2.
    Posts a summary PR comment and inline comments. Idempotency is not handled in v1.
    Auth: App password (username + app password) or Bearer token.
    Env:
      - BITBUCKET_WORKSPACE
      - BITBUCKET_REPO_SLUG
      - BITBUCKET_USERNAME / BITBUCKET_APP_PASSWORD  (for Basic auth)
        or BITBUCKET_TOKEN (for Bearer auth)
      - BITBUCKET_API_BASE (optional; default https://api.bitbucket.org/2.0)
    """

    def __init__(self, workspace: Optional[str] = None, repo_slug: Optional[str] = None) -> None:
        self.workspace = workspace or os.getenv("BITBUCKET_WORKSPACE")
        self.repo_slug = repo_slug or os.getenv("BITBUCKET_REPO_SLUG")
        self.base = os.getenv("BITBUCKET_API_BASE", "https://api.bitbucket.org/2.0")
        token = os.getenv("BITBUCKET_TOKEN")
        user = os.getenv("BITBUCKET_USERNAME")
        app_pw = os.getenv("BITBUCKET_APP_PASSWORD")
        self._auth_header = None
        if token:
            self._auth_header = {"Authorization": f"Bearer {token}"}
        elif user and app_pw:
            raw = f"{user}:{app_pw}".encode("utf-8")
            b64 = base64.b64encode(raw).decode("utf-8")
            self._auth_header = {"Authorization": f"Basic {b64}"}

        if not self.workspace or not self.repo_slug:
            raise ValueError("BITBUCKET_WORKSPACE and BITBUCKET_REPO_SLUG are required")

    def _headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        if self._auth_header:
            h.update(self._auth_header)
        return h

    def _url(self, pr_id: str, path: str) -> str:
        return f"{self.base}/repositories/{self.workspace}/{self.repo_slug}/pullrequests/{pr_id}{path}"

    def post_summary(self, pr_id: str, summary: Summary) -> None:
        url = self._url(pr_id, "/comments")
        content = {
            "content": {
                "raw": self._format_summary(summary)
            }
        }
        requests.post(url, headers=self._headers(), json=content, timeout=15).raise_for_status()

    def post_inline(self, pr_id: str, comments: List[InlineComment]) -> None:
        url = self._url(pr_id, "/comments")
        for c in comments:
            payload = {
                "content": {"raw": c.body},
                "inline": {"path": c.file, "to": c.line},
            }
            requests.post(url, headers=self._headers(), json=payload, timeout=15).raise_for_status()

    def attach_report(self, pr_id: str, report: FullReport) -> None:
        # For v1, include report overview as a separate comment
        url = self._url(pr_id, "/comments")
        payload = {"content": {"raw": f"Report overview: {report.overview}"}}
        requests.post(url, headers=self._headers(), json=payload, timeout=15).raise_for_status()

    @staticmethod
    def _format_summary(summary: Summary) -> str:
        kc = "\n".join(f"- {s}" for s in summary.key_changes)
        risks = "\n".join(f"- [{r.severity}] {r.title}: {r.why_it_matters}" for r in summary.top_risks)
        qw = "\n".join(f"- {s}" for s in summary.quick_wins)
        meta = f"files={summary.meta.files}, changed_loc={summary.meta.changed_loc}"
        return f"AI Review Summary\n\nKey Changes:\n{kc}\n\nTop Risks:\n{risks}\n\nQuick Wins:\n{qw}\n\nMeta: {meta}"

