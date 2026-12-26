#!/usr/bin/env python3
"""Inspect governance templates, render drafts, and preview three-way upgrades."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


DELIVERY_ROOT = Path(__file__).resolve().parents[1]
DELIVERY_TEMPLATES = {
    "agents": ("AGENTS.md", "templates/init/agents.md"),
    "constitution": (".specify/memory/constitution.md", "templates/init/constitution.md"),
}
DOCS_TARGETS = {
    "documentation": "docs/README.md",
    "decisions": "docs/decisions/README.md",
    "repository-map": "docs/architecture/repository-map.md",
    "architecture-boundaries": "docs/architecture/boundaries.md",
    **{
        name: f"docs/development/{name}.md"
        for name in ("code-governance", "technical-debt", "quality-gates", "testing-policy",
                     "harness", "verification-map")
    },
    **{
        f"{language}-conventions": f"docs/development/{language}-conventions.md"
        for language in ("csharp", "go", "java", "python", "rust", "typescript")
    },
}
TEMPLATES = {
    **DELIVERY_TEMPLATES,
    **{key: (target, "templates/project-docs/" + target.removeprefix("docs/"))
       for key, target in DOCS_TARGETS.items()},
}

MARKER_PREFIX = ("<!-- sd-governance:", "<!-- sd-section:")
IDENTIFIER = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
DOCUMENT = re.compile(rf"<!-- sd-governance: ({IDENTIFIER})@([1-9][0-9]*) -->")
SECTION = re.compile(rf"<!-- sd-section: ({IDENTIFIER}) -->")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
PLACEHOLDER = re.compile(r"(?<!\[)\[([^\[\]]+)\](?![([])")
LINK_REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:")
TABLE_DIVIDER = re.compile(r":?-{3,}:?")
AUTHORING_NOTE = re.compile(r"\A\s*<!--(?! sd-governance:).*?-->\s*", re.DOTALL)
FACT_SCAFFOLD = re.compile(r"\bVerified from [^\n:]+ repository evidence:", re.IGNORECASE)
SLOT_IDENTIFIER = re.compile(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+")
GATE_OBLIGATIONS = {"required", "advisory", "not-applicable", "proposed"}
GATE_EXECUTION = re.compile(r"^(executed|configured|unavailable|not-configured)\b(.*)$")


@dataclass(frozen=True)
class Heading:
    line: int
    level: int
    title: str
    marker: str
    parent: int | None


@dataclass(frozen=True)
class Markdown:
    lines: list[str]
    code_lines: set[int]
    headings: list[Heading]

    @property
    def marker_lines(self) -> set[int]:
        return {index for index, line in enumerate(self.lines) if line.startswith(MARKER_PREFIX)}


def parse_markdown(text: str) -> Markdown:
    lines: list[str] = []
    code_lines: set[int] = set()
    headings: list[Heading] = []
    ancestors: list[Heading] = []
    fence = ""
    in_comment = False
    for index, raw in enumerate(text.splitlines()):
        match = FENCE.match(raw)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
            elif raw.strip():
                code_lines.add(index)
            lines.append("")
            continue
        if not in_comment and match:
            fence = match[1]
            lines.append("")
            continue
        line = raw.strip()
        if not in_comment and line.startswith(MARKER_PREFIX):
            lines.append(line)
            continue
        visible = ""
        remainder = raw
        while remainder:
            if in_comment:
                _, end, remainder = remainder.partition("-->")
                in_comment = not end
            else:
                prose, start, remainder = remainder.partition("<!--")
                visible += prose
                in_comment = bool(start)
        match = HEADING.match(visible)
        if match:
            level = len(match[1])
            while ancestors and ancestors[-1].level >= level:
                ancestors.pop()
            heading = Heading(index, level, match[2], lines[-1] if lines else "",
                              ancestors[-1].line if ancestors else None)
            headings.append(heading)
            ancestors.append(heading)
        lines.append(visible)
    return Markdown(lines, code_lines, headings)


def table_columns(line: str) -> list[str]:
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return []
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def tables(lines: list[str], *, require_row: bool) -> Counter[int]:
    widths: Counter[int] = Counter()
    end = len(lines) - 1 if require_row else len(lines)
    for index in range(1, end):
        divider = table_columns(lines[index])
        if not divider or not all(TABLE_DIVIDER.fullmatch(cell) for cell in divider):
            continue
        header = table_columns(lines[index - 1])
        if len(header) != len(divider) or not all(header):
            continue
        if require_row:
            row = table_columns(lines[index + 1])
            if len(row) != len(divider) or not any(row):
                continue
        widths[len(header)] += 1
    return widths


def placeholder_names(markdown: Markdown) -> set[str]:
    prose = "\n".join(line for line in markdown.lines
                      if not line.startswith(MARKER_PREFIX) and not LINK_REFERENCE.match(line))
    return {" ".join(match.split()) for match in PLACEHOLDER.findall(prose)}


def required_sections(markdown: Markdown) -> dict[str, dict]:
    sections: dict[str, dict] = {}
    section_ids: dict[int, str] = {}
    for index, heading in enumerate(markdown.headings):
        match = SECTION.fullmatch(heading.marker)
        if heading.level == 1:
            continue
        if not match:
            if not PLACEHOLDER.search(heading.title):
                raise ValueError(f"Unmarked fixed template heading on line {heading.line + 1}")
            continue
        section_id = match[1]
        if section_id in sections:
            raise ValueError(f"Duplicate template section {section_id}")
        next_line = (markdown.headings[index + 1].line if index + 1 < len(markdown.headings)
                     else len(markdown.lines))
        section_ids[heading.line] = section_id
        sections[section_id] = {
            "title": heading.title,
            "level": heading.level,
            "parent": section_ids.get(heading.parent),
            "tables": tables(markdown.lines[heading.line + 1:next_line], require_row=False),
        }
    return sections


def load_template(template_id: str) -> tuple[dict, set[str]]:
    target, relative_path = TEMPLATES[template_id]
    source = DELIVERY_ROOT / relative_path
    markdown = parse_markdown(source.read_text(encoding="utf-8-sig"))
    titles = [heading for heading in markdown.headings if heading.level == 1]
    marker = DOCUMENT.fullmatch(titles[0].marker) if len(titles) == 1 else None
    if not marker or marker[1] != template_id:
        raise ValueError(f"Invalid document marker in {source}")
    sections = required_sections(markdown)
    if not sections:
        raise ValueError(f"No fixed sections in {source}")
    placeholders = placeholder_names(markdown)
    return {
        "template": template_id,
        "version": int(marker[2]),
        "source": str(source),
        "default_path": target,
        "sections": sections,
        "slots": sorted(placeholders),
    }, placeholders


def check_structure(markdown: Markdown, required: dict[str, dict]) -> list[str]:
    findings: list[str] = []
    found: dict[str, Heading] = {}
    headings = markdown.headings
    heading_lines = {heading.line for heading in headings}
    titles = [heading for heading in headings if heading.level == 1]
    for index, heading in enumerate(headings):
        marker = SECTION.fullmatch(heading.marker)
        if not marker:
            continue
        section_id = marker[1]
        if section_id not in required:
            findings.append(f"Retired or unknown section marker: {section_id}")
            continue
        if section_id in found:
            findings.append(f"Duplicate section marker: {section_id}")
            continue
        found[section_id] = heading
        expected = required[section_id]
        parent = found.get(expected["parent"])
        if parent is None and expected["parent"] is None and len(titles) == 1:
            parent = titles[0]
        if heading.level != expected["level"] or parent is None or heading.parent != parent.line:
            findings.append(f"Wrong heading level or parent: {section_id}")
        next_heading = headings[index + 1].line if index + 1 < len(headings) else len(markdown.lines)
        actual_tables = tables(markdown.lines[heading.line + 1:next_heading], require_row=True)
        for width, count in (expected["tables"] - actual_tables).items():
            findings.append(f"Missing {count} populated {width}-column table(s): {section_id}")
        end = next((candidate.line for candidate in headings[index + 1:]
                    if candidate.level <= heading.level), len(markdown.lines))
        if not any(line in markdown.code_lines
                   or (markdown.lines[line].strip() and line not in heading_lines
                       and not markdown.lines[line].startswith(MARKER_PREFIX))
                   for line in range(heading.line + 1, end)):
            findings.append(f"Empty section: {section_id}")
    findings.extend(f"Missing section: {key}" for key in required if key not in found)
    if list(found) != [key for key in required if key in found]:
        findings.append("Fixed sections are out of template order")
    return findings


def check_instantiation(template: dict, placeholders: set[str], markdown: Markdown) -> list[str]:
    findings = [f"Unfilled template placeholder: [{name}]"
                for name in sorted(placeholder_names(markdown) & placeholders)]
    identifiers = {match[0] for name in placeholders
                   if (match := SLOT_IDENTIFIER.match(name))}
    section_id = ""
    for index, line in enumerate(markdown.lines):
        section = SECTION.fullmatch(line)
        if section:
            section_id = section[1]
        if line.startswith(MARKER_PREFIX) or LINK_REFERENCE.match(line):
            continue
        if FACT_SCAFFOLD.search(line):
            findings.append(f"Non-factual template filler on line {index + 1}")
        remaining = set(SLOT_IDENTIFIER.findall(line)) & identifiers
        for identifier in sorted(remaining):
            if f"[{identifier}]" not in line:
                findings.append(f"Unfilled template identifier on line {index + 1}: {identifier}")
        if template["template"] != "quality-gates" or section_id != "gate-coverage":
            continue
        cells = table_columns(line)
        if len(cells) != 5 or index == 0:
            continue
        if all(TABLE_DIVIDER.fullmatch(cell) for cell in cells):
            continue
        if index + 1 < len(markdown.lines):
            divider = table_columns(markdown.lines[index + 1])
            if divider and all(TABLE_DIVIDER.fullmatch(cell) for cell in divider):
                continue
        if cells[3].strip("`") not in GATE_OBLIGATIONS:
            findings.append(f"Gate obligation must select one value on line {index + 1}")
        execution = GATE_EXECUTION.fullmatch(cells[4].strip("`"))
        if (not execution or not execution[2].strip(" :：—-")
                or re.match(r"^\s*/\s*(?:executed|configured|unavailable|not-configured)\b",
                            execution[2])):
            findings.append(f"Gate execution must select one state with evidence on line {index + 1}")
    return findings


def check_content(template: dict, placeholders: set[str], text: str, path: Path,
                  require_managed: bool) -> dict:
    markdown = parse_markdown(text)
    result = {
        "template": template["template"],
        "file": str(path),
        "version": None,
        "expected_version": template["version"],
        "status": "legacy",
        "findings": check_instantiation(template, placeholders, markdown),
    }
    markers = markdown.marker_lines
    if not markers and not require_managed:
        if result["findings"]:
            result["status"] = "blocked"
        return result
    findings = result["findings"]
    titles = [heading for heading in markdown.headings if heading.level == 1]
    marker = DOCUMENT.fullmatch(titles[0].marker) if len(titles) == 1 else None
    if not marker or marker[1] != template["template"]:
        findings.append("Expected one H1 immediately after the correct document marker")
    else:
        result["version"] = int(marker[2])
        if result["version"] > template["version"]:
            result["status"] = "newer"
            findings.append("Document uses a newer template than the installed extension")
            return result
    recognized = {heading.line - 1 for heading in markdown.headings
                  if (heading.level == 1 and DOCUMENT.fullmatch(heading.marker))
                  or (heading.level > 1 and SECTION.fullmatch(heading.marker))}
    findings.extend(f"Malformed or detached marker on line {index + 1}"
                    for index in sorted(markers - recognized))
    findings.extend(check_structure(markdown, template["sections"]))
    if result["version"] is not None and result["version"] < template["version"]:
        result["status"] = "update"
    else:
        result["status"] = "blocked" if findings else "pass"
    return result


def check_document(template: dict, placeholders: set[str], path: Path, require_managed: bool) -> dict:
    return check_content(template, placeholders, path.read_text(encoding="utf-8-sig"),
                         path, require_managed)


def render_draft(template: dict, placeholders: set[str], path: Path) -> dict:
    facts = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(facts, dict):
        raise ValueError("Facts must be a JSON object keyed by the advertised slot names")
    findings = [f"Missing fact: {name}" for name in sorted(placeholders - facts.keys())]
    findings.extend(f"Unknown slot: {name}" for name in sorted(facts.keys() - placeholders))
    findings.extend(f"Fact must be nonempty Markdown text: {name}" for name, value in facts.items()
                    if not isinstance(value, str) or not value.strip())
    if findings:
        return {"status": "blocked", "findings": findings}
    source = Path(template["source"]).read_text(encoding="utf-8-sig")
    body = AUTHORING_NOTE.sub("", source, count=1)
    draft = PLACEHOLDER.sub(lambda match: facts.get(" ".join(match[1].split()), match[0]), body)
    report = check_content(template, placeholders, draft, Path(template["default_path"]), True)
    if report["status"] == "pass":
        report["content"] = draft
    return report


def merge_draft(template: dict, placeholders: set[str], owner: Path, base: Path, defaults: Path) -> dict:
    owner_bytes, base_bytes, defaults_bytes = (path.read_bytes() for path in (owner, base, defaults))
    working, previous, incoming = (
        check_content(template, placeholders, raw.decode("utf-8-sig"), path, True)
        for raw, path in zip((owner_bytes, base_bytes, defaults_bytes), (owner, base, defaults))
    )
    if working["status"] != "update" or previous["version"] != working["version"]:
        return {"status": "blocked", "findings": [
            "Three-way upgrade requires an adopted older owner and its exact original defaults "
            "with the same template revision"
        ]}
    if incoming["status"] != "pass":
        return incoming

    newline = b"\r\n" if b"\r\n" in owner_bytes and b"\n" not in owner_bytes.replace(b"\r\n", b"") else b"\n"
    bom = b"\xef\xbb\xbf" if owner_bytes.startswith(b"\xef\xbb\xbf") else b""
    with TemporaryDirectory(prefix="sd-governance-merge-") as temporary:
        scratch = Path(temporary)
        (scratch / "project.md").write_bytes(owner_bytes)
        for name, content in (("previous.md", base_bytes), ("defaults.md", defaults_bytes)):
            normalized = content.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n")
            (scratch / name).write_bytes(bom + normalized.replace(b"\n", newline))
        result = subprocess.run(
            ["git", "merge-file", "--stdout", "--diff3", "-L", "project",
             "-L", "previous defaults", "-L", "new defaults", "project.md",
             "previous.md", "defaults.md"],
            cwd=scratch, capture_output=True, check=False,
        )
    if result.returncode and not (1 <= result.returncode <= 127):
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip() or "Git merge-file failed")
    content = result.stdout.decode("utf-8")
    inputs = {name: sha256(raw).hexdigest() for name, raw in
              (("owner", owner_bytes), ("base", base_bytes), ("defaults", defaults_bytes))}
    if result.returncode:
        return {"status": "conflict", "findings": ["Resolve overlapping edits in the merge preview"],
                "preview": content, "input_sha256": inputs}
    report = check_content(template, placeholders, content.removeprefix("\ufeff"), owner, True)
    if report["status"] == "pass":
        report["content"] = content
    report["input_sha256"] = inputs
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="Show packaged templates, versions and fixed sections")
    check = commands.add_parser("check", help="Inspect a saved owner or a staged draft")
    check.add_argument("template", choices=TEMPLATES)
    check.add_argument("file", type=Path)
    check.add_argument("--require-managed", action="store_true")
    render = commands.add_parser("render", help="Render packaged defaults with a JSON facts file")
    render.add_argument("template", choices=TEMPLATES)
    render.add_argument("facts", type=Path)
    merge = commands.add_parser("merge", help="Preview an upgrade with exact previous and new defaults")
    merge.add_argument("template", choices=TEMPLATES)
    merge.add_argument("file", type=Path)
    merge.add_argument("base", type=Path)
    merge.add_argument("defaults", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "list":
            report = [load_template(key)[0] for key in TEMPLATES]
            status = 0
        else:
            template, placeholders = load_template(args.template)
            if args.action == "render":
                report = render_draft(template, placeholders, args.facts)
            elif args.action == "merge":
                report = merge_draft(template, placeholders, args.file, args.base, args.defaults)
            else:
                report = check_document(template, placeholders, args.file, args.require_managed)
            status = 0 if report["status"] in {"pass", "legacy"} else 1
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "error", "findings": [str(error)]}))
        return 2
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return status


if __name__ == "__main__":
    sys.exit(main())
