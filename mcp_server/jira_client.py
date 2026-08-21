from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx


class JiraClientError(RuntimeError):
    """Raised when Jira returns an unsuccessful response."""


@dataclass(frozen=True)
class JiraClient:
    base_url: str
    email: str
    api_token: str
    timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> "JiraClient":
        base_url = os.getenv("JIRA_BASE_URL", "").strip().rstrip("/")
        email = os.getenv("JIRA_EMAIL", "").strip()
        api_token = os.getenv("JIRA_API_TOKEN", "").strip()
        timeout = float(os.getenv("JIRA_TIMEOUT_SECONDS", "30"))

        missing = [
            name
            for name, value in {
                "JIRA_BASE_URL": base_url,
                "JIRA_EMAIL": email,
                "JIRA_API_TOKEN": api_token,
            }.items()
            if not value
        ]
        if missing:
            raise JiraClientError(f"Missing required environment variables: {', '.join(missing)}")

        return cls(
            base_url=base_url,
            email=email,
            api_token=api_token,
            timeout_seconds=timeout,
        )

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        url = f"{self.base_url}/rest/api/3/{path.lstrip('/')}"
        headers = kwargs.pop("headers", {})
        headers.setdefault("Accept", "application/json")
        if method.upper() in {"POST", "PUT", "PATCH"}:
            headers.setdefault("Content-Type", "application/json")

        try:
            response = httpx.request(
                method,
                url,
                auth=(self.email, self.api_token),
                headers=headers,
                timeout=self.timeout_seconds,
                **kwargs,
            )
        except httpx.HTTPError as exc:
            raise JiraClientError(f"Jira request failed: {exc}") from exc

        if response.is_error:
            try:
                detail: Any = response.json()
            except ValueError:
                detail = response.text
            raise JiraClientError(
                f"Jira returned HTTP {response.status_code} for {method.upper()} {path}: {detail}"
            )

        if not response.content:
            return {}
        return response.json()

    def get_issue(
        self,
        issue_key: str,
        *,
        expand: str | None = None,
        fields: list[str] | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {}
        if expand:
            params["expand"] = expand
        if fields:
            params["fields"] = ",".join(fields)
        return self._request("GET", f"issue/{issue_key}", params=params)

    def search_issues(
        self,
        *,
        jql: str,
        max_results: int = 100,
        fetch_all: bool = True,
        max_total_results: int = 1000,
        next_page_token: str | None = None,
        fields: list[str] | None = None,
        expand: str | None = None,
    ) -> dict[str, Any]:
        """Search Jira and optionally follow enhanced-search nextPageToken pagination."""
        if not jql or not jql.strip():
            raise JiraClientError("jql must not be empty")
        if not 1 <= max_results <= 100:
            raise JiraClientError("max_results must be between 1 and 100")
        if max_total_results < 1:
            raise JiraClientError("max_total_results must be at least 1")

        issues: list[dict[str, Any]] = []
        token = next_page_token
        last_page: dict[str, Any] = {}
        reached_last = False

        while True:
            payload: dict[str, Any] = {
                "jql": jql,
                "maxResults": max_results,
            }
            if token:
                payload["nextPageToken"] = token
            if fields:
                payload["fields"] = fields
            if expand:
                payload["expand"] = expand

            page = self._request("POST", "search/jql", json=payload)
            last_page = page
            page_issues = page.get("issues", [])
            if not isinstance(page_issues, list):
                raise JiraClientError("Unexpected Jira search response: 'issues' is not a list")

            remaining = max_total_results - len(issues)
            issues.extend(page_issues[:remaining])

            reached_last = bool(page.get("isLast", False))
            token = page.get("nextPageToken")

            if not fetch_all or reached_last or not token or len(issues) >= max_total_results:
                break

        is_complete = reached_last or (fetch_all and not token and len(issues) < max_total_results)

        return {
            "total": len(issues) if is_complete else last_page.get("total"),
            "returned": len(issues),
            "is_complete": is_complete,
            "next_page_token": None if is_complete else token,
            "issues": issues,
        }

    def count_issues(self, *, jql: str, max_total_results: int = 1000) -> dict[str, Any]:
        """Count matching issues exactly when the result set fits the safety ceiling."""
        result = self.search_issues(
            jql=jql,
            max_results=100,
            fetch_all=True,
            max_total_results=max_total_results,
            fields=["id"],
        )
        return {
            "count": result["returned"],
            "is_exact": bool(result["is_complete"]),
        }

    def get_issue_comments(self, issue_key: str, *, max_results: int = 100) -> dict[str, Any]:
        if not 1 <= max_results <= 100:
            raise JiraClientError("max_results must be between 1 and 100")
        return self._request(
            "GET",
            f"issue/{issue_key}/comment",
            params={"maxResults": max_results},
        )

    def get_issue_changelog(self, issue_key: str, *, max_results: int = 100) -> dict[str, Any]:
        if not 1 <= max_results <= 100:
            raise JiraClientError("max_results must be between 1 and 100")
        return self._request(
            "GET",
            f"issue/{issue_key}/changelog",
            params={"maxResults": max_results},
        )


if __name__ == "__main__":
    print("Use server.py to start the MCP server.")
