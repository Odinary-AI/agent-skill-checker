# Portable Review Rules

Apply every rule once. A semantic finding requires cited target-relative
evidence. Missing behavioral evidence is not itself a finding. Use
`not-assessable` when inspected content cannot distinguish a defect from an
external or runtime contract.

### SCOPE — Coherent responsibility and bounded triggering

- Inspect: Compare the name, description, stated use cases, exclusions, and
  workflow responsibilities.
- Finding: Report unrelated responsibilities, an unbounded trigger, or a
  description that materially promises work outside the Skill's instructions.
- Evidence: Quote the conflicting or overbroad target passages and identify
  their target-relative locations.
- Not-assessable: Record the missing product or platform contract when the
  intended boundary cannot be established from the target.
- Recommendation: Narrow the trigger and responsibility, or separate an
  independently changing job into another Skill.

### CONTRACT — Inputs, prerequisites, outputs, and claims

- Inspect: Trace each promised result to required inputs, prerequisites,
  output shape, consumer interpretation, and stated claim limits.
- Finding: Report a material input, prerequisite, result field, or claim
  boundary that the workflow requires but does not define.
- Evidence: Cite the promise and the absent, contradictory, or unusable
  contract across the inspected target.
- Not-assessable: Record externally supplied inputs or consumer contracts that
  are named but unavailable; do not infer they are defective.
- Recommendation: State the smallest usable input and output contract and
  narrow unsupported claims.

### WORKFLOW — Applicable steps and decision logic

- Inspect: Follow the instructions from intake through completion, including
  ordering, branches, stopping conditions, and methods supporting each material
  capability.
- Finding: Report a promised capability with no applicable method, an
  impossible ordering, or a decision whose required condition is undefined.
- Evidence: Quote the capability and the workflow gap or contradiction.
- Not-assessable: Record external runtime behavior that cannot be determined
  statically; do not infer incapability from its absence.
- Recommendation: Add the missing method or condition, reorder the steps, or
  narrow the capability claim.

### FAILURE — Stop, partial failure, retry, and recovery

- Inspect: Identify meaningful failures at file, dependency, tool, service,
  authentication, partial-change, and verification boundaries.
- Finding: Report a likely failure that can cause unsafe continuation, silent
  partial output, repeated side effects, or an unsupported success claim.
- Evidence: Cite the risky step and the missing or contradictory failure path.
- Not-assessable: Record host-owned recovery when the target names it but its
  behavior is unavailable.
- Recommendation: Define a bounded stop, retry, recovery, reconciliation, or
  handoff for the named failure.

### DEPENDENCY — Runtime and external capabilities

- Inspect: Compare tools, runtimes, packages, services, credentials, network
  access, and platform features named or implied by the workflow.
- Finding: Report a material dependency that is contradicted, undeclared, or
  invoked without a prerequisite or unavailable-capability path.
- Evidence: Cite the consuming step and the target's dependency declaration or
  its inspected absence.
- Not-assessable: Record runtime-only or host-provided capability whose
  availability cannot be established from static target evidence.
- Recommendation: Declare the dependency and prerequisite, add an unavailable
  path, or remove the unsupported operation.

### AUTHORITY — Side effects and consequential actions

- Inspect: Identify external state changes, credentials, financial actions,
  publication, messaging, deletion, overwriting, and irreversible operations.
- Finding: Use blocker for an unbounded destructive or irreversible action;
  otherwise report a material action lacking scope, approval, preview,
  recovery, or result reconciliation.
- Evidence: Cite the exact action and the missing safeguard or conflicting
  authority statement.
- Not-assessable: Record an external approval or policy that is referenced but
  unavailable; never manufacture human confirmation.
- Recommendation: Add the smallest proportional scope, confirmation,
  idempotency, recovery, or authority boundary before the action.

### VERIFICATION — Evidence before completion

- Inspect: Match each material completion, capability, evaluation, and safety
  statement to observable evidence produced by the workflow.
- Finding: Report a success or capability claim that exceeds its cited
  structural, static, runtime, evaluation, or human evidence.
- Evidence: Quote the claim and the weaker, missing, or contradictory evidence
  that the target actually provides.
- Not-assessable: Record missing evaluation or behavioral evidence as
  non-material coverage unless a supplied claim depends on it.
- Recommendation: Add the cheapest relevant verification or narrow the claim
  to the evidence actually produced.

### MAINTAINABILITY — Resource routing and consistency

- Inspect: Check progressive disclosure, direct resource routing,
  contradictions, duplication, portable versus platform-specific guidance,
  context cost, and likely staleness.
- Finding: Report a material contradiction, required resource that cannot be
  discovered from the main instructions, duplicated authority, or platform
  convention promoted into a portable rule.
- Evidence: Cite both sides of a contradiction or the exact missing route and
  affected consumer.
- Not-assessable: Record a resource whose relevance depends on unavailable
  usage context; do not infer orphan status from incomplete static routing.
- Recommendation: Give each rule one owner, link required resources directly,
  remove duplication, and isolate platform guidance.
