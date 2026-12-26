#!/usr/bin/env python3
"""Read-only ADR inventory for explicit Decision checks.

This helper does not create state, archives, tickets, or approvals. Only
Git-tracked ADR records are durable decisions; native documents and Git own the
facts.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


class CheckError(ValueError):
    pass


def root_path(value: str) -> Path:
    return Path(value).resolve()


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
        raise CheckError(detail[-1] if detail else "Git command failed.")
    return result.stdout


def inside(root: Path, value: str) -> Path:
    path = Path(value)
    path = path if path.is_absolute() else root / path
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise CheckError(f"Path escapes the project: {value}")
    return resolved


def relative(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def config_lines(root: Path, name: str) -> str:
    path = root / ".specify/extensions/decision/decision-config.yml"
    if name == "delivery":
        path = root / ".specify/extensions/delivery/delivery-config.yml"
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeError as exc:
        raise CheckError(f"Cannot read {path.name}.") from exc


def config_list(text: str, key: str) -> list[str]:
    lines = text.splitlines()
    matches = [(index, line.split("#", 1)[0].rstrip()) for index, line in enumerate(lines)
               if re.match(rf"^\s*{re.escape(key)}\s*:", line.split("#", 1)[0])]
    if len(matches) > 1:
        raise CheckError(f"Duplicate {key} in project configuration.")
    if not matches:
        return []
    index, line = matches[0]
    value = line.split(":", 1)[1].strip()
    if value:
        if not (value.startswith("[") and value.endswith("]")):
            raise CheckError(f"{key} must be an inline list or indented list.")
        return [item.strip().strip("\"'") for item in value[1:-1].split(",") if item.strip()]
    result = []
    for child in lines[index + 1:]:
        content = child.split("#", 1)[0].rstrip()
        if not content.strip():
            continue
        if not content[0].isspace():
            break
        item = re.match(r"^\s*-\s+(.*?)\s*$", content)
        if item:
            result.append(item[1].strip().strip("\"'"))
    return result


def adr_roots(root: Path) -> list[Path]:
    directories = config_list(config_lines(root, "decision"), "adr_directories")
    if not directories:
        directories = config_list(config_lines(root, "delivery"), "adr_directories")
    return [inside(root, item) for item in (directories or [".specify/decisions"])]


def sync_adr(root: Path, as_json: bool) -> None:
    roots = adr_roots(root)
    for path in roots:
        if not path.is_relative_to(root):
            raise CheckError("ADR root escapes the project.")
    names = [relative(root, path) for path in roots]
    tracked = set()
    others = set()
    if names:
        for item in git(root, "ls-files", "-z", "--cached", "--", *names).split(b"\0"):
            if item:
                tracked.add(item.decode("utf-8", "replace"))
        for item in git(root, "ls-files", "-z", "--others", "--exclude-standard", "--", *names).split(b"\0"):
            if item:
                others.add(item.decode("utf-8", "replace"))
    proposed = {item.lower() for item in config_list(config_lines(root, "decision"), "proposed_statuses")} or {"proposed"}
    accepted = {item.lower() for item in config_list(config_lines(root, "decision"), "accepted_statuses")} or {"accepted"}
    settled = accepted | {"rejected", "superseded", "deprecated", "withdrawn"}
    files = sorted(path for directory in roots for path in directory.rglob("*")
                   if path.is_file() and path.suffix.lower() == ".md"
                   and path.name.lower() not in {"readme.md", "readme.en.md", "readme.zh-cn.md"})
    records, drafts = [], []
    for path in files:
        name = relative(root, path)
        if name in others and name not in tracked:
            drafts.append({"path": name, "status": "untracked", "fix_status": "untracked",
                           "reason": "Untracked draft is not a governing decision."})
            continue
        if name not in tracked:
            continue
        text = path.read_text(encoding="utf-8-sig")
        statuses = re.findall(r"^\s*(?:[-*]\s*)?(?:\*\*)?Status(?:\*\*)?\s*:\s*([A-Za-z][A-Za-z-]*)", text, re.M)
        status = statuses[0].lower() if len(statuses) == 1 else None
        if status in proposed:
            records.append({"path": name, "status": "pending", "recorded_status": status,
                            "fix_status": "approval-required", "reason": "Ask the decision owner to confirm the disposition."})
        elif status in settled:
            records.append({"path": name, "status": "settled", "recorded_status": status,
                            "fix_status": "healthy", "reason": None})
        else:
            records.append({"path": name, "status": "invalid", "fix_status": "blocked",
                            "reason": "Recover a single recognized Status field from the decision record and its owner."})
    issues = [record for record in records if record["fix_status"] != "healthy"]
    result = {
        "scope": "project", "mode": "check", "target": "adr", "adr": issues, "untracked": drafts,
        "coverage": {"adr": [{"path": relative(root, path), "available": path.is_dir()} for path in roots]},
        "summary": {"adr": {"scanned": len(records), "healthy": len(records) - len(issues),
                            "issues": len(issues), "untracked": len(drafts)}},
    }
    print(json.dumps(result, ensure_ascii=False) if as_json else json.dumps(result, indent=2, ensure_ascii=False))


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Read-only ADR inventory for explicit Decision checks.")
    result.add_argument("--root", default=".", help="Project root (default: current directory)")
    commands = result.add_subparsers(dest="command", required=True)
    sync = commands.add_parser("sync-adr")
    sync.add_argument("--json", action="store_true")
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = root_path(args.root)
    try:
        if args.command == "sync-adr":
            sync_adr(root, args.json)
        return 0
    except (CheckError, OSError, UnicodeError) as exc:
        print(f"Delivery check blocked: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
