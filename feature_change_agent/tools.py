from __future__ import annotations

import os

from dotenv import load_dotenv
from google.adk.tools.mcp_tool import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

load_dotenv()

MCP_SERVER_URL = os.getenv("JIRA_MCP_URL", "http://localhost:9000/mcp")


def _jira_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    }
    token = os.getenv("JIRA_MCP_AUTH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


jira_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=MCP_SERVER_URL,
        headers=_jira_headers(),
    ),
    tool_filter=[
        "get_issue",
        "get_issue_fields",
        "get_issue_comments",
        "get_issue_changelog",
        "get_issue_attachments",
        "get_linked_issues",
    ],
)
