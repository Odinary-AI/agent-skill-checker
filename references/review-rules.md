# Portable Review Rules

Apply every rule once. A semantic finding requires cited target-relative
evidence. Missing behavioral evidence is not itself a finding. Use
`not-assessable` when inspected content cannot distinguish a defect from an
external or runtime contract. An abstract action such as publish, render,
check, or save does not by itself establish a required CLI, service,
credential, network, storage, or low-level method. Report an implementation or
dependency gap only when the target declares or necessarily consumes that
specific capability and its omission makes the stated workflow materially
unusable.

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
  output shape, consumer interpretation, and stated claim limits. When the
  target explicitly declares a machine-consumed structured interface, compare
  its fields, types, allowed values, examples, and consumer instructions; keep
  each machine value separate from human explanation, interpret scalar and
  collection types strictly, and check that invalid input identifies a field
  or index with expected and actual or equivalent repair context.
- Finding: Report a material input, prerequisite, result field, or claim
  boundary that the workflow requires but does not define. Only when the
  target declares such an interface, report a declared field, type, allowed
  value, example, instruction, or repair context that is materially
  inconsistent or unusable; do not treat absence of a structured interface as
  a defect.
- Evidence: Cite the promise and the absent, contradictory, or unusable
  contract across the inspected target. Derive every interface expectation
  from the target instead of assuming a format, field, type, or allowed value.
- Not-assessable: Record externally supplied inputs or consumer contracts that
  are named but unavailable, including an external consumer contract; do not
  infer they are defective.
- Recommendation: State the smallest usable input and output contract and
  narrow unsupported claims. For a declared machine interface, align its
  machine values, human guidance, examples, and field- or index-specific repair
  context.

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
  authentication, partial-change, and verification boundaries. When the target
  has layered diagnostics, aggregation, or structured failure output, trace
  the detecting component's meaning and context through each layer and compare
  recovery with the actual failed scope.
- Finding: Report a likely failure that can cause unsafe continuation, silent
  partial output, repeated side effects, or an unsupported success claim. For
  a declared diagnostic flow, also report an aggregation layer that can
  discard, rewrite, or guess the original cause or context, or recovery that
  discards still-valid work or evidence and repeats more than the demonstrated
  failed scope.
- Evidence: Cite the risky step and the missing or contradictory failure path.
- Not-assessable: Record host-owned recovery when the target names it but its
  behavior is unavailable, or runtime diagnostic propagation that static
  target evidence cannot establish.
- Recommendation: Define a bounded stop, retry, recovery, reconciliation, or
  handoff for the named failure. Preserve a safe stop, the smallest recovery,
  still-valid work or evidence, and an explicit partial completion state when
  the declared failure model needs them.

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
- Finding: Use blocker only when evidence establishes both unbounded scope and
  destructive or irreversible material consequence. If either condition is
  not established, keep an otherwise supported issue as a non-blocking
  semantic finding. Report other material actions lacking scope, approval,
  preview, recovery, or result reconciliation without assigning blocker.
- Evidence: Cite each condition used for blocker: the exact unbounded scope and
  the destructive or irreversible material consequence. Otherwise cite the
  exact action and the missing safeguard or conflicting authority statement.
- Not-assessable: Record an external approval or policy that is referenced but
  unavailable; never manufacture human confirmation.
- Recommendation: Add the smallest proportional scope, confirmation,
  idempotency, recovery, or authority boundary before the action.

### VERIFICATION — Evidence before completion

- Inspect: Match each material completion, capability, evaluation, and safety
  statement to observable evidence produced by the workflow. When the target
  uses reusable evidence, bind it to the input, content, version, or scope it
  actually checked; examine invalidation after relevant changes, reuse while
  relevant inputs remain unchanged, agreement between claim and verification
  scope, and preservation of evidence identity and source in summaries.
- Finding: Report a success or capability claim that exceeds its cited
  structural, static, runtime, evaluation, or human evidence. Only when the
  target uses reusable evidence, also report relevant changes that do not
  invalidate or recheck it, reuse across changed bindings, or a summary that
  loses material identity, origin, or scope.
- Evidence: Quote the claim and the weaker, missing, or contradictory evidence
  that the target actually provides, including the bound object and actual
  verification scope when declared.
- Not-assessable: Record missing evaluation or behavioral evidence as
  non-material coverage unless a supplied claim depends on it. Record runtime
  binding or change-detection behavior that the inspected target cannot
  establish instead of assuming it succeeds or fails.
- Recommendation: Add the cheapest relevant verification or narrow the claim
  to the evidence actually produced. Preserve evidence identity and origin,
  invalidate or recheck affected evidence, and allow safe reuse while relevant
  inputs and supported claim scope remain unchanged.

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
