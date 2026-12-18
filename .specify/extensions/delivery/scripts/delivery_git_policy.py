#!/usr/bin/env python3
"""Preview, apply, and verify the shared SD Git rules."""

from __future__ import annotations

import argparse
import difflib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


START = b"# BEGIN Spec Kit Delivery"
END = b"# END Spec Kit Delivery"
ATTR_START = b"# BEGIN Spec Kit Delivery byte policy"
ATTR_END = b"# END Spec Kit Delivery byte policy"
ATTR_RULES = (
    b".specify/extensions/delivery/templates/skill-resources/** -text",
)
BOM = b"\xef\xbb\xbf"
OPERATIONAL = (
    "/.specify/workflows/runs/",
    "/.specify/delivery/*/runtime/",
)
EPHEMERAL = (
    "/specs/",
    "/.specify/delivery/*/exploration.md",
    "/.specify/delivery/*/decision-context.md",
    "/.specify/delivery/*/code-context.md",
    "/.specify/delivery/*/slices.md",
    "/.specify/delivery/*/simplifications.md",
    "/.specify/delivery/*/checks/",
    "/.specify/delivery/*/receipts/",
    "/.specify/delivery/*/reviews/",
    "/.specify/delivery/*/task-verdicts.yml",
    "/.specify/delivery/*/slice-verdicts.yml",
    "/.specify/delivery/*/pull-request.md",
    "/.specify/delivery/*/pull-request-*.md",
)
DURABLE = (
    ".gitignore",
    ".gitattributes",
    "AGENTS.md",
    ".specify/memory/constitution.md",
    ".specify/extensions/delivery/delivery-config.yml",
    ".specify/extensions/ralph/ralph-config.yml",
    ".specify/extensions/quality/quality-config.yml",
    ".specify/workflows/feature-delivery/workflow.yml",
    ".specify/workflows/workflow-registry.json",
    ".specify/delivery/sd-policy-probe/evidence.md",
)


def git(*args: str, data: bytes | None = None, allowed: tuple[int, ...] = (0,)) -> bytes:
    result = subprocess.run(["git", *args], input=data, capture_output=True, check=False)
    if result.returncode not in allowed:
        raise ValueError(os.fsdecode(result.stderr).strip() or f"git {args[0]} failed")
    return result.stdout


def sample(rule: str) -> str:
    path = rule.lstrip("/").replace("*", "sd-policy-probe")
    return path + "probe.md" if path.endswith("/") else path


def verify_rules(ignored: tuple[str, ...], shareable: tuple[str, ...]) -> list[str]:
    paths = ignored + shareable
    data = b"".join(os.fsencode(path) + b"\0" for path in paths)
    output = git("check-ignore", "--no-index", "-z", "-v", "--non-matching", "--stdin",
                 data=data, allowed=(0, 1))
    fields = output.split(b"\0")[:-1]
    if len(fields) != len(paths) * 4:
        raise ValueError("Git did not report a rule for every SD policy probe.")
    problems = []
    for source, _, pattern, name in zip(fields[::4], fields[1::4], fields[2::4], fields[3::4]):
        path = os.fsdecode(name)
        is_ignored = bool(pattern) and not pattern.startswith(b"!")
        source_path = Path(os.fsdecode(source))
        if path in ignored and not (
            is_ignored and not source_path.is_absolute() and source_path.name == ".gitignore"
            and ".git" not in source_path.parts
        ):
            problems.append(f"Needs a shared ignore rule: {path} ({os.fsdecode(source or b'no rule')})")
        if path in shareable and is_ignored:
            problems.append(f"Must remain trackable: {path} ({os.fsdecode(source)}, {os.fsdecode(pattern)})")
    return problems


def render(original: bytes, rules: tuple[str, ...]) -> bytes:
    content = original.removeprefix(BOM)
    prefix = BOM if content != original else b""
    lines = content.splitlines(keepends=True)
    start = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == START]
    end = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == END]
    newline = b"\r\n" if original.partition(b"\n")[0].endswith(b"\r") else b"\n"
    block = newline.join((START, *(rule.encode("ascii") for rule in rules), END, b""))
    if not start and not end:
        separator = b"" if not content or content.endswith(b"\n") else newline
        return original + separator + block
    if len(start) != 1 or len(end) != 1 or start[0] >= end[0]:
        raise ValueError("Repair the ambiguous Spec Kit Delivery block in .gitignore before retrying.")
    return prefix + b"".join(lines[:start[0]]) + block + b"".join(lines[end[0] + 1:])


def feature_probes(explicit: str | None) -> tuple[str, ...]:
    binding = Path(".specify/feature.json")
    if explicit is None and binding.is_file():
        value = json.loads(binding.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError(".specify/feature.json must contain a project Feature binding object.")
        explicit = value.get("feature_directory")
    if explicit is None:
        return ()
    if not isinstance(explicit, str) or not explicit.strip():
        raise ValueError("The Feature directory must be a nonempty project path.")
    root = Path.cwd().resolve()
    directory = Path(explicit).resolve()
    if directory == root or not directory.is_relative_to(root):
        raise ValueError("The Feature directory must resolve inside the Git root.")
    feature = directory.relative_to(root).as_posix()
    return tuple(f"{feature}/{name}" for name in ("spec.md", "plan.md", "tasks.md"))


def shared_paths(values: list[str]) -> tuple[str, ...]:
    """Validate exact existing files without expanding globs or following links."""
    root = Path.cwd().resolve()
    paths = []
    for value in values:
        path = Path(value)
        if (
            not value or "\\" in value or any(char in value for char in "*?[]")
            or path.is_absolute() or path.as_posix() != value
            or any(part in ("..", ".git") for part in path.parts)
            or any((root / Path(*path.parts[:index])).is_symlink()
                   for index in range(1, len(path.parts) + 1))
            or not (root / path).resolve().is_relative_to(root)
            or not (root / path).is_file()
        ):
            raise ValueError(f"Shared path must be an exact existing regular project-relative file: {value}")
        if value not in paths:
            paths.append(value)
    return tuple(paths)


def write_atomic(path: Path, content: bytes, prefix: str = ".gitignore.sd-") -> None:
    stream = tempfile.NamedTemporaryFile(dir=path.parent, prefix=prefix, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(content)
        if path.exists():
            temporary.chmod(path.stat().st_mode)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def render_attributes(original: bytes) -> bytes:
    content = original.removeprefix(BOM)
    prefix = BOM if content != original else b""
    lines = content.splitlines(keepends=True)
    start = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == ATTR_START]
    end = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == ATTR_END]
    newline = b"\r\n" if original.partition(b"\n")[0].endswith(b"\r") else b"\n"
    block = newline.join((ATTR_START, *ATTR_RULES, ATTR_END, b""))
    if not start and not end:
        separator = b"" if not content or content.endswith(b"\n") else newline
        return original + separator + block
    if len(start) != 1 or len(end) != 1 or start[0] >= end[0]:
        raise ValueError("Repair the ambiguous Spec Kit Delivery byte policy block in .gitattributes before retrying.")
    return prefix + b"".join(lines[:start[0]]) + block + b"".join(lines[end[0] + 1:])


def verify_attributes() -> list[str]:
    path = Path(".gitattributes")
    sample_path = ".specify/extensions/delivery/templates/skill-resources/SKILL.md"
    result = subprocess.run(
        ["git", "check-attr", "text", "--", sample_path],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise ValueError(result.stderr.strip() or "git check-attr failed")
    line = result.stdout.strip()
    if not line.endswith(": unset"):
        return [f"Needs a byte-preserving .gitattributes rule for {sample_path} ({line or 'unspecified'})"]
    if not path.is_file() or path.is_symlink():
        return [".gitattributes must be a regular project file containing the byte-preserving Skill resource rule."]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preview", "apply", "check"))
    parser.add_argument("--artifact-policy", required=True, choices=("ephemeral", "tracked"))
    parser.add_argument("--feature-dir", help="exact Feature directory, overriding the Core feature binding for this check")
    parser.add_argument("--delivery-run", help="exact existing Delivery run to check")
    parser.add_argument("--shared-path", action="append", default=[],
                        help="exact existing shared host entry or governing file to verify (repeatable; check only)")
    args = parser.parse_args()
    rules = OPERATIONAL + (EPHEMERAL if args.artifact_policy == "ephemeral" else ())
    try:
        root = git("rev-parse", "--show-toplevel",
                   allowed=(0, 128) if args.action == "preview" else (0,)).rstrip(b"\r\n")
        if root and Path(os.fsdecode(root)).resolve() != Path.cwd().resolve():
            raise ValueError("Run from the project's Git root.")
        if args.shared_path and args.action != "check":
            raise ValueError("--shared-path is a read-only check option; apply approved files before checking them.")
        shared = shared_paths(args.shared_path)
        path = Path(".gitignore")
        attributes_path = Path(".gitattributes")
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(".gitignore must be a regular project file.")
        if attributes_path.is_symlink() or (attributes_path.exists() and not attributes_path.is_file()):
            raise ValueError(".gitattributes must be a regular project file.")
        if root:
            tracked = git("ls-files", "-z", "--cached", "--ignored",
                          *(f"--exclude={rule}" for rule in rules))
            if tracked:
                for name in tracked.split(b"\0")[:-1]:
                    print(f"Already tracked under a local-only rule: {os.fsdecode(name)}", file=sys.stderr)
                return 1
        existed = path.exists()
        original = path.read_bytes() if existed else b""
        updated = render(original, rules)
        attributes_existed = attributes_path.exists()
        attributes_original = attributes_path.read_bytes() if attributes_existed else b""
        attributes_updated = render_attributes(attributes_original)
        if args.action == "preview":
            diff = difflib.unified_diff(
                original.decode("utf-8", errors="replace").splitlines(),
                updated.decode("utf-8", errors="replace").splitlines(),
                fromfile=".gitignore (current)", tofile=".gitignore (proposed)", lineterm="",
            )
            attributes_diff = difflib.unified_diff(
                attributes_original.decode("utf-8", errors="replace").splitlines(),
                attributes_updated.decode("utf-8", errors="replace").splitlines(),
                fromfile=".gitattributes (current)", tofile=".gitattributes (proposed)", lineterm="",
            )
            preview = "\n".join(diff)
            byte_preview = "\n".join(attributes_diff)
            print("\n".join(item for item in (preview, byte_preview) if item) or "The SD Git policy is already up to date.")
            if not root:
                print("Preview only. Initialize Git before applying or checking these rules.")
            return 0
        ignored = tuple(map(sample, rules))
        shareable = DURABLE + shared
        project_artifacts = feature_probes(args.feature_dir)
        if args.delivery_run:
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", args.delivery_run) or ".." in args.delivery_run or args.delivery_run.endswith("."):
                raise ValueError("Use one safe Delivery run ID for the concrete Git rule check.")
            directory = f".specify/delivery/{args.delivery_run}"
            shareable += (f"{directory}/evidence.md",)
            runtime = Path(directory) / "runtime"
            ignored += (f"{runtime.as_posix()}/state.json", f"{runtime.as_posix()}/task-closures/T001.json")
            if runtime.is_dir() and not runtime.is_symlink():
                ignored += tuple(path.as_posix() for path in sorted(runtime.rglob("*")) if path.is_file() or path.is_symlink())
            project_artifacts += tuple(sample(rule.replace("*", args.delivery_run, 1)) for rule in EPHEMERAL[1:])
        if args.artifact_policy == "ephemeral":
            ignored += project_artifacts
            if project_artifacts:
                tracked = git("--literal-pathspecs", "ls-files", "-z", "--cached", "--", *project_artifacts)
                if tracked:
                    names = ", ".join(map(os.fsdecode, tracked.split(b"\0")[:-1]))
                    raise ValueError(f"Already tracked under the local-only policy: {names}")
        else:
            shareable += tuple(map(sample, EPHEMERAL)) + project_artifacts
        changed = args.action == "apply" and original != updated
        attributes_changed = args.action == "apply" and attributes_original != attributes_updated
        if changed:
            write_atomic(path, updated)
        if attributes_changed:
            write_atomic(attributes_path, attributes_updated, prefix=".gitattributes.sd-")
        verified = False
        try:
            problems = verify_rules(tuple(dict.fromkeys(ignored)), tuple(dict.fromkeys(shareable)))
            problems.extend(verify_attributes())
            verified = not problems
        finally:
            if changed and not verified and path.is_file() and path.read_bytes() == updated:
                if existed:
                    write_atomic(path, original)
                else:
                    path.unlink()
            if attributes_changed and not verified and attributes_path.is_file() and attributes_path.read_bytes() == attributes_updated:
                if attributes_existed:
                    write_atomic(attributes_path, attributes_original, prefix=".gitattributes.sd-")
                else:
                    attributes_path.unlink()
        if problems:
            for problem in problems:
                print(problem, file=sys.stderr)
            return 1
        print(f"Git rules verified for artifact_policy: {args.artifact_policy}.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"SD Git policy: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
