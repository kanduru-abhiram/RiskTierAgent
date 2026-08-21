# Historical Execution Agent Skill

## Purpose

Assess historical execution evidence relevant to a Jira change.

This agent is a specialist. It does not assign the final Risk Tier, assess application criticality,
or calculate a score for the change.

## Evidence Scope

Use Jira as the source of historical execution evidence. The generic Jira MCP may provide:

- Current issue details and fields
- Comments
- Changelog / status history
- Linked issues
- Attachments when they contain useful execution evidence
- JQL search results for focused retrieval of related historical issues

This is a capstone implementation. Jira history is a proxy for execution history; do not imply that
it represents complete CI/CD, deployment, monitoring, or production-incident telemetry unless such
evidence is explicitly present in Jira.

## What to Look For

### Similar Change History

Look for prior work that appears materially similar to the current change, such as:

- Previous implementation of the same capability
- Earlier versions of the same feature
- Related enhancements or migrations
- Repeated changes to the same component or business flow

Use the issue summary, description, labels, components, parent/epic relationships, versions, and
linked issues when available.

### Defect History

Look for historical evidence of:

- Bugs linked to the same capability
- Production or customer-impacting defects documented in Jira
- Reopened work
- Failed validation or testing
- Repeated defect themes

Do not assume every Bug issue indicates a serious execution failure.

### Rework and Rollback Signals

Look for evidence such as:

- Reopened stories or tasks
- Rework after implementation
- Rollback or revert language
- Hotfixes
- Emergency fixes
- Repeated changes after release

Only call something a rollback, hotfix, or failed release when Jira evidence supports that wording.

### Release History

Use release/version information, comments, changelog entries, and related issues to identify:

- Prior release progression
- Delays or repeated rescheduling
- Release-related defects
- Post-release fixes
- Repeated execution concerns around the capability

Do not invent deployment frequency, change-failure rate, lead time, or incident statistics.

## Changelog Interpretation

The issue changelog can show status progression and field changes over time. Use it as evidence of
workflow movement, reopening, reassignment, or other meaningful execution signals.

Do not interpret a normal status progression as a failure.

## Focused JQL Search

Use `search_issues` only when it helps find relevant historical evidence.

Prefer focused queries based on:

- The same project
- The same parent or epic
- The same component or label
- Clearly related keywords
- Specific issue types such as Bug when there is a reason to look for defects

Avoid broad searches that return large unrelated result sets.

## Signal Assessment

Choose one historical signal:

- `LOW`: history is broadly stable or shows few relevant execution concerns.
- `MEDIUM`: mixed history, some defects/rework, or limited but non-trivial concerns.
- `HIGH`: repeated or significant defects, rollback/revert evidence, recurring incidents, or clearly
  problematic execution history.
- `UNKNOWN`: insufficient relevant Jira history.

Choose one execution reliability value:

- `STABLE`: evidence supports generally reliable execution.
- `MIXED`: evidence contains both positive and negative signals.
- `UNSTABLE`: repeated or significant execution problems are evident.
- `UNKNOWN`: insufficient evidence.

Do not turn these labels into a numeric score.

## Evidence Discipline

Separate:

1. Facts directly supported by Jira.
2. Reasonable interpretation of those facts.
3. Unknowns and missing operational evidence.

Do not fabricate:

- Deployment counts
- Failure percentages
- Rollback percentages
- Production incident counts
- Mean time to recovery
- Change lead time
- Availability metrics
- Test pass rates

If history is insufficient, use `UNKNOWN` and explain what would be needed.

## Output Contract

Return one JSON object with exactly these fields:

```json
{
  "historical_signal": "LOW | MEDIUM | HIGH | UNKNOWN",
  "execution_reliability": "STABLE | MIXED | UNSTABLE | UNKNOWN",
  "similar_change_history": "...",
  "defect_history": "...",
  "rework_or_rollback_signal": "...",
  "release_history": "...",
  "historical_summary": "...",
  "evidence": ["..."],
  "uncertainties": ["..."]
}
```

Do not return markdown fences, commentary, or an overall Risk Tier.
