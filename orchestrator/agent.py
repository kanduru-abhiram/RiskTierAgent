from pathlib import Path

from google.adk.agents import Agent

from .tools import (
    a2a_call,
    jira_count,
    jira_get_issue,
    jira_get_issue_fields,
    jira_search,
)

MODEL = "gemini-3.1-flash-lite"
SKILL_PATH = Path(__file__).parent / "skills" / "SKILL.md"
INSTRUCTION = SKILL_PATH.read_text(encoding="utf-8")

root_agent = Agent(
    name="orchestrator",
    model=MODEL,
    description="Generic user-facing Jira and Risk Tier coordinator.",
    instruction=INSTRUCTION,
    tools=[
        jira_search,
        jira_count,
        jira_get_issue,
        jira_get_issue_fields,
        a2a_call,
    ],
)
