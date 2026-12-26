---
description: Read the current GitHub pull-request state without publishing or mutating remote state
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Delivery PR Status

Read `$ARGUMENTS`. Require an explicit `pr=<number|GitHub URL>` and accept an
optional `repo=<owner/name>`. This is a standalone read-only query; it does not
read or write Delivery Runtime state. It does not create, push, merge, retarget,
close, approve, comment on, or queue a PR. Run the installed helper from the
project root with the project's verified Python 3.11+ invocation:

```text
<verified-python> .specify/extensions/delivery/scripts/delivery_pr_status.py --pr <number-or-url> [--repo <owner/name>] --json
```

The helper uses `gh` only for read-only pull-request, check, branch-protection,
and review-thread queries. Do not replace it with a status inferred from a
green local test or from an older saved observation. A new head requires a new
observation.

Report the JSON result as:

```text
PR_STATUS: ready | waiting | blocked | merged | closed | unverified
PR_REPOSITORY: <owner/name>
PR_NUMBER: <number>
PR_HEAD: <head SHA>
PR_BASE: <base branch>
PR_CHECKS: <required check summary>
PR_REVIEW: <review decision>
PR_THREADS: <observed unresolved count or unavailable>
PR_BLOCKERS: <ordered blocker kinds or none>
PR_NEXT_ACTION: <helper result>
PR_LIMITATIONS: <none or exact limitations>
PR_OBSERVED_AT: <timestamp>
```

Use `ready` only when the current head, required checks, review threads, merge
state, and review decision were observed sufficiently to support a separately
authorized merge. `waiting` means an observed check or review is still pending.
`blocked` means an observed conflict, failed required check, unresolved thread,
draft state, requested changes, or merge gate. `unverified` means the helper
could not establish a required fact, such as branch protection or review-thread
visibility. `merged` and `closed` are terminal tracker observations for the
repository's own change record; they do not create a separate Delivery archive.

The helper's exit code is `0` for `ready`, `merged`, or `closed`, `1` for
`waiting` or `blocked`, and `2` for `unverified` or an invalid read-only query.