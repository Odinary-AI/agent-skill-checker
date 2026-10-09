> **Deprecated — archived on 2026-10-09.**
> `agent-skill-checker` is retired. Its checking capability has been fully
> absorbed into **Skill Creator King (SCK)**, which is actively maintained and
> also covers Skill creation and usage-based reflection:
> **https://github.com/Odinary-AI/skill-creator-king**
> 本仓库已退役归档，检查能力已由 Skill Creator King 接替并提供持续维护。
> This archive remains readable for reference and receives no further updates;
> existing local copies keep working unchanged.

# agent-skill-checker

`agent-skill-checker` reviews one explicitly selected Agent Skill directory
without modifying or executing the target. It runs a bounded deterministic
preflight and then asks the agent to perform one semantic review.

## Coverage

The deterministic preflight checks containment, inventory, readable
`SKILL.md`, simple frontmatter scalars, straightforward explicit Markdown
links, and supported Codex metadata. It does not infer dependencies from bare
paths, backticks, examples, scripts, or assets. Unsupported syntax remains a
visible limitation.

The agent applies eight portable concerns: scope, contract, workflow, failure,
dependency, authority, verification, and maintainability. Codex-only rules are
kept in the optional `codex` profile.

The inspector emits `agent-skill-checker.static-inspection.v2`. The complete
normalized Markdown or JSON report uses `agent-skill-checker.report.v2`.

Statuses are limited to `blocked`, `needs-review`, and
`no-common-issues-found`. There is no numeric score. Output is diagnostic
evidence, not behavioral validation, a security audit, readiness
certification, release or publication approval, or proof of safety.

## Requirements

- an Agent Skills-compatible host;
- Python 3.9 or later;
- no third-party Python packages.

## Install

For a personal Codex installation:

```bash
git clone https://github.com/Odinary-AI/agent-skill-checker.git
mkdir -p ~/.codex/skills/agent-skill-checker
cp -R agent-skill-checker/README.md agent-skill-checker/SKILL.md \
  agent-skill-checker/LICENSE agent-skill-checker/agents \
  agent-skill-checker/references agent-skill-checker/scripts \
  ~/.codex/skills/agent-skill-checker/
```

## Use

```text
Use $agent-skill-checker to review /absolute/path/to/one-skill without modifying it.
```

Optional choices are profile (`auto`, `generic`, or `codex`), Markdown or JSON
output, and concise or full presentation. Presentation changes explanation
length only.

To run only the deterministic preflight:

```bash
python3 scripts/inspect_skill.py /absolute/path/to/one-skill --profile auto
```

## Safety boundary

The checker never modifies the target, executes or imports target code,
installs target dependencies, authenticates services, calls target tools,
follows an escaping path or symbolic link, or inspects the surrounding
repository as target evidence.

## License

Available under the [MIT License](LICENSE).
