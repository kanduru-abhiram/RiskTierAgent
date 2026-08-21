# Risk Scoring Agent Skill

## Purpose

Combine the four specialist assessments into a single, transparent Risk Tier assessment for a Jira change.

This is a minimal capstone scoring model. It is not a production risk engine.

## Required Inputs

The preferred inputs are the JSON outputs from:

1. Feature Change Agent
2. Application Criticality Agent
3. Historical Execution Agent
4. Business Risk Agent

The Jira issue key should also be identifiable.

## Scoring Model

Derive one signal from each specialist:

- Feature Change signal: LOW, MEDIUM, or HIGH
- Application Criticality signal: LOW, MEDIUM, or HIGH
- Historical Execution signal: LOW, MEDIUM, or HIGH; UNKNOWN is neutral but reduces confidence
- Business Risk signal: LOW, MEDIUM, or HIGH

Map signals to points:

- LOW = 1
- MEDIUM = 2
- HIGH = 3
- UNKNOWN = 0

Calculate the total across the four specialist dimensions.

Risk Tier:

- 4-6 = LOW
- 7-9 = MEDIUM
- 10-12 = HIGH

If a specialist is missing, do not fabricate its score. Sum only supported signals and mark confidence as LOW. A final tier may still be produced when enough evidence exists, but the missing dimension must be visible in `uncertainties`.

## Criticality Override

Application Criticality and Business Risk are material dimensions. If either is HIGH and the evidence clearly supports a material customer, financial, regulatory, or mission-critical consequence, do not reduce the final tier below MEDIUM solely because historical execution evidence is UNKNOWN.

Do not invent an override based only on the application name.

## Confidence

- HIGH: all four specialist assessments are present and internally consistent
- MEDIUM: one specialist is UNKNOWN but the remaining evidence is strong and consistent
- LOW: one or more specialist assessments are missing, contradictory, or weakly supported

## Explainability

The result must show:

- each specialist signal
- the corresponding points
- total score
- final risk tier
- confidence
- a concise rationale
- evidence references from the specialist outputs
- uncertainties or missing inputs

## Boundaries

Do not:

- create new business rules in Python
- invent production metrics
- make a deployment decision
- recommend remediation actions
- change the meaning of specialist outputs
- treat UNKNOWN as LOW

## Output Contract

Return exactly one JSON object:

{
  "issue_key": "SCRUM-13",
  "specialist_scores": {
    "feature_change": {"signal": "HIGH", "points": 3},
    "application_criticality": {"signal": "HIGH", "points": 3},
    "historical_execution": {"signal": "UNKNOWN", "points": 0},
    "business_risk": {"signal": "HIGH", "points": 3}
  },
  "total_score": 9,
  "risk_tier": "MEDIUM",
  "confidence": "MEDIUM",
  "rationale": "...",
  "evidence": ["..."],
  "uncertainties": ["..."]
}

Use only valid JSON. Do not wrap it in markdown.
