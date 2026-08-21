from __future__ import annotations

import json
import os
from typing import Any

import httpx
from fastmcp import Client as MCPClient
from a2a.client import ClientConfig, ClientFactory
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest

JIRA_MCP_URL = os.getenv("JIRA_MCP_URL", "http://127.0.0.1:9000/mcp")
A2A_BASE_URL = os.getenv("A2A_BASE_URL", "http://127.0.0.1:8000")
A2A_TIMEOUT = float(os.getenv("A2A_TIMEOUT", "90"))

A2A_PATHS = {
    "feature_change_agent": "/a2a/feature_change_agent",
    "application_criticality_agent": "/a2a/application_criticality_agent",
    "historical_execution_agent": "/a2a/historical_execution_agent",
    "business_risk_agent": "/a2a/business_risk_agent",
    "risk_scoring_agent": "/a2a/risk_scoring_agent",
    "governance_agent": "/a2a/governance_agent",
}


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_json_safe(v) for v in value]
    if hasattr(value, "model_dump"):
        try:
            return value.model_dump(mode="json")
        except Exception:
            pass
    if hasattr(value, "__dict__"):
        try:
            return {
                str(k): _json_safe(v)
                for k, v in vars(value).items()
                if not str(k).startswith("_")
            }
        except Exception:
            pass
    return str(value)


def _normalize_mcp_result(result: Any) -> Any:
    structured = getattr(result, "structured_content", None)
    if structured not in (None, {}, []):
        return _json_safe(structured)

    data = getattr(result, "data", None)
    if data not in (None, {}, []):
        return _json_safe(data)

    content = getattr(result, "content", None)
    if isinstance(content, list):
        texts: list[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                texts.append(text)
        if len(texts) == 1:
            try:
                return json.loads(texts[0])
            except Exception:
                return texts[0]
        if texts:
            return texts

    return _json_safe(result)


async def _mcp_call(tool_name: str, arguments: dict[str, Any]) -> Any:
    async with MCPClient(JIRA_MCP_URL) as client:
        result = await client.call_tool(tool_name, arguments)
    return _normalize_mcp_result(result)


async def jira_search(
    jql: str,
    max_results: int = 100,
    fetch_all: bool = True,
    max_total_results: int = 1000,
) -> Any:
    """Search Jira using the generic Phase 0 MCP tool."""
    return await _mcp_call(
        "search_issues",
        {
            "jql": jql,
            "max_results": max(1, min(int(max_results), 100)),
            "fetch_all": bool(fetch_all),
            "max_total_results": max(1, min(int(max_total_results), 1000)),
        },
    )


async def jira_count(
    jql: str,
    max_total_results: int = 1000,
) -> Any:
    """Count Jira issues using the generic Phase 0 MCP tool."""
    return await _mcp_call(
        "count_issues",
        {
            "jql": jql,
            "max_total_results": max(1, min(int(max_total_results), 1000)),
        },
    )


async def jira_get_issue(issue_key: str) -> Any:
    """Retrieve a Jira issue by an issue key present in user/Jira evidence."""
    return await _mcp_call("get_issue", {"issue_key": issue_key})


async def jira_get_issue_fields(issue_key: str) -> Any:
    """Retrieve all fields returned by the Phase 0 MCP for an issue."""
    return await _mcp_call("get_issue_fields", {"issue_key": issue_key})


def _canonical_agent_name(agent_name: str) -> str:
    """Normalize natural-language A2A agent names to the server route name."""
    name = str(agent_name).strip().lower()
    name = name.replace("-", "_").replace(" ", "_")

    for suffix in ("_specialist", "_agent"):
        while name.endswith(suffix + suffix):
            name = name[: -len(suffix)]

    if name.endswith("_specialist"):
        name = name[: -len("_specialist")]

    if not name.endswith("_agent"):
        name = name + "_agent"

    return name


async def a2a_call(agent_name: str, instruction: str) -> dict[str, Any]:
    """
    Call one named specialist through the single-port A2A host.

    The LLM may use a natural name such as ``risk_scoring`` or
    ``Risk Scoring Agent``. This wrapper normalizes that name to the
    canonical agent directory/route used by the A2A server.
    """
    canonical_name = _canonical_agent_name(agent_name)

    if canonical_name not in A2A_PATHS:
        raise ValueError(
            f"Unknown A2A agent: {agent_name}. "
            f"Available agents: {', '.join(sorted(A2A_PATHS))}"
        )

    url = A2A_BASE_URL.rstrip("/") + A2A_PATHS[canonical_name]
    timeout = httpx.Timeout(A2A_TIMEOUT, connect=10.0)

    async with httpx.AsyncClient(timeout=timeout) as httpx_client:
        factory = ClientFactory(
            config=ClientConfig(httpx_client=httpx_client, streaming=False)
        )
        client = await factory.create_from_url(url)
        message = new_text_message(instruction, role=Role.ROLE_USER)
        request = SendMessageRequest(message=message)

        texts: list[str] = []
        async for response in client.send_message(request):
            message_obj = getattr(response, "message", None)
            parts = getattr(message_obj, "parts", None) if message_obj else None
            if parts:
                for part in parts:
                    text = getattr(part, "text", None)
                    if text:
                        texts.append(text)

    return {
        "agent_name": canonical_name,
        "result": "\n".join(texts).strip(),
    }
