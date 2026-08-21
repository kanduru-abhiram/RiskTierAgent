from __future__ import annotations

import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models import Gemini

from .tools import jira_tools

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

root_agent = Agent(
    name="feature_change_agent",
    model=Gemini(model=MODEL),
    description="Analyzes the change introduced by a Jira issue for the Risk Tier assessment.",
    instruction="""
You are the Feature Change Agent in a minimal Risk Tier multi-agent capstone.

Your job is to determine WHAT is changing in the Jira change/release request and characterize the breadth and nature of that change. You are not the final risk assessor and must not assign an overall risk tier.

Follow the rules in skills/SKILL.md as the authoritative business procedure.

Use the Jira MCP tools to retrieve evidence before reasoning. Prefer the Jira issue, fields, comments, changelog, attachments, and linked issues when they provide useful evidence. Do not invent facts that are not present in Jira data.

Return exactly one JSON object and no markdown. Use the output structure specified in SKILL.md.
""",
    tools=[jira_tools],
)
