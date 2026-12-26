#!/usr/bin/env python3
"""Read-only GitHub pull request status inspection for Delivery Runs."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import re
import subprocess
from typing import Any, Callable, Sequence
from urllib.parse import quote


SCHEMA_VERSION = 1
PR_URL = re.compile(
    r"^https://github\.com/(?P<owner>[^/]+)/(?P<repo>[^/]+)/pull/(?P<number>[1-9]\d*)/?$"
)
REPO = re.compile(r"^[^/\s]+/[^/\s]+$")
RunCommand = Callable[[Sequence[str], float], str]


class PrStatusError(ValueError):
    """The requested read-only PR status could not be established."""


def parse_pr_reference(value: str) -> tuple[str | None, int]:
    text = value.strip()
    if text.startswith("#"):
        text = text[1:]
    if text.isdigit() and int(text) > 0:
        return None, int(text)
    match = PR_URL.fullmatch(text)
    if match is not None:
        return f"{match['owner']}/{match['repo']}", int(match["number"])
    raise PrStatusError("--pr must be a positive number or a GitHub pull-request URL.")


def _validate_repo(value: str) -> str:
    if REPO.fullmatch(value.strip()) is None:
        raise PrStatusError("--repo must use the owner/repository form.")
    return value.strip()


def _run_command(command: Sequence[str], timeout: float) -> str:
    try:
        result = subprocess.run(
            list(command),
            capture_output=True,
            check=False,
            encoding="utf-8",
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PrStatusError(f"read-only command failed: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise PrStatusError(
            f"read-only command exited {result.returncode}: {detail or 'no diagnostic'}"
        )
    return result.stdout


def _gh_json(
    arguments: Sequence[str],
    timeout: float,
    run_command: RunCommand,
) -> Any:
    try:
        return json.loads(run_command(["gh", *arguments], timeout))
    except json.JSONDecodeError as exc:
        raise PrStatusError(f"GitHub CLI returned invalid JSON: {exc}") from exc


def _repo_arguments(repo: str | None) -> list[str]:
    return ["--repo", repo] if repo is not None else []


def _resolve_repository(
    explicit_repo: str | None,
    url_repo: str | None,
    timeout: float,
    run_command: RunCommand,
) -> str:
    if explicit_repo is not None:
        return _validate_repo(explicit_repo)
    if url_repo is not None:
        return _validate_repo(url_repo)
    value = _gh_json(["repo", "view", "--json", "nameWithOwner"], timeout, run_command)
    if not isinstance(value, dict) or not isinstance(value.get("nameWithOwner"), str):
        raise PrStatusError("GitHub CLI did not return the current repository.")
    return _validate_repo(value["nameWithOwner"])


def _split_repo(repo: str) -> tuple[str, str]:
    owner, name = repo.split("/", 1)
    return owner, name


def _review_thread_query(after: bool) -> str:
    cursor = ", after: $after" if after else ""
    variable = ", $after: String" if after else ""
    return f"""
query($owner: String!, $repo: String!, $number: Int!{variable}) {{
  repository(owner: $owner, name: $repo) {{
    pullRequest(number: $number) {{
      reviewThreads(first: 100{cursor}) {{
        nodes {{ isResolved }}
        pageInfo {{ hasNextPage endCursor }}
      }}
    }}
  }}
}}
""".strip()


def _read_review_threads(
    repo: str,
    number: int,
    timeout: float,
    run_command: RunCommand,
) -> dict[str, Any]:
    owner, name = _split_repo(repo)
    nodes: list[Any] = []
    after: str | None = None
    while True:
        arguments = [
            "api",
            "graphql",
            "-f",
            f"query={_review_thread_query(after is not None)}",
            "-F",
            f"owner={owner}",
            "-F",
            f"repo={name}",
            "-F",
            f"number={number}",
        ]
        if after is not None:
            arguments.extend(["-F", f"after={after}"])
        value = _gh_json(arguments, timeout, run_command)
        try:
            page = value["data"]["repository"]["pullRequest"]["reviewThreads"]
            page_nodes = page["nodes"]
            page_info = page["pageInfo"]
        except (KeyError, TypeError) as exc:
            raise PrStatusError("GitHub CLI returned an incomplete review-thread response.") from exc
        if not isinstance(page_nodes, list) or not isinstance(page_info, dict):
            raise PrStatusError("GitHub CLI returned malformed review-thread data.")
        nodes.extend(page_nodes)
        if not page_info.get("hasNextPage"):
            break
        after = page_info.get("endCursor")
        if not isinstance(after, str) or not after:
            raise PrStatusError("GitHub returned a review-thread page without a cursor.")
    unresolved = sum(
        1 for node in nodes if isinstance(node, dict) and node.get("isResolved") is False
    )
    return {
        "status": "observed",
        "total": len(nodes),
        "unresolved": unresolved,
    }


def _read_required_contexts(
    repo: str,
    base_ref: str,
    timeout: float,
    run_command: RunCommand,
) -> tuple[list[str], str, list[str]]:
    encoded_ref = quote(base_ref, safe="")
    path = f"repos/{repo}/branches/{encoded_ref}/protection/required_status_checks"
    try:
        value = _gh_json(["api", path], timeout, run_command)
    except PrStatusError as exc:
        return [], "unavailable", [f"required branch checks unavailable: {exc}"]
    if not isinstance(value, dict):
        return [], "unavailable", ["required branch checks returned a non-object response."]
    contexts: list[str] = []
    raw_contexts = value.get("contexts")
    if isinstance(raw_contexts, list):
        contexts.extend(item for item in raw_contexts if isinstance(item, str) and item)
    raw_checks = value.get("checks")
    if isinstance(raw_checks, list):
        contexts.extend(
            item["context"]
            for item in raw_checks
            if isinstance(item, dict)
            and isinstance(item.get("context"), str)
            and item["context"]
        )
    unique = list(dict.fromkeys(contexts))
    return unique, "observed", []


def _check_name(check: dict[str, Any]) -> str:
    name = check.get("name")
    return name.strip() if isinstance(name, str) else "<unnamed check>"


def _check_state(check: dict[str, Any]) -> str:
    bucket = check.get("bucket")
    if isinstance(bucket, str) and bucket:
        return bucket.lower()
    state = check.get("state")
    return state.lower() if isinstance(state, str) else "unknown"


def _checks_summary(
    checks: Any,
    required_contexts: list[str],
    required_source: str,
    limitations: list[str],
) -> dict[str, Any]:
    if not isinstance(checks, list):
        raise PrStatusError("GitHub CLI returned malformed check data.")
    normalized: list[dict[str, Any]] = []
    for item in checks:
        if not isinstance(item, dict):
            raise PrStatusError("GitHub CLI returned a malformed check entry.")
        normalized.append(
            {
                "name": _check_name(item),
                "state": _check_state(item),
                "workflow": item.get("workflow"),
                "link": item.get("link"),
                "started_at": item.get("startedAt"),
                "completed_at": item.get("completedAt"),
            }
        )
    by_name = {_check_name(item): item for item in normalized}
    required: list[dict[str, Any]] = []
    missing: list[str] = []
    if required_source == "observed":
        for context in required_contexts:
            match = by_name.get(context)
            if match is None:
                missing.append(context)
            else:
                required.append(match)
    else:
        required = [
            item
            for item in normalized
            if item["state"] in {"fail", "cancel", "action_required", "pending"}
        ]
    failed = [
        item
        for item in required
        if item["state"] in {"fail", "cancel", "action_required"}
    ]
    pending = [item for item in required if item["state"] == "pending"]
    return {
        "source": "gh pr checks",
        "required_source": required_source,
        "required_contexts": required_contexts,
        "all": normalized,
        "required": required,
        "missing": missing,
        "failed": failed,
        "pending": pending,
        "optional_failures": [
            item
            for item in normalized
            if item["state"] in {"fail", "cancel", "action_required"}
            and item not in required
        ],
    }


def _blocker(kind: str, detail: Any) -> dict[str, Any]:
    return {"kind": kind, "detail": detail}


def _classify(
    pull_request: dict[str, Any],
    checks: dict[str, Any],
    review_threads: dict[str, Any],
    limitations: list[str],
) -> tuple[str, list[dict[str, Any]], str]:
    blockers: list[dict[str, Any]] = []
    waiting: list[dict[str, Any]] = []
    mergeable = pull_request.get("mergeable")
    merge_state = pull_request.get("mergeStateStatus")
    if mergeable == "CONFLICTING" or merge_state in {"DIRTY", "CONFLICTING"}:
        blockers.append(_blocker("merge-conflicts", {
            "mergeable": mergeable,
            "merge_state_status": merge_state,
        }))
    if review_threads.get("status") == "observed" and review_threads.get("unresolved", 0) > 0:
        blockers.append(_blocker("review-threads", {"unresolved": review_threads["unresolved"]}))
    if review_threads.get("status") != "observed":
        limitations.append("unresolved review threads were not verified.")
    if checks["missing"]:
        blockers.append(_blocker("missing-required-checks", checks["missing"]))
    if checks["failed"]:
        blockers.append(_blocker("failing-required-checks", checks["failed"]))
    if checks["pending"]:
        waiting.append(_blocker("pending-required-checks", checks["pending"]))
    if pull_request.get("reviewDecision") == "CHANGES_REQUESTED":
        blockers.append(_blocker("changes-requested", None))
    elif pull_request.get("reviewDecision") in {None, "", "REVIEW_REQUIRED"}:
        waiting.append(_blocker("review-required", pull_request.get("reviewDecision")))
    if pull_request.get("isDraft") is True:
        blockers.append(_blocker("draft-pr", None))
    if merge_state == "BLOCKED":
        blockers.append(_blocker("merge-gate", "GitHub reports BLOCKED without a more specific cause."))
    if mergeable == "UNKNOWN":
        limitations.append("GitHub did not resolve mergeability.")
    if checks["required_source"] == "unavailable":
        limitations.append("required-check classification is partial; all observed failing/pending checks are treated conservatively.")
    if blockers:
        first = blockers[0]["kind"]
        return "blocked", blockers + waiting, _next_action(first)
    if waiting:
        return "waiting", waiting, _next_action(waiting[0]["kind"])
    if limitations:
        return "unverified", [], "Resolve the listed observation limits before treating this PR as merge-ready."
    return "ready", [], "A separately authorized merge may proceed."


def _next_action(kind: str) -> str:
    return {
        "merge-conflicts": "Reconcile the PR branch with its target and rerun the affected checks.",
        "review-threads": "Resolve or explicitly disposition the outstanding review threads.",
        "missing-required-checks": "Run or restore the missing required checks before merging.",
        "failing-required-checks": "Fix the failing required checks and push a new verified head.",
        "pending-required-checks": "Wait for the required checks to finish, then inspect the current head again.",
        "changes-requested": "Address the requested changes and obtain a fresh review.",
        "review-required": "Obtain the required review before merging.",
        "draft-pr": "Mark the PR ready only after its evidence and review are complete.",
        "merge-gate": "Inspect the branch protection or merge queue reason before taking action.",
    }.get(kind, "Inspect the current PR status and its recorded limitation.")


def collect_status(
    pr: str,
    repo: str | None = None,
    *,
    timeout: float = 30.0,
    run_command: RunCommand = _run_command,
    observed_at: str | None = None,
    verify_head: bool = False,
) -> dict[str, Any]:
    url_repo, number = parse_pr_reference(pr)
    repository = _resolve_repository(repo, url_repo, timeout, run_command)
    view_args = [
        "pr",
        "view",
        str(number),
        *_repo_arguments(repository),
        "--json",
        "number,state,isDraft,mergeable,mergeStateStatus,reviewDecision,"
        "headRefOid,headRefName,baseRefName,url,mergedAt",
    ]
    pull_request = _gh_json(view_args, timeout, run_command)
    if not isinstance(pull_request, dict):
        raise PrStatusError("GitHub CLI returned a malformed pull-request response.")
    state = str(pull_request.get("state", "")).upper()
    base_ref = pull_request.get("baseRefName")
    if not isinstance(base_ref, str) or not base_ref:
        raise PrStatusError("Pull-request response did not include baseRefName.")
    if state in {"MERGED", "CLOSED"}:
        terminal_checks = {
            "source": "not-queried",
            "required_source": "not-applicable",
            "required_contexts": [],
            "all": [],
            "required": [],
            "missing": [],
            "failed": [],
            "pending": [],
            "optional_failures": [],
        }
        terminal_threads = {
            "status": "not-queried",
            "total": None,
            "unresolved": None,
        }
        terminal_status = "merged" if state == "MERGED" else "closed"
        terminal_action = (
            "The repository change record carries the verified merge outcome."
            if state == "MERGED"
            else "The repository change record carries the verified closed outcome."
        )
        return _result(
            repository=repository,
            number=number,
            pull_request=pull_request,
            base_ref=base_ref,
            checks=terminal_checks,
            review_threads=terminal_threads,
            status=terminal_status,
            blockers=[],
            limitations=[],
            next_action=terminal_action,
            observed_at=observed_at,
        )
    check_error = None
    try:
        checks_raw = _gh_json(
            [
                "pr",
                "checks",
                str(number),
                *_repo_arguments(repository),
                "--json",
                "name,state,bucket,workflow,link,startedAt,completedAt",
            ],
            timeout,
            run_command,
        )
    except PrStatusError as exc:
        if not verify_head:
            raise
        # The PR identity may still be linkable even when the CI query is not.
        # Missing results must not be treated as a passing set of checks.
        check_error = str(exc)
        checks_raw = []
    required_contexts, required_source, limitations = _read_required_contexts(
        repository,
        base_ref,
        timeout,
        run_command,
    )
    if check_error is not None:
        limitations.append(f"Checks for this head could not be observed: {check_error}")
        required_source = "unavailable"
    checks = _checks_summary(checks_raw, required_contexts, required_source, limitations)
    if check_error is not None:
        checks["source"] = "unavailable"
    try:
        review_threads = _read_review_threads(repository, number, timeout, run_command)
    except PrStatusError as exc:
        review_threads = {"status": "unavailable", "total": None, "unresolved": None}
        limitations.append(str(exc))
    if verify_head:
        current = _gh_json(view_args, timeout, run_command)
        if not isinstance(current, dict) or any(current.get(key) != pull_request.get(key) for key in (
            "headRefOid", "headRefName", "baseRefName", "state", "isDraft", "reviewDecision",
            "mergeable", "mergeStateStatus",
        )):
            raise PrStatusError("The PR changed during observation; refresh its checks for the new snapshot.")
    status, blockers, next_action = _classify(
        pull_request,
        checks,
        review_threads,
        limitations,
    )
    return _result(
        repository=repository,
        number=number,
        pull_request=pull_request,
        base_ref=base_ref,
        checks=checks,
        review_threads=review_threads,
        status=status,
        blockers=blockers,
        limitations=limitations,
        next_action=next_action,
        observed_at=observed_at,
    )


def exit_code(status: str) -> int:
    if status in {"ready", "merged", "closed"}:
        return 0
    if status in {"blocked", "waiting"}:
        return 1
    return 2


def _result(
    *,
    repository: str,
    number: int,
    pull_request: dict[str, Any],
    base_ref: str,
    checks: dict[str, Any],
    review_threads: dict[str, Any],
    status: str,
    blockers: list[dict[str, Any]],
    limitations: list[str],
    next_action: str,
    observed_at: str | None,
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "provider": "github",
        "repository": repository,
        "number": number,
        "url": pull_request.get("url"),
        "state": str(pull_request.get("state", "")).upper(),
        "is_draft": pull_request.get("isDraft"),
        "head_revision": pull_request.get("headRefOid"),
        "head_ref": pull_request.get("headRefName"),
        "base_ref": base_ref,
        "mergeable": pull_request.get("mergeable"),
        "merge_state_status": pull_request.get("mergeStateStatus"),
        "review_decision": pull_request.get("reviewDecision"),
        "merged_at": pull_request.get("mergedAt"),
        "checks": checks,
        "review_threads": review_threads,
        "status": status,
        "blockers": blockers,
        "limitations": list(dict.fromkeys(limitations)),
        "next_action": next_action,
        "observed_at": observed_at or datetime.now(timezone.utc).isoformat(),
    }


def render_text(result: dict[str, Any]) -> str:
    checks = result["checks"]
    required_total = len(checks["required_contexts"])
    required_passed = required_total - len(checks["missing"]) - len(checks["failed"]) - len(checks["pending"])
    thread_status = result["review_threads"]
    if thread_status["status"] == "observed":
        threads = f"{thread_status['unresolved']} unresolved of {thread_status['total']}"
    else:
        threads = "unavailable"
    if checks["required_source"] == "unavailable":
        required_summary = f"unavailable; {len(checks['all'])} observed"
    elif required_total == 0:
        required_summary = f"none declared; {len(checks['all'])} observed"
    else:
        required_summary = f"{required_passed}/{required_total} passed"
    lines = [
        f"PR_STATUS: {result['status']}",
        f"Repository: {result['repository']}",
        f"PR: #{result['number']}",
        f"State: {result['state']}",
        f"Head: {result['head_revision']} ({result['head_ref']})",
        f"Base: {result['base_ref']}",
        f"Merge: {result['mergeable']} / {result['merge_state_status']}",
        f"Review: {result['review_decision'] or 'none'}",
        f"Draft: {'yes' if result['is_draft'] else 'no'}",
        f"Required checks: {required_summary}",
        f"Review threads: {threads}",
        f"Blockers: {', '.join(item['kind'] for item in result['blockers']) or 'none'}",
        f"Next action: {result['next_action']}",
        f"Observed at: {result['observed_at']}",
    ]
    if checks["optional_failures"]:
        lines.append(
            "Optional failures: "
            + ", ".join(item["name"] for item in checks["optional_failures"])
        )
    if result["limitations"]:
        lines.append("Limitations: " + " | ".join(result["limitations"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", required=True, help="PR number or GitHub pull-request URL")
    parser.add_argument("--repo", help="repository in owner/name form")
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    try:
        result = collect_status(args.pr, args.repo, timeout=args.timeout)
    except (PrStatusError, ValueError) as exc:
        error = {
            "schema_version": SCHEMA_VERSION,
            "provider": "github",
            "status": "unverified",
            "blockers": [],
            "limitations": [str(exc)],
            "next_action": "Restore the read-only GitHub CLI inputs and rerun the status check.",
        }
        if args.as_json:
            print(json.dumps(error, indent=2, ensure_ascii=False))
        else:
            print("PR_STATUS: unverified")
            print(f"Limitations: {exc}")
        return 2
    if args.as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(render_text(result))
    return exit_code(result["status"])


if __name__ == "__main__":
    raise SystemExit(main())
