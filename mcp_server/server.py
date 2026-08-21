from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from fastmcp import FastMCP

from jira_client import JiraClient

load_dotenv()

mcp = FastMCP("generic-jira-mcp")


def _client() -> JiraClient:
    return JiraClient.from_env()


@mcp.tool
def get_issue(
    issue_key: str,
    expand: str = "names,schema,operations,editmeta,changelog,renderedFields",
) -> dict[str, Any]:
    """Get a Jira issue with standard and custom fields plus optional expansions."""
    return _client().get_issue(issue_key, expand=expand)


@mcp.tool
def search_issues(
    jql: str,
    max_results: int = 100,
    fetch_all: bool = True,
    max_total_results: int = 1000,
    next_page_token: str | None = None,
    fields: list[str] | None = None,
    expand: str | None = None,
) -> dict[str, Any]:
    """Search Jira issues. When fetch_all is true, pagination is handled internally."""
    return _client().search_issues(
        jql=jql,
        max_results=max_results,
        fetch_all=fetch_all,
        max_total_results=max_total_results,
        next_page_token=next_page_token,
        fields=fields,
        expand=expand,
    )


@mcp.tool
def count_issues(jql: str, max_total_results: int = 1000) -> dict[str, Any]:
    """Count Jira issues matching JQL without returning full issue payloads."""
    return _client().count_issues(jql=jql, max_total_results=max_total_results)


@mcp.tool
def get_issue_comments(issue_key: str, max_results: int = 100) -> dict[str, Any]:
    """Get comments for a Jira issue."""
    return _client().get_issue_comments(issue_key, max_results=max_results)


@mcp.tool
def get_issue_changelog(issue_key: str, max_results: int = 100) -> dict[str, Any]:
    """Get the Jira issue changelog."""
    return _client().get_issue_changelog(issue_key, max_results=max_results)


@mcp.tool
def get_issue_attachments(issue_key: str) -> dict[str, Any]:
    """Get attachment metadata exposed on a Jira issue."""
    issue = _client().get_issue(issue_key, expand="names,schema")
    fields = issue.get("fields", {})
    return {"issue_key": issue_key, "attachments": fields.get("attachment", [])}


@mcp.tool
def get_linked_issues(issue_key: str) -> dict[str, Any]:
    """Get issue-link relationships for a Jira issue."""
    issue = _client().get_issue(issue_key, fields=["issuelinks"], expand="names,schema")
    return {"issue_key": issue_key, "issue_links": issue.get("fields", {}).get("issuelinks", [])}


@mcp.tool
def get_issue_fields(issue_key: str) -> dict[str, Any]:
    """Get the complete Jira fields object, including custom fields."""
    issue = _client().get_issue(issue_key, expand="names,schema,renderedFields")
    return {
        "issue_key": issue_key,
        "fields": issue.get("fields", {}),
        "names": issue.get("names", {}),
        "schema": issue.get("schema", {}),
        "renderedFields": issue.get("renderedFields", {}),
    }


if __name__ == "__main__":
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "9000"))
    mcp.run(transport="streamable-http", host=host, port=port)
