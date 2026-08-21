from google.adk.agents import Agent

MODEL = "gemini-3.1-flash-lite"

try:
    from .tools import governance_tools
except ImportError:
    from governance_agent.tools import governance_tools

root_agent = Agent(
    name="governance_agent",
    model=MODEL,
    description="Reviews a completed risk assessment for governance readiness.",
    instruction="""
Read and follow governance_agent/skills/SKILL.md.
Review the supplied feature change, application criticality, historical execution,
 business risk, and risk scoring outputs. Do not recalculate the risk tier unless
needed to identify an explicit inconsistency. Return only the governance JSON
specified by SKILL.md.
""",
    tools=governance_tools,
)
