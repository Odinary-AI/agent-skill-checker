# Codex Profile

Apply these rules only when the selected profile is `codex`. They supplement
the portable rules and never become generic Agent Skills requirements.

### CODEX-DESCRIPTION — Trigger quality

- Inspect: Check whether the frontmatter description lets Codex distinguish
  appropriate implicit use from adjacent tasks.
- Finding: Report a vague, process-only, or dangerously broad Codex trigger.
- Evidence: Quote the description and the conflicting or missing boundary.
- Not-assessable: Record unavailable product context when several trigger
  interpretations remain plausible.
- Recommendation: Describe the observable situations that should activate the
  Skill and exclude the nearest unsafe or unrelated cases.

### CODEX-OPENAI-YAML — Interface consistency

- Inspect: When `agents/openai.yaml` is present, compare supported interface
  fields with the Skill name, description, and documented behavior.
- Finding: Report a material contradiction or invalid supported field.
- Evidence: Cite the metadata field and conflicting Skill evidence.
- Not-assessable: Record metadata syntax outside the bounded inspector instead
  of guessing its value.
- Recommendation: Align the interface metadata with `SKILL.md` or remove an
  unnecessary optional field.

### CODEX-IMPLICIT-INVOCATION — Safe activation policy

- Inspect: Compare implicit invocation policy with the Skill's side effects,
  authority boundaries, and required user intent.
- Finding: Report implicit activation that could initiate consequential work
  without a required explicit request.
- Evidence: Cite the policy field and the consequential target instruction.
- Not-assessable: Record host-owned invocation behavior that is not present in
  the target.
- Recommendation: Require explicit invocation for consequential actions or
  narrow the implicitly safe path.

### CODEX-TOOL-DEPENDENCY — Declared Codex tools

- Inspect: Compare Codex tool dependency metadata with tools the workflow
  requires.
- Finding: Report a required Codex tool that is missing, empty, contradictory,
  or lacks an unavailable-tool path.
- Evidence: Cite the consuming instruction and the relevant dependency entry.
- Not-assessable: Record host-provided tools whose availability cannot be
  established from the target.
- Recommendation: Declare the tool accurately and define bounded behavior when
  it is unavailable.
