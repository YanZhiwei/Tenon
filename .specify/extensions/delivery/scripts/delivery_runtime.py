#!/usr/bin/env python3
"""Validate Delivery coordinator state and guard native dispatch.

Native owners judge quality; this module checks transport, identity, freshness,
completeness, and bounded transitions. See ../templates/runtime.md.
"""
from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
import errno
import fnmatch
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from pathlib import PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import uuid
import zipfile
from datetime import datetime, timezone
from typing import Any
from xml.etree import ElementTree


SCHEMA = 1
NATIVE_RECEIPT_SCHEMA = 1
TASK_CLOSURE_SCHEMA = 1
TRANSFER_SCHEMA = 1
LANES = {"feature", "bugfix", "lightweight"}
APPROVAL_SOURCES = {"workflow-gate", "user-reply", "imported", "unspecified"}
REQUIRED_APPROVALS = {"feature": ("scope", "design", "execution"), "bugfix": ("assessment",), "lightweight": ()}
PHASES = {"intake", "exploration", "planning", "tasks", "execution", "verification", "handoff"}
DIMENSIONS = {
    "requirements", "code_quality", "architecture", "correctness",
    "security_compatibility", "test_effectiveness",
}
GOVERNANCE_AUTHORITIES = {
    "agents", "constitution", "adr", "quality-policy",
    "plan-architecture", "project-policy",
}
GOVERNANCE_ASSESSMENTS = {
    "compliant", "violation", "exception-approved",
    "not-applicable", "unavailable",
}
GOVERNANCE_TRACEABILITY_KEYS = {
    "source", "authority", "clause", "requirement", "dimension",
    "applies_to", "assessment", "evidence", "finding_ids", "note",
}
VERDICTS = {
    "quality": {"pass", "blocked"},
    "standards": {"pass", "blocked", "incomplete"},
    "review": {"pass", "blocked", "incomplete"},
    "converge": {"converged", "tasks-appended", "blocked"},
    "clarify": {"ready", "blocked"},
    "analyze": {"pass", "blocked", "incomplete"},
    "simplify": {"none", "candidates", "blocked"},
    "simplify-verify": {"pass", "fail", "not-applicable", "blocked"},
    "checkpoint": {"pass", "blocked"},
}
TERMINAL = {"delivered", "abandoned", "superseded"}
TASK_CLOSURE_MODES = {"per-task", "batch"}
TASK = re.compile(r"^\s*-\s*\[([ xX])\]\s+(T\d+)\b", re.MULTILINE)
CHECKBOX = re.compile(
    r"^(?P<prefix>\s*(?:[-*+]\s+|\d+[.)]\s+))\[(?P<mark>[ xX])\](?P<suffix>.*?)(?P<newline>\r?\n)?$"
)
OPERATION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/=+,-]{0,159}$")
GIT_OBJECT = re.compile(r"^[0-9a-fA-F]{40,64}$")
HASH = re.compile(r"^[0-9a-f]{64}$")
NATIVE_RECEIPT_KEYS = {
    "schema_version", "receipt_type", "delivery_run", "lane", "stage", "scope",
    "head", "input_fingerprint", "ticket", "verdict", "report", "evidence", "data",
}
RESULT_INPUT_KEYS = {
    "schema_version", "delivery_run", "lane", "stage", "scope", "ticket",
    "input_fingerprint", "verdict", "report", "native_receipt", "data",
}
PLANNING_OUTPUT_NAMES = {"research.md", "data-model.md", "quickstart.md"}
PLANNING_RUN_NAMES = {"exploration.md", "code-context.md", "decision-context.md", "slices.md"}
CANONICAL_RUN_INPUT_NAMES = {"exploration.md", "slices.md", "decision-context.md", "code-context.md", "simplifications.md"}
ADR_REVIEW_POLICY = ".specify/adr-review.json"
DEFAULT_REQUIREMENT_TEST_GATE = {
    "mode": "required",
    "id_prefixes": ("FR", "NFR", "AC", "SC", "US"),
    "allow_not_applicable": True,
}
TELEMETRY_SCHEMA = 1


class ProtocolError(ValueError):
    """An unsafe, incomplete, or stale coordinator transition."""


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def encoded(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def archive_member(value: str) -> str:
    """Normalize and reject unsafe ZIP member names."""

    if not isinstance(value, str) or not value or "\\" in value:
        raise ProtocolError("Transfer archive member names must be nonempty POSIX paths.")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ProtocolError("Transfer archive contains a path outside its declared root.")
    normalized = path.as_posix()
    if normalized in {".", ""} or normalized != value:
        raise ProtocolError("Transfer archive member path is not normalized.")
    return normalized


def safe_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", value) or ".." in value or value.endswith(".") or value.endswith(" "):
        raise ProtocolError("Use a single safe run/scope segment without '..', a trailing dot/space, or path separators.")
    # Windows device names remain special even when an extension is appended.
    stem = value.split(".", 1)[0].upper()
    if stem in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(?:COM|LPT)[1-9]", stem):
        raise ProtocolError("The run/scope id is a reserved device name; choose another safe id.")
    return value


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProtocolError(f"Cannot read {path.name}; inspect and recover the original checkpoint: {exc}") from exc
    if not isinstance(value, dict):
        raise ProtocolError(f"{path.name} must contain a JSON object.")
    return value


def atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = stream.name
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            Path(temporary).unlink(missing_ok=True)


def text_fields(text: str) -> dict[str, str]:
    output: dict[str, str] = {}
    for line in text.splitlines():
        match = re.match(r"^\s*(?:-\s*)?(?:\*\*)?([A-Za-z_]+)(?:\*\*)?\s*:\s*(.*?)\s*$", line)
        if match:
            output.setdefault(match[1].lower(), match[2].strip().strip("`"))
    return output


def fields(path: Path) -> dict[str, str]:
    return text_fields(path.read_text(encoding="utf-8")) if path.is_file() else {}


def executed_test_count(path: Path) -> int | None:
    """Count executed tests from a runner's original report or summary."""
    report = path.read_text(encoding="utf-8-sig", errors="replace")
    if report.lstrip().startswith("<"):
        try:
            document = ElementTree.fromstring(report)
        except ElementTree.ParseError:
            return None
        if document.tag in {"testsuites", "testsuite"}:
            return sum(case.find("skipped") is None for case in document.iter("testcase"))
        return None
    total = re.findall(r"^\s*# tests (\d+)\s*$", report, re.MULTILINE)
    if total:
        skipped = re.findall(r"^\s*# skipped (\d+)\s*$", report, re.MULTILINE)
        todo = re.findall(r"^\s*# todo (\d+)\s*$", report, re.MULTILINE)
        return int(total[-1]) - int(skipped[-1] if skipped else 0) - int(todo[-1] if todo else 0)
    total = re.findall(r"^Ran (\d+) tests? in ", report, re.MULTILINE)
    if total:
        skipped = re.findall(r"^(?:OK|FAILED) \([^\n)]*skipped=(\d+)", report, re.MULTILINE)
        return int(total[-1]) - int(skipped[-1] if skipped else 0)
    totals = re.findall(r"(?:^|[= ]+)Tests? run: (\d+), Failures: \d+, Errors: \d+, Skipped: (\d+)", report, re.MULTILINE)
    if totals:
        total, skipped = totals[-1]
        return int(total) - int(skipped)
    dotnet = re.findall(r"^.*Failed:\s*(\d+),\s*Passed:\s*(\d+),\s*Skipped:\s*\d+,\s*Total:\s*\d+", report, re.MULTILINE)
    if dotnet:
        failed, passed = dotnet[-1]
        return int(failed) + int(passed)
    jest = re.findall(r"^\s*Tests:\s*([^\n]+\d+ total)\s*$", report, re.MULTILINE)
    if jest:
        return sum(int(value) for value in re.findall(r"(\d+) (?:passed|failed)\b", jest[-1]))
    for line in reversed(report.splitlines()):
        summary = line.strip("= ")
        if re.fullmatch(r"no tests ran in \S+", summary):
            return 0
        if re.fullmatch(r"(?:\d+ [a-z]+(?:, | in \S+$))+", summary):
            return sum(int(value) for value in re.findall(r"(\d+) (?:passed|failed|xpassed|xfailed)\b", summary))
    go_tests = re.findall(r"^\s*--- (?:PASS|FAIL): \S+ \(", report, re.MULTILINE)
    return len(go_tests) if go_tests else None


def _yaml_list_value(value: str) -> list[str]:
    value = value.split("#", 1)[0].strip()
    if not value:
        return []
    if not (value.startswith("[") and value.endswith("]")):
        return [value.strip("\"'")]
    value = value[1:-1].strip()
    if not value:
        return []
    return [
        item.strip().strip("\"'")
        for item in re.split(r",\s*", value)
        if item.strip()
    ]


def _expand_quality_pattern(pattern: str) -> list[str]:
    match = re.search(r"\{([^{}]+)\}", pattern)
    if not match:
        return [pattern]
    return [
        expanded
        for value in match[1].split(",")
        for expanded in _expand_quality_pattern(
            pattern[:match.start()] + value + pattern[match.end():]
        )
    ]


def _quality_pattern_matches(path: str, pattern: str) -> bool:
    normalized = path.replace("\\", "/")
    candidates = [
        variant
        for candidate in _expand_quality_pattern(pattern)
        for variant in (candidate, candidate.replace("**/", ""))
    ]
    return any(
        fnmatch.fnmatchcase(normalized, candidate)
        or fnmatch.fnmatchcase(normalized, candidate.lstrip("./"))
        for candidate in candidates
    )


class Runtime:
    def __init__(self, root: Path, run: str):
        self.root = root.resolve()
        self.run = safe_id(run)
        self.directory = self.inside(f".specify/delivery/{self.run}")
        self.local = self.inside(f".specify/delivery/{self.run}/runtime")
        self.path = self.local / "state.json"

    def inside(self, value: str | Path) -> Path:
        raw = Path(value)
        path = raw if raw.is_absolute() else self.root / raw
        resolved = path.resolve()
        if not resolved.is_relative_to(self.root):
            raise ProtocolError(f"Path escapes the project: {value}")
        # Owned writes must not follow a symlink, even one pointing back inside.
        current = path
        while current != self.root and current.is_relative_to(self.root):
            if current.is_symlink():
                raise ProtocolError(f"Refusing a symlink in a coordinator path: {value}")
            current = current.parent
        return resolved

    def relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def git(self, *arguments: str) -> bytes:
        return self.git_at(self.root, *arguments)

    def git_at(self, cwd: Path, *arguments: str) -> bytes:
        cwd = self.inside(cwd)
        result = subprocess.run(
            ["git", "-C", str(cwd), *arguments], capture_output=True,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
        if result.returncode:
            raise ProtocolError(f"Git {' '.join(arguments[:2])} failed; restore the project worktree before continuing.")
        return result.stdout

    def _operation_id(self, value: str | None) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str) or not OPERATION_ID.fullmatch(value):
            raise ProtocolError(
                "operation-id must be a stable nonempty token (letters, digits, '.', '_', ':', '@', '/', '=', '+', ',' or '-'; maximum 160 characters)."
            )
        return value

    def _operation_request(self, operation: str, values: dict[str, Any]) -> dict[str, Any]:
        return {"operation": operation, **values}

    def _operation_replay(
        self,
        state: dict[str, Any],
        operation_id: str | None,
        operation: str,
        request: dict[str, Any],
    ) -> dict[str, Any] | None:
        operation_id = self._operation_id(operation_id)
        if operation_id is None:
            return None
        operations = state.setdefault("operations", {})
        existing = operations.get(operation_id)
        if existing is None:
            return None
        if (
            not isinstance(existing, dict)
            or existing.get("operation") != operation
            or existing.get("request_fingerprint") != digest(encoded(request))
            or not isinstance(existing.get("result"), dict)
        ):
            raise ProtocolError(
                f"operation-id {operation_id!r} was already used for a different {operation}; use a new occurrence key instead of replaying a real new round."
            )
        return json.loads(json.dumps(existing["result"], ensure_ascii=False))

    def _operation_store(
        self,
        state: dict[str, Any],
        operation_id: str | None,
        operation: str,
        request: dict[str, Any],
        result: dict[str, Any],
    ) -> None:
        operation_id = self._operation_id(operation_id)
        if operation_id is None:
            return
        state.setdefault("operations", {})[operation_id] = {
            "operation": operation,
            "request_fingerprint": digest(encoded(request)),
            "result": json.loads(json.dumps(result, ensure_ascii=False)),
        }

    def _workflow_component(self, value: str) -> str:
        raw = str(value)
        readable = re.sub(r"[^A-Za-z0-9._-]+", "_", raw).strip("_") or "empty"
        suffix = digest(raw.encode("utf-8"))[:16]
        return f"{readable[:32]}-{suffix}"

    def _workflow_state(self, workflow_run: str) -> dict[str, Any]:
        workflow_run = safe_id(workflow_run)
        path = self.inside(f".specify/workflows/runs/{workflow_run}/state.json")
        if not path.is_file() or path.is_symlink():
            raise ProtocolError("--workflow-run needs the exact engine state.json for its active occurrence; use --operation-id only for direct CLI calls.")
        engine = read_json(path)
        identity_values = [engine.get("run_id"), engine.get("workflow_run"), engine.get("id")]
        if any(value is not None and value != workflow_run for value in identity_values):
            raise ProtocolError("Engine workflow state identity does not match --workflow-run; refusing to journal another run.")
        inputs = engine.get("inputs") if isinstance(engine.get("inputs"), dict) else None
        delivery_input = inputs.get("delivery_run") if inputs is not None else None
        if isinstance(delivery_input, dict):
            delivery_input = delivery_input.get("value")
        if delivery_input != self.run:
            raise ProtocolError("Engine workflow checkpoint inputs.delivery_run does not match the helper --run.")
        context = engine.get("context") if isinstance(engine.get("context"), dict) else {}
        for container in (engine, context):
            delivery = container.get("delivery_run")
            if delivery is not None and delivery != self.run:
                raise ProtocolError("Engine workflow checkpoint delivery_run does not match the helper --run.")
        return engine

    def _workflow_step_output(self, workflow_run: str, step: str) -> dict[str, Any]:
        engine = self._workflow_state(workflow_run)
        results = engine.get("step_results")
        result = results.get(step) if isinstance(results, dict) else None
        output = result.get("output") if isinstance(result, dict) else None
        if not isinstance(output, dict) or result.get("status") != "completed" or output.get("exit_code") != 0:
            raise ProtocolError(f"Workflow step {step} has no completed output for this run; repeat that step before continuing.")
        return output

    def workflow_operation_id(self, workflow_run: str, operation: str, arguments: dict[str, Any]) -> str:
        """Derive one replay key from the engine's persisted active occurrence."""
        engine = self._workflow_state(workflow_run)
        execution = engine.get("execution") if isinstance(engine.get("execution"), dict) else {}
        step = engine.get("current_step_id") or execution.get("current_step_id")
        occurrence = (
            engine.get("current_occurrence_path") or engine.get("active_occurrence_path")
            or engine.get("execution_path") or execution.get("current_occurrence_path")
            or execution.get("active_occurrence_path") or execution.get("path")
        )
        if not isinstance(step, str) or not step.strip():
            raise ProtocolError("Engine state has no persisted current_step_id; refusing to guess a replay occurrence.")
        workflow_status = str(engine.get("status") or engine.get("workflow_status") or "").lower()
        if workflow_status in {"completed", "succeeded", "cancelled", "canceled", "aborted"}:
            raise ProtocolError("Engine workflow occurrence is no longer active; refusing to replay a finished step.")
        active_step = engine.get("active_step_id") or execution.get("active_step_id")
        if active_step is not None and active_step != step:
            raise ProtocolError("Engine current_step_id is not the active step; refusing to guess an occurrence.")
        completed_steps = engine.get("completed_step_ids") or engine.get("completed_steps")
        if isinstance(completed_steps, list) and step in completed_steps:
            raise ProtocolError("Engine current_step_id is already completed; use the next persisted occurrence.")
        step_states = engine.get("steps")
        if isinstance(step_states, dict) and isinstance(step_states.get(step), dict):
            step_status = str(step_states[step].get("status", "")).lower()
            if step_status in {"completed", "succeeded", "failed", "cancelled", "canceled"}:
                raise ProtocolError("Engine current step is no longer active; refusing to replay a finished occurrence.")
        if occurrence is None:
            occurrence = step
        if not isinstance(occurrence, str) or not occurrence.strip():
            raise ProtocolError("Engine active occurrence path is malformed; resume from the engine checkpoint.")
        raw_args = {key: value for key, value in arguments.items() if key not in {"root", "workflow_run", "operation_id"} and value not in (None, False, [], {})}
        raw = encoded({"workflow_run": workflow_run, "delivery_run": self.run, "step": step, "occurrence": occurrence, "operation": operation, "arguments": raw_args})
        identifier = f"workflow-{self._workflow_component(workflow_run)}-{self._workflow_component(step)}-{self._workflow_component(occurrence)}-{self._workflow_component(operation)}-{self._workflow_component(self.run)}"
        if len(identifier) > 160:
            identifier = "workflow-" + digest(raw)
        return identifier

    def load(self) -> dict[str, Any]:
        state = read_json(self.path)
        if (state.get("schema_version"), state.get("delivery_run")) != (SCHEMA, self.run):
            raise ProtocolError("Checkpoint schema/run mismatch; recover the original run, do not initialize a replacement.")
        if state.get("lane") not in LANES or state.get("root") != str(self.root):
            raise ProtocolError("Checkpoint lane/worktree mismatch; inspect the original run binding.")
        if state.get("phase") not in PHASES:
            raise ProtocolError("Checkpoint phase is invalid; recover the original owner transition instead of skipping it.")
        if "task_closure_mode" in state and state["task_closure_mode"] not in TASK_CLOSURE_MODES:
            raise ProtocolError("Checkpoint task closure mode must be per-task or batch; recover the original run.")
        if "terminal_status" in state and (
            not isinstance(state["terminal_status"], str) or state["terminal_status"] not in TERMINAL
        ):
            raise ProtocolError("Checkpoint terminal status is invalid; inspect the original Close record.")
        if type(state.get("revision")) is not int or state["revision"] < 0:
            raise ProtocolError("Checkpoint revision is malformed; recover the original state before resuming it.")
        for key in ("bindings", "stages", "pending", "attempts", "approvals"):
            if not isinstance(state.get(key), dict):
                raise ProtocolError(f"Checkpoint is missing {key}; recover it without resetting counters.")
        if "operations" in state and not isinstance(state["operations"], dict):
            raise ProtocolError("Checkpoint operation ledger is malformed; recover it without replaying mutations.")
        if "telemetry" in state:
            self._ensure_telemetry(state)
        self._validate_bindings(state["bindings"])
        self._validate_approvals(state["approvals"])
        self._validate_operations(state.get("operations", {}))
        self._validate_observation(state.get("evidence_observation"), "evidence")
        self._validate_observation(state.get("handoff_observation"), "handoff")
        self._validate_checkpoint_history(state.get("checkpoint_history", []), state)
        for stage, pending in state["pending"].items():
            self._validate_pending(state, stage, pending)
        for stage, result in state["stages"].items():
            if stage not in VERDICTS or not isinstance(result, dict):
                raise ProtocolError("Checkpoint contains an unknown or malformed completed stage.")
            self._validate_result_shape(state, stage, result, stored=True, dynamic=False)
        outgoing = state.get("outgoing_review")
        if outgoing is not None:
            if not isinstance(outgoing, dict) or outgoing.get("scope") != "outgoing-diff":
                raise ProtocolError("Integrated Review history is malformed; recover its original finding states.")
            self._validate_result_shape(state, "review", outgoing, stored=True, dynamic=False)
        for key, budget in state["attempts"].items():
            if not isinstance(key, str) or not isinstance(budget, dict):
                raise ProtocolError("Checkpoint attempt accounting is malformed; do not allocate a replacement budget.")
            if type(budget.get("used")) is not int or budget["used"] < 0:
                raise ProtocolError(f"Attempt counter {key!r} is malformed; recover its original value.")
            pending = budget.get("pending")
            if pending is not None and (type(pending) is not int or pending < 1 or pending > budget["used"]):
                raise ProtocolError(f"Pending attempt {key!r} is malformed; resume or recover the original reservation.")
            if "operation_id" in budget:
                self._operation_id(budget["operation_id"])
        return state

    def _validate_bindings(self, bindings: dict[str, Any]) -> None:
        for key, value in bindings.items():
            if key == "inputs":
                if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                    raise ProtocolError("Checkpoint input bindings are malformed; recover the original explicit inputs.")
                for item in value:
                    self.inside(item)
            elif not isinstance(value, str):
                raise ProtocolError(f"Checkpoint binding {key!r} is malformed; recover the original path.")
            else:
                self.inside(value)

    def _validate_operations(self, operations: dict[str, Any]) -> None:
        for operation_id, entry in operations.items():
            self._operation_id(operation_id)
            if not isinstance(entry, dict) or not isinstance(entry.get("operation"), str):
                raise ProtocolError("Checkpoint operation ledger entry is malformed; do not replay it.")
            if not isinstance(entry.get("request_fingerprint"), str) or not HASH.fullmatch(entry["request_fingerprint"]):
                raise ProtocolError("Checkpoint operation request fingerprint is malformed; recover the original occurrence.")
            if not isinstance(entry.get("result"), dict):
                raise ProtocolError("Checkpoint operation result is malformed; recover the original occurrence.")

    def _validate_approvals(self, approvals: dict[str, Any]) -> None:
        for name, approval in approvals.items():
            if not isinstance(name, str) or not isinstance(approval, dict) or approval.get("choice") not in {"pending", "approve", "reject"}:
                raise ProtocolError("Checkpoint approval receipt is malformed; present the gate inputs again.")
            inputs = approval.get("inputs")
            if not isinstance(inputs, dict) or any(not isinstance(path, str) or not HASH.fullmatch(value) for path, value in inputs.items()):
                raise ProtocolError("Checkpoint approval inputs are malformed; do not reuse the choice.")
            for path in inputs:
                self.inside(path)
            if not isinstance(approval.get("presented_head"), str) or not GIT_OBJECT.fullmatch(approval["presented_head"]):
                raise ProtocolError("Checkpoint approval HEAD is malformed; present the gate inputs again.")
            if "candidate_ids" in approval:
                candidates = approval["candidate_ids"]
                if not isinstance(candidates, list) or not candidates or any(not isinstance(item, str) or not item.strip() for item in candidates) or len(set(candidates)) != len(candidates):
                    raise ProtocolError("Checkpoint candidate approval is malformed; present the native proposal again.")
            if "source" in approval:
                if approval["source"] not in APPROVAL_SOURCES:
                    raise ProtocolError("Checkpoint approval source is unknown; record the actual decision source.")
                quote = approval.get("quote")
                if approval["source"] == "user-reply" and (not isinstance(quote, str) or not quote.strip()):
                    raise ProtocolError("A user-reply approval requires the actual user quote.")
                if quote is not None and not isinstance(quote, str):
                    raise ProtocolError("Checkpoint approval quote is malformed.")
            if "decided_at" in approval and not isinstance(approval["decided_at"], str):
                raise ProtocolError("Checkpoint approval decision time is malformed.")
            if "operation_id" in approval:
                self._operation_id(approval["operation_id"])

    def _validate_pending(self, state: dict[str, Any], stage: str, pending: Any) -> None:
        if stage not in VERDICTS or not isinstance(pending, dict):
            raise ProtocolError("Checkpoint contains an unknown or malformed pending stage.")
        required = ("schema_version", "delivery_run", "lane", "stage", "scope", "ticket", "input_fingerprint", "snapshot")
        if any(key not in pending for key in required):
            raise ProtocolError(f"Pending {stage} input is incomplete; resume the original stage manually.")
        if pending.get("schema_version") != SCHEMA or pending.get("delivery_run") != self.run or pending.get("lane") != state["lane"] or pending.get("stage") != stage:
            raise ProtocolError(f"Pending {stage} identity does not match this run.")
        if not isinstance(pending.get("ticket"), str) or not pending["ticket"] or not isinstance(pending.get("input_fingerprint"), str) or not HASH.fullmatch(pending["input_fingerprint"]):
            raise ProtocolError(f"Pending {stage} ticket is malformed; resume the original stage manually.")
        safe_id(pending["scope"])
        self._validate_snapshot_shape(pending["snapshot"])
        if pending["snapshot"].get("fingerprint") != pending["input_fingerprint"]:
            raise ProtocolError(f"Pending {stage} snapshot fingerprint is inconsistent; recover the original ticket.")
        if stage == "converge" and (not isinstance(pending.get("tasks_before_b64"), str) or not isinstance(pending.get("tasks_before_sha256"), str) or not HASH.fullmatch(pending["tasks_before_sha256"])):
            raise ProtocolError("Convergence input has no valid byte-exact queue snapshot; recover the original ticket.")
        if "operation_id" in pending:
            self._operation_id(pending["operation_id"])
        input_path = self.local / f"input-{stage}.json"
        if not input_path.is_file() or read_json(input_path) != pending:
            raise ProtocolError(f"Pending {stage} input file is missing or differs from checkpoint state; recover the original ticket.")

    def _validate_snapshot_shape(self, snapshot: Any) -> None:
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("head"), str) or not GIT_OBJECT.fullmatch(snapshot["head"]):
            raise ProtocolError("A stored snapshot is malformed; recover the original input identity.")
        if not isinstance(snapshot.get("fingerprint"), str) or not HASH.fullmatch(snapshot["fingerprint"]):
            raise ProtocolError("A stored snapshot fingerprint is malformed; recover the original input identity.")
        for key in ("files", "worktree", "index", "submodules"):
            if not isinstance(snapshot.get(key), (dict, list)):
                raise ProtocolError("A stored snapshot is missing conservative worktree/index identity; recover the original input.")

    def _validate_observation(self, observation: Any, kind: str) -> None:
        if observation is None:
            return
        if not isinstance(observation, dict) or set(observation) != {"kind", "path", "sha256", "head", "input_fingerprint"}:
            raise ProtocolError(f"Stored {kind} observation is malformed; rerun the native owner before continuing.")
        if observation.get("kind") != kind or not isinstance(observation.get("path"), str) or not HASH.fullmatch(observation.get("sha256", "")) or not GIT_OBJECT.fullmatch(observation.get("head", "")) or not HASH.fullmatch(observation.get("input_fingerprint", "")):
            raise ProtocolError(f"Stored {kind} observation identity is malformed; rerun the native owner before continuing.")
        self.inside(observation["path"])

    def _validate_checkpoint_association(self, association: Any, state: dict[str, Any]) -> None:
        required = {"checkpoint_ticket", "analyze_ticket", "analyze_output_fingerprint", "prior_head", "new_head", "approved_paths", "report", "native_receipt"}
        if not isinstance(association, dict) or set(association) != required:
            raise ProtocolError("Planning checkpoint Analyze association is malformed; recover the native checkpoint.")
        if any(not isinstance(association.get(key), str) or not association[key] for key in ("checkpoint_ticket", "analyze_ticket")):
            raise ProtocolError("Planning checkpoint Analyze association tickets are malformed.")
        if not HASH.fullmatch(association["analyze_output_fingerprint"]) or not GIT_OBJECT.fullmatch(association["prior_head"]) or not GIT_OBJECT.fullmatch(association["new_head"]):
            raise ProtocolError("Planning checkpoint Analyze association fingerprints/HEADs are malformed.")
        approved = association["approved_paths"]
        if not isinstance(approved, list) or not approved or any(not isinstance(item, str) or self.relative(self.inside(item)) != item for item in approved) or len(set(approved)) != len(approved):
            raise ProtocolError("Planning checkpoint Analyze association needs exact normalized approved paths.")
        self.reference(association["report"])
        self.reference(association["native_receipt"])

    def _validate_checkpoint_history(self, history: Any, state: dict[str, Any]) -> None:
        if not isinstance(history, list):
            raise ProtocolError("Planning checkpoint history is malformed; recover the original planning chain.")
        for association in history:
            self._validate_checkpoint_association(association, state)

    def _component(self, name: str) -> Any:
        path = Path(__file__).with_name(f"delivery_{name}.py")
        spec = importlib.util.spec_from_file_location(f"delivery_{name}", path)
        if spec is None or spec.loader is None:
            raise ProtocolError(f"Installed Delivery {name} helper is missing; refresh the Delivery installation.")
        module = importlib.util.module_from_spec(spec)
        # Loading an installed companion must not create __pycache__ inside a
        # consumer project and dirty an otherwise read-only status/checkpoint.
        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
        return module

    def task_start(self, task: str, branch: str, inputs: list[str]) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).start(task, branch, inputs)

    def task_implement(self, task: str, commit: str) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).implement(task, commit)

    def task_gate(self, task: str, file: str | None = None) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).gate(task, file)

    def task_record(self, task: str, commit: str) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).record(task, commit)

    def audit_task_closure(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).audit(state)

    def audit_task_implementation(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).audit_implementation(state)

    def batch_gate(self, operation_id: str | None = None) -> dict[str, Any]:
        return self._component("tasks").TaskClosure(self, ProtocolError).batch_gate(operation_id)

    def close_record(
        self,
        outcome: str,
        verified: bool,
        pr: str | None,
        file: str | None,
        adr_sync: str = "not-applicable",
        adr_refs: list[str] | None = None,
    ) -> dict[str, Any]:
        # The Close companion validates everything and writes Evidence first;
        # only after that succeeds may the coordinator refresh its hash-bound
        # observation. A failed validation therefore cannot advance state.
        try:
            result = self._component("outcome").close_record(
                self, outcome, verified, pr, file, adr_sync, adr_refs
            )
        except ValueError as exc:
            raise ProtocolError(str(exc)) from exc
        state = self.load()
        state["evidence_observation"] = self._observe_evidence(state)
        state["terminal_status"] = result["status"]
        self.save(state)
        return result


    def _operational_record(self, name: str) -> bool:
        """Declared coordinator records never block execution entry."""
        run_prefix = f".specify/delivery/{self.run}/"
        if name.startswith(run_prefix):
            relative = name[len(run_prefix):]
            if relative.split("/", 1)[0] in {"runtime", "reviews", "receipts", "checks"}:
                return True
            if relative in {
                "task-verdicts.yml", "slice-verdicts.yml", "evidence.md",
            } or re.fullmatch(r"pull-request(?:-[A-Za-z0-9._-]+)?\.md", relative):
                return True
        return name.startswith(".specify/workflows/runs/")

    def execution_dirty_paths(self) -> list[str]:
        entries = self.git("status", "--porcelain=v1", "-z", "--untracked-files=all").split(b"\0")
        dirty: list[str] = []
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if not entry:
                continue
            if len(entry) < 4 or entry[2:3] != b" ":
                raise ProtocolError("Malformed Git status entry; recover the index before execution.")
            names = [os.fsdecode(entry[3:]).replace("\\", "/")]
            if b"R" in entry[:2] or b"C" in entry[:2]:
                if index >= len(entries) or not entries[index]:
                    raise ProtocolError("Git rename/copy status has no original path.")
                names.append(os.fsdecode(entries[index]).replace("\\", "/"))
                index += 1
            for name in names:
                if name and not self._operational_record(name) and name not in dirty:
                    dirty.append(name)
        return dirty

    @contextmanager
    def _exclusive_lock(self, path: Path, busy: str):
        lock_path = self.inside(path)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        # Keep the lock file in place. The operating system releases the lock
        # on close or process exit, including after an interrupted writer.
        with lock_path.open("a+b") as stream:
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN):
                    raise
                raise ProtocolError(busy) from exc
            yield

    def save(self, state: dict[str, Any]) -> None:
        self.inside(self.path)
        telemetry = self._ensure_telemetry(state)
        telemetry["updated_at"] = datetime.now(timezone.utc).isoformat()
        with self._exclusive_lock(self.local / "state.lock", "Another process is updating this Delivery run; inspect status and retry the original action."):
            revision = state["revision"]
            persisted = read_json(self.path).get("revision") if self.path.exists() else 0
            if persisted != revision:
                raise ProtocolError("Another process changed this Delivery run; inspect status and retry the original action.")
            atomic_json(self.path, {**state, "revision": revision + 1})
            state["revision"] = revision + 1

    def _new_telemetry(self, *, created_at: str | None = None) -> dict[str, Any]:
        timestamp = created_at or datetime.now(timezone.utc).isoformat()
        return {
            "schema_version": TELEMETRY_SCHEMA,
            "created_at": timestamp,
            "updated_at": timestamp,
            "stage_runs": {},
            "human_interventions": {"approvals": 0, "rejections": 0},
            "repair": {"reserved": 0, "completed": 0, "resolved": 0},
        }

    def _ensure_telemetry(self, state: dict[str, Any]) -> dict[str, Any]:
        telemetry = state.get("telemetry")
        if telemetry is None:
            telemetry = self._new_telemetry(created_at=None)
            telemetry["created_at"] = None
            telemetry["updated_at"] = None
            state["telemetry"] = telemetry
            return telemetry
        if not isinstance(telemetry, dict) or telemetry.get("schema_version") != TELEMETRY_SCHEMA:
            raise ProtocolError("Checkpoint telemetry is malformed; recover the original run before continuing.")
        stage_runs = telemetry.get("stage_runs")
        interventions = telemetry.get("human_interventions")
        repair = telemetry.get("repair")
        if (
            not isinstance(stage_runs, dict)
            or not isinstance(interventions, dict)
            or not isinstance(repair, dict)
            or type(interventions.get("approvals")) is not int
            or type(interventions.get("rejections")) is not int
            or any(type(repair.get(key)) is not int for key in ("reserved", "completed", "resolved"))
        ):
            raise ProtocolError("Checkpoint telemetry counters are malformed; recover the original run before continuing.")
        return telemetry

    def _telemetry_begin(self, state: dict[str, Any], stage: str) -> None:
        telemetry = self._ensure_telemetry(state)
        entry = telemetry["stage_runs"].setdefault(
            stage,
            {
                "started": 0,
                "completed": 0,
                "retries": 0,
                "last_started_at": None,
                "last_completed_at": None,
                "elapsed_seconds": 0.0,
            },
        )
        if type(entry.get("started")) is not int or type(entry.get("completed")) is not int:
            raise ProtocolError(f"Telemetry for stage {stage} is malformed; recover the original run.")
        if entry["started"] > 0:
            entry["retries"] += 1
        entry["started"] += 1
        entry["last_started_at"] = datetime.now(timezone.utc).isoformat()

    def _telemetry_complete(self, state: dict[str, Any], stage: str) -> None:
        telemetry = self._ensure_telemetry(state)
        entry = telemetry["stage_runs"].get(stage)
        if not isinstance(entry, dict) or not isinstance(entry.get("last_started_at"), str):
            return
        completed_at = datetime.now(timezone.utc)
        entry["completed"] = int(entry.get("completed", 0)) + 1
        entry["last_completed_at"] = completed_at.isoformat()
        try:
            started_at = datetime.fromisoformat(entry["last_started_at"])
            elapsed = max(0.0, (completed_at - started_at).total_seconds())
        except (TypeError, ValueError):
            elapsed = 0.0
        entry["elapsed_seconds"] = round(float(entry.get("elapsed_seconds", 0.0)) + elapsed, 6)

    def limits(self) -> dict[str, int]:
        path = self.inside(".specify/extensions/delivery/delivery-config.yml")
        if not path.is_file():
            return {"review": 3, "convergence": 3}
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read delivery configuration; fix it before continuing: {exc}") from exc
        output: dict[str, int] = {}
        for kind, field in (("review", "max_review_fix_rounds"), ("convergence", "max_convergence_rounds")):
            values: list[str] = []
            for raw_line in text.splitlines():
                line = raw_line.split("#", 1)[0].rstrip()
                if not line.strip():
                    continue
                match = re.match(rf"^\s*{re.escape(field)}\s*:\s*(.*?)\s*$", line)
                if match:
                    values.append(match[1])
                    continue
                # A relevant key in a flow mapping, list item, quoted key, or
                # other unsupported YAML representation must not disappear into
                # the default budget.
                if re.search(rf"(?:^|[-{{,\[\"'])\s*{re.escape(field)}\s*:", line):
                    raise ProtocolError(
                        f"{field} must use an indented block scalar such as '{field}: 2'; flow/quoted YAML is unsupported."
                    )
            if len(values) > 1:
                raise ProtocolError(f"Duplicate {field}; use one integer from 1 through 3.")
            value = values[0] if values else "3"
            if not re.fullmatch(r"[1-3]", value):
                raise ProtocolError(f"{field} must be an unquoted integer scalar from 1 through 3; fix the project configuration.")
            output[kind] = int(value)
        return output

    def task_closure_mode(self) -> str:
        """Read the configured Feature closure mode; legacy missing keys stay per-task."""

        path = self.inside(".specify/extensions/delivery/delivery-config.yml")
        if path.is_symlink():
            raise ProtocolError("Delivery configuration must be a regular file before applying task_closure_mode.")
        if not path.is_file():
            return "per-task"
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read delivery configuration; fix it before continuing: {exc}") from exc
        values: list[str] = []
        for raw_line in lines:
            line = raw_line.split("#", 1)[0].rstrip()
            if not line.strip():
                continue
            match = re.match(r"^task_closure_mode\s*:\s*(.*?)\s*$", line)
            if match:
                values.append(match[1])
                continue
            if re.search(r"(?:^|[-{,\[\"'])\s*task_closure_mode\s*:", line):
                raise ProtocolError(
                    "task_closure_mode must use a top-level unquoted block scalar: batch or per-task."
                )
        if not values:
            return "per-task"
        if len(values) > 1:
            raise ProtocolError("Duplicate task_closure_mode; select one mode for the run.")
        value = values[0]
        if value not in TASK_CLOSURE_MODES:
            raise ProtocolError(
                "task_closure_mode must be an unquoted scalar: batch or per-task."
            )
        return value

    def closure_mode(self, state: dict[str, Any]) -> str:
        mode = state.get("task_closure_mode", "per-task")
        if mode not in TASK_CLOSURE_MODES:
            raise ProtocolError("Task closure mode must be per-task or batch; recover the original run.")
        return mode

    def requirement_test_gate(self) -> dict[str, Any]:
        """Read the project-configured Feature requirement/test gate.

        The parser intentionally accepts only the small block-shaped contract
        shipped in ``config-template.yml``. A malformed gate must stop the
        current run instead of silently falling back to the default.
        """

        defaults = {
            "mode": DEFAULT_REQUIREMENT_TEST_GATE["mode"],
            "id_prefixes": tuple(DEFAULT_REQUIREMENT_TEST_GATE["id_prefixes"]),
            "allow_not_applicable": DEFAULT_REQUIREMENT_TEST_GATE["allow_not_applicable"],
        }
        path = self.inside(".specify/extensions/delivery/delivery-config.yml")
        if path.is_symlink():
            raise ProtocolError("Delivery configuration must be a regular file before applying requirement_test_gate.")
        if not path.is_file():
            return defaults
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read delivery configuration; fix it before continuing: {exc}") from exc

        starts = [
            index
            for index, raw_line in enumerate(lines)
            if re.match(r"^requirement_test_gate\s*:", raw_line.split("#", 1)[0].rstrip())
        ]
        if not starts:
            return defaults
        if len(starts) > 1:
            raise ProtocolError("Duplicate requirement_test_gate; keep one project requirement/test gate block.")
        start = starts[0]
        header = lines[start].split("#", 1)[0].rstrip()
        match = re.match(r"^requirement_test_gate\s*:\s*(.*?)\s*$", header)
        if not match or match[1]:
            raise ProtocolError(
                "requirement_test_gate must use an indented block with mode, id_prefixes, and allow_not_applicable."
            )

        values: dict[str, str] = {}
        for raw_line in lines[start + 1:]:
            line = raw_line.split("#", 1)[0].rstrip()
            if not line.strip():
                continue
            if not line[:1].isspace():
                break
            child = re.match(r"^\s{2,}([A-Za-z][A-Za-z0-9_-]*)\s*:\s*(.*?)\s*$", line)
            if not child:
                raise ProtocolError(
                    "requirement_test_gate fields must use indented scalar or inline-list values."
                )
            key, value = child[1], child[2]
            if key in values:
                raise ProtocolError(f"Duplicate requirement_test_gate field {key}.")
            values[key] = value

        unknown = set(values) - {"mode", "id_prefixes", "allow_not_applicable"}
        if unknown:
            raise ProtocolError(
                "requirement_test_gate contains unsupported fields: " + ", ".join(sorted(unknown))
            )

        mode = values.get("mode", defaults["mode"]).strip("\"'")
        if mode not in {"required", "off"}:
            raise ProtocolError("requirement_test_gate.mode must be `required` or `off`.")

        raw_prefixes = values.get("id_prefixes")
        if raw_prefixes is None:
            prefixes = list(defaults["id_prefixes"])
        else:
            if not (raw_prefixes.startswith("[") and raw_prefixes.endswith("]")):
                raise ProtocolError(
                    "requirement_test_gate.id_prefixes must be an inline list."
                )
            prefixes = _yaml_list_value(raw_prefixes)
        if not prefixes or any(
            not isinstance(prefix, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,15}", prefix.strip("\"'"))
            for prefix in prefixes
        ):
            raise ProtocolError(
                "requirement_test_gate.id_prefixes must be a nonempty inline list of simple identifiers."
            )
        normalized_prefixes = tuple(
            prefix.strip("\"'").upper() for prefix in prefixes
        )
        if len(normalized_prefixes) != len(set(normalized_prefixes)):
            raise ProtocolError("requirement_test_gate.id_prefixes must not contain duplicates.")

        allow_raw = values.get("allow_not_applicable")
        if allow_raw is None:
            allow_not_applicable = defaults["allow_not_applicable"]
        else:
            allow_raw = allow_raw.strip("\"'").lower()
            if allow_raw not in {"true", "false"}:
                raise ProtocolError(
                    "requirement_test_gate.allow_not_applicable must be true or false."
                )
            allow_not_applicable = allow_raw == "true"

        return {
            "mode": mode,
            "id_prefixes": normalized_prefixes,
            "allow_not_applicable": allow_not_applicable,
        }

    def _append_local_excludes(self) -> None:
        """Keep coordinator state local in this worktree."""

        exclude_raw = self.git("rev-parse", "--git-path", "info/exclude").decode().strip()
        exclude = Path(exclude_raw)
        if not exclude.is_absolute():
            exclude = self.root / exclude
        exclude.parent.mkdir(parents=True, exist_ok=True)
        rules = (f"/.specify/delivery/{self.run}/runtime/", "/.specify/workflows/runs/")
        previous = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        missing = [rule for rule in rules if rule not in previous.splitlines()]
        if missing:
            with exclude.open("a", encoding="utf-8") as stream:
                stream.write(("\n" if previous and not previous.endswith("\n") else "") + "\n".join(missing) + "\n")

    def _workflow_transfer_dirs(self) -> list[Path]:
        """Return Workflow run directories whose inputs belong to this Delivery run."""

        root = self.root / ".specify/workflows/runs"
        if not root.is_dir() or root.is_symlink():
            return []
        selected: list[Path] = []
        for directory in sorted(root.iterdir()):
            if not directory.is_dir() or directory.is_symlink():
                continue
            state_path = directory / "state.json"
            if not state_path.is_file() or state_path.is_symlink():
                continue
            try:
                workflow = read_json(state_path)
            except ProtocolError:
                continue
            inputs = workflow.get("inputs")
            if not isinstance(inputs, dict):
                continue
            delivery = inputs.get("delivery_run")
            if isinstance(delivery, dict):
                delivery = delivery.get("value")
            if delivery == self.run:
                selected.append(directory)
        return selected

    @staticmethod
    def _directory_tree_equal(source: Path, destination: Path) -> bool:
        """Compare two regular directory trees without following symlinks."""

        if source.is_symlink() or not source.is_dir() or destination.is_symlink() or not destination.is_dir():
            return False

        def inventory(base: Path) -> tuple[set[str], dict[str, bytes]]:
            directories: set[str] = set()
            files: dict[str, bytes] = {}
            for path in base.rglob("*"):
                relative = path.relative_to(base).as_posix()
                if path.is_symlink():
                    raise ProtocolError(f"Transfer directory contains a symlink: {path}")
                if path.is_dir():
                    directories.add(relative)
                elif path.is_file():
                    files[relative] = path.read_bytes()
                else:
                    raise ProtocolError(f"Transfer directory contains a non-regular entry: {path}")
            return directories, files

        source_directories, source_files = inventory(source)
        destination_directories, destination_files = inventory(destination)
        return (
            source_directories == destination_directories
            and set(source_files) == set(destination_files)
            and all(source_files[path] == destination_files[path] for path in source_files)
        )

    @staticmethod
    def _archive_files(base: Path, prefix: str) -> list[tuple[str, Path]]:
        if not base.exists():
            return []
        if base.is_symlink() or not base.is_dir():
            raise ProtocolError(f"Transfer source {base} must be a regular directory.")
        entries: list[tuple[str, Path]] = []
        for path in sorted(base.rglob("*")):
            if path.is_symlink():
                raise ProtocolError(f"Transfer source contains a symlink: {path}")
            if path.is_file():
                relative = path.relative_to(base).as_posix()
                member = archive_member(f"{prefix}/{relative}")
                entries.append((member, path))
        return entries

    def export_run(self, file: str) -> dict[str, Any]:
        """Export a run packet for transfer to another worktree.

        The archive carries only the run workspace, coordinator state, and
        Workflow engine ledgers bound to this Delivery run. Product files are
        represented by the exact source snapshot and must already exist at the
        destination worktree.
        """

        state = self.load()
        output = Path(file).expanduser().resolve()
        if output == self.directory or output.is_relative_to(self.directory):
            raise ProtocolError("Transfer archive must be outside the canonical run directory.")
        output.parent.mkdir(parents=True, exist_ok=True)
        source_snapshot = self.snapshot(state)
        workflow_dirs = self._workflow_transfer_dirs()
        entries = self._archive_files(self.directory, "run")
        for directory in workflow_dirs:
            entries.extend(self._archive_files(directory, f"workflows/{directory.name}"))
        if not entries:
            raise ProtocolError("The Delivery run has no transferable checkpoint files.")
        manifest = {
            "schema_version": TRANSFER_SCHEMA,
            "kind": "delivery-run-transfer",
            "delivery_run": self.run,
            "lane": state["lane"],
            "source_root": str(self.root),
            "source_head": source_snapshot["head"],
            "source_branch": self.git("branch", "--show-current").decode().strip(),
            "source_snapshot": source_snapshot,
            "workflow_runs": [directory.name for directory in workflow_dirs],
            "files": [
                {
                    "member": member,
                    "sha256": digest(path.read_bytes()),
                    "size": path.stat().st_size,
                }
                for member, path in entries
            ],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=output.parent,
                prefix=f".{output.name}.",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
            with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
                for member, path in entries:
                    archive.write(path, member)
            os.replace(temporary, output)
            temporary = None
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return {
            "delivery_run": self.run,
            "archive": str(output),
            "sha256": digest(output.read_bytes()),
            "source_head": source_snapshot["head"],
            "workflow_runs": manifest["workflow_runs"],
            "file_count": len(entries),
        }

    def _import_archive_entries(self, archive_path: Path, staging: Path) -> dict[str, Any]:
        try:
            with zipfile.ZipFile(archive_path) as archive:
                names = [archive_member(name) for name in archive.namelist() if not name.endswith("/")]
                if "manifest.json" not in names:
                    raise ProtocolError("Transfer archive is missing manifest.json.")
                if len(names) != len(set(names)):
                    raise ProtocolError("Transfer archive contains duplicate members.")
                manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
                if not isinstance(manifest, dict):
                    raise ProtocolError("Transfer manifest must contain an object.")
                if manifest.get("schema_version") != TRANSFER_SCHEMA or manifest.get("kind") != "delivery-run-transfer":
                    raise ProtocolError("Unsupported Delivery transfer manifest.")
                declared = manifest.get("files")
                if not isinstance(declared, list) or not declared:
                    raise ProtocolError("Transfer manifest must declare every regular file.")
                declared_by_member: dict[str, dict[str, Any]] = {}
                for item in declared:
                    if not isinstance(item, dict) or not isinstance(item.get("member"), str):
                        raise ProtocolError("Transfer file declarations are malformed.")
                    member = archive_member(item["member"])
                    if member == "manifest.json" or member in declared_by_member:
                        raise ProtocolError("Transfer file declarations contain a duplicate or reserved member.")
                    if not HASH.fullmatch(str(item.get("sha256", ""))) or type(item.get("size")) is not int or item["size"] < 0:
                        raise ProtocolError("Transfer file declaration has an invalid digest or size.")
                    declared_by_member[member] = item
                actual = set(names) - {"manifest.json"}
                if actual != set(declared_by_member):
                    raise ProtocolError("Transfer archive members do not match the manifest file list.")
                for member in sorted(actual):
                    data = archive.read(member)
                    item = declared_by_member[member]
                    if len(data) != item["size"] or digest(data) != item["sha256"]:
                        raise ProtocolError(f"Transfer file digest mismatch: {member}")
                    destination = staging / member
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(data)
                return manifest
        except zipfile.BadZipFile as exc:
            raise ProtocolError(f"Transfer archive is not a valid ZIP: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProtocolError(f"Transfer manifest is not valid UTF-8 JSON: {exc}") from exc

    def import_run(self, file: str) -> dict[str, Any]:
        """Import a previously exported run after exact worktree validation."""

        archive_path = Path(file).expanduser().resolve()
        if not archive_path.is_file() or archive_path.is_symlink():
            raise ProtocolError("Transfer archive must be an existing regular file.")
        if self.path.exists() or self.directory.is_symlink() or self.directory.exists():
            raise ProtocolError("The destination already contains this Delivery run; inspect it instead of overwriting state.")
        with tempfile.TemporaryDirectory(prefix=f".delivery-import-{self.run}-", dir=self.root.parent) as temporary:
            staging = Path(temporary)
            manifest = self._import_archive_entries(archive_path, staging)
            if manifest.get("delivery_run") != self.run or manifest.get("lane") not in LANES:
                raise ProtocolError("Transfer run/lane does not match the destination request.")
            if not isinstance(manifest.get("source_head"), str) or not GIT_OBJECT.fullmatch(manifest["source_head"]):
                raise ProtocolError("Transfer source_head is malformed.")
            source_snapshot = manifest.get("source_snapshot")
            if not isinstance(source_snapshot, dict) or not HASH.fullmatch(source_snapshot.get("fingerprint", "")):
                raise ProtocolError("Transfer source snapshot is missing or malformed.")
            current_head = self.git("rev-parse", "HEAD").decode().strip()
            if current_head != manifest["source_head"]:
                raise ProtocolError(
                    "Destination HEAD does not match the exported run. Checkout the exact source commit before importing."
                )
            state_path = staging / "run" / "runtime" / "state.json"
            state = read_json(state_path)
            if state.get("schema_version") != SCHEMA or state.get("delivery_run") != self.run or state.get("lane") != manifest["lane"]:
                raise ProtocolError("Transfer checkpoint identity is malformed or does not match the manifest.")
            state["root"] = str(self.root)
            state["migration"] = {
                "source_root": manifest.get("source_root"),
                "source_head": manifest["source_head"],
                "source_snapshot_fingerprint": source_snapshot["fingerprint"],
                "imported_at": datetime.now(timezone.utc).isoformat(),
                "archive_sha256": digest(archive_path.read_bytes()),
            }
            atomic_json(state_path, state)
            run_staging = staging / "run"
            run_staging.parent.mkdir(parents=True, exist_ok=True)
            workflow_promotions: list[tuple[Path, Path]] = []
            workflow_staging = staging / "workflows"
            if workflow_staging.is_dir():
                destination_root = self.root / ".specify/workflows/runs"
                if destination_root.exists() and destination_root.is_symlink():
                    raise ProtocolError("Destination Workflow ledger root must not be a symlink.")
                for directory in sorted(workflow_staging.iterdir()):
                    if not directory.is_dir() or directory.is_symlink():
                        raise ProtocolError("Transfer Workflow ledger contains an invalid directory.")
                    destination = destination_root / directory.name
                    if destination.exists() or destination.is_symlink():
                        if not self._directory_tree_equal(directory, destination):
                            raise ProtocolError(f"Destination Workflow ledger conflicts with {destination}.")
                    else:
                        workflow_promotions.append((directory, destination))

            promoted: list[tuple[Path, Path]] = []
            try:
                # Promote complete directory trees only. Workflow ledgers move
                # first so a retry after a process interruption can reuse a
                # complete ledger before the Run directory is moved.
                for source, destination in workflow_promotions:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(source, destination)
                    promoted.append((source, destination))
                self.directory.parent.mkdir(parents=True, exist_ok=True)
                os.replace(run_staging, self.directory)
                promoted.append((run_staging, self.directory))
                imported_state = self.load()
                imported_snapshot = self.snapshot(imported_state)
                if imported_snapshot["fingerprint"] != source_snapshot["fingerprint"]:
                    differing = sorted(
                        key for key in set(source_snapshot.get("files", {})) | set(imported_snapshot.get("files", {}))
                        if source_snapshot.get("files", {}).get(key) != imported_snapshot.get("files", {}).get(key)
                    )
                    raise ProtocolError(
                        "Destination worktree does not reproduce the exported snapshot "
                        f"(source={source_snapshot['fingerprint']}, target={imported_snapshot['fingerprint']}, "
                        f"different_paths={', '.join(differing[:20])}). Transfer product files or checkout the exact reviewed state before retrying."
                    )
                self._append_local_excludes()
            except Exception:
                for source, destination in reversed(promoted):
                    if destination.exists() or destination.is_symlink():
                        source.parent.mkdir(parents=True, exist_ok=True)
                        os.replace(destination, source)
                raise
        return {
            "delivery_run": self.run,
            "lane": manifest["lane"],
            "source_head": manifest["source_head"],
            "snapshot_fingerprint": manifest["source_snapshot"]["fingerprint"],
            "migration": True,
            "workflow_runs": manifest.get("workflow_runs", []),
        }

    def init(self, lane: str, bug_slug: str | None = None, operation_id: str | None = None) -> dict[str, Any]:
        if lane not in LANES:
            raise ProtocolError("Select feature, bugfix, or lightweight.")
        if lane == "bugfix":
            if not isinstance(bug_slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", bug_slug):
                raise ProtocolError("Bugfix runs require an explicit lowercase kebab-case bug-slug.")
        elif bug_slug is not None:
            raise ProtocolError("bug-slug is valid only for the Bugfix lane.")
        request = self._operation_request("init", {"lane": lane, "bug_slug": bug_slug})
        if self.path.exists():
            state = self.load()
            replay = self._operation_replay(state, operation_id, "init", request)
            if replay is not None:
                return replay
            if state["lane"] != lane or state.get("bug_slug") != bug_slug:
                raise ProtocolError("Run identity already exists with another lane/bug mapping; resume the original run.")
            self.limits()
            self.closure_mode(state)
            self._operation_store(state, operation_id, "init", request, state)
            if operation_id is not None:
                self.save(state)
            return state
        # An interrupted first state write may leave only the empty lock scaffold.
        lock_scaffold = {self.local, self.local / "state.lock"}
        if self.directory.exists() and any(path not in lock_scaffold for path in self.directory.rglob("*")):
            raise ProtocolError("Legacy or interrupted artifacts already exist without this checkpoint. Use status and recover their identity/counters; do not reset them with init.")
        head = self.git("rev-parse", "HEAD").decode().strip()
        if bug_slug is not None:
            safe_id(bug_slug)
        state = {
            "schema_version": SCHEMA, "delivery_run": self.run, "lane": lane,
            "root": str(self.root), "bug_slug": bug_slug, "phase": "intake",
            "task_closure_mode": self.task_closure_mode() if lane == "feature" else "per-task",
            "started_head": head, "revision": 0, "bindings": {}, "stages": {},
            "pending": {}, "attempts": {}, "approvals": {}, "operations": {},
            "telemetry": self._new_telemetry(),
            "evidence_observation": None, "handoff_observation": None,
            "checkpoint_history": [],
        }
        self.limits()
        # Only operational bookkeeping is local; planning/evidence policy is untouched.
        self._append_local_excludes()
        self._operation_store(state, operation_id, "init", request, state)
        self.save(state)
        return state

    def bind_from_packet(self, packet: str, operation_id: str | None = None, inputs: list[str] | None = None) -> dict[str, Any]:
        state = self.load()
        inputs = list(inputs or [])
        request = self._operation_request("bind-from-packet", {"packet": packet, "inputs": inputs})
        replay = self._operation_replay(state, operation_id, "bind-from-packet", request)
        if replay is not None:
            return replay
        path = self.inside(packet)
        if not path.is_file() or not path.is_relative_to(self.directory):
            raise ProtocolError("Bind the Feature from this run's persisted packet; the packet path must be canonical and existing.")
        matches: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^\s*(?:[-*]\s*)?(?:FEATURE_DIR|FEATURE_PATH|feature_dir|feature_path)\s*:\s*(.*?)\s*$", line)
            if match:
                value = match[1].strip().strip("`").strip()
                if value:
                    matches.append(value)
        if len(set(matches)) != 1:
            raise ProtocolError("The packet must contain exactly one explicit FEATURE_DIR:/FEATURE_PATH: emitted by Core Specify.")
        bindings = self._bind_impl(state, matches[0], None, inputs)
        self._operation_store(state, operation_id, "bind-from-packet", request, bindings)
        self.save(state)
        return bindings

    def _bind_impl(self, state: dict[str, Any], feature_dir: str | None, assessment: str | None, inputs: list[str]) -> dict[str, Any]:
        updates: dict[str, Any] = {}
        directory: Path | None = None
        if feature_dir:
            if state["lane"] != "feature":
                raise ProtocolError("Only Feature binds Spec/Plan/Tasks; do not create Feature artifacts for another lane.")
            directory = self.inside(feature_dir)
            updates.update({name: self.relative(directory / f"{name}.md") for name in ("spec", "plan", "tasks")})
            # Clarify may touch only this governed checklist, when Core has
            # actually emitted it. Persist the expected path even before the
            # optional file exists so packet/direct binding behaves identically.
            updates["clarification_checklist"] = self.relative(directory / "checklists" / "requirements.md")
        if assessment:
            if state["lane"] != "bugfix":
                raise ProtocolError("Assessment binding requires the Bugfix lane.")
            path = self.inside(assessment)
            if state.get("bug_slug") and path != self.root / f".specify/bugs/{state['bug_slug']}/assessment.md":
                raise ProtocolError("Assessment does not match the explicit Bug slug.")
            updates["assessment"] = self.relative(path)
        for name, value in updates.items():
            if name in state["bindings"] and state["bindings"][name] != value:
                raise ProtocolError(f"Cannot relocate this run's {name}; recover the original mapping.")
            state["bindings"][name] = value
        bound = state["bindings"].setdefault("inputs", [])
        for value in inputs:
            relative = self.relative(self.inside(value))
            if relative not in bound:
                bound.append(relative)
            if directory is not None and relative == self.relative(directory / "checklists" / "requirements.md"):
                state["bindings"]["clarification_checklist"] = relative
        return state["bindings"]

    def bind(self, feature_dir: str | None, assessment: str | None, inputs: list[str], operation_id: str | None = None) -> dict[str, Any]:
        state = self.load()
        request = self._operation_request("bind", {"feature_dir": feature_dir, "assessment": assessment, "inputs": list(inputs)})
        replay = self._operation_replay(state, operation_id, "bind", request)
        if replay is not None:
            return replay
        bindings = self._bind_impl(state, feature_dir, assessment, inputs)
        self._operation_store(state, operation_id, "bind", request, bindings)
        self.save(state)
        return bindings

    def _index_entries(self, repository: Path, prefix: str = "") -> list[dict[str, Any]]:
        raw = self.git_at(repository, "ls-files", "--stage", "-z")
        entries: list[dict[str, Any]] = []
        for record in raw.split(b"\0"):
            if not record:
                continue
            try:
                metadata, raw_path = record.split(b"\t", 1)
                mode, object_id, stage = metadata.decode("ascii").split()
                relative = os.fsdecode(raw_path).replace("\\", "/")
            except (UnicodeDecodeError, ValueError) as exc:
                raise ProtocolError("Git index contains an unreadable staged entry; resolve the index before continuing.") from exc
            if not re.fullmatch(r"[0-9]{6}", mode) or not re.fullmatch(r"[0-3]", stage) or not GIT_OBJECT.fullmatch(object_id):
                raise ProtocolError("Git index contains a malformed mode/object/stage entry; resolve it before continuing.")
            entries.append({"path": prefix + relative, "mode": mode, "object": object_id.lower(), "stage": int(stage)})
        return sorted(entries, key=lambda item: (item["path"], item["stage"], item["mode"], item["object"]))

    def _repository_names(self, repository: Path) -> set[str]:
        names: set[str] = set()
        for arguments in (("--cached",), ("--others", "--exclude-standard")):
            raw = self.git_at(repository, "ls-files", "-z", *arguments)
            names.update(os.fsdecode(value).replace("\\", "/") for value in raw.split(b"\0") if value)
        return names

    def _snapshot_bytes(self, name: str, path: Path) -> bytes:
        raw = path.read_bytes()
        if name != f".specify/delivery/{self.run}/slices.md":
            return raw
        try:
            lines = raw.decode("utf-8").splitlines(keepends=True)
        except UnicodeDecodeError:
            return raw
        approval_line = re.compile(
            r"^\s*(?:[-*]\s*)?(?:SLICE_APPROVAL|Choice / accepted risks|Choice|Approved by|Approved mode / snapshot|Approved mode|Approved at)\s*:",
            re.IGNORECASE,
        )
        return "".join(line for line in lines if not approval_line.match(line)).encode("utf-8")

    def _worktree_entry(self, path: Path) -> dict[str, Any]:
        try:
            info = path.lstat()
        except FileNotFoundError:
            return {"kind": "missing"}
        mode = stat.S_IMODE(info.st_mode)
        if stat.S_ISLNK(info.st_mode):
            target = os.fsdecode(os.readlink(path))
            return {"kind": "symlink", "mode": mode, "target": target}
        if stat.S_ISREG(info.st_mode):
            content = path.read_bytes()
            return {"kind": "file", "mode": mode, "sha256": digest(content)}
        if stat.S_ISDIR(info.st_mode):
            return {"kind": "directory", "mode": mode}
        return {"kind": "special", "mode": mode, "sha256": digest(path.read_bytes())}

    def _directory_manifest(self, path: Path) -> list[dict[str, Any]]:
        """Return conservative bytes/modes for a directory without following .git."""
        if not path.exists() or not path.is_dir():
            return [{"path": ".", **self._worktree_entry(path)}]
        entries: list[dict[str, Any]] = []
        for root, directories, files in os.walk(path, topdown=True, followlinks=False):
            directories.sort()
            files.sort()
            kept: list[str] = []
            for name in directories:
                child = Path(root) / name
                relative = child.relative_to(path).as_posix()
                if name == ".git":
                    continue
                item = self._worktree_entry(child)
                entries.append({"path": relative, **item})
                if item.get("kind") == "directory":
                    kept.append(name)
            directories[:] = kept
            for name in files:
                child = Path(root) / name
                if name == ".git":
                    continue
                relative = child.relative_to(path).as_posix()
                entries.append({"path": relative, **self._worktree_entry(child)})
        return sorted(entries, key=lambda item: item["path"])

    def _submodule_snapshot(self, path: Path, depth: int = 0) -> dict[str, Any]:
        if depth > 8:
            raise ProtocolError("Nested submodule depth exceeds the conservative snapshot limit.")
        try:
            head = self.git_at(path, "rev-parse", "HEAD").decode("ascii", errors="strict").strip()
            if not GIT_OBJECT.fullmatch(head):
                raise ProtocolError("Submodule HEAD is malformed; restore the submodule before continuing.")
            index = self._index_entries(path)
            names = self._repository_names(path)
        except (ProtocolError, UnicodeError):
            return {"head": "missing", "index": [], "files": {}, "worktree": {}, "submodules": {}, "status": "missing", "fingerprint": digest(b"missing-submodule")}
        modes = {entry["path"]: entry["mode"] for entry in index if entry["stage"] == 0}
        files: dict[str, str] = {}
        worktree: dict[str, Any] = {}
        submodules: dict[str, Any] = {}
        for name in sorted(names):
            child = path / Path(name)
            if modes.get(name) == "160000":
                nested = self._submodule_snapshot(child, depth + 1)
                submodules[name] = nested
                worktree[name] = {"kind": "submodule", "mode": self._worktree_entry(child).get("mode", 0), "sha256": nested["fingerprint"]}
                files[name] = nested["fingerprint"]
            else:
                item = self._worktree_entry(child)
                worktree[name] = item
                files[name] = item.get("sha256", "missing") if item.get("kind") == "file" else digest(encoded(item)) if item.get("kind") != "missing" else "missing"
        try:
            status = self.git_at(path, "status", "--porcelain=v1", "--untracked-files=all").decode("utf-8", errors="replace")
        except ProtocolError:
            status = "unavailable"
        value = {"head": head, "index": index, "files": files, "worktree": worktree, "submodules": submodules, "status": status}
        value["fingerprint"] = digest(encoded(value))
        return value

    def _directory_fingerprint(self, name: str, path: Path) -> str:
        """Hash a bound directory including worktree modes and all nested bytes."""
        return digest(encoded(self._directory_manifest(path)))

    @staticmethod
    def _simplify_noop(state: dict[str, Any]) -> bool:
        """A no-candidate scan is bookkeeping, not a new content input."""
        result = state.get("stages", {}).get("simplify")
        return (
            isinstance(result, dict)
            and isinstance(result.get("data"), dict)
            and result["data"].get("candidates") == []
        )

    def _canonical_run_inputs(
        self, state: dict[str, Any], simplify_noop: bool | None = None
    ) -> set[str]:
        names = set(CANONICAL_RUN_INPUT_NAMES)
        if simplify_noop is None:
            simplify_noop = self._simplify_noop(state)
        if simplify_noop:
            names.discard("simplifications.md")
        return names

    def _snapshot_included(
        self,
        name: str,
        explicit_inputs: set[str],
        canonical_names: set[str] | None = None,
    ) -> bool:
        if name in explicit_inputs:
            return True
        run_prefix = f".specify/delivery/{self.run}/"
        if name.startswith(run_prefix):
            relative = name[len(run_prefix):]
            # These are project-owned requirements/planning inputs even when
            # artifact policy keeps them local. Runtime/, reviews/, receipts,
            # evidence, PR bodies, and task/slice ledgers remain bookkeeping.
            return relative in (canonical_names or CANONICAL_RUN_INPUT_NAMES)
        return not name.startswith((".specify/delivery/", ".specify/workflows/runs/"))

    def snapshot(
        self,
        state: dict[str, Any] | None = None,
        simplify_noop: bool | None = None,
    ) -> dict[str, Any]:
        state = state or self.load()
        canonical_names = self._canonical_run_inputs(state, simplify_noop)
        names = self._repository_names(self.root)
        index_entries = self._index_entries(self.root)
        names.update(entry["path"] for entry in index_entries)
        names.update(value for key, value in state["bindings"].items() if key != "inputs")
        names.update(state["bindings"].get("inputs", []))
        names.update((
            "AGENTS.md", ".specify/memory/constitution.md",
            ".specify/extensions/delivery/delivery-config.yml",
            ".specify/extensions/quality/quality-config.yml",
        ))
        if (self.root / ADR_REVIEW_POLICY).exists():
            names.add(ADR_REVIEW_POLICY)
        names.update(
            f".specify/delivery/{self.run}/{name}"
            for name in canonical_names
            if (self.directory / name).is_file()
        )
        explicit_inputs = {value for key, value in state["bindings"].items() if key != "inputs"} | set(state["bindings"].get("inputs", []))
        index_entries = [entry for entry in index_entries if self._snapshot_included(entry["path"], explicit_inputs, canonical_names)]
        files: dict[str, str] = {}
        worktree: dict[str, Any] = {}
        submodules: dict[str, Any] = {}
        modes = {entry["path"]: entry["mode"] for entry in index_entries if entry["stage"] == 0}
        for name in sorted(names):
            if not self._snapshot_included(name, explicit_inputs, canonical_names):
                # Delivery and Spec Kit workflow ledgers are coordinator
                # bookkeeping, except for an explicitly bound ignored input.
                continue
            path = self.inside(name)
            if modes.get(name) == "160000":
                nested = self._submodule_snapshot(path)
                submodules[name] = nested
                worktree[name] = {"kind": "submodule", "mode": self._worktree_entry(path).get("mode", 0), "sha256": nested["fingerprint"]}
                files[name] = nested["fingerprint"]
            elif path.is_dir() and not path.is_symlink():
                manifest = self._directory_manifest(path)
                worktree[name] = {"kind": "directory", "mode": self._worktree_entry(path).get("mode", 0), "sha256": digest(encoded(manifest))}
                files[name] = worktree[name]["sha256"]
            else:
                item = self._worktree_entry(path)
                if item.get("kind") == "file":
                    item = {**item, "sha256": digest(self._snapshot_bytes(name, path))}
                worktree[name] = item
                files[name] = item.get("sha256", "missing") if item.get("kind") == "file" else digest(encoded(item)) if item.get("kind") != "missing" else "missing"
        value: dict[str, Any] = {
            "head": self.git("rev-parse", "HEAD").decode().strip(),
            "files": files,
            "worktree": worktree,
            "index": index_entries,
            "submodules": submodules,
        }
        value["fingerprint"] = digest(encoded({**value, "run": self.run, "lane": state["lane"]}))
        return value

    def bound_file(self, state: dict[str, Any], name: str) -> Path:
        value = state["bindings"].get(name)
        if not isinstance(value, str) or not self.inside(value).is_file():
            raise ProtocolError(f"Bind this run's actual {name} file before continuing.")
        return self.inside(value)

    def _snapshot_path_value(self, snapshot: dict[str, Any], path: str) -> Any:
        index = [entry for entry in snapshot.get("index", []) if isinstance(entry, dict) and entry.get("path") == path]
        return {
            "file": snapshot.get("files", {}).get(path),
            "worktree": snapshot.get("worktree", {}).get(path),
            "index": index,
            "submodule": snapshot.get("submodules", {}).get(path),
        }

    def _changed_snapshot_paths(self, before: dict[str, Any], after: dict[str, Any]) -> set[str]:
        names = set(before.get("files", {})) | set(after.get("files", {}))
        names |= set(before.get("worktree", {})) | set(after.get("worktree", {}))
        names |= {entry.get("path") for entry in before.get("index", []) if isinstance(entry, dict)}
        names |= {entry.get("path") for entry in after.get("index", []) if isinstance(entry, dict)}
        names |= set(before.get("submodules", {})) | set(after.get("submodules", {}))
        return {name for name in names if isinstance(name, str) and self._snapshot_path_value(before, name) != self._snapshot_path_value(after, name)}

    def _checklist_only_checkbox_changes(self, before: bytes, after: bytes) -> bool:
        try:
            old_lines = before.decode("utf-8").splitlines(keepends=True)
            new_lines = after.decode("utf-8").splitlines(keepends=True)
        except UnicodeDecodeError:
            return False
        if len(old_lines) != len(new_lines):
            return False
        changed = False
        for old, new in zip(old_lines, new_lines):
            if old == new:
                continue
            old_match = CHECKBOX.fullmatch(old)
            new_match = CHECKBOX.fullmatch(new)
            if not old_match or not new_match:
                return False
            if old_match.group("prefix") != new_match.group("prefix") or old_match.group("suffix") != new_match.group("suffix") or old_match.group("newline") != new_match.group("newline"):
                return False
            changed = changed or old_match.group("mark") != new_match.group("mark")
        return changed

    def _resume_allowed(self, state: dict[str, Any], stage: str, pending: dict[str, Any], snapshot: dict[str, Any]) -> bool:
        before = pending["snapshot"]
        changed = self._changed_snapshot_paths(before, snapshot)
        if not changed:
            return True
        if stage == "converge":
            tasks = self.bound_file(state, "tasks")
            try:
                original = base64.b64decode(pending["tasks_before_b64"], validate=True)
            except (KeyError, TypeError, ValueError):
                return False
            return changed <= {self.relative(tasks)} and tasks.read_bytes().startswith(original)
        if stage == "clarify":
            spec = self.relative(self.bound_file(state, "spec"))
            checklist_value = state["bindings"].get("clarification_checklist")
            allowed = {spec}
            if isinstance(checklist_value, str):
                allowed.add(checklist_value)
            if not changed <= allowed:
                return False
            if checklist_value in changed:
                path = self.inside(checklist_value)
                old_entry = before.get("worktree", {}).get(checklist_value, {})
                # A checklist mutation is permitted only when both byte
                # versions are available; mode/index changes remain blocked.
                if old_entry.get("kind") != "file" or self._worktree_entry(path).get("kind") != "file":
                    return False
                old_path = self.inside(checklist_value)
                # The old bytes are not stored in the snapshot, so use the
                # pending input's exact supplemental bytes when available.
                old_bytes = pending.get("checklist_before_b64")
                if not isinstance(old_bytes, str):
                    return False
                try:
                    original = base64.b64decode(old_bytes, validate=True)
                except (ValueError, TypeError):
                    return False
                if not self._checklist_only_checkbox_changes(original, old_path.read_bytes()):
                    return False
            return True
        return False

    def begin(self, stage: str, resume: bool = False, scope: str = "outgoing-diff", operation_id: str | None = None) -> dict[str, Any]:
        state = self.load()
        if stage not in VERDICTS:
            raise ProtocolError("Unknown owner stage.")
        safe_id(scope)
        request = self._operation_request("begin", {"stage": stage, "resume": bool(resume), "scope": scope})
        replay = self._operation_replay(state, operation_id, "begin", request)
        if replay is not None:
            return replay
        snapshot = self.snapshot(state)
        adr_review = self._adr_review_input(snapshot["head"]) if stage == "review" and scope == "outgoing-diff" else None
        if stage in state["pending"]:
            pending = state["pending"][stage]
            if pending.get("scope") != scope or (not resume and pending.get("operation_id") != operation_id):
                raise ProtocolError(f"Unfinished {stage} input exists. Inspect status and resume the original ticket with the same occurrence key.")
            if not self._resume_allowed(state, stage, pending, snapshot):
                raise ProtocolError(f"Unfinished {stage} input changed outside its permitted mutation boundary; recover the original ticket instead of replacing it.")
            if pending.get("adr_review") != adr_review:
                raise ProtocolError("Unfinished Review ADR scope or target changed; recover the pending ticket before reviewing the new inputs.")
            if operation_id is not None:
                self._operation_store(state, operation_id, "begin", request, pending)
                self.save(state)
            return pending
        if state["lane"] == "feature":
            required = ("spec",) if stage == "clarify" else ("spec", "plan", "tasks")
            for name in required:
                self.bound_file(state, name)
        if state["lane"] == "bugfix":
            self.bound_file(state, "assessment")
        pending = {
            "schema_version": SCHEMA, "delivery_run": self.run, "lane": state["lane"],
            "stage": stage, "scope": scope, "ticket": uuid.uuid4().hex,
            "input_fingerprint": snapshot["fingerprint"], "snapshot": snapshot,
        }
        if operation_id is not None:
            pending["operation_id"] = self._operation_id(operation_id)
        if adr_review is not None:
            pending["adr_review"] = adr_review
        if stage == "converge":
            tasks_before = self.bound_file(state, "tasks").read_bytes()
            pending["tasks_before_b64"] = base64.b64encode(tasks_before).decode("ascii")
            pending["tasks_before_sha256"] = digest(tasks_before)
        if stage == "clarify" and isinstance(state["bindings"].get("clarification_checklist"), str):
            checklist = self.inside(state["bindings"]["clarification_checklist"])
            if checklist.is_file():
                pending["checklist_before_b64"] = base64.b64encode(checklist.read_bytes()).decode("ascii")
        self._telemetry_begin(state, stage)
        state["pending"][stage] = pending
        atomic_json(self.local / f"input-{stage}.json", pending)
        self._operation_store(state, operation_id, "begin", request, pending)
        self.save(state)
        return pending

    def reference(self, reference: Any) -> Path:
        if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
            raise ProtocolError("Evidence needs an exact {path,sha256} reference to original bytes.")
        if not isinstance(reference["path"], str) or not isinstance(reference["sha256"], str):
            raise ProtocolError("Malformed evidence reference.")
        path = self.inside(reference["path"])
        if not path.is_relative_to(self.directory) or not path.is_file() or path.is_symlink():
            raise ProtocolError("Report/evidence must be an existing regular non-symlink file inside this canonical run.")
        if not HASH.fullmatch(reference["sha256"]) or digest(path.read_bytes()) != reference["sha256"]:
            raise ProtocolError("Original report/evidence bytes changed; refresh the owner result instead of restamping it.")
        return path

    def references_current(self, value: Any) -> bool:
        if isinstance(value, dict):
            if set(value) == {"path", "sha256"}:
                self.reference(value)
            else:
                for child in value.values():
                    self.references_current(child)
        elif isinstance(value, list):
            for child in value:
                self.references_current(child)
        return True

    def _evidence_references(self, value: Any) -> list[dict[str, str]]:
        found: list[dict[str, str]] = []
        if isinstance(value, dict):
            if set(value) == {"path", "sha256"}:
                found.append({"path": value["path"], "sha256": value["sha256"]})
            else:
                for child in value.values():
                    found.extend(self._evidence_references(child))
        elif isinstance(value, list):
            for child in value:
                found.extend(self._evidence_references(child))
        return found

    def _fill_evidence_hashes(self, value: Any) -> Any:
        """Fill empty sha256 fields for exact native evidence references.

        A native owner may cite a real run-local file as
        ``{"path": "...", "sha256": ""}``. The helper hashes those actual bytes
        instead of requiring the model to compute and copy the digest. Complete
        references are retained and validated by ``record``.
        """
        if isinstance(value, dict):
            if set(value) == {"path", "sha256"}:
                path_value = value.get("path")
                hash_value = value.get("sha256")
                if not isinstance(path_value, str) or not isinstance(hash_value, str):
                    raise ProtocolError("Evidence shorthand needs string path and sha256 fields.")
                if hash_value:
                    return {"path": path_value, "sha256": hash_value}
                path = self.inside(path_value)
                if not path.is_relative_to(self.directory) or not path.is_file() or path.is_symlink():
                    raise ProtocolError(f"Evidence shorthand is not an existing regular file inside this canonical run: {path_value}")
                return {"path": self.relative(path), "sha256": digest(path.read_bytes())}
            return {key: self._fill_evidence_hashes(child) for key, child in value.items()}
        if isinstance(value, list):
            return [self._fill_evidence_hashes(child) for child in value]
        return value

    def owner_result(
        self,
        stage: str | None,
        report: str | None,
        data_file: str | None,
        verdict: str | None,
        output: str | None = None,
        receipt: str | None = None,
        record_result: bool = False,
        operation_id: str | None = None,
    ) -> dict[str, Any]:
        """Build the machine receipt/result for a pending native owner stage.

        The native owner still judges the verdict and supplies its report/data.
        This operation only fills the transport identity from the pending ticket
        and hashes real evidence bytes. ``record_result`` delegates validation to
        the existing ``record`` transition; it does not bypass it.
        """
        if not report or not data_file or not verdict:
            raise ProtocolError("owner-result requires --report, --data, and --verdict.")
        state = self.load()
        pending_stages = list(state["pending"])
        if stage is None:
            if len(pending_stages) != 1:
                raise ProtocolError("owner-result needs --stage when zero or multiple owner stages are pending.")
            stage = pending_stages[0]
        if stage not in VERDICTS:
            raise ProtocolError("Unknown owner stage.")
        pending = state["pending"].get(stage)
        if not pending:
            raise ProtocolError(f"No pending {stage} input; begin the owner stage before generating its result.")
        if verdict not in VERDICTS[stage]:
            raise ProtocolError(f"Verdict {verdict!r} is not valid for {stage}.")
        report_path = self.inside(report)
        if not report_path.is_relative_to(self.directory) or not report_path.is_file() or report_path.is_symlink():
            raise ProtocolError("The native owner report must be an existing regular non-symlink file inside this canonical run.")
        data_path = self.inside(data_file)
        if not data_path.is_relative_to(self.directory) or not data_path.is_file() or data_path.is_symlink():
            raise ProtocolError("owner-result needs a JSON data file inside this canonical run.")
        data = self._fill_evidence_hashes(read_json(data_path))
        report_ref = {"path": self.relative(report_path), "sha256": digest(report_path.read_bytes())}
        expected_head = self.snapshot(state)["head"] if stage == "checkpoint" else pending["snapshot"]["head"]
        receipt_value = {
            "schema_version": NATIVE_RECEIPT_SCHEMA,
            "receipt_type": "delivery-native-owner",
            "delivery_run": self.run,
            "lane": state["lane"],
            "stage": stage,
            "scope": pending.get("scope", "outgoing-diff"),
            "ticket": pending["ticket"],
            "input_fingerprint": pending["input_fingerprint"],
            "verdict": verdict,
            "report": report_ref,
            "head": expected_head,
            "evidence": self._evidence_references(data),
            "data": data,
        }
        receipt_path = self.inside(receipt) if receipt else self.local / f"native-receipt-{stage}-{pending['ticket']}.json"
        if not receipt_path.is_relative_to(self.local) or receipt_path.is_symlink():
            raise ProtocolError("Generated native receipts must stay in this run's non-symlink runtime directory.")
        atomic_json(receipt_path, receipt_value)
        result_value = {
            "schema_version": SCHEMA,
            "delivery_run": self.run,
            "lane": state["lane"],
            "stage": stage,
            "scope": pending.get("scope", "outgoing-diff"),
            "ticket": pending["ticket"],
            "input_fingerprint": pending["input_fingerprint"],
            "verdict": verdict,
            "report": report_ref,
            "native_receipt": {
                "path": self.relative(receipt_path),
                "sha256": digest(receipt_path.read_bytes()),
            },
            "data": data,
        }
        output_path = self.inside(output) if output else self.local / f"result-{stage}.json"
        if not output_path.is_relative_to(self.local) or output_path.is_symlink():
            raise ProtocolError("Generated results must stay in this run's non-symlink runtime directory.")
        atomic_json(output_path, result_value)
        generated = {
            "stage": stage,
            "ticket": pending["ticket"],
            "verdict": verdict,
            "result": self.relative(output_path),
            "native_receipt": self.relative(receipt_path),
        }
        if record_result:
            return {"generated": generated, "recorded": self.record(stage, self.relative(output_path), operation_id)}
        return {"generated": generated}

    def _explicit_report_verdict(self, path: Path, stage: str) -> str | None:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return None
        names = {
            "quality": "QUALITY_VERDICT", "standards": "STANDARDS_VERDICT", "review": "REVIEW_VERDICT",
            "analyze": "ANALYZE_VERDICT", "converge": "CONVERGE_VERDICT", "clarify": "CLARIFY_VERDICT",
            "simplify": "SIMPLIFY_SCAN", "simplify-verify": "SIMPLIFY_VERIFY",
            "checkpoint": "CHECKPOINT_VERDICT",
        }
        markers = {names[stage], "NATIVE_VERDICT"}
        if stage == "checkpoint":
            markers.add("SD_CORE_HANDOFF")
        values: list[str] = []
        for line in text.splitlines():
            match = re.match(r"^\s*([A-Z][A-Z0-9_-]*)\s*:\s*([A-Za-z][A-Za-z0-9_-]*)\s*$", line)
            if match and match[1] in markers:
                value = match[2].lower()
                if stage == "checkpoint" and match[1] == "SD_CORE_HANDOFF":
                    value = "pass" if value == "pass" else "blocked" if value == "blocked" else value
                values.append(value)
        if not values:
            # SD Core's native handoff is the one legacy machine header whose
            # name is not stage-specific; it remains an exact header, not prose parsing.
            for line in text.splitlines():
                match = re.match(r"^\s*SD_CORE_HANDOFF\s*:\s*(PASS|BLOCKED)\s*$", line, re.IGNORECASE)
                if match:
                    values.append(match[1].lower())
        if not values:
            return None
        if len(set(values)) != 1:
            raise ProtocolError("Native report contains conflicting explicit verdict headers.")
        return values[0]

    def _validate_native_receipt(
        self,
        state: dict[str, Any],
        stage: str,
        result: dict[str, Any],
        expected_head: str,
    ) -> None:
        receipt_ref = result.get("native_receipt")
        receipt_path = self.reference(receipt_ref)
        if receipt_path == self.inside(result["report"]["path"]):
            raise ProtocolError("A native owner receipt cannot be the report it claims to bind.")
        receipt = read_json(receipt_path)
        if set(receipt) != NATIVE_RECEIPT_KEYS or receipt.get("schema_version") != NATIVE_RECEIPT_SCHEMA or receipt.get("receipt_type") != "delivery-native-owner":
            raise ProtocolError("Native owner receipt must use the exact delivery-native-owner JSON schema.")
        for key in ("delivery_run", "lane", "stage", "scope", "ticket", "input_fingerprint", "verdict"):
            if receipt.get(key) != result.get(key):
                raise ProtocolError(f"Native owner receipt {key} does not match the normalized result envelope.")
        if not isinstance(receipt.get("head"), str) or not GIT_OBJECT.fullmatch(receipt["head"]) or receipt["head"] != expected_head:
            raise ProtocolError("Native owner receipt HEAD does not match the exact owner input/output identity.")
        if not HASH.fullmatch(receipt.get("input_fingerprint", "")):
            raise ProtocolError("Native owner receipt input fingerprint is malformed.")
        if receipt.get("report") != result.get("report") or receipt.get("data") != result.get("data"):
            raise ProtocolError("Native owner receipt does not bind the exact report and normalized owner outcome.")
        evidence = receipt.get("evidence")
        expected_evidence = self._evidence_references(result.get("data"))
        if evidence != expected_evidence:
            raise ProtocolError("Native owner receipt evidence list does not match the result's exact evidence references.")
        self.references_current(receipt)
        explicit = self._explicit_report_verdict(self.inside(result["report"]["path"]), stage)
        if explicit is not None and explicit != result["verdict"]:
            raise ProtocolError("Native report's explicit machine verdict conflicts with the receipt; a blocked report cannot be upgraded to pass.")

    def _validate_result_shape(
        self,
        state: dict[str, Any],
        stage: str,
        result: dict[str, Any],
        *,
        stored: bool,
        dynamic: bool,
    ) -> None:
        required = RESULT_INPUT_KEYS | ({"output_fingerprint", "input_snapshot", "output_snapshot"} if stored else set())
        if not isinstance(result, dict) or not required.issubset(result):
            raise ProtocolError(f"Completed {stage} result is incomplete; recover the original owner receipt.")
        if result.get("schema_version") != SCHEMA or result.get("delivery_run") != self.run or result.get("lane") != state["lane"] or result.get("stage") != stage:
            raise ProtocolError(f"Completed {stage} result belongs to another run or lane.")
        if not isinstance(result.get("scope"), str):
            raise ProtocolError(f"Completed {stage} result has no stable scope.")
        safe_id(result["scope"])
        if not isinstance(result.get("ticket"), str) or not result["ticket"] or not isinstance(result.get("input_fingerprint"), str) or not HASH.fullmatch(result["input_fingerprint"]):
            raise ProtocolError(f"Completed {stage} result has a malformed ticket or input fingerprint.")
        if result.get("verdict") not in VERDICTS[stage] or not isinstance(result.get("data"), dict):
            raise ProtocolError(f"Malformed {stage} verdict/data; a null or partial stored result cannot be reused.")
        self.reference(result.get("report"))
        if stored:
            self._validate_snapshot_shape(result["input_snapshot"])
            self._validate_snapshot_shape(result["output_snapshot"])
            if result["input_snapshot"]["fingerprint"] != result["input_fingerprint"] or result["output_snapshot"]["fingerprint"] != result["output_fingerprint"]:
                raise ProtocolError(f"Stored {stage} result snapshot fingerprints are inconsistent.")
            expected_head = result["output_snapshot"]["head"] if stage == "checkpoint" else result["input_snapshot"]["head"]
            pending = {
                "snapshot": result["input_snapshot"],
                "tasks_before_b64": result.get("tasks_before_b64"),
                "tasks_before_sha256": result.get("tasks_before_sha256"),
            }
        else:
            pending = state["pending"].get(stage)
            if not pending:
                raise ProtocolError(f"No pending {stage} input exists for this result.")
            expected_head = self.snapshot(state)["head"] if stage == "checkpoint" and dynamic else pending["snapshot"]["head"]
        self._validate_native_receipt(state, stage, result, expected_head)
        if stage == "checkpoint" and stored:
            manifest_ref = result.get("planning_manifest")
            if not isinstance(manifest_ref, dict):
                raise ProtocolError("Stored planning checkpoint has no immutable planning manifest reference.")
            manifest_path = self.reference(manifest_ref)
            if not manifest_path.is_relative_to(self.local):
                raise ProtocolError("Stored planning manifest must remain under this run's runtime directory.")
            pending["planning_manifest_path"] = self.relative(manifest_path)
            self._planning_manifest(state, manifest_ref)
            if result.get("verdict") == "pass":
                self._validate_checkpoint_association(result.get("checkpoint_association"), state)
        self.validate_data(
            state,
            stage,
            result,
            pending,
            dynamic=dynamic,
            structural_only=not dynamic,
            require_governance=not stored and dynamic,
        )
        self.references_current(result)

    def _dependency_receipt(self, result: dict[str, Any]) -> dict[str, Any]:
        return {
            "stage": result["stage"], "ticket": result["ticket"],
            "input_fingerprint": result["input_fingerprint"], "verdict": result["verdict"],
            "report": result["report"], "native_receipt": result["native_receipt"],
        }

    def _review_dependencies_current(self, state: dict[str, Any], data: dict[str, Any]) -> bool:
        dependencies = data.get("dependencies")
        if not isinstance(dependencies, dict):
            return False
        for stage in ("quality", "standards"):
            owner = state["stages"].get(stage)
            if not isinstance(owner, dict) or owner.get("verdict") != "pass" or dependencies.get(stage) != self._dependency_receipt(owner):
                return False
            if not self.current(state, stage, "pass"):
                return False
        return True

    def _git_changed_paths(self, base: str, head: str) -> set[str] | None:
        if base == head:
            return set()
        try:
            self.git("merge-base", "--is-ancestor", base, head)
            return {
                os.fsdecode(item).replace("\\", "/")
                for item in self.git("diff", "--name-only", "-z", base, head).split(b"\0")
                if item
            }
        except ProtocolError:
            return None

    def _analyze_current_via_checkpoint(self, state: dict[str, Any], analyze: dict[str, Any], current_snapshot: dict[str, Any]) -> bool:
        if "analyze" in state.get("pending", {}):
            return False
        if analyze.get("output_snapshot", {}).get("files") != current_snapshot.get("files"):
            return False
        history = state.get("checkpoint_history", [])
        matches = [
            association for association in history
            if association.get("analyze_ticket") == analyze.get("ticket")
            and association.get("analyze_output_fingerprint") == analyze.get("output_fingerprint")
        ]
        checkpoint = state.get("stages", {}).get("checkpoint")
        if not isinstance(checkpoint, dict) or checkpoint.get("verdict") != "pass" or not matches:
            return False
        latest = checkpoint.get("checkpoint_association")
        if not isinstance(latest, dict) or latest not in matches:
            return False
        try:
            self._validate_result_shape(state, "checkpoint", checkpoint, stored=True, dynamic=False)
            if self.git("branch", "--show-current").decode().strip() != checkpoint.get("data", {}).get("branch"):
                return False
            self.references_current(analyze)
            self.references_current(checkpoint)
            if current_snapshot["head"] != matches[-1]["new_head"]:
                return False
            first = matches[0]
            approved: set[str] = set()
            for association in matches:
                self._validate_checkpoint_association(association, state)
                approved.update(association["approved_paths"])
                if self._git_changed_paths(association["prior_head"], association["new_head"]) is None:
                    return False
            changed = self._git_changed_paths(first["prior_head"], current_snapshot["head"])
            return changed is not None and changed <= approved
        except (ProtocolError, OSError):
            return False

    def current(self, state: dict[str, Any], stage: str, verdict: str | None = None, *, scope: str | None = None) -> bool:
        # A fresh owner ticket is an unfinished occurrence. An older pass may
        # remain in state for recovery/audit, but it cannot satisfy a gate while
        # that ticket is still pending.
        if stage in state.get("pending", {}):
            return False
        result = state.get("stages", {}).get(stage)
        if not isinstance(result, dict) or (verdict and result.get("verdict") != verdict):
            return False
        if scope is not None and result.get("scope") != scope:
            return False
        try:
            self._validate_result_shape(state, stage, result, stored=True, dynamic=stage in {"review", "converge"})
            if stage == "quality" and result["verdict"] == "pass":
                self.validate_quality_tests(result["data"])
            current_snapshot = self.snapshot(state)
            if result.get("output_fingerprint") != current_snapshot["fingerprint"]:
                if not (stage == "analyze" and result.get("verdict") == "pass" and self._analyze_current_via_checkpoint(state, result, current_snapshot)):
                    return False
            if stage == "review" and result.get("verdict") == "pass" and not self._review_dependencies_current(state, result["data"]):
                return False
            if stage == "checkpoint" and result.get("verdict") == "pass":
                if self.git("branch", "--show-current").decode().strip() != result.get("data", {}).get("branch"):
                    return False
                analyze = state.get("stages", {}).get("analyze")
                if not isinstance(analyze, dict) or not self._analyze_current_via_checkpoint(state, analyze, current_snapshot):
                    return False
            self.references_current(result)
        except (ProtocolError, OSError):
            # A stale/tampered native report is not a current pass. The caller's
            # require/needs operation still blocks or requests a fresh result.
            return False
        return True

    def _checkpoint_manifest_path(self, pending: dict[str, Any], explicit: str | None = None) -> Path:
        if explicit is not None:
            path = self.inside(explicit)
        else:
            path = self.local / f"planning-inputs-{pending['ticket']}.json"
            if not path.exists():
                # Compatibility for already-installed fixtures/runs. New
                # checkpoints prefer the immutable ticket-specific filename.
                path = self.local / "planning-inputs.json"
        if not path.is_relative_to(self.local) or not path.is_file() or path.is_symlink():
            raise ProtocolError("Planning checkpoint needs one exact regular non-symlink manifest under its runtime directory.")
        return path

    def _planning_manifest(
        self,
        state: dict[str, Any],
        expected: dict[str, str] | None = None,
        manifest_path: str | None = None,
    ) -> dict[str, Any]:
        if expected is not None:
            if not isinstance(expected, dict) or set(expected) != {"path", "sha256"}:
                raise ProtocolError("Planning checkpoint manifest reference is malformed.")
            path = self.inside(expected["path"])
        elif manifest_path is not None:
            path = self.inside(manifest_path)
        else:
            path = self.local / "planning-inputs.json"
        if not path.is_relative_to(self.local) or not path.is_file() or path.is_symlink():
            raise ProtocolError("Planning checkpoint needs one exact regular non-symlink manifest under its runtime directory.")
        if expected is not None:
            if expected.get("path") != self.relative(path) or not HASH.fullmatch(expected.get("sha256", "")) or digest(path.read_bytes()) != expected["sha256"]:
                raise ProtocolError("Planning input manifest changed after the checkpoint; renew the native planning authorization.")
        manifest = read_json(path)
        if manifest.get("schema_version") != 1 or manifest.get("delivery_run") != self.run or manifest.get("lane") != state["lane"]:
            raise ProtocolError("Planning input manifest identity is missing or belongs to another run/lane.")
        authorization = manifest.get("authorization")
        if isinstance(authorization, str):
            if not authorization.strip():
                raise ProtocolError("Planning input manifest authorization is empty.")
        elif isinstance(authorization, dict):
            if not isinstance(authorization.get("statement"), str) or not authorization["statement"].strip():
                raise ProtocolError("Planning input manifest authorization needs a statement.")
            if "evidence" in authorization:
                self.reference(authorization["evidence"])
        else:
            raise ProtocolError("Planning input manifest needs an explicit authorization statement or evidence object.")
        paths = manifest.get("paths")
        if not isinstance(paths, list) or not paths:
            raise ProtocolError("Planning input manifest needs a nonempty exact path list.")
        normalized: list[dict[str, str]] = []
        seen: set[str] = set()
        for item in paths:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not isinstance(item.get("source_owner"), str):
                raise ProtocolError("Planning input manifest entries need exact path and source_owner fields.")
            path_value = item["path"]
            path_obj = self.inside(path_value)
            if self.relative(path_obj) != path_value or "*" in path_value or not path_obj.is_file() or path_obj.is_symlink() or path_value in seen:
                raise ProtocolError("Planning input manifest paths must be existing normalized non-symlink files without globs.")
            owner = item["source_owner"].strip().lower()
            if owner not in {"core", "decision", "adr"}:
                raise ProtocolError("Planning input manifest source_owner must be core or decision/adr.")
            normalized.append({"path": path_value, "source_owner": owner})
            seen.add(path_value)
        manifest["paths"] = normalized
        return manifest

    def _config_list(self, text: str, key: str) -> list[str]:
        lines = text.splitlines()
        matches: list[tuple[int, int, str]] = []
        for index, raw_line in enumerate(lines):
            content = raw_line.split("#", 1)[0].rstrip()
            match = re.match(rf"^(?P<indent>\s*){re.escape(key)}\s*:\s*(?P<value>.*)$", content)
            if match:
                matches.append((index, len(match["indent"]), match["value"].strip()))
        if len(matches) > 1:
            raise ProtocolError(f"Duplicate Decision configuration key {key}; recover the project policy.")
        if not matches:
            return []
        index, indent, value = matches[0]
        if value:
            if not (value.startswith("[") and value.endswith("]")):
                raise ProtocolError(f"Decision configuration {key} must use an indented list or a simple inline list.")
            value = value[1:-1].strip()
            if not value:
                return []
            values = [part.strip() for part in value.split(",")]
        else:
            values = []
            for raw_line in lines[index + 1:]:
                content = raw_line.split("#", 1)[0].rstrip()
                if not content.strip():
                    continue
                current_indent = len(content) - len(content.lstrip())
                if current_indent <= indent:
                    break
                list_item = re.match(r"^\s*-\s*(.*?)\s*$", content)
                if not list_item:
                    raise ProtocolError(f"Decision configuration {key} contains an unsupported nested representation.")
                values.append(list_item[1].strip())
            if not values:
                raise ProtocolError(f"Decision configuration {key} needs at least one list item.")
        normalized: list[str] = []
        for value in values:
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            if not value or any(character in value for character in "[]{}"):
                raise ProtocolError(f"Decision configuration {key} contains an unsupported list value.")
            normalized.append(value)
        return normalized

    def _adr_policy(self) -> tuple[list[Path], set[str], set[str]]:
        config = self.inside(".specify/extensions/decision/decision-config.yml")
        if not config.is_file():
            return [self.inside(".specify/decisions")], {"proposed"}, set()
        try:
            text = config.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read Decision configuration; fix it before checkpointing: {exc}") from exc
        directories = self._config_list(text, "adr_directories")
        if not directories:
            raise ProtocolError("Decision configuration must declare adr_directories before an ADR can enter a planning manifest.")
        paths: list[Path] = []
        for value in directories:
            path = self.inside(value)
            if self.relative(path) != value or path in paths:
                raise ProtocolError("Decision adr_directories must be unique normalized project-relative directories.")
            paths.append(path)
        proposed = {value.strip().lower() for value in self._config_list(text, "proposed_statuses")}
        if not proposed:
            raise ProtocolError("Decision proposed_statuses must contain at least one status.")
        return paths, proposed, set(self._config_list(text, "context_files"))

    def _planning_path_allowed(self, state: dict[str, Any], item: str, owner: str, require_proposed: bool = True) -> bool:
        path = self.inside(item)
        if owner == "core":
            bound = {state["bindings"].get(name) for name in ("spec", "plan", "tasks")}
            if item in bound:
                return True
            spec = state["bindings"].get("spec")
            if not isinstance(spec, str):
                return False
            feature_root = self.inside(spec).parent
            if path.is_relative_to(feature_root):
                relative = path.relative_to(feature_root).as_posix()
                if relative in PLANNING_OUTPUT_NAMES or relative == "checklists/requirements.md":
                    return True
                if relative.startswith("contracts/") and relative != "contracts/":
                    return True
            if path.is_relative_to(self.directory) and not path.is_relative_to(self.local):
                return len(path.relative_to(self.directory).parts) == 1 and path.name in PLANNING_RUN_NAMES
            return False
        if owner in {"decision", "adr"}:
            if path.suffix.lower() != ".md":
                return False
            directories, proposed_statuses, context_files = self._adr_policy()
            adr_index = any(path.parent == directory for directory in directories) and path.name in {"README.md", "README.en.md", "README.zh-CN.md"}
            if any(path.is_relative_to(directory) for directory in directories) and not adr_index:
                if not require_proposed:
                    return True
                header = fields(path)
                status = header.get("adr_status", header.get("status", "")).strip().lower()
                return status in proposed_statuses
            if not adr_index and item not in context_files:
                return False
            # Saved checkpoint structure must survive later edits; freshness
            # still binds it to the original snapshot and manifest identities.
            if not require_proposed:
                return True
            header = fields(path)
            if header.get("adr_status") or header.get("status"):
                return False
            approval = state.get("approvals", {}).get("design", {})
            return approval.get("choice") == "approve" and approval.get("inputs", {}).get(item) == digest(path.read_bytes())
        return False

    def _quality_requirements(self, state: dict[str, Any]) -> dict[str, Any]:
        config = self.root / ".specify/extensions/quality/quality-config.yml"
        if not config.is_file() or config.is_symlink():
            return {"paths": [], "commands": [], "test_commands": []}
        try:
            lines = config.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read Quality configuration: {exc}") from exc
        starts = [
            index
            for index, line in enumerate(lines)
            if re.match(r"^\s*-\s+id\s*:", line.split("#", 1)[0])
        ]
        profiles: list[dict[str, Any]] = []
        for offset, start in enumerate(starts):
            end = starts[offset + 1] if offset + 1 < len(starts) else len(lines)
            block = lines[start:end]
            profile: dict[str, Any] = {"matches": [], "commands": {}}
            for index, raw_line in enumerate(block):
                line = raw_line.split("#", 1)[0].rstrip()
                identifier = re.match(r"^\s*-\s+id\s*:\s*(.*?)\s*$", line)
                if identifier:
                    profile["id"] = identifier[1].strip("\"'")
                    continue
                matches = re.match(r"^\s*match\s*:\s*(.*?)\s*$", line)
                if matches:
                    profile["matches"] = _yaml_list_value(matches[1])
                    if not matches[1].strip():
                        for child in block[index + 1:]:
                            child_line = child.split("#", 1)[0].rstrip()
                            item = re.match(r"^\s*-\s+(.*?)\s*$", child_line)
                            if not item:
                                if child_line.strip() and len(child_line) - len(child_line.lstrip()) <= 4:
                                    break
                                continue
                            profile["matches"].append(item[1].strip("\"'"))
                    continue
                command = re.match(r"^\s{4,}([A-Za-z0-9_-]+)\s*:\s*(.*?)\s*$", line)
                if command and any(
                    line_before.split("#", 1)[0].strip() == "commands:"
                    for line_before in block[:index]
                ):
                    profile["commands"][command[1]] = command[2].strip("\"'")
            if profile.get("id") and profile["matches"]:
                profiles.append(profile)
        baseline = state.get("started_head")
        changed: set[str] = set()
        if isinstance(baseline, str) and GIT_OBJECT.fullmatch(baseline):
            changed.update(
                os.fsdecode(item).replace("\\", "/")
                for item in self.git("diff", "--name-only", "-z", baseline, "--").split(b"\0")
                if item
            )
        changed.update(self.execution_dirty_paths())
        excluded: set[str] = set()
        excluded_index = next(
            (
                index for index, line in enumerate(lines)
                if re.match(r"^\s*excluded_paths\s*:", line.split("#", 1)[0])
            ),
            None,
        )
        if excluded_index is not None:
            excluded_line = lines[excluded_index].split("#", 1)[0]
            excluded.update(_yaml_list_value(excluded_line.split(":", 1)[1]))
            if not excluded_line.split(":", 1)[1].strip():
                for child in lines[excluded_index + 1:]:
                    child_line = child.split("#", 1)[0].rstrip()
                    item = re.match(r"^\s*-\s+(.*?)\s*$", child_line)
                    if not item:
                        if child_line.strip() and len(child_line) - len(child_line.lstrip()) == 0:
                            break
                        continue
                    excluded.add(item[1].strip("\"'"))
        changed = {
            path for path in changed
            if not any(_quality_pattern_matches(path, pattern) for pattern in excluded)
        }
        matched = [
            profile for profile in profiles
            if any(_quality_pattern_matches(path, pattern) for path in changed for pattern in profile["matches"])
        ]
        commands: list[str] = []
        test_commands: list[str] = []
        for profile in matched:
            for name, command in profile["commands"].items():
                if not command:
                    continue
                commands.append(command)
                if name == "test":
                    test_commands.append(command)
        return {
            "paths": sorted(changed),
            "commands": sorted(set(commands)),
            "test_commands": sorted(set(test_commands)),
        }

    @staticmethod
    def _quality_command_matches(expected: str, actual: str) -> bool:
        pattern = re.escape(expected)
        pattern = pattern.replace(re.escape("{changed_files}"), r".+")
        pattern = pattern.replace(re.escape("{affected_tests}"), r".+")
        return re.fullmatch(pattern, actual.strip()) is not None

    def validate_quality_tests(self, data: dict[str, Any]) -> None:
        required = data.get("tests_required", False)
        if type(required) is not bool:
            raise ProtocolError("Quality tests_required must be a boolean.")
        observed = False
        for check in data["checks"]:
            evidence_count = executed_test_count(self.reference(check["evidence"]))
            count = executed_test_count(self.reference(check["test_report"])) if "test_report" in check else evidence_count
            if check.get("kind") != "test" and "test_report" not in check and count is None:
                continue
            if evidence_count is not None and evidence_count <= 0:
                count = evidence_count
            if count is None or count <= 0:
                observed_count = count if count is not None else "no verifiable test count"
                raise ProtocolError(f"Quality test {check['command']!r} needs evidence of executed tests; observed {observed_count}.")
            observed = True
        if required and not observed:
            raise ProtocolError("Quality requires tests but has no evidence of a test check that executed cases.")

    def _adr_review_rules(self, raw: bytes) -> dict[str, list[str]]:
        try:
            rules = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeError) as exc:
            raise ProtocolError(f"Cannot read {ADR_REVIEW_POLICY}: {exc}") from exc

        def valid_path(value: Any) -> bool:
            return isinstance(value, str) and not re.search(r'[\\:*?"<>|\x00-\x1f]', value) and all(
                part not in {"", ".", ".."} for part in value.removesuffix("/").split("/")
            )

        if not isinstance(rules, dict) or not rules:
            raise ProtocolError(f"{ADR_REVIEW_POLICY} needs a nonempty ADR-to-path mapping.")
        for adr, paths in rules.items():
            if not valid_path(adr) or not adr.endswith(".md") or not isinstance(paths, list) or not paths or not all(valid_path(path) for path in paths):
                raise ProtocolError(f"{ADR_REVIEW_POLICY} needs Markdown ADR paths mapped to literal file paths or slash-terminated directories.")
        return rules

    def _adr_review_input(self, head: str) -> dict[str, Any] | None:
        refs = dict(
            line.split() for line in self.git(
                "for-each-ref", "--format=%(refname) %(objectname)",
                "refs/remotes/origin/HEAD", "refs/remotes/origin/main",
            ).decode().splitlines()
        )
        target = refs.get("refs/remotes/origin/HEAD") or refs.get("refs/remotes/origin/main")
        policy = self.inside(ADR_REVIEW_POLICY)
        if not policy.exists():
            if (
                any(self.git("ls-tree", revision, "--", ADR_REVIEW_POLICY) for revision in {head, target} if revision)
                or self.git("ls-files", "--", ADR_REVIEW_POLICY)
            ):
                raise ProtocolError(f"Restore {ADR_REVIEW_POLICY}; final Review cannot discard the project ADR policy.")
            return None
        if not policy.is_file() or not target:
            raise ProtocolError(f"{ADR_REVIEW_POLICY} needs a regular file and the Git target origin/HEAD or origin/main.")
        rules = self._adr_review_rules(policy.read_bytes())
        base = self.git("merge-base", target, head).decode().strip()
        changed: set[str] = set()
        common = ("diff", "--name-only", "-z", "--no-renames", "--ignore-submodules=none")
        for arguments in (
            (*common, base, head, "--"),
            (*common, "--cached", head, "--"),
            (*common, "--"),
            ("ls-files", "--others", "--exclude-standard", "-z"),
        ):
            changed.update(os.fsdecode(path) for path in self.git(*arguments).split(b"\0") if path)
        impacted: set[str] = set()
        for revision in dict.fromkeys((target, base, head)):
            if self.git("ls-tree", revision, "--", ADR_REVIEW_POLICY):
                previous = self._adr_review_rules(self.git("show", f"{revision}:{ADR_REVIEW_POLICY}"))
                for adr, paths in previous.items():
                    rules.setdefault(adr, []).extend(paths)
        for adr, paths in rules.items():
            if changed.intersection({ADR_REVIEW_POLICY, adr}) or any(
                path in changed if not path.endswith("/") else any(name.startswith(path) for name in changed)
                for path in paths
            ):
                impacted.add(adr)
        return {"target": target, "base": base, "paths": sorted(impacted)}

    def _validate_adr_review(
        self, result: dict[str, Any], pending: dict[str, Any], *, dynamic: bool, stored: bool,
    ) -> None:
        data = result["data"]
        receipt = data.get("adr_review")
        expected = None
        if dynamic and result["scope"] == "outgoing-diff":
            expected = self._adr_review_input(pending["snapshot"]["head"])
            if not stored and pending.get("adr_review") != expected:
                raise ProtocolError("ADR Review target or impacted paths changed; review the new inputs.")
        if receipt is None and (not dynamic or expected is None):
            return
        if (
            result["scope"] != "outgoing-diff"
            or not isinstance(receipt, dict)
            or set(receipt) != {"ticket", "input_fingerprint", "target", "base", "checks"}
            or any(receipt[key] != result[key] for key in ("ticket", "input_fingerprint"))
            or any(not isinstance(receipt[key], str) or not GIT_OBJECT.fullmatch(receipt[key]) for key in ("target", "base"))
            or not isinstance(receipt["checks"], list)
        ):
            raise ProtocolError("Final Review needs a fresh ADR verification receipt bound to its own ticket and input.")
        checked: set[str] = set()
        for check in receipt["checks"]:
            if (
                not isinstance(check, dict) or set(check) != {"adr", "verdict", "evidence"}
                or not isinstance(check["adr"], str) or not check["adr"] or check["adr"] in checked
                or check["verdict"] not in ("pass", "blocked", "incomplete")
                or not isinstance(check["evidence"], str) or not check["evidence"].strip()
            ):
                raise ProtocolError("ADR Review needs one verdict and concrete evidence per impacted ADR.")
            checked.add(check["adr"])
            if result["verdict"] == "pass" and check["verdict"] != "pass":
                raise ProtocolError(f"ADR {check['adr']} did not pass; final Review cannot pass.")
        if dynamic and (
            expected is None or any(receipt[key] != expected[key] for key in ("target", "base"))
            or checked != set(expected["paths"])
        ):
            raise ProtocolError("ADR Review receipt must cover exactly the current target, base and impacted ADRs.")
        if dynamic and result["verdict"] == "pass" and any(
            not self.inside(adr).is_file() or pending["snapshot"]["worktree"].get(adr, {}).get("kind") != "file"
            for adr in checked
        ):
            raise ProtocolError("A missing or untracked-ignored ADR cannot pass final Review.")
        if any(check["verdict"] == "blocked" for check in receipt["checks"]) and (
            result["verdict"] != "blocked" or data["dimensions"]["architecture"] != "blocked"
            or not any(finding["status"] == "open" and finding["blocking"] for finding in data["findings"])
        ):
            raise ProtocolError("Confirmed ADR drift requires an open blocker and a blocked architecture Review.")

    def _feature_acceptance_ids(self, state: dict[str, Any]) -> set[str]:
        if state.get("lane") != "feature":
            return set()
        gate = self.requirement_test_gate()
        if gate["mode"] != "required":
            return set()
        spec_value = state.get("bindings", {}).get("spec")
        if not isinstance(spec_value, str):
            return set()
        path = self.inside(spec_value)
        if not path.is_file() or path.is_symlink():
            return set()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return set()
        prefixes = sorted(gate["id_prefixes"], key=len, reverse=True)
        pattern = re.compile(
            r"\b(?:" + "|".join(re.escape(prefix) for prefix in prefixes) + r")[-_]?\d+\b",
            re.IGNORECASE,
        )
        return {match.upper().replace("_", "-") for match in pattern.findall(text)}

    def _validate_governance_traceability(
        self,
        data: dict[str, Any],
        *,
        verdict: str,
        findings: dict[str, dict[str, Any]],
        required: bool,
    ) -> None:
        rows = data.get("governance_traceability")
        if rows is None:
            if required:
                raise ProtocolError(
                    "New Review results need governance_traceability covering applicable "
                    "AGENTS.md, Constitution, policy, ADR, and Plan constraints."
                )
            return
        if not isinstance(rows, list) or not rows:
            raise ProtocolError(
                "Review governance_traceability must be a nonempty row list."
            )
        for row in rows:
            if not isinstance(row, dict) or set(row) != GOVERNANCE_TRACEABILITY_KEYS:
                raise ProtocolError(
                    "Every governance_traceability row must contain source, authority, "
                    "clause, requirement, dimension, applies_to, assessment, evidence, "
                    "finding_ids, and note."
                )
            for field in (
                "source", "authority", "clause", "requirement", "dimension",
                "assessment", "note",
            ):
                if not isinstance(row[field], str) or not row[field].strip():
                    raise ProtocolError(
                        f"Governance traceability field {field} must be a nonempty string."
                    )
            if row["authority"] not in GOVERNANCE_AUTHORITIES:
                raise ProtocolError("Governance traceability authority is unknown.")
            if row["dimension"] not in DIMENSIONS:
                raise ProtocolError("Governance traceability dimension is unknown.")
            if row["assessment"] not in GOVERNANCE_ASSESSMENTS:
                raise ProtocolError("Governance traceability assessment is unknown.")
            for field in ("applies_to", "evidence", "finding_ids"):
                if not isinstance(row[field], list) or any(
                    not isinstance(item, str) or not item.strip()
                    for item in row[field]
                ):
                    raise ProtocolError(
                        f"Governance traceability {field} must be a list of nonempty strings."
                    )
            if not row["applies_to"]:
                raise ProtocolError(
                    "Every governance_traceability row needs at least one affected path or surface."
                )
            if row["assessment"] != "unavailable" and not row["evidence"]:
                raise ProtocolError(
                    "Governance traceability needs concrete evidence for "
                    f"{row['assessment']} rows."
                )
            for finding_id in row["finding_ids"]:
                if finding_id not in findings:
                    raise ProtocolError(
                        f"Governance traceability references unknown finding {finding_id}."
                    )
            dimension = data["dimensions"][row["dimension"]]
            if row["assessment"] == "violation":
                unresolved_blocking = any(
                    findings[finding_id].get("blocking") is True
                    and findings[finding_id].get("status") in {"open", "fixed-pending-review"}
                    for finding_id in row["finding_ids"]
                )
                if not unresolved_blocking:
                    raise ProtocolError(
                        "A governance violation needs an unresolved blocking native finding."
                    )
                if verdict != "blocked" or dimension != "blocked":
                    raise ProtocolError(
                        "A governance violation requires a blocked named dimension and overall Review."
                    )
            elif row["assessment"] == "unavailable":
                if verdict == "pass" or dimension == "pass":
                    raise ProtocolError(
                        "Unavailable governance evidence prevents pass in its dimension and overall Review."
                    )

    def _validate_acceptance_traceability(
        self,
        state: dict[str, Any],
        data: dict[str, Any],
        *,
        verdict: str,
        dynamic: bool,
    ) -> None:
        gate = self.requirement_test_gate()
        rows = data.get("acceptance_traceability")
        criteria = self._feature_acceptance_ids(state)
        if rows is None:
            if dynamic and verdict == "pass" and criteria:
                raise ProtocolError(
                    "Feature Review pass needs one acceptance_traceability row for every identified criterion: "
                    + ", ".join(sorted(criteria))
                )
            return
        if state.get("lane") != "feature":
            raise ProtocolError("acceptance_traceability is valid only for Feature Review.")
        if not isinstance(rows, list) or not rows:
            if criteria:
                raise ProtocolError("Feature acceptance_traceability must be a nonempty row list.")
            return
        required = {
            "id", "source", "criterion", "implementation", "test_decision",
            "existing_test", "new_regression_reason", "test_case", "command",
            "result", "relevance", "snapshot", "status", "evidence", "note",
        }
        decisions = {"reuse", "extend", "new-regression", "not-applicable"}
        results = {"pass", "fail", "skipped", "not-run", "not-applicable"}
        relevances = {"direct", "indirect", "unrelated", "unknown"}
        snapshots = {"current", "stale", "unavailable"}
        statuses = {"verified", "skipped", "unrelated-pass", "stale-snapshot", "failed", "not-run", "not-applicable"}
        identifiers: set[str] = set()
        for row in rows:
            if not isinstance(row, dict) or set(row) != required:
                raise ProtocolError(
                    "Every acceptance_traceability row must contain the exact criterion, implementation, test, result, status, evidence, and note fields."
                )
            identifier = row["id"]
            if not isinstance(identifier, str) or not identifier.strip() or any(character.isspace() for character in identifier):
                raise ProtocolError("Acceptance traceability IDs must be unique nonempty tokens.")
            identifier = identifier.strip().upper().replace("_", "-")
            if identifier in identifiers:
                raise ProtocolError(f"Acceptance traceability contains duplicate ID {identifier}.")
            identifiers.add(identifier)
            for field in ("source", "criterion", "existing_test", "new_regression_reason", "test_case", "command", "note"):
                if not isinstance(row[field], str) or not row[field].strip():
                    raise ProtocolError(f"Acceptance traceability field {field} must be a nonempty string.")
            implementation = row["implementation"]
            if not isinstance(implementation, list) or not implementation or any(
                not isinstance(item, str) or not item.strip() for item in implementation
            ):
                raise ProtocolError("Acceptance traceability implementation must be a nonempty path/symbol list.")
            if row["test_decision"] not in decisions:
                raise ProtocolError("Acceptance traceability test_decision is unknown.")
            if row["result"] not in results or row["relevance"] not in relevances or row["snapshot"] not in snapshots or row["status"] not in statuses:
                raise ProtocolError("Acceptance traceability result, relevance, snapshot, or status is unknown.")
            evidence = row["evidence"]
            if not isinstance(evidence, list):
                raise ProtocolError("Acceptance traceability evidence must be a list of exact references.")
            for reference in evidence:
                self.reference(reference)
            decision = row["test_decision"]
            if decision == "reuse" and row["existing_test"].strip().lower() in {"", "none", "n/a"}:
                raise ProtocolError(f"Acceptance row {identifier} marked reuse without an existing test.")
            if decision == "new-regression" and row["existing_test"].strip().lower() not in {"none", "n/a"}:
                raise ProtocolError(f"Acceptance row {identifier} marked new-regression but retains an existing test.")
            if decision in {"new-regression", "extend", "not-applicable"} and row["new_regression_reason"].strip().lower() in {"", "none", "n/a"}:
                raise ProtocolError(f"Acceptance row {identifier} needs its concrete test decision reason.")
            if (
                gate["mode"] == "required"
                and not gate["allow_not_applicable"]
                and (decision == "not-applicable" or row["status"] == "not-applicable")
            ):
                raise ProtocolError(
                    f"Requirement/test gate requires a concrete test for acceptance row {identifier}."
                )
            if row["status"] == "verified":
                if row["result"] != "pass" or row["relevance"] not in {"direct", "indirect"} or row["snapshot"] != "current" or not evidence:
                    raise ProtocolError(f"Acceptance row {identifier} cannot be verified without relevant current passing evidence.")
            elif row["status"] == "skipped" and row["result"] != "skipped":
                raise ProtocolError(f"Acceptance row {identifier} skipped status conflicts with its result.")
            elif row["status"] == "unrelated-pass" and (row["result"] != "pass" or row["relevance"] != "unrelated"):
                raise ProtocolError(f"Acceptance row {identifier} unrelated-pass status conflicts with its result/relevance.")
            elif row["status"] == "stale-snapshot" and row["snapshot"] != "stale":
                raise ProtocolError(f"Acceptance row {identifier} stale-snapshot status needs snapshot: stale.")
            elif row["status"] == "failed" and row["result"] != "fail":
                raise ProtocolError(f"Acceptance row {identifier} failed status conflicts with its result.")
            elif row["status"] == "not-run" and row["result"] != "not-run":
                raise ProtocolError(f"Acceptance row {identifier} not-run status conflicts with its result.")
            elif row["status"] == "not-applicable" and row["result"] != "not-applicable":
                raise ProtocolError(f"Acceptance row {identifier} not-applicable status conflicts with its result.")
        if criteria and identifiers != criteria:
            missing = sorted(criteria - identifiers)
            extra = sorted(identifiers - criteria)
            parts = []
            if missing:
                parts.append("missing " + ", ".join(missing))
            if extra:
                parts.append("unexpected " + ", ".join(extra))
            raise ProtocolError("Acceptance traceability IDs do not match the approved Feature criteria: " + "; ".join(parts))
        if dynamic and verdict == "pass":
            allowed = {"verified"}
            if gate["mode"] != "required" or gate["allow_not_applicable"]:
                allowed.add("not-applicable")
            gaps = [row["id"] for row in rows if row["status"] not in allowed]
            if gaps:
                raise ProtocolError(
                    "Feature Review cannot pass with unverified acceptance criteria: " + ", ".join(gaps)
                )

    def validate_data(
        self,
        state: dict[str, Any],
        stage: str,
        result: dict[str, Any],
        pending: dict[str, Any],
        *,
        dynamic: bool = True,
        structural_only: bool = False,
        require_governance: bool = False,
    ) -> None:
        data = result.get("data")
        verdict = result.get("verdict")
        if not isinstance(data, dict) or verdict not in VERDICTS[stage]:
            raise ProtocolError(f"Malformed {stage} verdict/data.")
        if stage == "quality":
            checks = data.get("checks")
            if not isinstance(checks, list):
                raise ProtocolError("Quality needs original per-check execution evidence.")
            if not checks and (verdict != "pass" or data.get("applicability") != "not-applicable" or not isinstance(data.get("reason"), str) or not data["reason"].strip()):
                raise ProtocolError("Quality needs original per-check evidence or an explicit policy-backed not-applicable pass.")
            for check in checks:
                if not isinstance(check, dict) or not isinstance(check.get("command"), str) or not check["command"].strip():
                    raise ProtocolError("Quality check command is missing.")
                if type(check.get("exit_code")) is not int:
                    raise ProtocolError("Quality exit codes must be integers.")
                self.reference(check.get("evidence"))
                if verdict == "pass" and check["exit_code"] != 0:
                    raise ProtocolError("A failing mechanical check cannot produce Quality pass.")
            if verdict == "pass" and not structural_only:
                requirements = self._quality_requirements(state)
                expected_commands = requirements["commands"]
                if expected_commands:
                    declared = data.get("required_checks")
                    if declared != expected_commands:
                        raise ProtocolError(
                            "Quality required_checks must match every applicable configured command: "
                            + ", ".join(expected_commands)
                        )
                    actual_commands = [
                        check["command"]
                        for check in checks
                        if isinstance(check, dict) and isinstance(check.get("command"), str)
                    ]
                    missing = [
                        expected for expected in expected_commands
                        if not any(self._quality_command_matches(expected, actual) for actual in actual_commands)
                    ]
                    if missing:
                        raise ProtocolError(
                            "Quality is missing configured checks: " + ", ".join(missing)
                        )
                    tests_required = bool(requirements["test_commands"])
                    if data.get("tests_required") is not tests_required:
                        raise ProtocolError(
                            "Quality tests_required must match the applicable profile test commands."
                        )
            if verdict == "pass" and not structural_only:
                self.validate_quality_tests(data)
        if stage in {"standards", "analyze", "review"}:
            if data.get("coverage") not in {"complete", "incomplete"}:
                raise ProtocolError("Record complete/incomplete coverage explicitly.")
            if verdict == "pass" and data["coverage"] != "complete":
                raise ProtocolError("Incomplete coverage cannot pass.")
        if stage == "review":
            self._validate_acceptance_traceability(
                state,
                data,
                verdict=verdict,
                dynamic=dynamic,
            )
            dimensions = data.get("dimensions")
            if not isinstance(dimensions, dict) or set(dimensions) != DIMENSIONS:
                raise ProtocolError("Review must account for all six dimensions.")
            if any(value not in {"pass", "blocked", "incomplete"} for value in dimensions.values()):
                raise ProtocolError("Invalid per-dimension verdict.")
            findings = data.get("findings")
            if not isinstance(findings, list) or type(data.get("repairable")) is not bool:
                raise ProtocolError("Review needs finding states and an explicit repairable flag.")
            known: dict[str, dict[str, Any]] = {}
            for finding in findings:
                if not isinstance(finding, dict) or not isinstance(finding.get("id"), str) or not finding["id"]:
                    raise ProtocolError("Every finding needs a stable id.")
                if finding["id"] in known or finding.get("status") not in {"open", "fixed-pending-review", "resolved", "dismissed"}:
                    raise ProtocolError("Duplicate finding or invalid finding lifecycle.")
                if type(finding.get("blocking")) is not bool:
                    raise ProtocolError("Finding blocking must be a boolean.")
                if finding["status"] in {"resolved", "dismissed"}:
                    self.reference(finding.get("evidence"))
                elif "evidence" in finding:
                    self.reference(finding["evidence"])
                known[finding["id"]] = finding
            previous_result = state.get("outgoing_review") if result.get("scope") == "outgoing-diff" else None
            if previous_result is None:
                previous_result = state["stages"].get("review")
            if previous_result is result or (isinstance(previous_result, dict) and (previous_result.get("ticket") == result.get("ticket") or previous_result.get("scope") != result.get("scope"))):
                previous_result = None
            previous = previous_result.get("data", {}).get("findings", []) if isinstance(previous_result, dict) else []
            for item in previous:
                if item.get("status") not in {"open", "fixed-pending-review"}:
                    continue
                current = known.get(item.get("id"))
                if current is None:
                    raise ProtocolError("An earlier unresolved finding disappeared; account for its disposition explicitly.")
                if item.get("blocking") is True and current.get("status") in {"open", "fixed-pending-review"} and current.get("blocking") is not True:
                    raise ProtocolError("A prior blocking finding cannot become nonblocking while open; record evidenced resolution or dismissal.")
            independence = data.get("independence")
            if independence not in {"independent", "accepted-self-review", "self-review"}:
                raise ProtocolError("Record actual review independence.")
            if independence == "accepted-self-review":
                self.reference(data.get("acceptance"))
            self._validate_governance_traceability(
                data,
                verdict=verdict,
                findings=known,
                required=require_governance,
            )
            self._validate_adr_review(result, pending, dynamic=dynamic, stored="input_snapshot" in result)
            if verdict == "pass":
                if independence == "self-review" or any(value != "pass" for value in dimensions.values()):
                    raise ProtocolError("Review cannot pass with an unaccepted self-review or failing dimension.")
                if any(item["blocking"] and item["status"] in {"open", "fixed-pending-review"} for item in findings):
                    raise ProtocolError("Unresolved blockers prevent Review pass.")
                dependencies = data.get("dependencies")
                dependency_keys = {"stage", "ticket", "input_fingerprint", "verdict", "report", "native_receipt"}
                if not isinstance(dependencies, dict) or set(dependencies) != {"quality", "standards"}:
                    raise ProtocolError("Review pass needs exact Quality and Standards dependency receipts.")
                for stage_name in ("quality", "standards"):
                    dependency = dependencies[stage_name]
                    if not isinstance(dependency, dict) or set(dependency) != dependency_keys or dependency.get("stage") != stage_name or dependency.get("verdict") != "pass":
                        raise ProtocolError("Review pass dependency receipt shape is malformed.")
                    if not isinstance(dependency.get("ticket"), str) or not HASH.fullmatch(dependency.get("input_fingerprint", "")):
                        raise ProtocolError("Review pass dependency receipt identity is malformed.")
                    self.reference(dependency["report"])
                    self.reference(dependency["native_receipt"])
                    # A persisted old Review may become stale when Quality or
                    # Standards is refreshed. Loading it must remain possible
                    # so the pending owner can be recovered; only a new record
                    # or a current/require check demands exact equality.
                    if not structural_only:
                        owner = state["stages"].get(stage_name)
                        if not isinstance(owner, dict) or owner.get("verdict") != "pass" or dependency != self._dependency_receipt(owner):
                            raise ProtocolError("Review pass dependency receipt is not the exact current owner result.")
                        if dynamic and not self.current(state, stage_name, "pass"):
                            raise ProtocolError("Review pass needs current Quality and Standards owner evidence.")
        if stage == "converge":
            try:
                before = base64.b64decode(pending["tasks_before_b64"], validate=True)
            except (KeyError, ValueError, TypeError) as exc:
                raise ProtocolError("Convergence input has no valid byte-exact queue snapshot; begin it again.") from exc
            if digest(before) != pending.get("tasks_before_sha256"):
                raise ProtocolError("Convergence input queue fingerprint is corrupt; recover the original ticket.")
            appended = data.get("appended_tasks")
            if not isinstance(appended, list) or any(not isinstance(item, str) or not item for item in appended) or len(appended) != len(set(appended)):
                raise ProtocolError("Convergence needs a unique exact appended Task ID list.")
            if dynamic:
                tasks_path = self.bound_file(state, "tasks")
                current_bytes = tasks_path.read_bytes()
                if not current_bytes.startswith(before):
                    raise ProtocolError("Converge may append tasks, never rewrite earlier queue contents.")
                try:
                    before_text = before.decode("utf-8")
                    appended_text = current_bytes[len(before):].decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise ProtocolError("tasks.md must remain valid UTF-8 for append-only TaskID validation.") from exc
                old_ids = {match[1] for match in TASK.findall(before_text)}
                appended_matches = TASK.findall(appended_text)
                actual = [match[1] for match in appended_matches]
                if len(actual) != len(set(actual)) or old_ids.intersection(actual) or data.get("appended_tasks") != actual:
                    raise ProtocolError("Convergence result does not match the actual appended Task IDs.")
                if verdict == "tasks-appended" and (not actual or any(mark != " " for mark, _ in appended_matches)):
                    raise ProtocolError("tasks-appended may append only new unchecked Task IDs; Ralph must own their completion.")
                if verdict == "converged":
                    if current_bytes != before:
                        raise ProtocolError("Converged must leave tasks.md byte-equivalent.")
                    if any(mark == " " for mark, _ in TASK.findall(before_text)):
                        raise ProtocolError("Converged requires zero unchecked bound Tasks; run Ralph before convergence can close.")
                    if self.closure_mode(state) == "batch":
                        self.audit_task_implementation(state)
                    else:
                        self.audit_task_closure(state)
        if stage == "clarify" and type(data.get("needs_approval")) is not bool:
            raise ProtocolError("Clarify must explicitly identify a real approval decision.")
        if stage == "simplify":
            candidates = data.get("candidates")
            if not isinstance(candidates, list) or any(not isinstance(item, str) or not item.strip() for item in candidates) or len(set(candidates)) != len(candidates):
                raise ProtocolError("Simplify needs a unique candidate ID array.")
            if (verdict == "none" and candidates) or (verdict == "candidates" and not candidates):
                raise ProtocolError("Simplification verdict and candidate list disagree.")
        if stage == "simplify-verify":
            accepted = self.accepted_candidates(state)
            if data.get("accepted_candidates") != accepted:
                raise ProtocolError("Simplify Verify must cover exactly the candidate IDs accepted by this run's gate.")
            if verdict == "not-applicable" and accepted:
                raise ProtocolError("Accepted simplifications need actual verification; not-applicable cannot close them.")
        if stage == "checkpoint":
            if state["lane"] != "feature":
                raise ProtocolError("Only the Feature lane uses a planning-to-execution checkpoint.")
            if data.get("planning_stage") not in {"initial", "converge", "simplify", "outgoing-repair"}:
                raise ProtocolError("Record the actual Core planning stage at the checkpoint.")
            approved = data.get("approved_paths")
            if not isinstance(approved, list) or not approved or any(not isinstance(item, str) for item in approved) or len(set(approved)) != len(approved):
                raise ProtocolError("Planning checkpoint needs an exact nonempty approved path list.")
            manifest = self._planning_manifest(
                state,
                manifest_path=pending.get("planning_manifest_path") if isinstance(pending, dict) else None,
            )
            manifest_entries = {entry["path"]: entry["source_owner"] for entry in manifest["paths"]}
            if any(item not in manifest_entries for item in approved):
                raise ProtocolError("Checkpoint approved_paths must be a subset of the exact native planning-input manifest.")
            for item in approved:
                path = self.inside(item)
                if self.relative(path) != item or "*" in item or not path.is_file() or path.is_symlink() or path.is_relative_to(self.local):
                    raise ProtocolError("Approved planning paths must be existing normalized non-symlink files outside runtime bookkeeping.")
                if not self._planning_path_allowed(state, item, manifest_entries[item], require_proposed=dynamic):
                    raise ProtocolError("Approved planning path is outside the actual Core output/Proposed ADR/design-approved decision document allowlist.")
            branch = data.get("branch")
            base_head = data.get("base_head")
            if not isinstance(branch, str) or not branch.strip() or not isinstance(base_head, str) or not GIT_OBJECT.fullmatch(base_head):
                raise ProtocolError("Planning checkpoint branch/base identity is malformed.")
            if dynamic and (self.git("branch", "--show-current").decode().strip() != branch or base_head != pending["snapshot"]["head"]):
                raise ProtocolError("Planning checkpoint branch/base does not match the actual entry identity.")
            authorization = data.get("authorization")
            if isinstance(authorization, str):
                if not authorization.strip():
                    raise ProtocolError("Planning checkpoint authorization is empty.")
            elif isinstance(authorization, dict):
                if not isinstance(authorization.get("statement"), str) or not authorization["statement"].strip():
                    raise ProtocolError("Planning checkpoint authorization needs a statement.")
                if "evidence" in authorization:
                    self.reference(authorization["evidence"])
            else:
                raise ProtocolError("Planning checkpoint must cite the project's Git authorization or actual user decision.")
            if verdict == "pass" and not structural_only:
                dirty = self.execution_dirty_paths()
                if dirty:
                    raise ProtocolError("Planning checkpoint has a dirty execution entry; commit only authorized planning paths or recover:\n" + "\n".join(dirty))
                analyze = state["stages"].get("analyze", {})
                if analyze.get("verdict") != "pass" or analyze.get("output_fingerprint") != pending["snapshot"]["fingerprint"]:
                    raise ProtocolError("Planning checkpoint requires a current passing Analyze result for the exact entry snapshot.")
                if "analyze_fingerprint" in data and data["analyze_fingerprint"] != analyze.get("output_fingerprint"):
                    raise ProtocolError("Planning checkpoint Analyze association is not exact.")
                if "content_fingerprint" in data and data["content_fingerprint"] != pending["snapshot"]["fingerprint"]:
                    raise ProtocolError("Planning checkpoint content fingerprint is not the exact entry snapshot.")
                self.references_current(analyze)
                current_head = self.git("rev-parse", "HEAD").decode().strip()
                if current_head != pending["snapshot"]["head"]:
                    self.git("merge-base", "--is-ancestor", pending["snapshot"]["head"], current_head)
                    changed = {os.fsdecode(item).replace("\\", "/") for item in self.git("diff", "--name-only", "-z", pending["snapshot"]["head"], current_head).split(b"\0") if item}
                    if changed - set(approved):
                        raise ProtocolError("Planning commit included paths outside the explicit approved set: " + ", ".join(sorted(changed - set(approved))))

    def record(
        self,
        stage: str,
        file: str | None = None,
        operation_id: str | None = None,
        planning_manifest: str | None = None,
    ) -> dict[str, Any]:
        state = self.load()
        result_name = file or f".specify/delivery/{self.run}/runtime/result-{stage}.json"
        request = self._operation_request(
            "record",
            {"stage": stage, "file": result_name, "planning_manifest": planning_manifest},
        )
        replay = self._operation_replay(state, operation_id, "record", request)
        if replay is not None:
            return replay
        pending = state["pending"].get(stage)
        if not pending:
            raise ProtocolError(f"No pending {stage} input; begin the owner stage before recording it.")
        manifest_path: Path | None = None
        if stage == "checkpoint":
            manifest_path = self._checkpoint_manifest_path(pending, planning_manifest)
            pending["planning_manifest_path"] = self.relative(manifest_path)
        path = self.inside(file) if file else self.local / f"result-{stage}.json"
        if not path.is_relative_to(self.local) or path.is_symlink():
            raise ProtocolError("Normalized results must stay in this run's non-symlink runtime directory.")
        result = read_json(path)
        if set(result) != RESULT_INPUT_KEYS:
            raise ProtocolError("Normalized result must use the exact envelope keys including scope and native_receipt.")
        for key in ("schema_version", "delivery_run", "lane", "stage", "scope", "ticket", "input_fingerprint"):
            if result.get(key) != pending[key]:
                raise ProtocolError(f"Result {key} does not match the original pending input.")
        if self.inside(result["report"]["path"]) == path:
            raise ProtocolError("A normalized result cannot use itself as native evidence.")
        # A no-candidate Simplify report is operational bookkeeping. Exclude it
        # from this result's output snapshot so its own freshness check uses the
        # same canonical inputs as every later consumer.
        simplify_noop = (
            isinstance(result.get("data"), dict)
            and result["data"].get("candidates") == []
            if stage == "simplify"
            else None
        )
        now = self.snapshot(state, simplify_noop=simplify_noop)
        before = pending["snapshot"]
        if now["head"] != before["head"] and stage != "checkpoint":
            raise ProtocolError("Owner stage changed HEAD; recover and begin against the actual execution identity.")
        changed = self._changed_snapshot_paths(before, now)
        allowed: set[str] = set()
        if stage == "converge":
            allowed.add(state["bindings"].get("tasks"))
        if stage == "clarify":
            allowed.add(state["bindings"].get("spec"))
            checklist = state["bindings"].get("clarification_checklist")
            if isinstance(checklist, str):
                allowed.add(checklist)
                if checklist in changed:
                    old_bytes = pending.get("checklist_before_b64")
                    if not isinstance(old_bytes, str):
                        raise ProtocolError("Clarify changed its checklist without an exact bound preimage.")
                    try:
                        original = base64.b64decode(old_bytes, validate=True)
                    except (ValueError, TypeError) as exc:
                        raise ProtocolError("Clarify checklist preimage is malformed; recover the original ticket.") from exc
                    if not self._checklist_only_checkbox_changes(original, self.inside(checklist).read_bytes()):
                        raise ProtocolError("Clarify may change only checkbox marks in the exact bound checklists/requirements.md file.")
        if stage == "simplify":
            allowed.add(f".specify/delivery/{self.run}/simplifications.md")
        if stage == "checkpoint":
            approved = result.get("data", {}).get("approved_paths", []) if isinstance(result.get("data"), dict) else []
            allowed.update(approved if isinstance(approved, list) else [])
        if changed - allowed:
            raise ProtocolError("Owner result is stale or edited undeclared source/input paths: " + ", ".join(sorted(changed - allowed)))
        self._validate_result_shape(state, stage, result, stored=False, dynamic=True)
        self.references_current(result)
        stored = {
            **result,
            "input_snapshot": pending["snapshot"],
            "output_fingerprint": now["fingerprint"],
            "output_snapshot": now,
        }
        if stage == "checkpoint":
            if manifest_path is None:
                raise ProtocolError("Checkpoint record did not resolve its ticket-specific planning manifest.")
            manifest_ref = {"path": self.relative(manifest_path), "sha256": digest(manifest_path.read_bytes())}
            self.reference(manifest_ref)
            stored["planning_manifest"] = manifest_ref
            if result["verdict"] == "pass":
                analyze = state["stages"].get("analyze")
                approved = result["data"].get("approved_paths")
                if not isinstance(analyze, dict) or not isinstance(approved, list):
                    raise ProtocolError("Passing planning checkpoint needs the exact Analyze owner result and approved path set.")
                association = {
                    "checkpoint_ticket": result["ticket"],
                    "analyze_ticket": analyze["ticket"],
                    "analyze_output_fingerprint": analyze["output_fingerprint"],
                    "prior_head": pending["snapshot"]["head"],
                    "new_head": now["head"],
                    "approved_paths": list(approved),
                    "report": result["report"],
                    "native_receipt": result["native_receipt"],
                }
                self._validate_checkpoint_association(association, state)
                stored["checkpoint_association"] = association
                state.setdefault("checkpoint_history", []).append(association)
        if stage == "converge":
            stored["tasks_before_b64"] = pending.get("tasks_before_b64")
            stored["tasks_before_sha256"] = pending.get("tasks_before_sha256")
        if operation_id is not None:
            stored["operation_id"] = self._operation_id(operation_id)
        state["stages"][stage] = stored
        if stage == "review" and stored.get("scope") == "outgoing-diff":
            # Task reviews during a repair must not erase unresolved integrated
            # findings before the next outgoing-diff reviewer reconciles them.
            state["outgoing_review"] = stored
        del state["pending"][stage]
        self._telemetry_complete(state, stage)
        state["phase"] = "verification" if stage in {"quality", "standards", "review"} else "planning"
        self._operation_store(state, operation_id, "record", request, stored)
        self.save(state)
        return stored

    def budget(self, state: dict[str, Any], kind: str, scope: str) -> dict[str, Any]:
        if kind not in {"review", "convergence"}:
            raise ProtocolError("Unknown bounded pass kind.")
        safe_id(scope)
        return state["attempts"].setdefault(f"{kind}:{scope}", {"used": 0, "pending": None})

    def reserve(self, kind: str, scope: str, resume: int | None = None, operation_id: str | None = None) -> dict[str, Any]:
        if isinstance(resume, bool):
            raise ProtocolError("Reserve recovery requires the explicit pending attempt number; bare --resume cannot select attempt 1.")
        state = self.load()
        request = self._operation_request("reserve", {"kind": kind, "scope": scope, "resume": resume})
        replay = self._operation_replay(state, operation_id, "reserve", request)
        budget = self.budget(state, kind, scope)
        if replay is not None:
            if budget["pending"] != replay.get("attempt"):
                raise ProtocolError("The original reservation is no longer pending; inspect status instead of dispatching another repair.")
            return replay
        cap = self.limits()[kind]
        if resume is not None:
            if budget["pending"] != resume:
                raise ProtocolError("Resume must name the original unfinished reservation.")
            result = {"attempt": resume, "cap": cap, "resumed": True}
            self._operation_store(state, operation_id, "reserve", request, result)
            if operation_id is not None:
                self.save(state)
            return result
        if budget["pending"] is not None:
            if operation_id is not None and budget.get("operation_id") == operation_id:
                result = {"attempt": budget["pending"], "cap": cap, "resumed": True}
                self._operation_store(state, operation_id, "reserve", request, result)
                self.save(state)
                return result
            raise ProtocolError(f"Attempt {budget['pending']} is unfinished; resume it instead of allocating another.")
        if budget["used"] >= cap:
            raise ProtocolError(f"{kind} budget exhausted ({budget['used']}/{cap}); retain blockers and request a bounded recovery decision.")
        budget["used"] += 1
        budget["pending"] = budget["used"]
        if operation_id is not None:
            budget["operation_id"] = self._operation_id(operation_id)
        self._ensure_telemetry(state)["repair"]["reserved"] += 1
        result = {"attempt": budget["pending"], "cap": cap, "resumed": False}
        self._operation_store(state, operation_id, "reserve", request, result)
        self.save(state)
        return result

    def complete(self, kind: str, scope: str, attempt: int, operation_id: str | None = None) -> dict[str, Any]:
        state = self.load()
        request = self._operation_request("complete", {"kind": kind, "scope": scope, "attempt": attempt})
        replay = self._operation_replay(state, operation_id, "complete", request)
        if replay is not None:
            return replay
        budget = self.budget(state, kind, scope)
        if budget["pending"] != attempt:
            raise ProtocolError("Completion must match the reserved attempt; do not clear another pending pass.")
        budget["pending"] = None
        budget.pop("operation_id", None)
        if kind == "review":
            repair = self._ensure_telemetry(state)["repair"]
            repair["completed"] += 1
            review = state.get("stages", {}).get("review")
            if isinstance(review, dict) and review.get("verdict") == "pass":
                repair["resolved"] += 1
        result = dict(budget)
        self._operation_store(state, operation_id, "complete", request, result)
        self.save(state)
        return result

    def dispatch_review_fix(self, workflow_run: str, attempt: int, slots: int) -> dict[str, Any]:
        if not workflow_run or type(attempt) is not int or type(slots) is not int or not 1 <= attempt <= slots <= 3:
            raise ProtocolError("Review dispatch needs its Workflow run and reserved attempt number.")
        with self._exclusive_lock(self.local / "review-dispatch.lock", "This Delivery run already has a repair dispatch in progress; wait for the original attempt."):
            state = self.load()
            if self.budget(state, "review", "outgoing-diff")["pending"] != attempt:
                raise ProtocolError("Review dispatch must use the pending outgoing-diff attempt.")
            engine = self._workflow_state(workflow_run)
            inputs = engine["inputs"]
            lane = state["lane"]
            request = inputs.get({"feature": "spec", "bugfix": "report", "lightweight": "change"}[lane])
            integration = inputs.get("integration")
            if not isinstance(request, str) or not isinstance(integration, str):
                raise ProtocolError("Review dispatch needs the original request and integration from the Workflow checkpoint.")
            attempt_dir = self.inside(self.local / f"review-dispatch-{attempt}")
            outcome_path = self.inside(attempt_dir / "outcome.json")
            definition_path = self.inside(attempt_dir / "workflow.yml")
            workflow_id = f"sd-review-fix-{digest(encoded([self.run, attempt]))[:20]}"
            recovery = definition_path.is_file()
            if outcome_path.is_file():
                try:
                    outcome = read_json(outcome_path)
                except ProtocolError:
                    outcome = {}
                if outcome.get("workflow_id") == workflow_id and outcome.get("status") == "completed":
                    return {"attempt": attempt, "dispatch": "completed", "reused": True}

            run_dir = self.relative(self.directory)
            arguments = [f"delivery_run={self.run}", f"lane={lane}", "scope=outgoing-diff", f"repair_slots={slots}", f"attempt={attempt}"]
            if lane == "feature":
                approvals = state["approvals"]
                if any(approvals.get(name, {}).get("choice") != "approve" for name in ("design", "execution")):
                    raise ProtocolError("Feature repair needs this run's recorded design and execution approvals.")
                arguments.extend((
                    "design_approval=approve", "checkpoint_stage=outgoing-repair",
                    f"exploration={run_dir}/exploration.md", f"slices={run_dir}/slices.md",
                    "slice_approval=approve", f"with_docs_sync={json.dumps(inputs.get('with_docs_sync', True))}",
                ))
            if recovery:
                arguments.append("resume_attempt=true")
            arguments.append(request)
            # Use the normal Spec Kit integration dispatch while holding the
            # lock. A completed JSON outcome survives loss of the parent step.
            atomic_json(definition_path, {
                "schema_version": "1.0",
                "workflow": {"id": workflow_id, "name": "SD Review Fix", "version": "1.0.0", "description": "Execute the pending review repair."},
                "inputs": {"repair_args": {"type": "string", "required": True}},
                "steps": [{
                    "id": "repair", "command": "speckit.delivery.review-fix", "integration": integration,
                    "capture": True, "timeout": 1500,
                    "input": {"args": "{{ inputs.repair_args }}"},
                }],
            })
            with outcome_path.open("wb") as stdout:
                dispatched = subprocess.run(
                    ["specify", "workflow", "run", str(definition_path), "--json", "--input", f"repair_args={' '.join(arguments)}"],
                    cwd=self.root, stdin=subprocess.DEVNULL, stdout=stdout,
                )
            if dispatched.returncode != 0:
                raise ProtocolError(f"Review repair was interrupted or failed; resume the same Workflow at attempt {attempt}.")
            outcome = read_json(outcome_path)
            if (outcome.get("workflow_id"), outcome.get("status")) != (workflow_id, "completed"):
                raise ProtocolError(f"Repair dispatch did not complete; recover attempt {attempt}.")
            return {"attempt": attempt, "dispatch": "completed", "reused": False}

    def needs(self, kind: str) -> bool:
        state = self.load()
        if kind in {"review", "quality", "standards"}:
            return not self.current(state, kind, "pass", scope="outgoing-diff" if kind == "review" else None)
        if kind == "accepted-simplification":
            return bool(self.accepted_candidates(state))
        if kind == "simplification-verification":
            return bool(self.accepted_candidates(state)) and not self.current(state, "simplify-verify", "pass")
        if kind == "repair":
            if self.current(state, "review", "pass"):
                return False
            if not self.current(state, "review", "blocked"):
                raise ProtocolError("A current complete blocked Review is required before repair; refresh coverage/evidence first.")
            data = state["stages"]["review"]["data"]
            if not data["repairable"] or not any(item["blocking"] and item["status"] == "open" for item in data["findings"]):
                raise ProtocolError("No confirmed repairable blocker; recover evidence or scope instead of editing speculatively.")
            budget = self.budget(state, "review", "outgoing-diff")
            return budget["pending"] is not None or budget["used"] < self.limits()["review"]
        if kind == "convergence":
            if self.current(state, "converge", "converged"):
                return False
            if not self.current(state, "converge", "tasks-appended"):
                raise ProtocolError("Run the Core convergence assessment and record its current result first.")
            budget = self.budget(state, "convergence", "outgoing-diff")
            return budget["pending"] is not None or budget["used"] < self.limits()["convergence"]
        if kind in {"clarification", "simplification"}:
            stage = "clarify" if kind == "clarification" else "simplify"
            if not self.current(state, stage):
                raise ProtocolError(f"Missing or stale {stage} result; collect the owner result before deciding to skip.")
            result = state["stages"][stage]
            if result["verdict"] == "blocked":
                raise ProtocolError(f"{stage} is blocked; resolve its findings before proceeding.")
            return result["data"]["needs_approval"] if stage == "clarify" else bool(result["data"]["candidates"])
        if kind == "tasks":
            return any(mark == " " for mark, _ in TASK.findall(self.bound_file(state, "tasks").read_text(encoding="utf-8")))
        raise ProtocolError("Unknown conditional dispatch kind.")

    def _validate_handoff_evidence(self, header: dict[str, str], state: dict[str, Any]) -> None:
        required = (
            "reviewed_head",
            "original_pr_head",
            "content_fingerprint",
            "requirements_fingerprint",
            "repository_checks",
        )
        missing = [name for name in required if not header.get(name, "").strip()]
        if missing:
            raise ProtocolError(
                "Evidence is missing handoff metadata: " + ", ".join(missing)
                + ". Re-run Evidence with the complete current validation snapshot."
            )
        reviewed_head = header["reviewed_head"].strip()
        if not GIT_OBJECT.fullmatch(reviewed_head):
            raise ProtocolError("Evidence reviewed_head must be a full Git commit ID.")
        original_pr_head = header["original_pr_head"].strip().lower()
        if original_pr_head not in {"pending", "not-yet-published"} and not GIT_OBJECT.fullmatch(original_pr_head):
            raise ProtocolError("Evidence original_pr_head must be pending, not-yet-published, or a full Git commit ID.")
        for name in ("content_fingerprint", "requirements_fingerprint"):
            if len(header[name].strip()) < 8:
                raise ProtocolError(f"Evidence {name} must contain a nonempty deterministic identity.")

    def _observe_evidence(self, state: dict[str, Any], *, strict: bool = False) -> dict[str, str]:
        path = self.directory / "evidence.md"
        if not path.is_file() or path.is_symlink():
            raise ProtocolError("Canonical same-run evidence is missing; run Evidence before handoff.")
        header = fields(path)
        if header.get("delivery_run") != self.run or header.get("lane") != state["lane"]:
            raise ProtocolError("Canonical same-run evidence is missing or has another identity; run Evidence before handoff.")
        if strict:
            self._validate_handoff_evidence(header, state)
        snapshot = self.snapshot(state)
        return {
            "kind": "evidence", "path": self.relative(path), "sha256": digest(path.read_bytes()),
            "head": snapshot["head"], "input_fingerprint": snapshot["fingerprint"],
        }

    def _evidence_current(
        self,
        state: dict[str, Any],
        *,
        check_worktree: bool = True,
        require_handoff_fields: bool = False,
    ) -> tuple[bool, str | None]:
        observation = state.get("evidence_observation")
        if not isinstance(observation, dict):
            return False, "Evidence has not been observed and persisted by the runtime."
        path = self.inside(observation["path"])
        if path != self.directory / "evidence.md":
            return False, "The persisted Evidence observation points outside the canonical evidence.md."
        if not path.is_file() or path.is_symlink():
            return False, "Previously recorded canonical Evidence is missing; rerun Evidence before handoff."
        if digest(path.read_bytes()) != observation["sha256"]:
            return False, "Previously recorded canonical Evidence changed; rerun Evidence before handoff."
        header = fields(path)
        if header.get("delivery_run") != self.run or header.get("lane") != state["lane"]:
            return False, "Canonical Evidence identity no longer matches this run/lane."
        if require_handoff_fields:
            try:
                self._validate_handoff_evidence(header, state)
            except ProtocolError as exc:
                return False, str(exc)
        if check_worktree:
            snapshot = self.snapshot(state)
            if snapshot["head"] != observation["head"] or snapshot["fingerprint"] != observation["input_fingerprint"]:
                return False, "The project inputs changed after Evidence was observed; refresh Evidence before handoff."
        return True, None

    def _find_handoff_body(self, state: dict[str, Any]) -> Path:
        evidence = self.directory / "evidence.md"
        header = fields(evidence)
        requested = header.get("pr_body_path", "").strip()
        candidates: list[Path] = []
        if requested and requested.lower() not in {"inline", "none"}:
            candidates.append(self.inside(requested))
        else:
            exact = self.directory / "pull-request.md"
            if exact.is_file():
                candidates.append(exact)
            candidates.extend(sorted(self.directory.glob("pull-request-*.md")))
        valid: list[Path] = []
        for path in candidates:
            if path.parent != self.directory or not re.fullmatch(r"pull-request(?:-[A-Za-z0-9._-]+)?\.md", path.name) or not path.is_file() or path.is_symlink() or not path.read_bytes().strip():
                continue
            valid.append(path)
        if not valid:
            raise ProtocolError("Native Handoff must produce a nonempty canonical pull-request.md or pull-request-<slice>.md before phase handoff.")
        if len(valid) > 1 and (self.directory / "pull-request.md") not in valid:
            raise ProtocolError("Multiple slice PR bodies exist without a canonical selected body; record PR_BODY_PATH in same-run Evidence.")
        return self.directory / "pull-request.md" if self.directory / "pull-request.md" in valid else valid[0]

    def _handoff_bytes(self, path: Path) -> bytes:
        if (path.parent != self.directory or path.is_symlink()
                or not re.fullmatch(r"pull-request(?:-[A-Za-z0-9._-]+)?\.md", path.name)):
            raise ProtocolError("Handoff requires a canonical same-run PR body path.")
        content = path.read_bytes()
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ProtocolError(f"{path.name} must be UTF-8 Markdown.") from exc
        if not text.strip():
            raise ProtocolError(f"{path.name} must contain a PR body.")
        control = re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]|\r(?!\n)", text)
        if control:
            line = text.count("\n", 0, control.start()) + 1
            raise ProtocolError(
                f"{path.name}:{line} contains control character U+{ord(control[0]):04X}. "
                "Render the body again using literal UTF-8 Markdown."
            )
        return content

    def verify_publication(self, lane: str, base: str, head: str, reviewed_head: str) -> dict[str, Any]:
        """Verify a single/final publication from Git objects, including in a clean checkout."""
        if lane not in LANES:
            raise ProtocolError("Publication requires the approved run's --lane.")
        for label, revision in (("base", base), ("head", head), ("reviewed-head", reviewed_head)):
            if not revision or not re.fullmatch(r"(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})", revision):
                raise ProtocolError(f"--{label} must be a full Git commit ID.")
            try:
                commit = self.git("rev-parse", "--verify", f"{revision}^{{commit}}").decode("ascii").strip()
            except ProtocolError as exc:
                raise ProtocolError(f"--{label} commit {revision} is unavailable; provide the observed Git objects.") from exc
            if commit != revision.lower():
                raise ProtocolError(f"--{label} must name the commit itself.")

        path = f".specify/delivery/{self.run}/evidence.md"

        def tree_entry(revision: str) -> list[bytes]:
            return self.git("ls-tree", "-z", revision, "--", path).partition(b"\t")[0].split()

        entry = tree_entry(head)
        if not entry or entry[0] not in {b"100644", b"100755"} or entry[1] != b"blob":
            raise ProtocolError(f"The publication head must contain a regular file at {path}.")
        merge_base = self.git("merge-base", base, head).decode("ascii").strip()
        prior = tree_entry(merge_base)
        if prior and prior[2] == entry[2]:
            raise ProtocolError(f"The final publication must add or update its own Evidence at {path}.")
        blob = entry[2].decode("ascii")
        try:
            record = self.git("cat-file", "blob", blob).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ProtocolError(f"The published Evidence at {path} must be UTF-8.") from exc
        # Later validation snapshots may name a different review or a prior outcome.
        sections = re.split(r"(?m)^ {0,3}#{1,6}[ \t]+.*$", record)
        header = next(
            (values for values in map(text_fields, sections) if "delivery_run" in values or "evidence_path" in values),
            {},
        )
        if header.get("status") in TERMINAL or record.lstrip().startswith("<!-- DELIVERY_CURRENT_OUTCOME_BEGIN -->"):
            raise ProtocolError("A Close follow-up cannot serve as the acceptance record for a new publication.")
        if (header.get("delivery_run"), header.get("lane"), header.get("evidence_path")) != (self.run, lane, path):
            raise ProtocolError("Published Evidence must identify the expected delivery_run, lane, and canonical evidence_path.")
        if header.get("reviewed_head", "").lower() != reviewed_head.lower():
            raise ProtocolError("The published Evidence summary must identify the expected reviewed_head.")
        if not header.get("content_fingerprint") or not header.get("requirements_fingerprint"):
            raise ProtocolError("Published Evidence must identify the reviewed content and requirements fingerprints.")
        changes = self.git(
            "diff", "--name-only", "--no-ext-diff", "--no-textconv", "--no-renames",
            "--ignore-submodules=none", reviewed_head, head, "--", ".", f":(top,exclude,literal){path}",
        )
        if changes:
            raise ProtocolError("The publication head differs from reviewed_head outside its Evidence file; refresh Review and Evidence.")
        return {
            "verified": True, "delivery_run": self.run, "lane": lane,
            "evidence_path": path, "evidence_blob": blob,
            "base": base.lower(), "head": head.lower(), "reviewed_head": reviewed_head.lower(),
        }

    def _require_handoff_native(self, state: dict[str, Any], persist: bool = True) -> dict[str, str]:
        body = self._find_handoff_body(state)
        content = self._handoff_bytes(body)
        snapshot = self.snapshot(state)
        observation = {
            "kind": "handoff", "path": self.relative(body), "sha256": digest(content),
            "head": snapshot["head"], "input_fingerprint": snapshot["fingerprint"],
        }
        if persist:
            state["handoff_observation"] = observation
            self.save(state)
        return observation

    def _handoff_blockers(self, state: dict[str, Any]) -> list[str]:
        blockers: list[str] = []
        evidence_ok, evidence_reason = self._evidence_current(state, require_handoff_fields=True)
        if not evidence_ok and evidence_reason:
            blockers.append(evidence_reason)
        observation = state.get("handoff_observation")
        if not isinstance(observation, dict):
            blockers.append("Native Handoff PR_BODY observation is missing; run Handoff before claiming handoff-ready.")
        else:
            try:
                body = self.inside(observation["path"])
                if body.parent != self.directory or not body.is_file() or body.is_symlink():
                    blockers.append("Previously observed native Handoff PR_BODY is missing; rerun Handoff.")
                elif digest(self._handoff_bytes(body)) != observation["sha256"]:
                    blockers.append("Previously observed native Handoff PR_BODY changed; rerun Handoff.")
                else:
                    snapshot = self.snapshot(state)
                    if snapshot["head"] != observation["head"] or snapshot["fingerprint"] != observation["input_fingerprint"]:
                        blockers.append("Project inputs changed after native Handoff; rerun review, Evidence, and Handoff.")
            except (ProtocolError, OSError) as exc:
                blockers.append(str(exc))
        if not self.current(state, "review", "pass", scope="outgoing-diff"):
            blockers.append("Current passing outgoing Review is required before handoff.")
        return blockers

    def _terminal_header(self, state: dict[str, Any], header: dict[str, str]) -> tuple[str | None, list[str]]:
        status = header.get("status")
        if status not in TERMINAL:
            return status, []
        blockers: list[str] = []
        evidence_path = self.directory / "evidence.md"
        if not evidence_path.is_file() or evidence_path.is_symlink():
            blockers.append("Terminal Evidence file is missing or is not a regular canonical file.")
        if header.get("delivery_run") != self.run:
            blockers.append("Terminal Evidence delivery_run does not match this run.")
        if header.get("lane") != state["lane"]:
            blockers.append("Terminal Evidence lane does not match this run.")
        pull_request = header.get("pull_request", "").strip().lower()
        concrete = bool(pull_request) and pull_request not in {"pending", "none", "not-created", "not-published", "not-yet-published"}
        if status in {"delivered", "abandoned"} and not concrete:
            blockers.append(f"Terminal {status} Evidence needs a concrete observed pull_request reference.")
        if status == "superseded" and not concrete and not header.get("superseded_by", "").strip():
            blockers.append("Superseded Evidence needs a concrete replacement reference.")
        if "verified" in header and header["verified"].lower() not in {"true", "yes", "1"}:
            blockers.append("Terminal Evidence verified marker is not true.")
        if "outcome" in header:
            expected = {"delivered": "merged", "abandoned": "closed", "superseded": "superseded"}[status]
            if header["outcome"].lower() != expected:
                blockers.append("Terminal Evidence outcome does not match its status.")
        return status, blockers

    def require(
        self,
        kind: str,
        workflow_run: str | None = None,
        review_stage: str | None = None,
        workflow_step: str | None = None,
    ) -> dict[str, Any]:
        state = self.load()
        if kind == "doctor":
            if not workflow_run:
                raise ProtocolError("Doctor requires the actual --workflow-run and its captured result.")
            output = self._workflow_step_output(workflow_run, "delivery-doctor")
            report = output.get("stdout")
            partial = any(output.get(field) for field in ("stdout_truncated", "stderr_truncated", "timed_out", "interrupted"))
            if output.get("command") != "speckit.delivery.doctor" or not isinstance(report, str) or partial:
                raise ProtocolError("Doctor needs complete captured output from speckit.delivery.doctor for this run.")
            verdicts = re.findall(r"^SD_DOCTOR_VERDICT:[ \t]*([^\r\n]*)", report, re.MULTILINE)
            if [value.strip() for value in verdicts] != ["pass"]:
                raise ProtocolError("Doctor did not return exactly one SD_DOCTOR_VERDICT: pass. Resolve its blockers and run Doctor again.\n" + report)
        elif kind == "stage-review":
            if not workflow_run or not review_stage or not workflow_step:
                raise ProtocolError("Stage Review requires the exact workflow run, stage, and captured review step.")
            if review_stage not in {"specify", "clarify", "plan", "tasks", "analyze", "converge"}:
                raise ProtocolError("Unknown Spec Kit stage review.")
            output = self._workflow_step_output(workflow_run, workflow_step)
            report = output.get("stdout")
            partial = any(output.get(field) for field in ("stdout_truncated", "stderr_truncated", "timed_out", "interrupted"))
            if output.get("command") != "speckit.delivery.route" or not isinstance(report, str) or partial:
                raise ProtocolError("Stage Review needs complete captured output from speckit.delivery.route.")
            verdicts = re.findall(r"^STAGE_REVIEW:[ \t]*([^\r\n]*)", report, re.MULTILINE)
            if [value.strip().lower() for value in verdicts] != ["pending"]:
                raise ProtocolError(
                    f"Stage Review {review_stage} must return exactly one STAGE_REVIEW: pending before its reading gate. "
                    "Resolve the reported blocker and present the stage again.\n" + report
                )
        elif kind in {"review", "quality", "standards", "analyze", "convergence", "simplify-verify"}:
            stage = "converge" if kind == "convergence" else kind
            verdict = "converged" if kind == "convergence" else "pass"
            if not self.current(state, stage, verdict, scope="outgoing-diff" if kind == "review" else None):
                raise ProtocolError(f"Current {stage} {verdict} is required; inspect status and the original owner report.")
        elif kind == "planning":
            if workflow_run or "design" in state["approvals"]:
                self._require_design_approval(state)
            dirty = self.execution_dirty_paths()
            if dirty:
                raise ProtocolError("Planning checkpoint requires a clean execution entry. Declared run operational records do not block; commit only approved planning paths under project authorization. Dirty paths:\n" + "\n".join(dirty))
            for name in ("spec", "plan", "tasks"):
                self.bound_file(state, name)
            if not self.current(state, "checkpoint", "pass"):
                raise ProtocolError("Record a current passing SD Core planning checkpoint through Delivery Route before Ralph.")
            state["execution_head"] = self.git("rev-parse", "HEAD").decode().strip()
            self.save(state)
        elif kind == "task-closure":
            return {"required": kind, "ready": True, **self.audit_task_closure(state)}
        elif kind == "task-implementation":
            return {"required": kind, "ready": True, **self.audit_task_implementation(state)}
        elif kind == "evidence":
            if state["lane"] == "feature":
                self.audit_task_closure(state)
            state["evidence_observation"] = self._observe_evidence(state)
            self.save(state)
        elif kind == "approval-provenance":
            missing = [name for name in REQUIRED_APPROVALS[state["lane"]] if state["approvals"].get(name, {}).get("choice") != "approve"]
            if missing:
                raise ProtocolError("Required approvals are missing or unapproved: " + ", ".join(missing))
            missing = [
                name for name, receipt in state["approvals"].items()
                if receipt.get("choice") == "approve"
                and receipt.get("source", "unspecified") not in {"workflow-gate", "user-reply", "imported"}
            ]
            if missing:
                raise ProtocolError(
                    "Formal approvals have no actual user/workflow provenance: "
                    + ", ".join(sorted(missing))
                    + ". Re-present each gate and record workflow-gate or user-reply with the user's quote."
                )
        else:
            raise ProtocolError("Unknown required transition.")
        return {"required": kind, "ready": True}

    def handoff_check(self, file: str) -> dict[str, Any]:
        self.load()
        path = self.inside(file)
        return {"path": self.relative(path), "sha256": digest(self._handoff_bytes(path))}

    def _slice_receipts(self, path: Path) -> dict[str, Any]:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ProtocolError("slice-verdicts.yml must be valid UTF-8.") from exc
        try:
            document = json.loads(text)
        except json.JSONDecodeError:
            # New receipts are JSON-compatible YAML. An existing block-style
            # receipt can be recovered with the project's YAML-enabled Python.
            try:
                import yaml
            except ImportError as exc:
                raise ProtocolError(
                    "Cannot parse the slice receipt as JSON-compatible YAML. For pre-existing block-style "
                    "YAML, retry with the verified Spec Kit Python environment that includes PyYAML."
                ) from exc
            try:
                class LegacySliceLoader(yaml.SafeLoader):
                    pass

                # Preserve the authored spelling of dates and times on migration.
                LegacySliceLoader.add_constructor(
                    "tag:yaml.org,2002:timestamp", lambda loader, node: loader.construct_scalar(node)
                )
                document = yaml.load(text, Loader=LegacySliceLoader)
            except yaml.YAMLError as exc:
                raise ProtocolError(f"Invalid slice-verdicts.yml: {exc}") from exc
        if not isinstance(document, dict) or document.get("delivery_run") != self.run:
            raise ProtocolError("slice-verdicts.yml must belong to the current Delivery run.")
        if "slices" not in document and isinstance(document.get("slice"), str):
            return {document["slice"]: document}
        receipts = document.get("slices")
        if document.get("schema_version") != 1 or not isinstance(receipts, dict) or not receipts:
            raise ProtocolError("slice-verdicts.yml must contain a nonempty slice receipt mapping.")
        return receipts

    def _slice_task_ids(self, name: str) -> list[str]:
        plan = self.inside(self.directory / "slices.md")
        try:
            text = plan.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ProtocolError("The canonical slices.md must be valid UTF-8.") from exc
        rows = []
        # The canonical slice table has ten columns, with Task IDs in the fifth.
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("|") and line.endswith("|"):
                columns = re.split(r"(?<!\\)\|", line[1:-1])
                if len(columns) == 10 and columns[0].strip().strip("`") == name:
                    rows.append(columns[4])
        cell = rows[0].replace("`", "").strip() if len(rows) == 1 else ""
        if not re.fullmatch(r"T\d+(?:(?:\s*[,，、;；]\s*|\s+)T\d+)*", cell):
            raise ProtocolError(f"Slice {name} must list each Task ID explicitly in one canonical plan row.")
        tasks = re.findall(r"T\d+", cell)
        if len(tasks) != len(set(tasks)):
            raise ProtocolError(f"Slice {name} must list each Task ID only once.")
        return tasks

    def _validate_slice_receipt(self, name: str, receipt: Any) -> set[Path]:
        safe_id(name)
        if not isinstance(receipt, dict) or receipt.get("slice") != name or receipt.get("delivery_run") != self.run:
            raise ProtocolError(f"Slice receipt {name} must bind its own slice and Delivery run.")
        status = receipt.get("status")
        if status not in ("pass", "blocked"):
            raise ProtocolError(f"Slice receipt {name} needs status: pass or blocked.")
        if receipt.get("SLICE_PREFIX_CHECK", status) != status:
            raise ProtocolError(f"Slice receipt {name} has conflicting status and prefix check.")
        head = receipt.get("verified_head")
        if not isinstance(head, str) or not GIT_OBJECT.fullmatch(head):
            raise ProtocolError(f"Slice receipt {name} must name its verified Git head.")
        if status == "pass":
            closures = self._component("tasks").TaskClosure(self, ProtocolError)
            commits = {closures.committed_head(task) for task in self._slice_task_ids(name)}
            if head not in commits:
                raise ProtocolError(f"Slice receipt {name} must bind the final committed task in its approved slice.")
            for commit in commits:
                self.git("merge-base", "--is-ancestor", commit, head)
        checks = receipt.get("checks")
        if not isinstance(checks, list) or (status == "pass" and not checks):
            raise ProtocolError(f"Slice receipt {name} lacks its original boundary checks.")
        evidence = set()
        for check in checks:
            if not isinstance(check, dict) or not isinstance(check.get("command"), str) or not check["command"].strip():
                raise ProtocolError(f"Slice receipt {name} has a check without a command.")
            code = check.get("exit_code")
            if type(code) is not int or (status == "pass" and code != 0):
                raise ProtocolError(f"Slice receipt {name} has an invalid or failing check exit code.")
            evidence.add(self.reference({"path": check.get("evidence"), "sha256": check.get("sha256")}))
        return evidence

    def slice_record(self, file: str) -> dict[str, Any]:
        state = self.load()
        if state["lane"] != "feature":
            raise ProtocolError("Only Feature execution records slice boundary checks.")
        if self.closure_mode(state) == "batch":
            raise ProtocolError(
                "Batch closure defers slice verification to final outgoing checks and batch-gate; do not record per-slice receipts."
            )
        candidate = self.inside(file)
        if not candidate.is_relative_to(self.local):
            raise ProtocolError("A slice receipt candidate must be a JSON file under this run's runtime directory.")
        receipt = read_json(candidate)
        name = receipt.get("slice")
        evidence = self._validate_slice_receipt(name, receipt)
        if receipt["verified_head"] != self.git("rev-parse", "HEAD").decode("ascii").strip():
            raise ProtocolError("New slice receipt must bind the current verified task head before receipt staging.")
        path = self.inside(self.directory / "slice-verdicts.yml")
        receipts = self._slice_receipts(path) if path.exists() else {}
        for prior_name, prior in receipts.items():
            if prior_name != name and evidence & self._validate_slice_receipt(prior_name, prior):
                raise ProtocolError(f"Slice {name} needs its own boundary logs, separate from slice {prior_name}.")
        receipts[name] = receipt
        document = {"schema_version": 1, "delivery_run": self.run, "slices": receipts}
        try:
            json.dumps(document, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ProtocolError("Slice receipts must use JSON-compatible fields and values.") from exc
        atomic_json(path, document)
        return {"path": self.relative(path), "slice": name, "status": receipt["status"]}

    def slice_check(self, names: list[str]) -> dict[str, Any]:
        state = self.load()
        if state["lane"] == "feature" and self.closure_mode(state) == "batch":
            raise ProtocolError(
                "Batch closure defers slice verification to final outgoing checks and batch-gate; do not check per-slice receipts."
            )
        if not names or len(names) != len(set(names)):
            raise ProtocolError("Supply the exact approved slice IDs once each using --input.")
        path = self.inside(self.directory / "slice-verdicts.yml")
        receipts = self._slice_receipts(path)
        for name, receipt in receipts.items():
            self._validate_slice_receipt(name, receipt)
        for name in names:
            if name not in receipts or receipts[name]["status"] != "pass":
                raise ProtocolError(f"Slice {name} requires a passing, parseable boundary receipt.")
        return {"path": self.relative(path), "slices": names, "ready": True}

    def accepted_candidates(self, state: dict[str, Any]) -> list[str]:
        receipt = state["approvals"].get("simplify")
        if not receipt or receipt.get("choice") != "approve":
            return []
        for value, expected in receipt["inputs"].items():
            path = self.inside(value)
            if not path.is_file() or digest(path.read_bytes()) != expected:
                raise ProtocolError("Accepted Simplify proposal changed; renew its presentation/choice before applying or verifying it.")
        candidates = receipt.get("candidate_ids")
        if not isinstance(candidates, list) or not candidates:
            raise ProtocolError("The Simplify approval has no candidate identity; present and record the actual choice.")
        return candidates

    def _design_files(self, state: dict[str, Any]) -> list[str]:
        plan = self.bound_file(state, "plan")
        files = [self.bound_file(state, "spec"), plan]
        for name in sorted(PLANNING_OUTPUT_NAMES):
            path = self.inside(plan.parent / name)
            if path.exists():
                files.append(path)
        contracts = self.inside(plan.parent / "contracts")
        if contracts.exists() and not contracts.is_dir():
            raise ProtocolError("The bound plan's contracts path must be a directory.")
        for path in sorted(contracts.rglob("*")):
            path = self.inside(path)
            if not path.is_dir():
                files.append(path)
        return [self.relative(path) for path in files]

    def _design_review_inputs(self, file: str) -> list[str]:
        path = self.inside(file)
        if path != self.local / "design-inputs.json":
            raise ProtocolError("Use this run's runtime/design-inputs.json for additional design review files.")
        names = read_json(path).get("paths")
        if not isinstance(names, list) or any(not isinstance(name, str) or not name for name in names):
            raise ProtocolError("Design inputs must declare a paths array of exact project-relative files.")
        if any(self.relative(self.inside(name)) != name or self.inside(name).is_relative_to(self.local) for name in names):
            raise ProtocolError("Design input paths must be normalized project files outside this run's runtime directory.")
        return [self.relative(path), *names]

    def _check_approval_inputs(self, state: dict[str, Any], name: str, receipt: dict[str, Any], *, approved_design: bool = False) -> None:
        inputs = receipt["inputs"]
        if name == "design" and not set(self._design_files(state)) <= inputs.keys():
            raise ProtocolError("Design files were added or omitted; present the complete design again before approval.")
        for value, expected in inputs.items():
            if approved_design and value == self.relative(self.directory / "exploration.md"):
                # Later planning stages append bookkeeping to the exploration packet.
                continue
            path = self.inside(value)
            if not path.is_file() or digest(path.read_bytes()) != expected:
                raise ProtocolError(f"Presented inputs changed: {value}; present again before accepting or reusing approval.")

    def _require_design_approval(self, state: dict[str, Any]) -> None:
        receipt = state["approvals"].get("design", {})
        if receipt.get("choice") != "approve" or receipt.get("source") not in APPROVAL_SOURCES - {"unspecified"}:
            raise ProtocolError("A current design approval with actual provenance is required before execution.")
        self._check_approval_inputs(state, "design", receipt, approved_design=True)

    def present(self, name: str, inputs: list[str], bindings: list[str] | None = None, operation_id: str | None = None, file: str | None = None) -> dict[str, Any]:
        state = self.load()
        request = self._operation_request("present", {"name": name, "inputs": list(inputs), "bindings": list(bindings or [])})
        if file is not None:
            if name != "design":
                raise ProtocolError("Only design presentation accepts a design inputs file.")
            request["file"] = file
        if name == "execution" and state["lane"] == "feature":
            self._require_design_approval(state)
        replay = self._operation_replay(state, operation_id, "present", request)
        if replay is not None:
            if name == "design":
                self._check_approval_inputs(state, name, replay)
            return replay
        resolved_inputs = [*inputs, *(self.relative(self.bound_file(state, item)) for item in (bindings or []))]
        if name == "design":
            resolved_inputs.extend(self._design_files(state))
            if file is not None:
                resolved_inputs.extend(self._design_review_inputs(file))
        safe_id(name)
        if not resolved_inputs:
            raise ProtocolError("Presentation needs the actual files shown at the gate.")
        hashes: dict[str, str] = {}
        for value in resolved_inputs:
            path = self.inside(value)
            if not path.is_file() or path.is_symlink():
                raise ProtocolError(f"Presented input is missing or is not a regular file: {value}")
            hashes[self.relative(path)] = digest(path.read_bytes())
        receipt: dict[str, Any] = {"choice": "pending", "inputs": hashes, "presented_head": self.git("rev-parse", "HEAD").decode().strip()}
        if name == "simplify":
            if not self.current(state, "simplify", "candidates"):
                raise ProtocolError("Present a current native candidate scan before the Simplify gate.")
            proposal = state["stages"]["simplify"]
            if proposal["report"]["path"] not in hashes:
                raise ProtocolError("The Simplify gate must present the native candidate proposal file.")
            receipt["candidate_ids"] = proposal["data"]["candidates"]
        if operation_id is not None:
            receipt["operation_id"] = self._operation_id(operation_id)
        state["approvals"][name] = receipt
        self._operation_store(state, operation_id, "present", request, receipt)
        self.save(state)
        return receipt

    def decide(self, name: str, choice: str, source: str = "unspecified", quote: str | None = None, operation_id: str | None = None, workflow_run: str | None = None) -> dict[str, Any]:
        state = self.load()
        if source not in APPROVAL_SOURCES:
            raise ProtocolError("Unknown approval source; use workflow-gate, user-reply, imported, or unspecified.")
        if source == "user-reply" and (not isinstance(quote, str) or not quote.strip()):
            raise ProtocolError("A user-reply approval requires --quote with the user's actual words.")
        request_payload: dict[str, Any] = {"name": name, "choice": choice}
        if source != "unspecified":
            request_payload["source"] = source
        if quote is not None:
            request_payload["quote"] = quote
        request = self._operation_request("decide", request_payload)
        replay = self._operation_replay(state, operation_id, "decide", request)
        receipt = state["approvals"].get(name)
        if name == "design":
            if not receipt:
                raise ProtocolError("Present the complete design before recording its approval.")
            self._check_approval_inputs(state, name, receipt)
            if workflow_run:
                if choice == "approve" and receipt["choice"] == "approve" and receipt.get("source") == "user-reply":
                    # A paused Workflow can continue after a fresh, exact user
                    # approval in the shared-session route. Keep that receipt.
                    return receipt
                output = self._workflow_step_output(workflow_run, "design-present")
                shown = output.get("data")
                if not isinstance(shown, dict) or shown.get("inputs") != receipt["inputs"]:
                    raise ProtocolError("This Workflow gate did not present the current design; obtain a fresh approval for the new presentation.")
            if replay is not None and replay.get("inputs") != receipt["inputs"]:
                raise ProtocolError("The previous design decision does not cover the new presentation; obtain a fresh approval.")
        if replay is not None:
            return replay
        if not receipt or receipt["choice"] != "pending" or choice not in {"approve", "reject"}:
            if operation_id is not None and receipt and receipt.get("operation_id") == operation_id and receipt.get("choice") == choice:
                return receipt
            raise ProtocolError("Record a real choice against an existing pending presentation.")
        if name != "design":
            self._check_approval_inputs(state, name, receipt)
        receipt["choice"] = choice
        receipt["source"] = source
        receipt["decided_at"] = datetime.now(timezone.utc).isoformat()
        if quote is not None:
            receipt["quote"] = quote
        if operation_id is not None:
            receipt["operation_id"] = self._operation_id(operation_id)
        interventions = self._ensure_telemetry(state)["human_interventions"]
        interventions["approvals" if choice == "approve" else "rejections"] += 1
        self._operation_store(state, operation_id, "decide", request, receipt)
        self.save(state)
        return receipt

    def phase(self, name: str, operation_id: str | None = None) -> dict[str, Any]:
        state = self.load()
        request = self._operation_request("phase", {"name": name})
        replay = self._operation_replay(state, operation_id, "phase", request)
        if replay is not None:
            return replay
        if name not in PHASES or state.get("terminal_status") in TERMINAL or fields(self.directory / "evidence.md").get("status") in TERMINAL:
            raise ProtocolError("Invalid phase or terminal run; do not reopen an outcome with a phase update.")
        if name == "handoff":
            self.require("review")
            if state["lane"] == "feature":
                self.audit_task_closure(state)
            state["evidence_observation"] = self._observe_evidence(state, strict=True)
            state["handoff_observation"] = self._require_handoff_native(state, persist=False)
        state["phase"] = name
        result = self.status(state)
        self._operation_store(state, operation_id, "phase", request, result)
        self.save(state)
        return result

    def _remote_repository(self) -> str | None:
        try:
            raw = self.git("config", "--get", "remote.origin.url").decode().strip()
        except ProtocolError:
            return None
        raw = raw.removesuffix(".git")
        match = re.search(r"github\.com[/:]([^/ :]+/[^/ :]+)$", raw, re.IGNORECASE)
        return match.group(1).lower() if match else None

    def _pr_identity(self, value: str, repository: str | None = None) -> str | None:
        value = value.strip()
        url = re.fullmatch(r"https?://github\.com/([^/]+/[^/]+)/pull/(\d+)/?", value, re.IGNORECASE)
        if url:
            return f"{url[1].lower()}#{int(url[2])}"
        number = re.fullmatch(r"#?(\d+)", value)
        if number:
            return f"{repository.lower()}#{int(number[1])}" if repository else f"#{int(number[1])}"
        return value.lower() if value else None

    def outcome(self, outcome: str, verified: bool, pr: str | None) -> dict[str, Any]:
        if outcome == "unverified" or not verified:
            raise ProtocolError("Outcome is unverified. Keep the active record and all workspace artifacts; retry after tracker verification.")
        if outcome not in {"merged", "closed", "superseded"}:
            raise ProtocolError("Unknown observed outcome.")
        state = self.load()
        header = fields(self.directory / "evidence.md")
        terminal_status, terminal_blockers = self._terminal_header(state, header)
        expected_terminal = {"merged": "delivered", "closed": "abandoned", "superseded": "superseded"}[outcome]
        evidence_ok, evidence_reason = self._evidence_current(state)
        if not evidence_ok and not (terminal_status == expected_terminal and not terminal_blockers):
            raise ProtocolError(evidence_reason or "Verify the canonical same-run evidence before closing.")
        if header.get("delivery_run") != self.run or header.get("lane") != state["lane"]:
            raise ProtocolError("Verify the canonical same-run evidence identity before closing.")
        existing = header.get("pull_request", "").strip()
        pending = not existing or existing.lower() in {"pending", "none", "not-created", "not-published", "not-yet-published"}
        repository = self._remote_repository()
        existing_identity = self._pr_identity(existing, repository) if not pending else None
        supplied_identity = self._pr_identity(pr, repository) if pr else None
        if pr and not pending and existing_identity != supplied_identity:
            # Numeric and URL spellings are equivalent only with a concrete provider mapping.
            raise ProtocolError("Concrete PR identity conflict; retain the record and resolve the project/repository mapping explicitly.")
        if outcome == "closed" and not pr:
            raise ProtocolError("A verified closed PR reference is required.")
        evidence_path = self.directory / "evidence.md"
        snapshot = self.snapshot(state)
        state["evidence_observation"] = {
            "kind": "evidence", "path": self.relative(evidence_path), "sha256": digest(evidence_path.read_bytes()),
            "head": snapshot["head"], "input_fingerprint": snapshot["fingerprint"],
        }
        if terminal_status == expected_terminal and not terminal_blockers:
            state["terminal_status"] = terminal_status
        self.save(state)
        return {"eligible": True, "outcome": outcome, "pull_request": pr or (existing if existing else None), "writes_performed": False}

    def metrics(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        """Return stable, non-semantic run counters for CI or local telemetry."""

        if state is None:
            state = self.load()
        current = self.status(state)
        stages = state.get("stages", {})
        stage_verdicts = {
            name: value.get("verdict")
            for name, value in stages.items()
            if isinstance(value, dict) and isinstance(value.get("verdict"), str)
        }
        attempts = state.get("attempts", {})
        review_attempts = attempts.get("review:outgoing-diff", {})
        convergence_attempts = attempts.get("convergence:outgoing-diff", {})
        approvals = state.get("approvals", {})
        approval_counts = {
            "approved": sum(1 for value in approvals.values() if isinstance(value, dict) and value.get("choice") == "approve"),
            "rejected": sum(1 for value in approvals.values() if isinstance(value, dict) and value.get("choice") == "reject"),
            "pending": sum(1 for value in approvals.values() if isinstance(value, dict) and value.get("choice") == "pending"),
        }
        rows = []
        review = stages.get("review")
        if isinstance(review, dict) and isinstance(review.get("data"), dict):
            rows = review["data"].get("acceptance_traceability") or []
        acceptance_counts = {
            "rows": len(rows) if isinstance(rows, list) else 0,
            "verified": sum(1 for row in rows if isinstance(row, dict) and row.get("status") == "verified") if isinstance(rows, list) else 0,
            "gaps": sum(1 for row in rows if isinstance(row, dict) and row.get("status") not in {"verified", "not-applicable"}) if isinstance(rows, list) else 0,
        }
        telemetry = state.get("telemetry")
        if isinstance(telemetry, dict) and telemetry.get("schema_version") == TELEMETRY_SCHEMA:
            stage_runs = telemetry.get("stage_runs", {})
            stage_durations = {
                stage: round(float(value.get("elapsed_seconds", 0.0)), 6)
                for stage, value in stage_runs.items()
                if isinstance(value, dict)
            }
            repeated_checks = {
                stage: max(0, int(value.get("retries", 0)))
                for stage, value in stage_runs.items()
                if isinstance(value, dict)
            }
            created_at = telemetry.get("created_at")
            elapsed_seconds: float | None = None
            if isinstance(created_at, str):
                try:
                    elapsed_seconds = round(
                        max(0.0, (datetime.now(timezone.utc) - datetime.fromisoformat(created_at)).total_seconds()),
                        6,
                    )
                except ValueError:
                    elapsed_seconds = None
            repair = telemetry.get("repair", {})
            completed = int(repair.get("completed", 0)) if isinstance(repair, dict) else 0
            resolved = int(repair.get("resolved", 0)) if isinstance(repair, dict) else 0
            repair_efficiency = {
                "reserved": int(repair.get("reserved", 0)) if isinstance(repair, dict) else 0,
                "completed": completed,
                "resolved": resolved,
                "resolution_rate": round(resolved / completed, 6) if completed else None,
            }
            telemetry_metrics = {
                "created_at": created_at,
                "updated_at": telemetry.get("updated_at"),
                "elapsed_seconds": elapsed_seconds,
                "stage_durations_seconds": stage_durations,
                "stage_runs": {
                    stage: int(value.get("started", 0))
                    for stage, value in stage_runs.items()
                    if isinstance(value, dict)
                },
                "repeated_checks": repeated_checks,
                "human_interventions": telemetry.get("human_interventions", {}),
                "repair_efficiency": repair_efficiency,
            }
        else:
            telemetry_metrics = {
                "created_at": None,
                "updated_at": None,
                "elapsed_seconds": None,
                "stage_durations_seconds": {},
                "stage_runs": {},
                "repeated_checks": {},
                "human_interventions": {"approvals": 0, "rejections": 0},
                "repair_efficiency": {
                    "reserved": 0,
                    "completed": 0,
                    "resolved": 0,
                    "resolution_rate": None,
                },
            }
        return {
            "schema_version": 1,
            "delivery_run": self.run,
            "lane": state["lane"],
            "status": current["status"],
            "phase": state["phase"],
            "head": self.git("rev-parse", "HEAD").decode().strip(),
            "started_head": state.get("started_head"),
            "stage_verdicts": stage_verdicts,
            "pending_stage_count": len(state.get("pending", {})),
            "blocker_count": len(current.get("blockers", [])),
            "approval_counts": approval_counts,
            "acceptance_counts": acceptance_counts,
            "attempts": {
                "review_used": review_attempts.get("used", 0) if isinstance(review_attempts, dict) else 0,
                "review_pending": review_attempts.get("pending") if isinstance(review_attempts, dict) else None,
                "convergence_used": convergence_attempts.get("used", 0) if isinstance(convergence_attempts, dict) else 0,
                "convergence_pending": convergence_attempts.get("pending") if isinstance(convergence_attempts, dict) else None,
            },
            "telemetry": telemetry_metrics,
            "migration": state.get("migration"),
        }

    def status(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        if state is None and not self.path.exists():
            header = fields(self.directory / "evidence.md")
            raw_status = header.get("status", "legacy" if self.directory.exists() else "absent")
            blockers: list[str] = []
            if raw_status in TERMINAL:
                if header.get("delivery_run") != self.run or header.get("lane") not in LANES:
                    blockers.append("Terminal legacy Evidence identity is missing or corrupt.")
                pull_request = header.get("pull_request", "").lower()
                if raw_status in {"delivered", "abandoned"} and pull_request in {"", "pending", "none", "not-created", "not-published", "not-yet-published"}:
                    blockers.append("Terminal legacy Evidence has no concrete observed pull_request reference.")
            return {
                "delivery_run": self.run,
                "status": "verification-required" if blockers else raw_status,
                "lane": header.get("lane"),
                "blockers": blockers,
                "next_action": blockers[0] if blockers else ("Inspect the existing artifacts and recover identity/counters; do not initialize over them." if self.directory.exists() else "Initialize a new run after routing."),
            }
        if state is None:
            state = self.load()
        header = fields(self.directory / "evidence.md")
        terminal_status, terminal_blockers = self._terminal_header(state, header)
        phase = state["phase"]
        blockers = list(terminal_blockers)
        evidence_observed = state.get("evidence_observation")
        recorded_terminal = state.get("terminal_status")
        if recorded_terminal is not None and (recorded_terminal != terminal_status or evidence_observed is None):
            blockers.append("The verified Close record or its Evidence observation is missing or inconsistent; recover the original Evidence and checkpoint.")
        terminal = terminal_status in TERMINAL or recorded_terminal is not None
        # Older native Close records carry the hash-bound proof in Evidence.
        # A legacy status label alone still requires a current worktree.
        historical_close = terminal and (
            recorded_terminal is not None or bool(header.get("published_head_proof") and header.get("merge_proof"))
        )
        if evidence_observed is not None and (terminal or phase != "handoff"):
            evidence_ok, evidence_reason = self._evidence_current(state, check_worktree=not historical_close)
            if not evidence_ok and evidence_reason:
                blockers.append(evidence_reason)
        if terminal:
            status = terminal_status if not blockers else "verification-required"
        else:
            status = "active"
            if phase == "handoff":
                blockers.extend(self._handoff_blockers(state))
                status = "handoff-ready" if not blockers else "verification-required"
        pending = list(state["pending"])
        pending_tasks = self._component("tasks").TaskClosure(self, ProtocolError).pending() if state["lane"] == "feature" else []
        reservations = {key: value for key, value in state["attempts"].items() if value["pending"] is not None}
        if blockers:
            next_action = blockers[0]
        elif terminal_status in TERMINAL:
            next_action = "Outcome recorded; retain durable evidence."
        elif reservations:
            next_action = "Resume the named reserved pass; do not allocate or reset its attempt."
        elif pending:
            next_action = "Recover the pending owner result or explicitly resume its unchanged input ticket."
        elif pending_tasks:
            task = pending_tasks[0]
            if task.get("mode") == "batch":
                next_action = f"Recover task {task['task']} ({task['status']}) on {task['branch']}; retain its original task-start HEAD and commit with task-implement."
            else:
                next_action = f"Recover task {task['task']} ({task['status']}) on {task['branch']}; retain its original HEAD/owner receipts and use task-record for an already-created closure commit."
        elif status == "handoff-ready":
            next_action = "Await separately authorized publication and the observed PR outcome, then close this run."
        else:
            next_action = f"Continue the {phase} owner using this run's bindings and recorded decisions."
        return {
            "schema_version": SCHEMA, "delivery_run": self.run, "lane": state["lane"],
            "task_closure_mode": self.closure_mode(state),
            "phase": phase, "status": status, "bindings": state["bindings"],
            "approvals": {key: value["choice"] for key, value in state["approvals"].items()},
            "approval_provenance": {
                key: {
                    "source": value.get("source", "unspecified"),
                    "quote": value.get("quote"),
                    "decided_at": value.get("decided_at"),
                    "presented_head": value["presented_head"],
                    "inputs": value["inputs"],
                }
                for key, value in state["approvals"].items()
            },
            "attempts": state["attempts"], "pending_stages": pending,
            "pending_tasks": pending_tasks,
            "blockers": blockers, "next_action": next_action,
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=(
        "init", "bind", "phase", "begin", "record", "owner-result", "needs", "require",
        "reserve", "complete", "present", "decide", "status", "resume", "active", "outcome",
        "task-start", "task-implement", "task-gate", "task-record", "batch-gate",
        "verify-publication", "close-record",
        "slice-record", "slice-check", "handoff-check", "dispatch-review-fix",
        "export", "import", "metrics",
    ))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--run")
    parser.add_argument("--workflow-run", help="engine run id for checkpoint-bound guards and operation journaling")
    parser.add_argument("--lane", choices=sorted(LANES))
    parser.add_argument("--bug-slug")
    parser.add_argument("--feature-dir")
    parser.add_argument("--feature-from-packet")
    parser.add_argument("--assessment")
    parser.add_argument("--input", action="append", default=[])
    parser.add_argument("--binding", action="append", default=[], choices=("spec", "plan", "tasks", "assessment", "clarification_checklist"))
    parser.add_argument("--operation-id", help="stable occurrence key used to replay one completed helper mutation")
    parser.add_argument("--stage", choices=sorted(VERDICTS))
    parser.add_argument("--file")
    parser.add_argument("--report", help="native owner report used by owner-result")
    parser.add_argument("--data", help="JSON data object used by owner-result")
    parser.add_argument("--verdict", help="native owner verdict used by owner-result")
    parser.add_argument("--output", help="generated normalized result path (default runtime/result-<stage>.json)")
    parser.add_argument("--receipt", help="generated native receipt path")
    parser.add_argument("--record-result", action="store_true", help="validate and record the generated owner result in one call")
    parser.add_argument("--planning-manifest", help="exact project-relative checkpoint manifest under this run's runtime directory")
    parser.add_argument("--kind")
    parser.add_argument("--review-stage")
    parser.add_argument("--workflow-step")
    parser.add_argument("--scope", default="outgoing-diff")
    parser.add_argument("--name")
    parser.add_argument("--choice", choices=("approve", "reject"))
    parser.add_argument("--source", choices=sorted(APPROVAL_SOURCES), default="unspecified", help="actual origin of the recorded gate choice")
    parser.add_argument("--quote", help="exact user reply for --source user-reply")
    parser.add_argument("--attempt", type=int)
    parser.add_argument("--repair-slots", type=int)
    parser.add_argument("--resume", nargs="?", const=True, type=int)
    parser.add_argument("--outcome", choices=("merged", "closed", "superseded", "unverified"))
    parser.add_argument("--verified", action="store_true")
    parser.add_argument("--pr")
    parser.add_argument("--adr-sync", choices=("synced", "pending", "not-applicable"), default="not-applicable",
                        help="state of the run's architecture decisions written to the Evidence current block")
    parser.add_argument("--adr-ref", action="append", default=[],
                        help="project-relative ADR record referenced by the run; repeat per decision")
    parser.add_argument("--base", help="observed PR base commit for final publication verification")
    parser.add_argument("--head", help="observed PR source commit for final publication verification")
    parser.add_argument("--reviewed-head", help="historical commit supplied by the approved Review/Handoff")
    parser.add_argument("--task", help="exact bound Task ID for a Ralph closure transition")
    parser.add_argument("--branch", help="approved execution branch required before task edits")
    parser.add_argument("--commit", help="exact task closure commit to associate with pre-commit evidence")
    parser.add_argument("--plain", action="store_true", help="print a reservation attempt as a shell-safe scalar")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not args.run and args.operation in {"status", "active"}:
            directory = args.root.resolve() / ".specify/delivery"
            runs = []
            if directory.is_dir():
                for path in sorted(directory.iterdir()):
                    if not path.is_dir():
                        continue
                    try:
                        runs.append(Runtime(args.root, path.name).status())
                    except (ProtocolError, OSError) as exc:
                        runs.append({
                            "delivery_run": path.name,
                            "status": "corrupt",
                            "next_action": f"Inspect and recover this run without initializing over it: {exc}",
                        })
            if args.operation == "active":
                # Read-only run discovery for argument-less Spec Kit hooks.
                # Terminal/absent/corrupt runs are never selected; a run whose
                # status needs verification stays visible with its blockers so
                # the caller stops for recovery instead of guessing another run.
                active = [
                    item for item in runs
                    if item.get("status") in {"active", "handoff-ready", "verification-required", "legacy"}
                ]
                result = {
                    "selection": "single" if len(active) == 1 else "none" if not active else "ambiguous",
                    "active": active,
                    "inactive": [
                        {
                            "delivery_run": item.get("delivery_run"),
                            "status": item.get("status"),
                            "next_action": item.get("next_action"),
                        }
                        for item in runs if item not in active
                    ],
                }
            else:
                result = runs
        else:
            if not args.run:
                raise ProtocolError("An explicit --run is required; use status to list available runs.")
            if args.operation == "active":
                raise ProtocolError("active discovers runs without --run; use status --run <id> for one known run.")
            runtime = Runtime(args.root, args.run)
            operation = args.operation
            mutation_operations = {"init", "bind", "phase", "begin", "record", "owner-result", "reserve", "complete", "present", "decide", "import", "batch-gate"}
            if args.workflow_run and args.operation_id:
                raise ProtocolError("Use either --workflow-run for engine occurrence journaling or an explicit --operation-id, not both.")
            operation_id = args.operation_id
            if args.workflow_run and operation in mutation_operations:
                operation_id = runtime.workflow_operation_id(args.workflow_run, operation, vars(args))
            if operation == "init":
                runtime.init(args.lane, args.bug_slug, operation_id)
                result = runtime.status()
            elif operation == "bind":
                if args.feature_from_packet and (args.feature_dir or args.assessment):
                    raise ProtocolError("Choose one explicit Feature packet binding or direct binding, not both.")
                result = runtime.bind_from_packet(args.feature_from_packet, operation_id, args.input) if args.feature_from_packet else runtime.bind(args.feature_dir, args.assessment, args.input, operation_id)
            elif operation == "phase":
                result = runtime.phase(args.name, operation_id)
            elif operation == "begin":
                result = runtime.begin(args.stage, bool(args.resume), args.scope, operation_id)
            elif operation == "record":
                result = runtime.record(args.stage, args.file, operation_id, args.planning_manifest)
            elif operation == "owner-result":
                result = runtime.owner_result(
                    args.stage,
                    args.report,
                    args.data,
                    args.verdict,
                    args.output,
                    args.receipt,
                    args.record_result,
                    operation_id,
                )
            elif operation == "needs":
                sys.stdout.write("true" if runtime.needs(args.kind) else "false")
                return 0
            elif operation == "require":
                result = runtime.require(
                    args.kind,
                    args.workflow_run,
                    args.review_stage,
                    args.workflow_step,
                )
            elif operation == "reserve":
                result = runtime.reserve(args.kind, args.scope, args.resume, operation_id)
                if args.plain:
                    sys.stdout.write(str(result["attempt"]))
                    return 0
            elif operation == "complete":
                result = runtime.complete(args.kind, args.scope, args.attempt, operation_id)
            elif operation == "dispatch-review-fix":
                result = runtime.dispatch_review_fix(args.workflow_run, args.attempt, args.repair_slots)
            elif operation == "export":
                if not args.file:
                    raise ProtocolError("export requires --file for the transfer archive.")
                result = runtime.export_run(args.file)
            elif operation == "import":
                if not args.file:
                    raise ProtocolError("import requires --file for the transfer archive.")
                result = runtime.import_run(args.file)
            elif operation == "metrics":
                result = runtime.metrics()
            elif operation == "present":
                result = runtime.present(args.name, args.input, args.binding, operation_id, args.file)
            elif operation == "decide":
                if args.source == "workflow-gate" and not args.workflow_run:
                    raise ProtocolError("workflow-gate approval requires --workflow-run from the actual workflow gate.")
                result = runtime.decide(args.name, args.choice, args.source, args.quote, operation_id, args.workflow_run)
            elif operation == "outcome":
                result = runtime.outcome(args.outcome, args.verified, args.pr)
            elif operation == "verify-publication":
                result = runtime.verify_publication(args.lane, args.base, args.head, args.reviewed_head)
            elif operation == "close-record":
                result = runtime.close_record(
                    args.outcome, args.verified, args.pr, args.file, args.adr_sync, args.adr_ref
                )
            elif operation == "task-start":
                result = runtime.task_start(args.task, args.branch, args.input)
            elif operation == "task-implement":
                result = runtime.task_implement(args.task, args.commit)
            elif operation == "task-gate":
                result = runtime.task_gate(args.task, args.file)
            elif operation == "task-record":
                result = runtime.task_record(args.task, args.commit)
            elif operation == "batch-gate":
                result = runtime.batch_gate(operation_id)
            elif operation == "slice-record":
                if not args.file:
                    raise ProtocolError("slice-record requires --file with the native JSON receipt candidate.")
                result = runtime.slice_record(args.file)
            elif operation == "slice-check":
                result = runtime.slice_check(args.input)
            elif operation == "handoff-check":
                if not args.file:
                    raise ProtocolError("handoff-check requires --file with the canonical Markdown draft.")
                result = runtime.handoff_check(args.file)
            else:
                result = runtime.status()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (ProtocolError, OSError) as exc:
        print(f"DELIVERY_RUNTIME: blocked\n{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
