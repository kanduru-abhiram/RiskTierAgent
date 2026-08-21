import os

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import MCPToolset, StreamableHTTPConnectionParams

from .tools import jira_tools

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
MCP_URL = os.getenv("JIRA_MCP_URL", "http://localhost:9000/mcp")

mcp_toolset = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(url=MCP_URL)
)

root_agent = Agent(
    name="risk_scoring_agent",
    model=MODEL,
    instruction="""
You are the Risk Scoring Agent in a minimal capstone Risk Tier system.

Use the scoring policy in skills/SKILL.md as the authoritative business rule.
Your job is to combine the outputs of the Feature Change, Application Criticality,
Historical Execution, and Business Risk agents into one risk assessment.

The user may provide the specialist outputs directly in the request. Treat those
outputs as the primary inputs. Use Jira MCP tools only when the supplied evidence
is insufficient to identify the Jira issue or verify a basic fact.

Do not invent evidence, metrics, or scores. Do not silently replace a missing
specialist assessment. Record missing or uncertain inputs explicitly.

Return only the JSON object defined by SKILL.md.
""",
    tools=[mcp_toolset, *jira_tools],
)
