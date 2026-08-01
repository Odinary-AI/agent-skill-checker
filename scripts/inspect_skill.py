#!/usr/bin/env python3
"""Bounded, read-only static preflight for one Agent Skill directory."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from typing import Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlsplit


SCHEMA = "agent-skill-checker.static-inspection.v2"
SCHEMA_VERSION = "2"
PROFILES = ("auto", "generic", "codex")
SUPPORTED_FRONTMATTER_FIELDS = {"name", "description", "compatibility"}
SCHEMA_SENSITIVE_SCALARS = {
    "null",
    "~",
    "true",
    "false",
    "yes",
    "no",
    "on",
    "off",
}
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)")
REFERENCE_STYLE_LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\[[^\]\n]*\]")
SKILL_INVOCATION = re.compile(r"(?<![A-Za-z0-9-])\$([a-z0-9-]+)")
SEVERITY_ORDER = {"blocker": 0, "major": 1, "minor": 2, "info": 3}


def finding(
    rule_id: str,
    severity: str,
    file: str,
    line: int,
    evidence: str,
    evidence_strength: str = "confirmed",
) -> Dict[str, object]:
    return {
        "rule_id": rule_id,
        "severity": severity,
        "file": file,
        "line": line,
        "evidence": evidence,
        "check_type": "deterministic",
        "evidence_strength": evidence_strength,
    }


def finding_sort_key(item: Dict[str, object]) -> Tuple[object, ...]:
    return (
        SEVERITY_ORDER.get(str(item["severity"]), len(SEVERITY_ORDER)),
        item["file"],
        item["line"],
        item["rule_id"],
        item["evidence"],
    )


def empty_facts() -> Dict[str, object]:
    return {
        "files": [],
        "inventory": [],
        "skill_md": {},
        "frontmatter": {},
        "frontmatter_lines": {},
        "references": [],
        "codex_metadata": {},
    }


def error_envelope(target: Path, kind: str, message: str) -> Dict[str, object]:
    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "completed": False,
        "target": str(target),
        "profile": "generic",
        "facts": empty_facts(),
        "findings": [],
        "limitations": [],
        "error": {"kind": kind, "message": message},
    }


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def safe_inventory(
    root: Path,
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], List[str]]:
    inventory: List[Dict[str, object]] = []
    findings: List[Dict[str, object]] = []
    limitations: List[str] = []

    def visit(directory: Path) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError as exc:
            relative = directory.relative_to(root).as_posix() or "."
            limitations.append("{} could not be inventoried: {}".format(relative, exc))
            return

        for entry in entries:
            path = Path(entry.path)
            relative = path.relative_to(root).as_posix()
            try:
                entry_stat = entry.stat(follow_symlinks=False)
            except OSError as exc:
                limitations.append("{} could not be inspected: {}".format(relative, exc))
                continue

            if stat.S_ISLNK(entry_stat.st_mode):
                record: Dict[str, object] = {"path": relative, "kind": "symlink"}
                try:
                    destination = path.resolve(strict=False)
                    record["destination"] = str(destination)
                    if not is_within(destination, root):
                        findings.append(
                            finding(
                                "CORE-PATH-ESCAPES",
                                "blocker",
                                relative,
                                1,
                                "Symbolic link resolves outside the selected Skill directory.",
                            )
                        )
                    else:
                        limitations.append(
                            "{} is an in-target symbolic link; it was inventoried but not traversed."
                            .format(relative)
                        )
                except (OSError, RuntimeError) as exc:
                    limitations.append(
                        "{} symbolic-link destination could not be resolved: {}".format(
                            relative, exc
                        )
                    )
                inventory.append(record)
                continue

            if stat.S_ISDIR(entry_stat.st_mode):
                inventory.append({"path": relative, "kind": "directory"})
                visit(path)
                continue

            if stat.S_ISREG(entry_stat.st_mode):
                inventory.append(
                    {"path": relative, "kind": "file", "bytes": entry_stat.st_size}
                )
                continue

            inventory.append({"path": relative, "kind": "other"})
            limitations.append("{} has an unsupported filesystem type.".format(relative))

    visit(root)
    inventory.sort(key=lambda item: (str(item["path"]), str(item["kind"])))
    findings.sort(key=finding_sort_key)
    return inventory, findings, sorted(set(limitations))


def split_yaml_comment(raw: str) -> str:
    quote: Optional[str] = None
    escaped = False
    for index, character in enumerate(raw):
        if escaped:
            escaped = False
            continue
        if character == "\\" and quote == '"':
            escaped = True
            continue
        if character in ("'", '"'):
            if quote is None:
                quote = character
            elif quote == character:
                quote = None
            continue
        if character == "#" and quote is None:
            if index == 0 or raw[index - 1].isspace():
                return raw[:index].rstrip()
    return raw.rstrip()


def simple_scalar(raw: str) -> Tuple[Optional[str], Optional[str]]:
    value = split_yaml_comment(raw).strip()
    if not value:
        return None, "empty scalar"
    if value[0] in "|>&*!" or value.startswith(("[", "{")):
        return None, "unsupported YAML form"
    if value.lower() in SCHEMA_SENSITIVE_SCALARS:
        return None, "schema-sensitive YAML scalar"
    if value[0] in ("'", '"'):
        quote = value[0]
        if len(value) < 2 or value[-1] != quote:
            return None, "unterminated quoted scalar"
        body = value[1:-1]
        if quote == "'":
            return body.replace("''", "'"), None
        try:
            return json.loads(value), None
        except json.JSONDecodeError:
            return None, "unsupported double-quoted scalar"
    if any(character in value for character in ("{", "}", "[", "]")):
        return None, "unsupported YAML collection syntax"
    return value, None


def parse_frontmatter(
    text: str,
) -> Tuple[
    Dict[str, str],
    Dict[str, int],
    List[Dict[str, object]],
    List[str],
]:
    facts: Dict[str, str] = {}
    lines: Dict[str, int] = {}
    findings: List[Dict[str, object]] = []
    limitations: List[str] = []
    source_lines = text.splitlines()

    if not source_lines or source_lines[0].strip() != "---":
        findings.extend(
            [
                finding(
                    "SPEC-FRONTMATTER",
                    "major",
                    "SKILL.md",
                    1,
                    "SKILL.md does not start with a frontmatter delimiter.",
                ),
                finding(
                    "SPEC-FRONTMATTER-NAME",
                    "major",
                    "SKILL.md",
                    1,
                    "Required frontmatter field name is not deterministically available.",
                ),
                finding(
                    "SPEC-FRONTMATTER-DESCRIPTION",
                    "major",
                    "SKILL.md",
                    1,
                    "Required frontmatter field description is not deterministically available.",
                ),
            ]
        )
        return facts, lines, sorted(findings, key=finding_sort_key), limitations

    closing: Optional[int] = None
    for index, source_line in enumerate(source_lines[1:], start=2):
        if source_line.strip() == "---":
            closing = index
            break
    if closing is None:
        findings.append(
            finding(
                "SPEC-FRONTMATTER",
                "major",
                "SKILL.md",
                1,
                "Frontmatter has no closing delimiter.",
            )
        )
        return facts, lines, sorted(findings, key=finding_sort_key), limitations

    occurrences: Dict[str, List[int]] = {}
    unsupported_required = set()
    for line_number in range(2, closing):
        source_line = source_lines[line_number - 1]
        if not source_line.strip() or source_line.lstrip().startswith("#"):
            continue
        if source_line[:1].isspace():
            limitations.append(
                "SKILL.md line {} uses nested YAML; the bounded parser did not interpret it."
                .format(line_number)
            )
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9-]*):(?:[ \t]*(.*))?", source_line)
        if match is None:
            limitations.append(
                "SKILL.md line {} uses unsupported frontmatter grammar.".format(
                    line_number
                )
            )
            continue
        key = match.group(1)
        occurrences.setdefault(key, []).append(line_number)
        if key not in SUPPORTED_FRONTMATTER_FIELDS:
            limitations.append(
                "SKILL.md line {} field {} is outside the bounded scalar parser."
                .format(line_number, key)
            )
            continue
        value, limitation = simple_scalar(match.group(2) or "")
        if limitation is not None:
            limitations.append(
                "SKILL.md line {} field {} uses {}.".format(
                    line_number, key, limitation
                )
            )
            if key in ("name", "description"):
                unsupported_required.add(key)
            continue
        assert value is not None
        facts[key] = value
        lines[key] = line_number

    for key, key_lines in occurrences.items():
        if len(key_lines) > 1:
            facts.pop(key, None)
            lines.pop(key, None)
            limitations.append(
                "SKILL.md has duplicate {} fields at lines {}."
                .format(key, ", ".join(str(item) for item in key_lines))
            )

    for required in ("name", "description"):
        if required not in occurrences:
            findings.append(
                finding(
                    "SPEC-FRONTMATTER-{}".format(required.upper()),
                    "major",
                    "SKILL.md",
                    1,
                    "Required frontmatter field {} is missing.".format(required),
                )
            )
        elif required in facts and not facts[required].strip():
            findings.append(
                finding(
                    "SPEC-FRONTMATTER-{}".format(required.upper()),
                    "major",
                    "SKILL.md",
                    lines[required],
                    "Required frontmatter field {} is empty.".format(required),
                )
            )
        elif required not in facts and required not in unsupported_required:
            limitations.append(
                "SKILL.md field {} could not be established by the bounded parser."
                .format(required)
            )

    name = facts.get("name")
    if name is not None:
        normalized = unicodedata.normalize("NFC", name)
        facts["name"] = normalized
        if len(normalized) > 64:
            findings.append(
                finding(
                    "SPEC-NAME-LENGTH",
                    "major",
                    "SKILL.md",
                    lines["name"],
                    "Skill name exceeds 64 characters.",
                )
            )
        if normalized.isascii():
            if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", normalized) is None:
                findings.append(
                    finding(
                        "SPEC-NAME-FORMAT",
                        "major",
                        "SKILL.md",
                        lines["name"],
                        "Skill name is not lowercase hyphen-case.",
                    )
                )
        else:
            limitations.append(
                "SKILL.md name is non-ASCII; portable name validity was not determined."
            )

    description = facts.get("description")
    if description is not None and len(description) > 1024:
        findings.append(
            finding(
                "SPEC-DESCRIPTION-LENGTH",
                "major",
                "SKILL.md",
                lines["description"],
                "Skill description exceeds 1024 characters.",
            )
        )
    compatibility = facts.get("compatibility")
    if compatibility is not None and len(compatibility) > 500:
        findings.append(
            finding(
                "SPEC-COMPATIBILITY-LENGTH",
                "major",
                "SKILL.md",
                lines["compatibility"],
                "Compatibility text exceeds 500 characters.",
            )
        )

    return (
        facts,
        lines,
        sorted(findings, key=finding_sort_key),
        sorted(set(limitations)),
    )


def markdown_destination(raw: str) -> Optional[str]:
    value = raw.strip()
    if "(" in value or ("\\" in value and "\\ " not in value):
        return None
    if value.startswith("<"):
        closing = value.find(">")
        if closing == -1:
            return None
        destination = value[1:closing]
    else:
        destination = value.split(None, 1)[0]
    return unquote(destination.replace("\\ ", " "))


def fenced_code_lines(text: str) -> set[int]:
    fenced: set[int] = set()
    marker_character: Optional[str] = None
    marker_length = 0
    for line_number, source_line in enumerate(text.splitlines(), start=1):
        match = re.match(r"^\s*(`{3,}|~{3,})", source_line)
        if marker_character is None:
            if match is not None:
                marker_character = match.group(1)[0]
                marker_length = len(match.group(1))
                fenced.add(line_number)
            continue
        fenced.add(line_number)
        if (
            match is not None
            and match.group(1)[0] == marker_character
            and len(match.group(1)) >= marker_length
        ):
            marker_character = None
            marker_length = 0
    return fenced


def explicit_markdown_references(
    root: Path, sources: List[Path]
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]], List[str]]:
    references: List[Dict[str, object]] = []
    findings: List[Dict[str, object]] = []
    limitations: List[str] = []

    for source in sorted(sources, key=lambda item: item.relative_to(root).as_posix()):
        relative_source = source.relative_to(root).as_posix()
        try:
            text = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            limitations.append("{} could not be read as UTF-8: {}".format(relative_source, exc))
            continue
        fenced_lines = fenced_code_lines(text)
        if any(
            REFERENCE_STYLE_LINK.search(source_line)
            for line_number, source_line in enumerate(text.splitlines(), start=1)
            if line_number not in fenced_lines
        ):
            limitations.append(
                "{} uses reference-style Markdown links; those links were not resolved."
                .format(relative_source)
            )
        for match in MARKDOWN_LINK.finditer(text):
            destination = markdown_destination(match.group(1))
            line = text.count("\n", 0, match.start()) + 1
            if line in fenced_lines:
                continue
            if destination is None:
                limitations.append(
                    "{}:{} uses unsupported Markdown link grammar.".format(
                        relative_source, line
                    )
                )
                continue
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or destination.startswith("#"):
                continue
            local_part = parsed.path
            if not local_part:
                continue
            unresolved = source.parent / local_part
            try:
                candidate = unresolved.resolve(strict=False)
            except (OSError, RuntimeError) as exc:
                limitations.append(
                    "{}:{} destination could not be resolved: {}".format(
                        relative_source, line, exc
                    )
                )
                continue
            record = {
                "source": relative_source,
                "line": line,
                "target": local_part,
                "status": "unknown",
            }
            if Path(local_part).is_absolute() or not is_within(candidate, root):
                record["status"] = "escaping"
                references.append(record)
                findings.append(
                    finding(
                        "CORE-REFERENCE-ESCAPES",
                        "blocker",
                        relative_source,
                        line,
                        "Explicit Markdown link resolves outside the selected Skill directory: {}"
                        .format(local_part),
                    )
                )
                continue
            target_relative = candidate.relative_to(root).as_posix()
            record["target"] = target_relative
            if unresolved.is_symlink():
                if not is_within(candidate, root):
                    record["status"] = "escaping"
                    references.append(record)
                    continue
                record["status"] = "not-read"
                references.append(record)
                limitations.append(
                    "{}:{} links to in-target symlink {}; it was not read."
                    .format(relative_source, line, target_relative)
                )
                continue
            if not candidate.exists() or not candidate.is_file():
                record["status"] = "missing"
                references.append(record)
                findings.append(
                    finding(
                        "CORE-REFERENCE-MISSING",
                        "major",
                        relative_source,
                        line,
                        "Explicit Markdown link target is missing: {}".format(
                            target_relative
                        ),
                    )
                )
                continue
            try:
                with candidate.open("rb") as handle:
                    handle.read(1)
            except OSError as exc:
                record["status"] = "unreadable"
                references.append(record)
                limitations.append(
                    "{}:{} target {} could not be read: {}".format(
                        relative_source, line, target_relative, exc
                    )
                )
                continue
            record["status"] = "resolved"
            references.append(record)

    references.sort(
        key=lambda item: (item["source"], item["line"], item["target"], item["status"])
    )
    findings.sort(key=finding_sort_key)
    return references, findings, sorted(set(limitations))


def select_profile(root: Path, requested: str) -> str:
    if requested == "auto":
        return "codex" if (root / "agents" / "openai.yaml").exists() else "generic"
    return requested


def simple_codex_yaml(text: str) -> Tuple[Dict[str, object], List[str]]:
    facts: Dict[str, object] = {}
    limitations: List[str] = []
    section: Optional[str] = None
    tool: Optional[Dict[str, str]] = None
    tools: List[Dict[str, str]] = []
    for line_number, source_line in enumerate(text.splitlines(), start=1):
        if not source_line.strip() or source_line.lstrip().startswith("#"):
            continue
        top = re.fullmatch(r"([a-z_]+):\s*", source_line)
        if top:
            section = top.group(1)
            tool = None
            continue
        nested = re.fullmatch(r"  ([a-z_]+):\s*(.*)", source_line)
        if nested and section in ("interface", "policy", "dependencies"):
            key, raw = nested.groups()
            if section == "dependencies" and key == "tools" and not raw:
                facts["tools"] = tools
                continue
            if section == "policy" and key == "allow_implicit_invocation":
                boolean = raw.strip().lower()
                if boolean in ("true", "false"):
                    facts["policy.allow_implicit_invocation"] = boolean == "true"
                    continue
            value, problem = simple_scalar(raw)
            if problem is not None:
                limitations.append(
                    "agents/openai.yaml line {} uses {}.".format(line_number, problem)
                )
                continue
            assert value is not None
            facts["{}.{}".format(section, key)] = value
            continue
        tool_start = re.fullmatch(r"    - ([a-z_]+):\s*(.*)", source_line)
        if tool_start and section == "dependencies":
            tool = {}
            tools.append(tool)
            key, raw = tool_start.groups()
            value, problem = simple_scalar(raw)
            if problem is None and value is not None:
                tool[key] = value
            continue
        tool_field = re.fullmatch(r"      ([a-z_]+):\s*(.*)", source_line)
        if tool_field and section == "dependencies" and tool is not None:
            key, raw = tool_field.groups()
            value, problem = simple_scalar(raw)
            if problem is None and value is not None:
                tool[key] = value
            continue
        limitations.append(
            "agents/openai.yaml line {} is outside the bounded metadata parser."
            .format(line_number)
        )
    if tools:
        facts["tools"] = tools
    return facts, sorted(set(limitations))


def inspect_codex_metadata(
    root: Path, skill_name: Optional[str]
) -> Tuple[Dict[str, object], List[Dict[str, object]], List[str]]:
    metadata_path = root / "agents" / "openai.yaml"
    if not metadata_path.exists() and not metadata_path.is_symlink():
        return {}, [], []
    if metadata_path.is_symlink():
        return {}, [], [
            "agents/openai.yaml is a symbolic link; Codex metadata was not read."
        ]
    try:
        text = metadata_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return {}, [], ["agents/openai.yaml could not be read as UTF-8: {}".format(exc)]

    facts, limitations = simple_codex_yaml(text)
    findings: List[Dict[str, object]] = []
    short_description = facts.get("interface.short_description")
    if short_description is not None and not str(short_description).strip():
        findings.append(
            finding(
                "CODEX-SHORT-DESCRIPTION",
                "major",
                "agents/openai.yaml",
                1,
                "interface.short_description is empty.",
            )
        )
    default_prompt = facts.get("interface.default_prompt")
    if default_prompt is not None and skill_name is not None:
        invoked = SKILL_INVOCATION.findall(str(default_prompt))
        if invoked != [skill_name]:
            findings.append(
                finding(
                    "CODEX-DEFAULT-PROMPT",
                    "major",
                    "agents/openai.yaml",
                    1,
                    "default_prompt must invoke exactly ${}.".format(skill_name),
                )
            )
    implicit = facts.get("policy.allow_implicit_invocation")
    if implicit is not None and str(implicit).lower() not in ("true", "false"):
        findings.append(
            finding(
                "CODEX-IMPLICIT-INVOCATION",
                "major",
                "agents/openai.yaml",
                1,
                "allow_implicit_invocation must be true or false when present.",
            )
        )
    tools = facts.get("tools", [])
    if isinstance(tools, list):
        for item in tools:
            if not item.get("type") or not item.get("value"):
                findings.append(
                    finding(
                        "CODEX-TOOL-DEPENDENCY",
                        "major",
                        "agents/openai.yaml",
                        1,
                        "Each declared tool dependency needs non-empty type and value.",
                    )
                )
                break
    findings.sort(key=finding_sort_key)
    return facts, findings, limitations


def inspect_skill(target: Path, profile: str) -> Dict[str, object]:
    if profile not in PROFILES:
        return error_envelope(target, "profile", "Unsupported profile: {}".format(profile))
    try:
        root = target.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        return error_envelope(target, "target-resolution", str(exc))
    if not root.is_dir():
        return error_envelope(target, "target-resolution", "Target is not a directory.")

    inventory, inventory_findings, inventory_limitations = safe_inventory(root)
    files = sorted(
        str(item["path"])
        for item in inventory
        if item["kind"] in ("file", "symlink")
    )
    findings = list(inventory_findings)
    limitations = list(inventory_limitations)
    facts = empty_facts()
    facts["files"] = files
    facts["inventory"] = inventory
    skill_text: Optional[str] = None
    skill_path = root / "SKILL.md"

    if not skill_path.exists() and not skill_path.is_symlink():
        findings.append(
            finding(
                "SPEC-SKILL-MISSING",
                "blocker",
                "SKILL.md",
                1,
                "Selected directory has no SKILL.md file.",
            )
        )
    elif skill_path.is_symlink():
        findings.append(
            finding(
                "SPEC-SKILL-SYMLINK",
                "blocker",
                "SKILL.md",
                1,
                "SKILL.md is a symbolic link and was not read.",
            )
        )
    elif not skill_path.is_file():
        findings.append(
            finding(
                "SPEC-SKILL-TYPE",
                "blocker",
                "SKILL.md",
                1,
                "SKILL.md is not a regular file.",
            )
        )
    else:
        try:
            skill_text = skill_path.read_text(encoding="utf-8")
            facts["skill_md"] = {
                "bytes": skill_path.stat().st_size,
                "lines": len(skill_text.splitlines()),
            }
        except (OSError, UnicodeError) as exc:
            findings.append(
                finding(
                    "SPEC-SKILL-READABLE",
                    "blocker",
                    "SKILL.md",
                    1,
                    "SKILL.md could not be read as UTF-8: {}".format(exc),
                )
            )

    if skill_text is not None:
        frontmatter, frontmatter_lines, fm_findings, fm_limitations = parse_frontmatter(
            skill_text
        )
        facts["frontmatter"] = frontmatter
        facts["frontmatter_lines"] = frontmatter_lines
        findings.extend(fm_findings)
        limitations.extend(fm_limitations)
        skill_name = frontmatter.get("name")
        if skill_name is not None and skill_name != root.name:
            findings.append(
                finding(
                    "SPEC-NAME-DIRECTORY",
                    "major",
                    "SKILL.md",
                    frontmatter_lines.get("name", 1),
                    "Frontmatter name {} does not match directory name {}.".format(
                        skill_name, root.name
                    ),
                )
            )
    else:
        skill_name = None

    sources: List[Path] = []
    if skill_text is not None:
        sources.append(skill_path)
    for item in inventory:
        relative = str(item["path"])
        if (
            item["kind"] == "file"
            and relative.startswith("references/")
            and relative.lower().endswith(".md")
        ):
            sources.append(root / relative)
    references, reference_findings, reference_limitations = explicit_markdown_references(
        root, sources
    )
    facts["references"] = references
    findings.extend(reference_findings)
    limitations.extend(reference_limitations)

    selected_profile = select_profile(root, profile)
    if selected_profile == "codex":
        codex_facts, codex_findings, codex_limitations = inspect_codex_metadata(
            root, skill_name
        )
        facts["codex_metadata"] = codex_facts
        findings.extend(codex_findings)
        limitations.extend(codex_limitations)

    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "completed": True,
        "target": str(root),
        "profile": selected_profile,
        "facts": facts,
        "findings": sorted(findings, key=finding_sort_key),
        "limitations": sorted(set(limitations)),
        "error": None,
    }


def parser() -> argparse.ArgumentParser:
    argument_parser = argparse.ArgumentParser(
        description="Inspect one Agent Skill without modifying or executing it."
    )
    argument_parser.add_argument("target", type=Path)
    argument_parser.add_argument("--profile", choices=PROFILES, default="auto")
    return argument_parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        result = inspect_skill(arguments.target, arguments.profile)
    except Exception as exc:  # Stable CLI envelope for unexpected checker failures.
        result = error_envelope(arguments.target, "inspection", str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    return 0 if result["completed"] else 2


if __name__ == "__main__":
    sys.exit(main())
