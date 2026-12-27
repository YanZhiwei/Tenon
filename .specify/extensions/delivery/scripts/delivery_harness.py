#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML>=6,<7"]
# ///
"""Read live project context and check supported agent actions without writes."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

import yaml

sys.dont_write_bytecode = True
from governance_template import parse_markdown

EXTENSION = Path(".specify/extensions/delivery")
FEATURE_BINDING = Path(".specify/feature.json")
OPERATORS = frozenset("\n;&|<>()")
TOOL_HINT = re.compile(r"\b(?:git|gh)(?:\.exe)?\b", re.IGNORECASE)
OPTIONAL_HEADING = "<!-- sd-pr: optional -->"


class HarnessError(ValueError):
    pass


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(cwd), *args],
        capture_output=True, encoding="utf-8", errors="replace", timeout=5,
    )


def git_root(cwd: Path) -> Path | None:
    result = git(cwd, "rev-parse", "--show-toplevel")
    return Path(result.stdout.strip()).resolve() if result.returncode == 0 else None


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def read_mapping(path: Path) -> dict:
    try:
        value = yaml.safe_load(read_text(path))
    except yaml.YAMLError as error:
        raise HarnessError(f"Invalid YAML in {path}.") from error
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise HarnessError(f"Expected a YAML mapping in {path}.")
    return value


def feature_context(root: Path) -> str:
    binding = root / FEATURE_BINDING
    if not binding.is_file():
        return "Feature binding absent. Recover the exact Feature or Bug from the request and native artifacts."
    value = json.loads(read_text(binding))
    directory = value.get("feature_directory") if isinstance(value, dict) else None
    if not isinstance(directory, str) or not directory.strip():
        return f"{FEATURE_BINDING.as_posix()} has no usable Feature directory. Resolve the binding before implementation."
    path = (root / directory).resolve()
    if path == root or not path.is_relative_to(root):
        return f"{FEATURE_BINDING.as_posix()} points outside this worktree. Resolve the binding before implementation."
    existing = [name for name in ("spec.md", "plan.md", "tasks.md") if (path / name).is_file()]
    return f"Bound Feature {path.relative_to(root).as_posix()}. Native files present: {', '.join(existing) or 'none'}."


def context(cwd: Path) -> str:
    root = git_root(cwd)
    if root is None or not (root / EXTENSION / "extension.yml").is_file():
        return ""
    status = git(root, "status", "--porcelain=v1", "--branch", "--untracked-files=normal")
    if status.returncode:
        raise HarnessError("Git could not read the current worktree status.")
    head = git(root, "rev-parse", "--verify", "HEAD")
    branch, *changes = status.stdout.splitlines()
    owners = [name for name in (
        "AGENTS.md", "CLAUDE.md", ".specify/memory/constitution.md", "docs/README.md",
        "docs/development/harness.md", "docs/development/quality-gates.md", "docs/decisions/README.md",
    ) if (root / name).is_file()]
    return "\n".join((
        f"SD Harness — worktree {root}, {branch.removeprefix('## ')}, "
        f"HEAD {head.stdout.strip() if head.returncode == 0 else 'unborn'}. "
        f"{'Working changes present.' if changes else 'No visible working changes.'}",
        f"Project instruction and verification entry points: {', '.join(owners) or 'discover from the worktree'}. "
        "Read the rules applicable to the current paths.",
        feature_context(root),
        "For Feature implementation, verify actual native stage, enabled mandatory hook and owner pre-edit results. "
        "File presence is only a lookup aid. Resume from the earliest missing required result and preserve completed work.",
        "Reuse checks or Review only against the inputs they covered, including relevant working changes and policies. "
        "Follow existing authorization and project CI. Read the current PR template before creating a PR and read back the result.",
    ))


def command_segments(command: str) -> list[list[str]]:
    lexer = shlex.shlex(command.strip(), posix=True, punctuation_chars="\n;&|<>()")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    if os.name == "nt":
        lexer.escape = "`"
    segments: list[list[str]] = [[]]
    for token in lexer:
        if token == "&" and os.name == "nt" and not segments[-1]:
            continue  # PowerShell's call operator before a literal executable
        if token and set(token) <= OPERATORS:
            segments.append([])
        else:
            segments[-1].append(token)
    return segments


def executable_name(value: str) -> str:
    return value.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe")


def protected_call(command: str) -> tuple[str, list[str], str | None, bool] | None:
    if not TOOL_HINT.search(command):
        return None
    try:
        segments = command_segments(command)
    except ValueError:
        return None  # Outside the supported literal-shell syntax.
    for words in segments:
        if words and executable_name(words[0]) == "rtk":
            words = words[1:]
        if not words:
            continue
        program, *args = words
        program = executable_name(program)
        target = None
        if program == "git" and args[:1] == ["-C"] and len(args) >= 2:
            target, *args = args[1:]
        if program == "gh" and args:
            if args[0] in {"--repo", "-R"}:
                args = args[2:]
            elif args[0].startswith("--repo="):
                args = args[1:]
        verb = " ".join(args[:1] if program == "git" else args[:2])
        if (program, verb) in {
            ("git", "commit"), ("git", "push"), ("gh", "pr create"),
            ("gh", "pr merge"), ("gh", "release create"),
        }:
            return verb, args[1 if program == "git" else 2:], target, len(segments) != 1
    return None


def choose_template(root: Path, config: dict) -> Path:
    configured = config.get("pull_request_template")
    if configured is not None:
        if not isinstance(configured, str) or not configured.strip():
            raise HarnessError("pull_request_template must be a Markdown file path or null.")
        path = root / configured
        if not path.is_file():
            raise HarnessError(f"Configured PR template is unavailable: {path}")
        return path
    for directory in (root / ".github", root, root / "docs"):
        if not directory.is_dir():
            continue
        matches = sorted(path for path in directory.iterdir()
                         if path.name.casefold() == "pull_request_template.md" and path.is_file())
        if len(matches) > 1:
            raise HarnessError(f"Multiple PR templates in {directory}. Select pull_request_template explicitly.")
        if matches:
            return matches[0]
    return root / EXTENSION / "templates/pull-request.md"


def required_headings(template: str) -> list[tuple[int, str]]:
    headings = parse_markdown(template).headings
    if not headings:
        return []
    level = min(heading.level for heading in headings)
    if level == 1 and headings[0].level == 1 and sum(h.level == 1 for h in headings) == 1:
        level = min((h.level for h in headings[1:]), default=1)
    lines = template.splitlines()
    return [(h.level, h.title) for h in headings if h.level == level
            and (not h.line or lines[h.line - 1].strip() != OPTIONAL_HEADING)]


def check_pr_body(cwd: Path, root: Path, config: dict, args: list[str]) -> None:
    template = choose_template(root, config)
    guidance = f"Read {template}, fill its applicable sections and use gh pr create --body-file <path>."
    files = []
    for index, argument in enumerate(args):
        flag, separator, value = argument.partition("=")
        if flag in {"--body", "--editor", "--web", "--template", "--fill", "--fill-first",
                    "--fill-verbose", "-b", "-e", "-w", "-T", "-f"}:
            raise HarnessError(guidance)
        if flag in {"--body-file", "-F"}:
            files.append(value if separator else (args[index + 1] if index + 1 < len(args) else ""))
    if len(files) != 1 or not files[0] or files[0].startswith("-") or any(c in files[0] for c in "$`*?%"):
        raise HarnessError(guidance)
    body_path = cwd / Path(files[0]).expanduser()
    if not body_path.is_file():
        raise HarnessError(f"PR body file is unavailable: {body_path}. {guidance}")
    source, body = read_text(template), read_text(body_path)
    if not body.strip() or body.strip() == source.strip():
        raise HarnessError(f"PR body is empty or is the unfilled template. {guidance}")
    actual = iter((heading.level, heading.title) for heading in parse_markdown(body).headings)
    for heading in required_headings(source):
        if heading not in actual:
            raise HarnessError(f"Missing or out-of-order PR section {heading[1]!r}. {guidance}")


def check_adopted_review(root: Path, config: dict) -> None:
    hooks = config.get("harness_hooks")
    if hooks is None:
        return
    if not isinstance(hooks, dict):
        raise HarnessError("harness_hooks must be a mapping.")
    name = hooks.get("pr_review_report")
    if name is None:
        return
    if not isinstance(name, str) or not name.strip() or Path(name).is_absolute():
        raise HarnessError("harness_hooks.pr_review_report must be a worktree-relative native Review report path.")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise HarnessError(f"Adopted outgoing Review report is unavailable: {name}")
    report = read_mapping(path)
    snapshot = report.get("snapshot")
    head = git(root, "rev-parse", "--verify", "HEAD")
    if (report.get("REVIEW_VERDICT") != "pass" or report.get("scope") != "outgoing-diff"
            or not isinstance(snapshot, dict) or head.returncode or snapshot.get("head") != head.stdout.strip()):
        raise HarnessError(f"{name} needs a passing outgoing Review for the current HEAD.")
    status = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    report_entry = f"?? {path.relative_to(root).as_posix()}"
    if status.returncode or any(entry and entry != report_entry for entry in status.stdout.split("\0")):
        raise HarnessError(f"Working changes may invalidate {name} at the same HEAD. Review the intended committed candidate.")


def edit_paths(tool_name: str, tool: dict) -> list[str]:
    if tool_name in {"edit", "write", "multiedit", "notebookedit"}:
        path = tool.get("file_path") or tool.get("notebook_path") or tool.get("path")
        return [path] if isinstance(path, str) and path else []
    if tool_name == "apply_patch" and isinstance(tool.get("command"), str):
        return re.findall(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$",
                          tool["command"], re.MULTILINE)
    return []


def check_tool(payload: dict) -> None:
    tool = payload.get("tool_input")
    if not isinstance(tool, dict):
        return
    tool_name = str(payload.get("tool_name", "")).lower()
    paths = edit_paths(tool_name, tool)
    command = tool.get("command")
    call = protected_call(command) if not paths and isinstance(command, str) else None
    if not paths and call is None:
        return
    cwd = Path(payload.get("cwd") or Path.cwd())
    anchor = Path(payload.get("workspace_cwd") or cwd)
    root = git_root(anchor)
    if root is None or not (root / EXTENSION / "extension.yml").is_file():
        return
    if payload.get("tool_target_is_remote"):
        raise HarnessError("Cannot inspect the remote worktree for this action. Use the intended worktree's project workflow.")
    if paths:
        for value in paths:
            path = (cwd / value).resolve()
            directory = next((parent for parent in path.parents if parent.is_dir()), None)
            target_root = git_root(directory) if directory is not None else None
            if target_root is not None and target_root != root:
                raise HarnessError(f"{path} belongs to Git worktree {target_root}. Switch the session to that worktree before editing.")
        return
    verb, args, target, compound = call
    working_directory = cwd / (tool.get("workdir") or ".")
    if target is not None:
        working_directory /= target
    if compound or git_root(working_directory) != root:
        raise HarnessError(f"Run {verb} in a standalone tool call from the active worktree {root}. "
                           "Switch the session to the intended worktree if needed.")
    if verb in {"commit", "push"} and ("--no-verify" in args or verb == "commit" and "-n" in args):
        raise HarnessError(f"Run git {verb} with the project's normal hooks.")
    if verb == "pr create":
        config_path = root / EXTENSION / "delivery-config.yml"
        config = read_mapping(config_path) if config_path.is_file() else {}
        check_pr_body(working_directory, root, config, args)
        check_adopted_review(root, config)


def respond(event: str, **fields: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, **fields}}))


def main() -> int:
    event = "PreToolUse"
    try:
        payload = json.load(sys.stdin.buffer)
        if not isinstance(payload, dict):
            raise HarnessError("Expected a host hook event object.")
        event = payload.get("hook_event_name", event)
        if event == "SessionStart":
            message = context(Path(payload.get("cwd") or Path.cwd()))
            if message:
                respond(event, additionalContext=message)
        elif event == "PreToolUse":
            check_tool(payload)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        message = f"SD Harness: {error}"
        if event == "PreToolUse":
            respond(event, permissionDecision="deny", permissionDecisionReason=message)
        elif event == "SessionStart":
            respond(event, additionalContext=message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
