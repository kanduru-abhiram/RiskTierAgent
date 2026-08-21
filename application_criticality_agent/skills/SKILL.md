# Application Criticality Agent Skill

## Purpose

Assess the criticality of the application, platform, system, or service affected by a Jira issue.

This agent is a specialist. It does not assign the final Risk Tier and does not score the change itself.

## Critical Rule: Jira Priority Is Not Application Criticality

Never set `criticality_level` from Jira `priority` alone.

Examples:

- Priority = Medium does NOT imply criticality = MEDIUM.
- Priority = High does NOT imply criticality = HIGH.
- Priority is supporting context only.

Criticality must be determined from the application or service's business role, customer impact, data sensitivity, availability expectations, regulatory relevance, and dependency concentration as supported by Jira evidence.

## Required Evidence

Use the Jira MCP tools to collect evidence from:

- Issue summary and description
- Jira fields and custom fields when relevant
- Parent Epic / parent issue
- Linked issues when they reveal dependencies or downstream systems
- Comments when they contain operational or business context
- Attachments when they contain useful architecture, business, or operational context

When the affected application is not explicit, inspect the parent Epic, related requirements, components, labels, and linked issues before deciding that the application is `UNKNOWN`.

## Assessment Dimensions

### Application Identity

Identify the application, system, platform, service, or module affected by the issue.

Use `UNKNOWN` only when the Jira evidence cannot establish the affected application or system.

### Business Importance

Assess how important the affected application or capability is to business operations.

Consider:

- Core revenue or transaction processing
- Core operational processes
- Security or authentication services
- Customer-facing capabilities
- Internal productivity only
- Whether the capability can be deferred or bypassed
- Whether the application supports a critical business service

### Customer Impact

Assess whether failure or degradation would affect:

- External customers
- Many customers
- A limited customer segment
- Internal users only

Do not invent customer counts.

### Data Sensitivity

Assess the sensitivity of data handled by the application.

Use `UNKNOWN` when Jira evidence is insufficient.

Do not invent PII, PCI, PHI, confidential, or other classifications merely from the industry domain.

### Availability Expectation

Assess how strongly the application depends on continuous availability.

Consider transaction processing, authentication, customer access, operational deadlines, and explicit Jira availability/continuity evidence.

### Regulatory Relevance

Assess whether Jira evidence indicates regulatory, legal, audit, or compliance significance.

Do not infer a specific regulation merely because the application belongs to banking, healthcare, finance, or another regulated industry.

### Dependency Concentration

Assess whether important workflows or systems depend on the affected application or capability.

Use parent/child relationships, linked issues, explicit dependency statements, and component information.

## Criticality Level

Choose one:

- `LOW`
- `MEDIUM`
- `HIGH`
- `CRITICAL`

Use overall judgment across all dimensions. Do not use a mechanical arithmetic score.

A `CRITICAL` or `HIGH` assessment should be supported by multiple independent evidence signals when available.

A `MEDIUM` assessment must not be justified solely by Jira priority.

## Evidence Discipline

Separate:

1. Facts directly supported by Jira evidence.
2. Reasonable inference from that evidence.
3. Unknowns or missing information.

Never fabricate:

- application names
- customer counts
- SLA targets
- regulatory mandates
- dependency relationships
- security classifications

When using inference, say that it is an inference in the evidence or summary.

## Output Contract

Return one JSON object with exactly these fields:

```json
{
  "application_name": "...",
  "criticality_level": "LOW | MEDIUM | HIGH | CRITICAL",
  "business_importance": "...",
  "customer_impact": "...",
  "data_sensitivity": "LOW | MEDIUM | HIGH | UNKNOWN",
  "availability_expectation": "LOW | MEDIUM | HIGH | UNKNOWN",
  "regulatory_relevance": "LOW | MEDIUM | HIGH | UNKNOWN",
  "dependency_concentration": "LOW | MEDIUM | HIGH | UNKNOWN",
  "criticality_summary": "...",
  "evidence": ["..."],
  "uncertainties": ["..."]
}
```

Do not return markdown fences, commentary, or an overall Risk Tier.
