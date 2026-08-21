import os

from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StreamableHTTPConnectionParams

MCP_URL = os.getenv("JIRA_MCP_URL", "http://localhost:9000/mcp")

jira_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=MCP_URL,
        headers={
            "Accept": "application/json, text/event-stream",
        },
    ),
    tool_filter=[
        "get_issue",
        "get_issue_fields",
        "get_issue_comments",
        "get_issue_changelog",
        "get_linked_issues",
        "search_issues",
    ],
)
