#!/usr/bin/env python3
"""Ralph task-close transport checks; native owners retain semantic authority."""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any

TASK = re.compile(r"^\s*-\s*\[([ xX])\]\s+(T\d+)\b", re.MULTILINE)
OBJECT = re.compile(r"[0-9a-f]{40,64}")
CLOSURE_MODES = {"per-task", "batch"}


def read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Task closure record must be an object.")
    return value


class TaskClosure:
    def __init__(self, runtime: Any, error: type[Exception]):
        self.runtime = runtime
        self.error = error

    def _mode(self, state: dict[str, Any] | None = None) -> str:
        state = state or self.runtime.load()
        mode = state.get("task_closure_mode", "per-task")
        if mode not in CLOSURE_MODES:
            raise self.error("Task closure mode must be per-task or batch; recover the run state.")
        return mode

    def _queue(self, state: dict[str, Any]) -> tuple[Path, str, list[tuple[str, str]]]:
        if state["lane"] != "feature":
            raise self.error("Task closure auditing requires a bound Feature run.")
        path = self.runtime.bound_file(state, "tasks")
        text = path.read_bytes().decode("utf-8")
        entries = [(task, mark.lower()) for mark, task in TASK.findall(text)]
        ids = [task for task, _ in entries]
        if not ids or len(ids) != len(set(ids)):
            raise self.error("Task closure needs a nonempty queue with unique Task IDs.")
        return path, text, entries

    def _path(self, task: str) -> Path:
        if not isinstance(task, str) or not re.fullmatch(r"T\d+", task):
            raise self.error("Use the exact T<number> identifier from the bound tasks.md.")
        return self.runtime.inside(self.runtime.local / "task-closures" / f"{task}.json")

    def _save(self, path: Path, value: dict[str, Any]) -> None:
        # Same atomic writer as the central helper, without another schema owner.
        import tempfile
        path.parent.mkdir(parents=True, exist_ok=True)
        name = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
                name = stream.name
                json.dump(value, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, path)
            name = None
        finally:
            if name:
                Path(name).unlink(missing_ok=True)

    def _load(self, task: str) -> dict[str, Any]:
        path = self._path(task)
        if not path.is_file() or path.is_symlink():
            raise self.error(f"Task {task} has no runtime closure record; run task-start before editing.")
        try:
            record = read(path)
        except (ValueError, UnicodeError) as exc:
            raise self.error(f"Task {task} closure record is malformed: {exc}") from exc
        if record.get("schema_version") != 1 or record.get("delivery_run") != self.runtime.run or record.get("task") != task or record.get("lane") != "feature":
            raise self.error(f"Task {task} closure identity does not match this run.")
        if record.get("closure_mode", "per-task") != self._mode():
            raise self.error(f"Task {task} closure mode does not match this run; recover the original record.")
        return record

    def _branch(self) -> str:
        return self.runtime.git("branch", "--show-current").decode().strip()

    def committed_head(self, task: str) -> str:
        record = self._load(task)
        commit = record.get("commit")
        if record.get("status") != "committed" or not isinstance(commit, str) or not OBJECT.fullmatch(commit):
            raise self.error(f"Task {task} has no committed closure for the slice boundary.")
        return commit

    def _head(self) -> str:
        return self.runtime.git("rev-parse", "HEAD").decode().strip()

    def _tree(self, revision: str) -> dict[str, dict[str, str]]:
        result = {}
        for entry in self.runtime.git("ls-tree", "-r", "-z", "--full-tree", revision).split(b"\0"):
            if not entry:
                continue
            metadata, raw_name = entry.split(b"\t", 1)
            mode, _, oid = metadata.decode("ascii").split()
            name = os.fsdecode(raw_name)
            if not self.runtime._operational_record(name):
                result[name] = {"mode": mode, "oid": oid}
        return result

    def _reviewed_tree(self) -> dict[str, dict[str, str]]:
        result = {}
        index = {item["path"]: item for item in self.runtime._index_entries(self.runtime.root)}
        for name in sorted(self.runtime._repository_names(self.runtime.root) | set(index)):
            if self.runtime._operational_record(name):
                continue
            path = self.runtime.inside(name)
            if not path.exists():
                continue
            item = index.get(name, {})
            if item.get("stage", 0) != 0:
                raise self.error("Resolve index conflicts before a task can close.")
            if item.get("mode") == "160000":
                if self.runtime.git_at(path, "status", "--porcelain").strip():
                    raise self.error("A dirty submodule cannot be associated with a task commit.")
                oid = self.runtime.git_at(path, "rev-parse", "HEAD").decode().strip()
                result[name] = {"mode": "160000", "oid": oid}
            elif path.is_file():
                # Reuse the index blob for a path Git considers clean. This is
                # important when a prior task queue is CRLF and the current
                # checkout has core.autocrlf enabled: hash-object --path uses
                # the current attribute/filter context and can otherwise project
                # an unchanged file differently from the committed blob. For a
                # genuinely changed path, use Git's own clean filters so the
                # projection still matches the blob task commit will contain.
                unchanged = False
                if item.get("stage") == 0:
                    try:
                        self.runtime.git("diff", "--quiet", "--", name)
                        self.runtime.git("diff", "--cached", "--quiet", "--", name)
                        unchanged = True
                    except self.error:
                        unchanged = False
                oid = item["object"] if unchanged else self.runtime.git("hash-object", f"--path={name}", str(path)).decode().strip()
                mode = item.get("mode", "100755" if os.name != "nt" and path.stat().st_mode & 0o111 else "100644")
                result[name] = {"mode": mode, "oid": oid}
            else:
                raise self.error(f"Unsupported task commit entry: {name}")
        return result

    def _candidate_tree(self) -> dict[str, dict[str, str]]:
        return {
            name: entry
            for name, entry in self._reviewed_tree().items()
            if not name.startswith(".specify/delivery/")
        }

    def start(self, task: str, branch: str, inputs: list[str]) -> dict[str, Any]:
        state = self.runtime.load()
        mode = self._mode(state)
        path, text, entries = self._queue(state)
        if dict(entries).get(task) != " ":
            raise self.error(f"Task {task} must be an unchecked item from the bound queue.")
        if not branch or self._branch() != branch:
            raise self.error("Task branch differs from the explicit approved execution branch; switch before editing.")
        allowed = []
        for name in inputs:
            normalized = self.runtime.relative(self.runtime.inside(name)).rstrip("/")
            if not normalized or normalized == "." or "*" in normalized or normalized.startswith(".git/") or self.runtime._operational_record(normalized):
                raise self.error("Task allowed paths must be exact project paths or directory prefixes, not broad globs/bookkeeping.")
            allowed.append(normalized)
        if not allowed or len(allowed) != len(set(allowed)):
            raise self.error("Task start requires a unique explicit --input allowed-path list.")
        record_path = self._path(task)
        if record_path.exists():
            original = self._load(task)
            if original.get("status") == "started" and original.get("branch") == branch and original.get("pre_commit_head") == self._head() and original.get("allowed_paths") == allowed:
                return original
            raise self.error(f"Task {task} already has a closure occurrence; recover it without resetting evidence.")
        directory = record_path.parent
        if directory.exists():
            completed_status = "implemented" if mode == "batch" else "committed"
            for existing in directory.glob("T*.json"):
                previous = self._load(existing.stem)
                if previous.get("status") != completed_status:
                    raise self.error(f"Task {previous.get('task')} is unfinished; recover it before selecting {task}.")
        dirty = self.runtime.execution_dirty_paths()
        if dirty:
            raise self.error("Task start requires a clean execution entry: " + ", ".join(dirty))
        record = {
            "schema_version": 1, "delivery_run": self.runtime.run, "lane": "feature", "task": task,
            "closure_mode": mode, "status": "started", "branch": branch, "pre_commit_head": self._head(),
            "tasks_path": self.runtime.relative(path), "tasks_before_b64": base64.b64encode(text.encode("utf-8")).decode("ascii"),
            "allowed_paths": allowed,
        }
        self._save(record_path, record)
        return record

    def _owners_for_scope(
        self,
        state: dict[str, Any],
        snapshot: dict[str, Any],
        scope: str,
    ) -> dict[str, Any]:
        owners = {}
        for stage in ("quality", "standards", "review"):
            owner = state["stages"].get(stage)
            if not isinstance(owner, dict) or owner.get("scope") != scope or not self.runtime.current(state, stage, "pass", scope=scope):
                raise self.error(f"Closure requires current {scope} {stage} evidence.")
            if owner["input_fingerprint"] != snapshot["fingerprint"]:
                raise self.error(f"{scope} {stage} did not inspect the exact reviewed snapshot.")
            report = self.runtime.reference(owner["report"])
            if self.runtime._explicit_report_verdict(report, stage) != "pass":
                raise self.error(f"{scope} needs an explicit native {stage} pass header.")
            owners[stage] = copy.deepcopy(owner)
        self._validate_owners_for_scope(state, owners, snapshot, scope)
        return owners

    def _owners(self, state: dict[str, Any], task: str, snapshot: dict[str, Any]) -> dict[str, Any]:
        return self._owners_for_scope(state, snapshot, f"task-{task}")

    def gate(self, task: str, file: str | None = None) -> dict[str, Any]:
        state = self.runtime.load()
        if self._mode(state) == "batch":
            raise self.error("Batch closure uses task-implement and batch-gate; task-gate is per-task closure only.")
        record = self._load(task)
        if record.get("status") not in {"started", "gated"} or record["pre_commit_head"] != self._head() or record["branch"] != self._branch():
            raise self.error("Task HEAD/branch changed before closure; recover the original task instead of restamping it.")
        tasks_path, text, _ = self._queue(state)
        before = base64.b64decode(record["tasks_before_b64"], validate=True).decode("utf-8")
        if text != before:
            raise self.error("Task queue changed before task-gate; leave the selected checkbox unchecked.")
        for name in self.runtime.execution_dirty_paths():
            if not any(name == prefix or name.startswith(prefix + "/") for prefix in record["allowed_paths"]):
                raise self.error(f"Task {task} changed an undeclared path: {name}")
        snapshot = self.runtime.snapshot(state)
        owners = self._owners(state, task, snapshot)
        if not file:
            raise self.error("Task gate requires --file pointing to the native docs-refresh applicability record.")
        docs_path = self.runtime.inside(file)
        if not docs_path.is_relative_to(self.runtime.local) or docs_path.is_symlink():
            raise self.error("Docs-refresh applicability must be a regular JSON file inside this run's runtime.")
        docs = read(docs_path)
        if type(docs.get("required")) is not bool:
            raise self.error("Task docs-refresh applicability must say required: true or false.")
        if docs["required"]:
            if docs.get("verdict") not in {"pass", "updated", "unchanged"} or docs.get("input_fingerprint") != snapshot["fingerprint"]:
                raise self.error("Required task docs-refresh is missing, blocked or stale.")
            self.runtime.reference(docs.get("report"))
        elif not isinstance(docs.get("reason"), str) or not docs["reason"].strip():
            raise self.error("A task without docs refresh needs an explicit applicability reason.")
        record.update({"status": "gated", "reviewed_snapshot": snapshot, "reviewed_tree": self._reviewed_tree(), "owners": owners, "docs_refresh": docs})
        self._save(self._path(task), record)
        return {"task": task, "gate": "pass", "head": record["pre_commit_head"], "input_fingerprint": snapshot["fingerprint"]}

    def _validate_owners_for_scope(
        self,
        state: dict[str, Any],
        owners: Any,
        snapshot: Any,
        scope: str,
        *,
        expected_head: str | None = None,
    ) -> None:
        if not isinstance(owners, dict) or set(owners) != {"quality", "standards", "review"} or not isinstance(snapshot, dict):
            raise self.error(f"{scope} has incomplete Quality/Standards/Review receipts.")
        self.runtime._validate_snapshot_shape(snapshot)
        historical = {**state, "stages": owners, "pending": {}}
        for stage, owner in owners.items():
            self.runtime._validate_result_shape(historical, stage, owner, stored=True, dynamic=False)
            if stage == "quality":
                self.runtime.validate_quality_tests(owner["data"])
            head = expected_head if expected_head is not None else snapshot.get("head")
            if owner.get("scope") != scope or owner.get("verdict") != "pass" or owner.get("input_fingerprint") != snapshot["fingerprint"] or owner.get("input_snapshot", {}).get("head") != head:
                raise self.error(f"{scope} {stage} scope/snapshot/HEAD does not match its closure.")
            if owner.get("input_snapshot") != snapshot or owner.get("output_snapshot") != snapshot:
                raise self.error("Closure owner did not validate the exact unchanged snapshot.")
        dependencies = owners["review"]["data"].get("dependencies", {})
        if any(dependencies.get(stage) != self.runtime._dependency_receipt(owners[stage]) for stage in ("quality", "standards")):
            raise self.error("Closure Review does not bind the exact Quality/Standards receipts.")

    def _validate_owners(self, state: dict[str, Any], record: dict[str, Any]) -> None:
        owners = record.get("owners")
        snapshot = record.get("reviewed_snapshot")
        self._validate_owners_for_scope(
            state,
            owners,
            snapshot,
            f"task-{record['task']}",
            expected_head=record.get("pre_commit_head"),
        )
        docs = record.get("docs_refresh", {})
        if type(docs.get("required")) is not bool or (not docs["required"] and not docs.get("reason")):
            raise self.error("Historical task docs-refresh applicability is incomplete.")
        if docs["required"]:
            if docs.get("input_fingerprint") != snapshot["fingerprint"] or docs.get("verdict") not in {"pass", "updated", "unchanged"}:
                raise self.error("Historical task docs-refresh identity is stale.")
            self.runtime.reference(docs.get("report"))

    def _verify_commit(self, state: dict[str, Any], record: dict[str, Any], commit: str) -> None:
        if not isinstance(commit, str) or not OBJECT.fullmatch(commit):
            raise self.error("Task commit must be a full Git commit object id.")
        parents = self.runtime.git("rev-list", "--parents", "-n", "1", commit).decode().split()
        if parents != [commit, record["pre_commit_head"]]:
            raise self.error("Task commit must have exactly the task-start HEAD as its sole parent.")
        message = self.runtime.git("show", "-s", "--format=%B", commit).decode("utf-8", errors="replace")
        if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(record['task'])}(?![A-Za-z0-9_])", message):
            raise self.error("Task commit message must identify the exact Task ID.")
        actual = self._tree(commit)
        expected = copy.deepcopy(record.get("reviewed_tree"))
        if not isinstance(expected, dict):
            raise self.error("Task closure has no reviewed Git tree projection.")
        tasks_name = record["tasks_path"]
        # A tracked tasks.md may change only the selected checkbox between the
        # original owner snapshot and the closure commit. Ignored queues stay local.
        actual_queue = actual.pop(tasks_name, None)
        original_queue = expected.pop(tasks_name, None)
        if original_queue is not None:
            closed_queue = record.get("closed_queue")
            if not isinstance(closed_queue, dict) or closed_queue.get("mode") != original_queue.get("mode") or actual_queue != closed_queue:
                raise self.error("The tracked task queue must retain its mode and exact checkbox-adjusted committed blob.")
        elif actual_queue is not None:
            raise self.error("Task closure cannot change the queue's tracked/ignored policy.")
        if actual != expected:
            raise self.error("Task commit contents/modes differ from the reviewed tree; rerun native owners before closing.")
        self._validate_owners(state, record)
        self.runtime.git("merge-base", "--is-ancestor", commit, self._head())

    def _closed_queue(self, record: dict[str, Any], text: str) -> None:
        before = base64.b64decode(record["tasks_before_b64"], validate=True).decode("utf-8")
        matches = [match for match in TASK.finditer(before) if match[2] == record["task"]]
        if len(matches) != 1 or matches[0][1] != " ":
            raise self.error("Task-start queue does not contain exactly one unchecked selected Task.")
        match = matches[0]
        variants = {before[:match.start(1)] + mark + before[match.end(1):] for mark in ("x", "X")}
        if text not in variants:
            raise self.error("Closure may change only the selected task checkbox; task text or another checkbox changed.")

    def record(self, task: str, commit: str) -> dict[str, Any]:
        state = self.runtime.load()
        if self._mode(state) == "batch":
            raise self.error("Batch closure records implementation with task-implement and closes through batch-gate; task-record is per-task closure only.")
        record = self._load(task)
        if record.get("status") == "committed" and record.get("commit") == commit:
            self._verify_commit(state, record, commit)
            return record
        if record.get("status") != "gated" or self._branch() != record.get("branch") or self._head() != commit:
            raise self.error("Run task-gate before the exact task commit on its original execution branch.")
        path, text, _ = self._queue(state)
        self._closed_queue(record, text)
        current = self.runtime.snapshot(state)
        before = record["reviewed_snapshot"]
        names = set(before["files"]) | set(current["files"])
        if any(name != record["tasks_path"] and before["files"].get(name) != current["files"].get(name) for name in names):
            raise self.error("Requirements or worktree inputs changed after the task gate.")
        original_queue = record["reviewed_tree"].get(record["tasks_path"])
        record["closed_queue"] = None if original_queue is None else {
            "mode": original_queue["mode"],
            "oid": self.runtime.git("hash-object", f"--path={record['tasks_path']}", str(path)).decode().strip(),
        }
        self._verify_commit(state, record, commit)
        if self.runtime.execution_dirty_paths():
            raise self.error("Task commit left execution-relevant dirt; recover before recording closure.")
        record.update({"status": "committed", "commit": commit, "tasks_after_b64": base64.b64encode(path.read_bytes()).decode("ascii"), "queue_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        self._save(self._path(task), record)
        return record

    def _within_allowed(self, name: str, record: dict[str, Any]) -> bool:
        return any(
            name == prefix or name.startswith(prefix + "/")
            for prefix in record.get("allowed_paths", [])
        )

    def _verify_implementation_commit(
        self,
        record: dict[str, Any],
        commit: str,
        *,
        check_worktree: bool = False,
    ) -> None:
        task = record["task"]
        if not isinstance(commit, str) or not OBJECT.fullmatch(commit):
            raise self.error("Task implementation commit must be a full Git commit object id.")
        parents = self.runtime.git("rev-list", "--parents", "-n", "1", commit).decode().split()
        if parents != [commit, record["pre_commit_head"]]:
            raise self.error("Task implementation commit must have exactly the task-start HEAD as its sole parent.")
        message = self.runtime.git("show", "-s", "--format=%B", commit).decode("utf-8", errors="replace")
        if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(task)}(?![A-Za-z0-9_])", message):
            raise self.error("Task implementation commit message must identify the exact Task ID.")
        before = self._tree(record["pre_commit_head"])
        actual = self._tree(commit)
        tasks_name = record["tasks_path"]
        original_queue = before.get(tasks_name)
        actual_queue = actual.get(tasks_name)
        expected_queue = record.get("closed_queue")
        if original_queue is None:
            if actual_queue is not None or expected_queue is not None:
                raise self.error("Task implementation cannot change the queue's tracked/ignored policy.")
        else:
            if actual_queue != expected_queue or actual_queue.get("mode") != original_queue.get("mode"):
                raise self.error("Task implementation commit must contain the exact checkbox-only queue transition.")
        for name in set(before) | set(actual):
            if name == tasks_name or before.get(name) == actual.get(name):
                continue
            if not self._within_allowed(name, record):
                raise self.error(f"Task {task} implementation changed an undeclared path: {name}")
        tree_id = self.runtime.git("rev-parse", f"{commit}^{{tree}}").decode().strip()
        if record.get("implementation_tree") != tree_id:
            raise self.error(f"Task {task} implementation tree does not match its recorded commit.")
        if check_worktree and self.runtime.execution_dirty_paths():
            raise self.error("Task implementation commit left execution-relevant dirt; recover before recording.")
        self.runtime.git("merge-base", "--is-ancestor", commit, self._head())

    def implement(self, task: str, commit: str) -> dict[str, Any]:
        state = self.runtime.load()
        if self._mode(state) != "batch":
            raise self.error("Task implementation without closure owners is available only in batch mode.")
        record = self._load(task)
        if record.get("status") == "implemented":
            if record.get("commit") != commit:
                raise self.error(f"Task {task} already has a different implementation commit; recover the original record.")
            self._verify_implementation_commit(record, commit)
            return record
        if record.get("status") != "started":
            raise self.error(f"Task {task} has an unexpected closure state for task-implement.")
        if self._branch() != record.get("branch") or self._head() != commit:
            raise self.error("Task implementation must record the current commit on its original execution branch.")
        path, text, _ = self._queue(state)
        self._closed_queue(record, text)
        before = self._tree(record["pre_commit_head"])
        actual = self._tree(commit)
        tasks_name = record["tasks_path"]
        original_queue = before.get(tasks_name)
        actual_queue = actual.get(tasks_name)
        if original_queue is None:
            if actual_queue is not None:
                raise self.error("Task implementation cannot change the queue's tracked/ignored policy.")
            closed_queue = None
        else:
            if actual_queue is None or actual_queue.get("mode") != original_queue["mode"]:
                raise self.error("The tracked task queue must retain its mode and exact checkbox-adjusted committed blob.")
            closed_queue = {
                "mode": original_queue["mode"],
                "oid": self.runtime.git("hash-object", f"--path={tasks_name}", str(path)).decode().strip(),
            }
            if actual_queue != closed_queue:
                raise self.error("The tracked task queue must retain its mode and exact checkbox-adjusted committed blob.")
        record.update({
            "status": "implemented",
            "commit": commit,
            "closed_queue": closed_queue,
            "implementation_tree": self.runtime.git("rev-parse", f"{commit}^{{tree}}").decode().strip(),
            "tasks_after_b64": base64.b64encode(path.read_bytes()).decode("ascii"),
            "queue_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
        self._verify_implementation_commit(record, commit, check_worktree=True)
        self._save(self._path(task), record)
        return record

    def pending(self) -> list[dict[str, Any]]:
        state = self.runtime.load()
        mode = self._mode(state)
        directory = self.runtime.inside(self.runtime.local / "task-closures")
        if not directory.exists():
            return []
        result = []
        completed = "implemented" if mode == "batch" else "committed"
        allowed_statuses = {"started", "implemented"} if mode == "batch" else {"started", "gated", "committed"}
        for path in sorted(directory.glob("T*.json")):
            record = self._load(path.stem)
            if record.get("status") not in allowed_statuses:
                raise self.error("Task closure has an unknown transition; recover the original record.")
            if record["status"] != completed:
                result.append({
                    "task": record["task"],
                    "status": record["status"],
                    "mode": mode,
                    "branch": record["branch"],
                    "pre_commit_head": record["pre_commit_head"],
                })
        return result

    @staticmethod
    def _definitions(text: str) -> str:
        # Preserve task definitions, order, whitespace and newlines. Only a
        # task checkbox is mutable; later Converge work may append to the tail.
        for match in reversed(list(TASK.finditer(text))):
            text = text[:match.start(1)] + " " + text[match.end(1):]
        return text

    def _audit_per_task(self, state: dict[str, Any]) -> dict[str, Any]:
        _, current_text, entries = self._queue(state)
        unchecked = [task for task, mark in entries if mark == " "]
        if unchecked:
            raise self.error("Task closure requires zero unchecked Tasks: " + ", ".join(unchecked))
        ids = {task for task, _ in entries}
        directory = self.runtime.inside(self.runtime.local / "task-closures")
        recorded_ids = {path.stem for path in directory.glob("*.json")} if directory.exists() else set()
        if recorded_ids - ids:
            raise self.error("The queue removed historical or unfinished Task IDs: " + ", ".join(sorted(recorded_ids - ids)))
        current_head_tree = self._tree(self._head())
        commits = set()
        for task, _ in entries:
            record = self._load(task)
            original_queue = record.get("reviewed_tree", {}).get(record.get("tasks_path")) if isinstance(record.get("reviewed_tree"), dict) else None
            current_queue = current_head_tree.get(record.get("tasks_path"))
            if (original_queue is None) != (current_queue is None) or (original_queue is not None and current_queue.get("mode") != original_queue.get("mode")):
                raise self.error(f"Task {task} changed the bound task queue's tracked/mode policy after its closure.")
            commit = record.get("commit")
            if record.get("status") != "committed" or commit in commits:
                raise self.error(f"Task {task} has no unique verified committed closure.")
            try:
                after_bytes = base64.b64decode(record["tasks_after_b64"], validate=True)
                after_text = after_bytes.decode("utf-8")
                self._closed_queue(record, after_text)
            except (KeyError, ValueError, UnicodeError) as exc:
                raise self.error(f"Task {task} has no valid original queue closure: {exc}") from exc
            if hashlib.sha256(after_bytes).hexdigest() != record.get("queue_sha256"):
                raise self.error(f"Task {task} queue receipt hash changed.")
            if not self._definitions(current_text).startswith(self._definitions(after_text)):
                raise self.error(f"Task {task} definitions/order were rewritten or removed after closure; only checkbox changes and append-only planning are allowed.")
            self._verify_commit(state, record, commit)
            commits.add(commit)
        return {"audited": True, "delivery_run": self.runtime.run, "head": self._head(), "task_count": len(entries), "task_ids": [task for task, _ in entries]}

    def _audit_implementation(self, state: dict[str, Any]) -> dict[str, Any]:
        state = state or self.runtime.load()
        _, current_text, entries = self._queue(state)
        unchecked = [task for task, mark in entries if mark == " "]
        if unchecked:
            raise self.error("Task implementation requires zero unchecked Tasks: " + ", ".join(unchecked))
        ids = {task for task, _ in entries}
        directory = self.runtime.inside(self.runtime.local / "task-closures")
        recorded_ids = {path.stem for path in directory.glob("*.json")} if directory.exists() else set()
        if recorded_ids - ids:
            raise self.error("The queue removed historical or unfinished Task IDs: " + ", ".join(sorted(recorded_ids - ids)))
        commits = set()
        records = []
        for task, _ in entries:
            record = self._load(task)
            commit = record.get("commit")
            if record.get("status") != "implemented" or commit in commits:
                raise self.error(f"Task {task} has no unique verified implementation commit.")
            try:
                after_bytes = base64.b64decode(record["tasks_after_b64"], validate=True)
                after_text = after_bytes.decode("utf-8")
                self._closed_queue(record, after_text)
            except (KeyError, ValueError, UnicodeError) as exc:
                raise self.error(f"Task {task} has no valid original implementation queue record: {exc}") from exc
            if hashlib.sha256(after_bytes).hexdigest() != record.get("queue_sha256"):
                raise self.error(f"Task {task} queue receipt hash changed.")
            if not self._definitions(current_text).startswith(self._definitions(after_text)):
                raise self.error(f"Task {task} definitions/order were rewritten or removed after closure; only checkbox changes and append-only planning are allowed.")
            self._verify_implementation_commit(record, commit)
            commits.add(commit)
            records.append({
                "task": task,
                "commit": commit,
                "implementation_tree": record["implementation_tree"],
            })
        return {
            "audited": True,
            "mode": "batch",
            "implementation": True,
            "delivery_run": self.runtime.run,
            "head": self._head(),
            "task_count": len(entries),
            "task_ids": [task for task, _ in entries],
            "tasks": records,
        }

    def audit_implementation(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        state = state or self.runtime.load()
        if self._mode(state) == "batch":
            return self._audit_implementation(state)
        return self._audit_per_task(state)

    def _batch_owners(self, state: dict[str, Any], snapshot: dict[str, Any]) -> dict[str, Any]:
        return self._owners_for_scope(state, snapshot, "outgoing-diff")

    def batch_gate(self, operation_id: str | None = None) -> dict[str, Any]:
        state = self.runtime.load()
        request = self.runtime._operation_request("batch-gate", {"delivery_run": self.runtime.run})
        replay = self.runtime._operation_replay(state, operation_id, "batch-gate", request)
        if replay is not None:
            return replay
        mode = self._mode(state)
        if mode == "per-task":
            result = {
                "mode": mode,
                "gate": "skipped",
                "ready": True,
                "reason": "Per-task closure uses task-gate and task-record.",
            }
        else:
            implementation = self._audit_implementation(state)
            snapshot = self.runtime.snapshot(state)
            owners = self._batch_owners(state, snapshot)
            tasks_path = self.runtime.bound_file(state, "tasks")
            record = {
                "schema_version": 1,
                "delivery_run": self.runtime.run,
                "lane": "feature",
                "closure_mode": "batch",
                "status": "closed",
                "head": snapshot["head"],
                "input_fingerprint": snapshot["fingerprint"],
                "reviewed_snapshot": snapshot,
                "reviewed_tree": self._candidate_tree(),
                "owners": owners,
                "tasks": implementation["tasks"],
                "queue_sha256": hashlib.sha256(tasks_path.read_bytes()).hexdigest(),
            }
            path = self.runtime.inside(self.runtime.local / "batch-closure.json")
            self._save(path, record)
            result = {
                "mode": "batch",
                "gate": "pass",
                "head": snapshot["head"],
                "input_fingerprint": snapshot["fingerprint"],
                "task_count": implementation["task_count"],
                "task_ids": implementation["task_ids"],
                "path": self.runtime.relative(path),
            }
        self.runtime._operation_store(state, operation_id, "batch-gate", request, result)
        if operation_id is not None:
            self.runtime.save(state)
        return result

    def _audit_batch(self, state: dict[str, Any]) -> dict[str, Any]:
        implementation = self._audit_implementation(state)
        path = self.runtime.inside(self.runtime.local / "batch-closure.json")
        if not path.is_file() or path.is_symlink():
            raise self.error("Batch closure has no runtime batch-closure.json; run batch-gate after final Quality, Standards, and outgoing Review.")
        try:
            record = read(path)
        except (ValueError, UnicodeError) as exc:
            raise self.error(f"Batch closure receipt is malformed: {exc}") from exc
        if (
            record.get("schema_version") != 1
            or record.get("delivery_run") != self.runtime.run
            or record.get("lane") != "feature"
            or record.get("closure_mode") != "batch"
            or record.get("status") != "closed"
        ):
            raise self.error("Batch closure receipt identity does not match this run.")
        snapshot = self.runtime.snapshot(state)
        if record.get("reviewed_snapshot") != snapshot or record.get("head") != snapshot["head"] or record.get("input_fingerprint") != snapshot["fingerprint"]:
            raise self.error("Batch closure receipt is stale for the current candidate; rerun final checks and batch-gate.")
        if record.get("reviewed_tree") != self._candidate_tree():
            raise self.error("Batch closure reviewed tree differs from the current candidate; rerun batch-gate.")
        tasks_path = self.runtime.bound_file(state, "tasks")
        if record.get("queue_sha256") != hashlib.sha256(tasks_path.read_bytes()).hexdigest():
            raise self.error("Batch closure task queue changed; rerun batch-gate.")
        if record.get("tasks") != implementation["tasks"]:
            raise self.error("Batch closure task implementations do not match current verified commits.")
        owners = record.get("owners")
        self._validate_owners_for_scope(
            state,
            owners,
            snapshot,
            "outgoing-diff",
            expected_head=snapshot["head"],
        )
        for stage in ("quality", "standards", "review"):
            if state.get("stages", {}).get(stage) != owners.get(stage):
                raise self.error(f"Batch closure {stage} receipt differs from the current final owner result; rerun batch-gate.")
            if not self.runtime.current(state, stage, "pass", scope="outgoing-diff"):
                raise self.error(f"Batch closure requires current outgoing-diff {stage} pass evidence.")
        return {
            "audited": True,
            "mode": "batch",
            "batch_closed": True,
            "delivery_run": self.runtime.run,
            "head": self._head(),
            "task_count": implementation["task_count"],
            "task_ids": implementation["task_ids"],
            "input_fingerprint": snapshot["fingerprint"],
        }

    def audit(self, state: dict[str, Any] | None = None) -> dict[str, Any]:
        state = state or self.runtime.load()
        if self._mode(state) == "batch":
            return self._audit_batch(state)
        return self._audit_per_task(state)
