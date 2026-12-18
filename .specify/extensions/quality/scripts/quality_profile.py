#!/usr/bin/env python3
"""Plan and execute project-owned Quality Profile commands."""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from typing import Any, Sequence


SCHEMA_VERSION = 1
KNOWN_PLACEHOLDERS = {"changed_files", "affected_tests"}


class QualityProfileError(ValueError):
    """The project Quality Profile cannot be safely selected or executed."""


def _load_yaml() -> Any:
    try:
        import yaml
    except ImportError as exc:
        raise QualityProfileError(
            "PyYAML is required by the portable Quality Profile helper; use the "
            "verified Spec Kit Python environment or report the check unavailable."
        ) from exc
    return yaml


def _mapping(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise QualityProfileError(f"{name} must be a mapping.")
    return value


def _list(value: Any, name: str) -> list[Any]:
    if not isinstance(value, list):
        raise QualityProfileError(f"{name} must be a list.")
    return value


def _strings(value: Any, name: str, *, allow_empty: bool = True) -> list[str]:
    items = _list(value, name)
    result = []
    for item in items:
        if not isinstance(item, str) or (not allow_empty and not item.strip()):
            raise QualityProfileError(f"{name} must contain only nonempty strings.")
        if item.strip():
            result.append(item.strip())
    return result


def _expand_pattern(pattern: str) -> list[str]:
    match = re.search(r"\{([^{}]+)\}", pattern)
    if match is None:
        return [pattern]
    return [
        expanded
        for value in match.group(1).split(",")
        for expanded in _expand_pattern(
            pattern[: match.start()] + value + pattern[match.end() :]
        )
    ]


def _matches(path: str, pattern: str) -> bool:
    normalized = path.replace("\\", "/").lstrip("./")
    candidates = [
        variant
        for expanded in _expand_pattern(pattern)
        for variant in (expanded, expanded.replace("**/", ""))
    ]
    return any(
        fnmatch.fnmatchcase(normalized, candidate.lstrip("./"))
        for candidate in candidates
    )


def _relative_path(root: Path, value: str) -> str:
    candidate = Path(value)
    if candidate.is_absolute():
        try:
            candidate = candidate.resolve().relative_to(root.resolve())
        except ValueError as exc:
            raise QualityProfileError(
                f"Path must stay inside the repository: {value}"
            ) from exc
    normalized = candidate.as_posix()
    if normalized in {"", "."} or normalized.startswith("../") or "/../" in normalized:
        raise QualityProfileError(f"Path must be repository-relative: {value}")
    return normalized


def _config_path(root: Path, value: str | None) -> Path:
    path = Path(value or ".specify/extensions/quality/quality-config.yml")
    if not path.is_absolute():
        path = root / path
    return path.resolve()


def _read_config(root: Path, config: Path) -> dict[str, Any]:
    if not config.is_file() or config.is_symlink():
        raise QualityProfileError(f"Quality configuration is missing: {config}")
    try:
        document = _load_yaml().safe_load(config.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        raise QualityProfileError(f"Cannot read Quality configuration: {exc}") from exc
    return _mapping(document or {}, "quality-config.yml")


def _profiles(config: dict[str, Any]) -> list[dict[str, Any]]:
    raw_profiles = _list(config.get("profiles", []), "profiles")
    profiles: list[dict[str, Any]] = []
    ids: set[str] = set()
    for index, raw_profile in enumerate(raw_profiles):
        profile = _mapping(raw_profile, f"profiles[{index}]")
        profile_id = profile.get("id")
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise QualityProfileError(f"profiles[{index}].id must be nonempty.")
        profile_id = profile_id.strip()
        if profile_id in ids:
            raise QualityProfileError(f"Duplicate Quality Profile id: {profile_id}")
        ids.add(profile_id)
        matches = _strings(profile.get("match", []), f"profiles[{index}].match", allow_empty=False)
        if not matches:
            raise QualityProfileError(f"profiles[{index}].match must not be empty.")
        discovery_files = _strings(
            profile.get("discovery_files", []),
            f"profiles[{index}].discovery_files",
        )
        commands = _mapping(profile.get("commands", {}), f"profiles[{index}].commands")
        normalized_commands: dict[str, str] = {}
        for name, command in commands.items():
            if not isinstance(name, str) or not name.strip():
                raise QualityProfileError(f"profiles[{index}].commands has an invalid name.")
            if not isinstance(command, str) or not command.strip():
                raise QualityProfileError(
                    f"profiles[{index}].commands.{name} must be nonempty."
                )
            placeholders = set(re.findall(r"\{([^{}]+)\}", command))
            unknown = placeholders - KNOWN_PLACEHOLDERS
            if unknown:
                raise QualityProfileError(
                    f"profiles[{index}].commands.{name} has unknown placeholders: "
                    + ", ".join(sorted(unknown))
                )
            normalized_commands[name.strip()] = command.strip()
        profiles.append(
            {
                "id": profile_id,
                "match": matches,
                "discovery_files": discovery_files,
                "commands": normalized_commands,
                "rules": profile.get("rules", {}),
            }
        )
    return profiles


def _excluded(config: dict[str, Any]) -> list[str]:
    return _strings(config.get("excluded_paths", []), "excluded_paths")


def _hook_candidates(root: Path) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    for relative, kind in (
        (".pre-commit-config.yaml", "pre-commit"),
        (".pre-commit-config.yml", "pre-commit"),
        (".githooks/pre-commit", "git-hook"),
    ):
        path = root / relative
        if path.is_file():
            candidates.append({"kind": kind, "path": relative})
    return candidates


def _discovery_blockers(
    root: Path,
    profiles: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    blockers: list[dict[str, Any]] = []
    for profile in profiles:
        missing = [
            path
            for path in profile["discovery_files"]
            if not (root / path).is_file()
        ]
        if missing:
            blockers.append(
                {
                    "id": "quality-profile-discovery-missing",
                    "profile": profile["id"],
                    "paths": missing,
                    "reason": "Profile discovery files do not exist.",
                }
            )
    return blockers


def plan(
    root: Path,
    config_path: Path,
    files: Sequence[str],
    affected_tests: Sequence[str] = (),
) -> dict[str, Any]:
    config = _read_config(root, config_path)
    profiles = _profiles(config)
    excluded_patterns = _excluded(config)
    normalized_files = sorted({_relative_path(root, value) for value in files})
    excluded_files = sorted(
        path
        for path in normalized_files
        if any(_matches(path, pattern) for pattern in excluded_patterns)
    )
    included_files = [
        path for path in normalized_files if path not in set(excluded_files)
    ]
    matched_profiles: list[dict[str, Any]] = []
    matched_paths: set[str] = set()
    for profile in profiles:
        profile_paths = sorted(
            path
            for path in included_files
            if any(_matches(path, pattern) for pattern in profile["match"])
        )
        if not profile_paths:
            continue
        matched_paths.update(profile_paths)
        checks = [
            {
                "profile": profile["id"],
                "name": name,
                "command": command,
                "kind": "test" if name == "test" else name,
            }
            for name, command in profile["commands"].items()
        ]
        matched_profiles.append(
            {
                "id": profile["id"],
                "paths": profile_paths,
                "discovery_files": profile["discovery_files"],
                "checks": checks,
            }
        )
    unprofiled = sorted(set(included_files) - matched_paths)
    policy = config.get("unprofiled_changed_paths", "block")
    if policy not in {"block", "report"}:
        raise QualityProfileError(
            "unprofiled_changed_paths must be 'block' or 'report'."
        )
    blockers: list[dict[str, Any]] = _discovery_blockers(root, matched_profiles)
    if unprofiled and policy == "block":
        blockers.append(
            {
                "id": "quality-profile-missing",
                "paths": unprofiled,
                "reason": "Changed paths do not match a Quality Profile.",
            }
        )
    required_checks = [
        check
        for profile in matched_profiles
        for check in profile["checks"]
    ]
    status = "blocked" if blockers else ("not-applicable" if not included_files else "ready")
    return {
        "schema_version": SCHEMA_VERSION,
        "status": status,
        "config": config_path.relative_to(root).as_posix()
        if config_path.is_relative_to(root)
        else str(config_path),
        "paths": included_files,
        "excluded_paths": excluded_files,
        "unprofiled_paths": unprofiled,
        "profiles": matched_profiles,
        "required_checks": required_checks,
        "tests_required": any(check["kind"] == "test" for check in required_checks),
        "affected_tests": sorted(
            {_relative_path(root, value) for value in affected_tests}
        ),
        "hook_candidates": _hook_candidates(root),
        "blockers": blockers,
    }


def _quote_args(values: Sequence[str]) -> str:
    if os.name == "nt":
        return subprocess.list2cmdline(list(values))
    return shlex.join(list(values))


def _render_command(
    command: str,
    changed_files: Sequence[str],
    affected_tests: Sequence[str],
) -> str:
    if "{changed_files}" in command:
        command = command.replace("{changed_files}", _quote_args(changed_files))
    if "{affected_tests}" in command:
        if not affected_tests:
            raise QualityProfileError(
                f"Cannot execute command without affected tests: {command}"
            )
        command = command.replace("{affected_tests}", _quote_args(affected_tests))
    return command


def _run_project_command(
    command: str,
    root: Path,
    timeout: float,
) -> subprocess.CompletedProcess[str]:
    if re.search(r"(?:&&|\|\||[|><;&])", command) is not None:
        return subprocess.run(
            command,
            cwd=root,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout,
        )
    tokens = shlex.split(command, posix=os.name != "nt")
    if os.name == "nt":
        tokens = [
            token[1:-1]
            if len(token) >= 2 and token[0] == token[-1] == '"'
            else token
            for token in tokens
        ]
    if not tokens:
        raise QualityProfileError("A Quality Profile command cannot be empty.")
    return subprocess.run(
        tokens,
        cwd=root,
        shell=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )


def execute(
    root: Path,
    config_path: Path,
    files: Sequence[str],
    affected_tests: Sequence[str] = (),
    timeout: float = 300.0,
) -> dict[str, Any]:
    result = plan(root, config_path, files, affected_tests)
    if result["status"] != "ready":
        return {
            **result,
            "verdict": "blocked" if result["status"] == "blocked" else "not-applicable",
            "checks": [],
        }
    checks: list[dict[str, Any]] = []
    verdict = "pass"
    for check in result["required_checks"]:
        rendered = _render_command(
            check["command"],
            result["paths"],
            result["affected_tests"],
        )
        try:
            completed = _run_project_command(rendered, root, timeout)
            check_result = {
                **check,
                "rendered_command": rendered,
                "exit_code": completed.returncode,
                "stdout": completed.stdout[-4000:],
                "stderr": completed.stderr[-4000:],
            }
        except (OSError, subprocess.TimeoutExpired) as exc:
            check_result = {
                **check,
                "rendered_command": rendered,
                "exit_code": None,
                "stdout": "",
                "stderr": str(exc),
            }
        checks.append(check_result)
        if check_result["exit_code"] != 0:
            verdict = "blocked"
    return {**result, "verdict": verdict, "checks": checks}


def _files_from_args(root: Path, values: Sequence[str], files_from: str | None) -> list[str]:
    files = list(values)
    if files_from:
        path = Path(files_from)
        if not path.is_absolute():
            path = root / path
        files.extend(
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("validate", "plan", "check"))
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--config")
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--files-from")
    parser.add_argument("--affected-test", action="append", default=[])
    parser.add_argument("--timeout", type=float, default=300.0)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    config_path = _config_path(root, args.config)
    try:
        if args.operation == "validate":
            config = _read_config(root, config_path)
            profiles = _profiles(config)
            blockers = _discovery_blockers(root, profiles)
            result = {
                "schema_version": SCHEMA_VERSION,
                "status": "blocked" if blockers else "valid",
                "config": str(config_path.relative_to(root)),
                "profiles": [profile["id"] for profile in profiles],
                "hook_candidates": _hook_candidates(root),
                "blockers": blockers,
            }
        else:
            files = _files_from_args(root, args.file, args.files_from)
            result = (
                plan(root, config_path, files, args.affected_test)
                if args.operation == "plan"
                else execute(root, config_path, files, args.affected_test, args.timeout)
            )
    except (OSError, UnicodeError, QualityProfileError) as exc:
        result = {
            "schema_version": SCHEMA_VERSION,
            "status": "blocked",
            "verdict": "blocked",
            "blockers": [{"id": "quality-profile-invalid", "reason": str(exc)}],
        }
        if args.as_json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print("QUALITY_PROFILE: blocked")
            print(str(exc))
        return 1
    if args.as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        label = "QUALITY_PROFILE" if args.operation != "check" else "QUALITY_VERDICT"
        value = result.get("verdict", result.get("status", "unknown"))
        print(f"{label}: {value}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("verdict", result.get("status")) in {"pass", "ready", "valid", "not-applicable"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
