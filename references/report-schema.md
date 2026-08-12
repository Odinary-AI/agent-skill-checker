# Report Contract

Build one normalized report, then render it as Markdown or JSON. Presentation
verbosity may compress explanation only. It never changes the normalized
findings, `not_assessable` items, limitations, status, or claim boundary.

## Status

- `blocked`: at least one confirmed blocker.
- `needs-review`: no blocker and at least one major or minor finding, or a
  material `not_assessable` item.
- `no-common-issues-found`: every applicable rule was assessed and there is no
  finding or material `not_assessable` item.
- No status: deterministic inspection or another required phase did not
  complete; return the operational error instead of this report.

Never emit a numeric score. These statuses never mean safety, production
readiness, release readiness, publication approval, deployment approval,
`human_confirmed`, or accountable-human acceptance.

## Finding

Every finding contains:

- `rule_id`;
- `severity`: `blocker`, `major`, `minor`, or `info`;
- `check_type`: `deterministic` or `semantic`;
- `evidence_strength`: `confirmed` or `inferred`;
- `file` and one-based `line`, or null when unavailable;
- `evidence` and bounded `impact`;
- `recommendation`.

When carrying a static finding into the final report, preserve its rule,
severity, location, evidence, `check_type`, and `evidence_strength`; add the
bounded impact and recommendation required by the final report. Preserve all
deterministic findings, removing only an exact duplicate with the same rule,
file, line, and evidence. Consolidate semantic findings by causal problem as
defined in `SKILL.md`: keep one primary finding unless another rule has
independent target evidence and an independent impact or remediation. Sort
severity in the order `blocker`, `major`, `minor`, `info`, then file, line, and
rule ID.

## Not assessable

Every item contains `rule_id`, `reason`, `needed_evidence`, and whether the item
is material to status. Missing evidence never becomes a defect by itself.

## JSON

```json
{
  "schema": "agent-skill-checker.report.v2",
  "schema_version": "2",
  "target": "/resolved/target",
  "profile": "generic",
  "status": "needs-review",
  "findings": [],
  "not_assessable": [],
  "limitations": [],
  "claim_boundary": "Bounded static and semantic review only; not safety, readiness, release, publication, deployment, or human acceptance."
}
```

Return plain valid JSON without Markdown fences around the final object.

## Markdown

Render sections in this order:

1. `# Skill Check: <target name>`
2. `Status`
3. `Scope and profile`
4. `Findings`
5. `Not assessable`
6. `Limitations`
7. `Claim boundary`

For each finding show rule, severity, evidence location, evidence, impact, and
recommendation. If a section has no items, write `None`.
