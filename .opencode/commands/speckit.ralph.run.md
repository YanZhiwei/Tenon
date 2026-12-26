---
description: Execute native Spec Kit tasks with real checks and authorized Story commits
---


<!-- Extension: ralph -->
<!-- Config: .specify/extensions/ralph/ -->
# Ralph task execution

```text
$ARGUMENTS
```

Use Ralph as the implementation owner for complex work already planned in
native Spec Kit. The current `tasks.md` is the sole execution queue. Ralph runs
standalone in the active host and does not need a Delivery Workflow or run ID.

## Prepare

- Resolve `feature_dir` from the caller or the actual native Spec Kit binding
  or prerequisite output in this worktree. Verify the directory is inside the
  project and contains `spec.md`, `plan.md`, and `tasks.md`. When the binding or
  selected Feature is ambiguous, stop before editing. Read the three native
  files, applicable project instructions, and relevant design artifacts. Reuse
  the Plan's ADR references and read the cited clauses as needed for the task.
  Review affected ADRs again if scope or governing decisions change. Use
  existing scope, design, and local commit authorization.
- Confirm the current branch is the named working branch and inspect Git status, the index, and
  relevant commits. Preserve unrelated work and never stage it. A tracked or
  untracked native planning file from the current authorized Feature may be
  part of the first Story commit if the project's artifact policy tracks it.
  Keep ignored native files local. A partially implemented current Story can
  be resumed when its changes are attributable to that Story. Stop before
  committing if pre-existing staged changes cannot be safely kept out.
- Use the project's configured checks and normal Git hooks. Do not execute a
  placeholder, bypass hooks with `--no-verify`, or claim unrun checks passed.

## Execute

1. Select the next dependency-ready unchecked work in native Tasks order.
   Prefer a complete Story when the queue provides a coherent Story block.
   Respect prerequisites, including shared setup and polish tasks without a
   Story ID. Preserve the queue, Task IDs, dependencies, and approved scope.
2. Implement the selected work. Use the builtin implementation approach unless
   a verified project `skill_routes` configuration selects an optional provider.
   If implementation exposes a material requirement or design change, pause
   only the affected work and return to the relevant native document and its
   owner. Continue from the reconciled queue after the decision.
3. Format before checking behavior. Run the targeted tests and any required
   checks for the work, and keep the actual commands, results, and gaps. If
   required validation fails or is missing, leave the affected tasks open.
4. Mark exactly the verified tasks `[x]`, stage only the intended source,
   tests, documentation, and tracked-policy Tasks update, then commit under
   existing local authorization with normal hooks. Inspect the resulting commit
   and worktree. If a hook changes source or tests, revalidate affected
   behavior. If a commit fails, restore only the completion marks added by
   this iteration for uncommitted work and keep its edits for retry. Never
   force-add ignored artifacts or discard existing changes.
5. On interruption, inspect both Git and `tasks.md` before continuing. Reuse
   checks only when their inputs still match. Reconcile a pending checkbox
   update with a proven completed commit or continue the same unfinished
   work, without repeating an accepted commit. Continue until the requested
   scope is complete or a concrete blocker prevents further work.

## Handoff

Report completed and open Task IDs, actual checks and results, authorized local
commits, and any remaining gaps. The project's existing PR/MR review and CI
own final verification and integration. Ralph does not push, open or merge a
PR, change ADR status, or run a second implementation queue.