#!/usr/bin/env python3
"""
Validate a skill against the Agent Skills spec (https://agentskills.io/specification).

Usage:
    quick_validate.py <skill-dir> [--target default|claude-ai|spec]

Targets:
    default    Spec violations are errors. Non-spec top-level frontmatter keys
               are WARNINGS that name the runtime that reads them.
    claude-ai  Same as spec: claude.ai uploads, the Skills API and Anthropic's
               package_skill.py hard-reject unknown top-level keys, so they are
               errors. (package_skill.py --target claude-ai strips them.)
    spec       Strict spec: non-spec top-level keys are errors.

Every target also warns about gaps in the body (Prerequisites, one-app tool names,
subagent wording, MCP names, outlines, flowcharts, length, tables of contents,
stray README files). references/shipping-gates.md lists the rules.

Exit codes:
    0  valid (warnings may be printed)
    1  one or more errors
    2  usage error
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

try:
    import yaml
except ModuleNotFoundError:
    yaml = None

MAX_SKILL_NAME_LENGTH = 64


def _extract_frontmatter(content: str) -> Optional[str]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i])
    return None


def _parse_simple_frontmatter(frontmatter_text: str) -> Optional[dict[str, str]]:
    """
    Minimal fallback parser used when PyYAML is unavailable.
    Supports simple `key: value` mappings used by SKILL.md frontmatter.
    """
    parsed: dict[str, str] = {}
    current_key: Optional[str] = None
    for raw_line in frontmatter_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # Indented lines and column-0 sequence items ("- x", as PyYAML dumps
        # lists under a key) both belong to the current key's value.
        is_indented = raw_line[:1].isspace()
        is_seq_item = stripped == "-" or stripped.startswith("- ")
        if is_indented or is_seq_item:
            if current_key is None:
                return None
            current_value = parsed[current_key]
            parsed[current_key] = (
                f"{current_value}\n{stripped}" if current_value else stripped
            )
            continue

        if ":" not in stripped:
            return None
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            return None
        if value in {"|", "|-", "|+", ">", ">-", ">+"}:
            value = ""
        elif (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        parsed[key] = value
        current_key = key
    return parsed


def _validate_description_scalar(frontmatter_text: str) -> Optional[str]:
    """Reject YAML-unsafe plain descriptions before selecting a parser."""
    for raw_line in frontmatter_text.splitlines():
        if raw_line[:1].isspace() or ":" not in raw_line:
            continue

        key, raw_value = raw_line.split(":", 1)
        if key.strip() != "description":
            continue

        value = raw_value.strip()
        if not value or value[0] in {"|", ">"}:
            return None

        # A leading quote means a quoted scalar, which may continue onto later
        # lines (multi-line quoted descriptions are valid YAML).
        is_quoted = value[0] in {'"', "'"}
        if not is_quoted and ": " in value:
            return (
                "Description contains an unquoted ': ' sequence, which breaks YAML "
                "frontmatter. Quote the entire description, use a block scalar, or "
                "rewrite the sentence without ': '."
            )
        return None

    return None



SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
TARGETS = ("default", "claude-ai", "spec")

# Non-spec top-level keys we recognise -> who reads them.
CLAUDE_CODE_KEYS = {
    "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
    "user-invocable", "disallowed-tools", "model", "effort", "context",
    "agent", "background", "hooks", "paths", "shell",
}
HERMES_KEYS = {"required_environment_variables", "platforms", "required_credential_files", "prerequisites"}
# Keys people often put at top level that belong under metadata.
METADATA_HINT_KEYS = {"version", "author", "tags", "related_skills", "category", "homepage"}


# Never packaged for upload, so a SKILL.md inside them doesn't count (see package_skill.py).
UNPACKAGED_DIRS = {".git", ".svn", ".hg", "__pycache__", "node_modules"}


def nested_skill_mds(skill_path: Path) -> list[str]:
    """SKILL.md files below the skill root that an upload build would carry."""
    out = []
    for p in skill_path.rglob("SKILL.md"):
        dirs = p.relative_to(skill_path).parts[:-1]
        if dirs and dirs[0] != "evals" and not UNPACKAGED_DIRS.intersection(dirs):
            out.append(p.relative_to(skill_path).as_posix())
    return sorted(out)


# A concrete MCP name with one app's prefix. `mcp__<server>__<tool>` and `mcp__x__*` don't match.
RUNTIME_MCP_NAME = re.compile(r"\bmcp__[A-Za-z0-9_-]+?__[A-Za-z0-9_]+")
SUBAGENT_CONSENT = "the user has explicitly asked for them"
# "Requires the space-research skill": the engine skill carries the sentence.
REQUIRES_SKILL = re.compile(r"\bthe [a-z0-9-]+ skill\b")


def runtime_mcp_names(skill_path: Path) -> dict[str, list[str]]:
    """Files that name an MCP tool with one app's prefix -> the names found."""
    found = {}
    for p in sorted(skill_path.rglob("*")):
        rel = p.relative_to(skill_path)
        if p.suffix not in {".md", ".py", ".sh"} or not p.is_file():
            continue
        if rel.parts[0] in {"evals", "tests"} or UNPACKAGED_DIRS.intersection(rel.parts):
            continue
        names = sorted(set(RUNTIME_MCP_NAME.findall(p.read_text(encoding="utf-8", errors="replace"))))
        if names:
            found[rel.as_posix()] = names
    return found


# --- Body checks: the rules in SKILL.md and references/shipping-gates.md that text can show. ---
# All of them are warnings. They match wording, so a hit can be wrong; read it in context.

MAX_LINES, MAX_WORDS, TOC_LINES = 500, 5000, 100
STRAY_DOCS = ("README.md", "CHANGELOG.md", "INSTALL.md", "INSTALLATION.md")
# "Requires the space-research skill ..." at the start: a thin variant that inherits the engine's setup.
VARIANT = re.compile(r"^Requires the [a-z0-9-]+ skill\b")
RUNTIME_CHECK = re.compile(r"\bconfirm that (every|each)\b[^.]*\b(tool|requirement)", re.I)
# Hermes built-in -> what the skill must also name, so Claude has a tool for the same job.
APP_TOOLS = {
    "web_extract": r"WebFetch",
    "web_search": r"WebSearch",
    "browser_exec": r"Claude in Chrome|[Cc]loud browser tools|without `browser_exec`|Without `browser_exec`",
    "vision_analyze": r"`Read`",
    "delegate_task": r"\bAgent\b",
    "cronjob_manage": r"scheduled[- ]task|`create_trigger`",
    "process_manage": r"`tmux\b|`Bash`|`run_in_background`",
}
SPAWNS = re.compile(
    r"\b(spawn|launch|delegate)\b[^.\n]{0,80}\bsub-?agents?\b|\bUse Subagents\b|\bsub-?agent delegation\b", re.I)
QUALIFIED = re.compile(r"(?<![\w/.-])([A-Z][\w-]*):([a-z]+(?:[_-][a-z0-9]+)+)\b")
MATCH_NOTE = re.compile(r"match(?:es|ing)? (?:it |them )?on the (?:tool name|last part)", re.I)
STEP_HEADING = re.compile(r"^#{2,4} (?:Step |Phase )?(\d+)[.:] ", re.I)
NUMBERED = re.compile(r"^(\d+)\. ")
CONTENTS = re.compile(r"^(?:#+ |\*\*)?(?:table of )?contents\b", re.I | re.M)


def unfenced(text: str) -> list[tuple[int, str]]:
    """Lines outside fenced code blocks, with their line numbers."""
    out, fence = [], None
    for i, line in enumerate(text.splitlines()):
        m = re.match(r"\s*(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m[1]
            elif m[1][0] == fence[0] and len(m[1]) >= len(fence) and line.strip() == m[1]:
                fence = None
            continue
        if fence is None:
            out.append((i, line))
    return out


def outline_gap(lines: list[tuple[int, str]]) -> int:
    """Number of step sections, if three or more exist with no numbered outline above them. Else 0."""
    steps, outline, best, first = set(), 0, 0, False
    for _, line in lines:
        if m := STEP_HEADING.match(line):
            first = True
            steps.add((line.split(" ", 1)[0], int(m[1])))
        elif not first and (m := NUMBERED.match(line)):
            outline = outline + 1 if int(m[1]) == outline + 1 else int(int(m[1]) == 1)
            best = max(best, outline)
    if not steps:
        return 0
    levels = [level for level, _ in steps]
    count = max(levels.count(level) for level in set(levels))
    return count if count >= 3 and best < count else 0


def body_warnings(skill_path: Path, frontmatter: dict, content: str) -> list[str]:
    """Gaps in the body and bundled files that frontmatter checks can't see."""
    out: list[str] = []
    parts = content.split("\n---", 1)
    body = parts[1] if len(parts) == 2 else content
    lines = unfenced(body)
    flat = " ".join(" ".join(line for _, line in lines).split())
    comp = frontmatter.get("compatibility")
    comp = comp.strip() if isinstance(comp, str) else ""
    variant = bool(VARIANT.match(comp))

    if comp.startswith("Needs "):
        out.append("Compatibility starts with 'Needs'. Write 'Requires ...', like the spec's examples.")

    if comp and not variant:
        at = next((i for i, line in lines if re.match(r"#{2,3} .*\bprerequisites?\b", line, re.I)), None)
        step = next((i for i, line in lines
                     if STEP_HEADING.match(line) or re.match(r"## (Workflow|Steps|Procedure)\b", line)), None)
        if at is None:
            out.append("Compatibility lists requirements, but the body has no Prerequisites section. "
                       "Add one above the first step that says what to do when each is missing.")
        elif step is not None and step < at:
            out.append("Prerequisites comes after the first step. Move it above, so it is read before work starts.")
        if at is not None and not RUNTIME_CHECK.search(flat):
            out.append("Prerequisites has no run-time check. Add: \"Before the first step, confirm that every tool "
                       "below is available ...\" (full text in agent-skill-creator, 'Creator's job or skill's job?').")

    meta = frontmatter.get("metadata")
    sync = meta.get("sync") if isinstance(meta, dict) else None
    one_app = isinstance(sync, dict) and isinstance(sync.get("agents"), list) and len(sync["agents"]) == 1
    if not one_app:
        lone = [tool for tool, other in APP_TOOLS.items()
                if re.search(rf"\b{tool}\b", body) and not re.search(other, body)]
        if lone:
            out.append(f"SKILL.md names Hermes tools without Claude's tool for the same job: {', '.join(lone)}. "
                       "List both side by side (see 'One process, each app's own mechanics').")

    if SPAWNS.search(flat) and SUBAGENT_CONSENT not in flat and not variant \
            and not re.search(r"\bsub-?agents?\b", comp, re.I):
        out.append("The body launches subagents but doesn't say that invoking the skill asks for them. If it was "
                   "designed to use them, add to Prerequisites: \"This skill requires subagents. Invoking it means "
                   f"{SUBAGENT_CONSENT}.\"")

    qualified = {tool: server for server, tool in QUALIFIED.findall(body)}
    if not variant and not MATCH_NOTE.search(flat):
        if qualified:
            out.append("MCP tools are written as ServerName:tool_name, but nothing says to match on the tool name.")
        elif re.search(r"\bMCPs?\b", comp):
            out.append("Compatibility requires an MCP, but SKILL.md names no tool as ServerName:tool_name "
                       "and doesn't say to match on the tool name.")
    for tool, server in sorted(qualified.items()):
        if re.search(rf"(?<![\w/]){re.escape(server.lower())}\.{re.escape(tool)}\b", body):
            out.append(f"'{server.lower()}.{tool}' and '{server}:{tool}' are both used. Keep '{server}:{tool}'.")

    steps = outline_gap(lines)
    if steps:
        out.append(f"{steps} numbered step sections, but no numbered outline of them above the first one.")

    name = frontmatter.get("name")
    if isinstance(name, str) and re.search(r"-(search|research)$", name) and "```mermaid" not in body:
        out.append("Search and research skills open with a mermaid flowchart of the process; this one has none.")

    n_lines, n_words = len(content.splitlines()), len(content.split())
    if n_lines > MAX_LINES or n_words > MAX_WORDS:
        out.append(f"SKILL.md is {n_lines} lines and {n_words} words (aim under {MAX_LINES} and {MAX_WORDS}). "
                   "Move detail to references/ and say when to read each file.")

    for p in sorted((skill_path / "references").rglob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        headings = sum(bool(re.match(r"#{2,4} ", line)) for _, line in unfenced(text))
        # One verbatim block (a subagent brief) has no sections to list.
        if headings >= 2 and len(text.splitlines()) > TOC_LINES and not CONTENTS.search("\n".join(text.splitlines()[:40])):
            out.append(f"{p.relative_to(skill_path).as_posix()} is over {TOC_LINES} lines with no table of contents.")

    stray = [n for n in STRAY_DOCS if (skill_path / n).exists()]
    if stray:
        out.append(f"Skills don't carry {', '.join(stray)}. Keep it at repo level, or move what an agent needs "
                   "into references/.")
    return out


def key_owner(key: str) -> str:
    if key in CLAUDE_CODE_KEYS:
        return "read by Claude Code"
    if key in HERMES_KEYS:
        return "read by Hermes"
    return "not read by any known runtime"


def check_skill(skill_path, target: str = "default"):
    """Return (errors, warnings) as lists of strings."""
    errors: list[str] = []
    warnings: list[str] = []
    skill_path = Path(skill_path)
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return ["SKILL.md not found"], warnings
    try:
        content = skill_md.read_text(encoding="utf-8")
    except OSError as e:
        return [f"Could not read SKILL.md: {e}"], warnings

    frontmatter_text = _extract_frontmatter(content)
    if frontmatter_text is None:
        return ["Invalid frontmatter format"], warnings

    description_error = _validate_description_scalar(frontmatter_text)
    if description_error:
        return [description_error], warnings

    if yaml is not None:
        try:
            frontmatter = yaml.safe_load(frontmatter_text)
        except yaml.YAMLError as e:
            return [f"Invalid YAML in frontmatter: {e}"], warnings
        if not isinstance(frontmatter, dict):
            return ["Frontmatter must be a YAML dictionary"], warnings
    else:
        frontmatter = _parse_simple_frontmatter(frontmatter_text)
        if frontmatter is None:
            return ["Invalid YAML in frontmatter: unsupported syntax without PyYAML installed"], warnings

    strict = target in ("claude-ai", "spec")
    nested = nested_skill_mds(skill_path)
    if nested:
        (errors if strict else warnings).append(
            f"Extra SKILL.md files: {', '.join(nested)}. claude.ai uploads and the Skills API accept "
            f"exactly one, at the skill root. Package them as separate skills, or rename them if they are samples."
        )
    for key in sorted(set(frontmatter) - SPEC_KEYS, key=str):
        key = str(key)
        if "." in key:
            root_key, _, rest = key.partition(".")
            msg = (f"Top-level key '{key}' looks like a nested path. YAML does not nest dotted keys. "
                   f"Fix: write '{root_key}:' on its own line with '{rest}:' indented beneath it.")
            (errors if strict else warnings).append(msg)
            continue
        hint = ""
        if key in METADATA_HINT_KEYS:
            hint = f" Consider moving it under metadata ({key}: ...)."
        if strict:
            errors.append(
                f"Unexpected top-level key '{key}' ({key_owner(key)}). "
                f"Allowed: {', '.join(sorted(SPEC_KEYS))}.{hint}"
            )
        else:
            warnings.append(
                f"Non-spec top-level key '{key}' ({key_owner(key)}). Stripped by "
                f"'package_skill.py --target claude-ai'; claude.ai uploads reject it.{hint}"
            )

    for required in ("name", "description"):
        if required not in frontmatter:
            errors.append(f"Missing '{required}' in frontmatter")

    name = frontmatter.get("name")
    if name is not None:
        if not isinstance(name, str):
            errors.append(f"Name must be a string, got {type(name).__name__}")
        else:
            name = name.strip()
            if not name:
                errors.append("Name is empty")
            else:
                if not re.match(r"^[a-z0-9-]+$", name):
                    errors.append(f"Name '{name}' should be hyphen-case (lowercase letters, digits, and hyphens only)")
                if name.startswith("-") or name.endswith("-") or "--" in name:
                    errors.append(f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens")
                if len(name) > MAX_SKILL_NAME_LENGTH:
                    errors.append(f"Name is too long ({len(name)} characters). Maximum is {MAX_SKILL_NAME_LENGTH} characters.")
                dir_name = skill_path.resolve().name
                if name != dir_name:
                    errors.append(f"Name '{name}' must match the skill directory name '{dir_name}'")

    description = frontmatter.get("description")
    if description is not None:
        if not isinstance(description, str):
            errors.append(f"Description must be a string, got {type(description).__name__}")
        else:
            description = description.strip()
            if not description:
                errors.append("Description is empty")
            else:
                if "<" in description or ">" in description:
                    errors.append("Description cannot contain angle brackets (< or >)")
                if len(description) > 1024:
                    errors.append(f"Description is too long ({len(description)} characters). Maximum is 1024 characters.")

    if "compatibility" in frontmatter:
        comp = frontmatter["compatibility"]
        if not isinstance(comp, str):
            errors.append(f"Compatibility must be a string, got {type(comp).__name__}")
        elif not comp.strip():
            errors.append("Compatibility is empty (omit the field instead)")
        elif len(comp.strip()) > 500:
            errors.append(f"Compatibility is too long ({len(comp.strip())} characters). Maximum is 500 characters.")
        elif (re.search(r"\bsub-?agents?\b", comp, re.I) and not REQUIRES_SKILL.search(comp)
              and SUBAGENT_CONSENT not in " ".join(content.split())):
            warnings.append(
                "Compatibility lists subagents, but the body doesn't say that invoking the skill asks for them. "
                "Add to Prerequisites: \"This skill requires subagents. Invoking it means "
                f"{SUBAGENT_CONSENT}.\""
            )

    for rel, names in runtime_mcp_names(skill_path).items():
        warnings.append(
            f"{rel} names MCP tools with one app's prefix: {', '.join(names)}. "
            "Write ServerName:tool_name, unless the skill only works in that app or is explaining the prefix."
        )

    warnings.extend(body_warnings(skill_path, frontmatter, content))

    if "metadata" in frontmatter and yaml is not None and not isinstance(frontmatter["metadata"], dict):
        errors.append("Metadata must be a mapping")

    return errors, warnings


def validate_skill(skill_path, target: str = "default"):
    """Return (ok, message). Message lists errors (if any) or 'Skill is valid!' plus warnings."""
    errors, warnings = check_skill(skill_path, target)
    if errors:
        return False, "\n".join(errors + [f"warning: {w}" for w in warnings])
    msg = "Skill is valid!"
    if warnings:
        msg += "\n" + "\n".join(f"warning: {w}" for w in warnings)
    return True, msg


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate a skill directory", add_help=True)
    parser.add_argument("skill_dir")
    parser.add_argument("--target", choices=TARGETS, default="default")
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    ok, message = validate_skill(args.skill_dir, args.target)
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
