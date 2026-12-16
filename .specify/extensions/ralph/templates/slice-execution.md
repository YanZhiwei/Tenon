# Ralph slice execution

This file is installed at `.specify/extensions/ralph/templates/slice-execution.md`
and is the detailed slice-boundary contract for the installed
`.specify/extensions/ralph/commands/speckit.ralph.run.md` command. When that
command receives `slices=<path>`, it must read this file in full before preflight
and apply the sequence below. The command remains the execution owner; this
template adds no runtime, extension, or state engine. The Delivery Slice command
owns derivation and validation of internal boundaries, execution mode,
publication mode, and publication groups; this template enforces the approved
snapshot.

For an SD Feature handoff, also read the installed
`.specify/extensions/delivery/templates/core-adapter.md` in full. It owns the
Core Tasks/Analyze/Converge adaptation, task shape, planning-to-execution
checkpoint, and canonical receipt identity. Refer to the installed Reviewer
contract at `.specify/extensions/review/templates/reviewer.md` for independence,
coverage, and finding policy; do not copy that policy here.

If `runtime_stage` or `runtime_result` is supplied, require the canonical
`delivery_run` and read the installed
`.specify/extensions/delivery/templates/runtime.md` in full. That central
contract owns the `.specify/extensions/delivery/scripts/delivery_runtime.py`
helper and local `.specify/delivery/<delivery_run>/runtime/` operational state.
For an SD checkpoint, read exactly
`.specify/delivery/<delivery_run>/runtime/core-handoff.md`, or use the current
`.specify/delivery/<delivery_run>/runtime/result-checkpoint.json` only to resolve
its report reference to that exact handoff file. Keep `runtime/` local/ignored;
do not stage the handoff. Apply the runtime contract's exact hook/result
contract without inventing a CLI or duplicating its state schema. With neither
runtime argument, do not create runtime state here.

Existing Delivery run workspace receipts remain the durable execution records;
coordinator-only runtime bookkeeping stays local and is never staged as a task
or planning change.

Resolve the SD Feature run's frozen `task_closure_mode` (`per-task` or `batch`;
legacy state without it is `per-task`). The per-task sections below preserve
task-scoped Quality/Standards/Review and per-slice receipts. Batch mode replaces
those steps with implementation-only checkpoints and defers formal verification
to the final outgoing checks and `batch-gate`; keep the same queue, branch,
allowed-path, and clean-worktree rules.

## Resolve the sliced invocation

The Feature workflow passes these control arguments:

- `delivery_run=<id>` — the user-assigned safe run id;
- `exploration=<path>` — the exact canonical exploration packet;
- `slices=<path>` — the exact canonical slice plan; and
- `slice_approval=approve` — the actual workflow gate choice.

For a sliced invocation:

1. Validate `delivery_run` as one safe path segment matching
   `[A-Za-z0-9][A-Za-z0-9._-]*`, then use only
   `.specify/delivery/<delivery_run>/` as the run root. Require `slices` to be
   exactly `.specify/delivery/<delivery_run>/slices.md`; when `exploration` is
   supplied, require the matching `.specify/delivery/<delivery_run>/exploration.md`.
   Do not fall back to a Feature-derived or most-recent run path.
2. Resolve the canonical receipts before task selection. In `per-task` mode,
   use exactly `.specify/delivery/<delivery_run>/task-verdicts.yml` and
   `.specify/delivery/<delivery_run>/slice-verdicts.yml`. In `batch` mode, do
   not create either formal receipt; task implementation progress lives under
   `.specify/delivery/<delivery_run>/runtime/task-closures/`, and only
   `batch-gate` writes `runtime/batch-closure.json` after final owners pass. A
   sliced invocation never uses the legacy standalone Feature mapping, and no
   receipt may leak a Feature-derived path when this run id is supplied.
3. Read exactly
   `.specify/delivery/<delivery_run>/runtime/core-handoff.md`, or read the
   current `.specify/delivery/<delivery_run>/runtime/result-checkpoint.json`
   only to resolve its report reference to that exact file. Verify
   `SD_CORE_HANDOFF: PASS` from that handoff and the installed
   `.specify/extensions/delivery/templates/core-adapter.md`. Before task
   selection, verify the current `planning_commit`, `execution_base`, exact
   approved paths and producing owners/native-output manifest, task IDs/order,
   target/slice base and prefix, and branch identity against Git and the
   artifacts. Missing or stale handoff evidence, missing authorization, changed
   input, missing planning baseline, or a branch that does not contain that
   baseline blocks with the adapter's concrete recovery. Keep `runtime/`
   local/ignored and do not stage the handoff; do not create a planning commit,
   restamp a fingerprint, cherry-pick/copy source changes, or bypass clean Git
   in this execution command.
4. Read the exact run packet, approved Spec/Plan, `tasks.md`, the Delivery
   configuration, and the installed Delivery slice contract. Resolve one active
   Feature from those artifacts; ambiguity or a run collision blocks execution.
5. Require the actual gate choice (`approve`, or the persisted equivalent
   `approved`) and a canonical approval record with `SLICE_APPROVAL: approved`.
   Verify the plan's `Approved mode / snapshot` and baseline still match the
   current plan, requirements, policy inputs, task mapping, and relevant
   working-tree contents. A missing, changed, stale, or context-only approval
   blocks direct execution; do not replace a fingerprint to make it fit.
6. Read the plan's approved `Execution mode` and `Publication mode` (accept
   `Merge mode` only as the legacy execution-mode alias) and accept only
   `single`, `stacked`, or `integration` for each. If the legacy alias is
   present, it must equal `Execution mode`; do not choose between conflicting
   fields. Both modes, the requested `pr_slicing` value, and the complete
   publication-group map must be present in the approved snapshot; `undecided`,
   an unknown slice classification, an
   incomplete task map, or a task mapped to more than one slice blocks
   execution. A `single` plan may contain one or more internal review slices,
   but all use the ordinary Ralph branch/queue contract and one approved
   publication group. Do not infer remote PR count from slice count or amend the
   grouping at final handoff. Batch closure supports `single` and `stacked`
   execution. If `task_closure_mode` is `batch` and `Execution mode` is
   `integration`, stop before edits unless the approved base is already one
   candidate checkout containing every task commit; otherwise use `per-task`.

When `slices` is absent, preserve the existing non-sliced Ralph behavior: the
ordinary feature branch, the active Feature's `tasks.md`, one ready task per
iteration, and per-task commits. In `per-task` mode, require task-scoped
Quality/Standards/Review; in `batch` mode, use `task-implement` and defer formal
verification to the final candidate. Do not invent a slice plan or receipt for
that path.

## Slice branch and clean preflight

Before selecting a task, and again before every new slice, require a clean Git
worktree and re-verify the current planning-to-execution checkpoint from
`.specify/extensions/delivery/templates/core-adapter.md`. Apply the command's
declared operational-record exception: only `.specify/delivery/<delivery_run>/`
runtime/review/receipt/verdict/evidence/PR-body records and
`.specify/workflows/runs/` may remain dirty/local; any source, Spec/Plan/Tasks,
test, policy, or unrelated path blocks. Record the current
branch, starting `HEAD`, `planning_commit`, `execution_base`, relevant baseline
paths, approved paths, declared prefix, and approved slice base. Re-run the
adapter's ancestry and native-output identity checks after any branch
create/reuse. Never stash, reset, clean, or stage pre-existing changes; never
silently switch away from unrelated work. A checkpoint does not waive this
clean-entry gate.

Resolve `branch_prefix` from the Ralph configuration, defaulting to `ralph/`,
and compose branches as follows:

- no slice or `single`: `<branch_prefix><feature-slug>`;
- `stacked`: `<branch_prefix><feature-slug>/<slice-id>`;
- `integration`: `<branch_prefix><feature-slug>/<slice-id>`.

Preserve the target/integration branch and the exact `branch_prefix` declared by
the slice plan. The first stacked slice has the approved target as its declared
base; each later stacked slice has the previous verified slice `HEAD` in
`per-task` mode or the previous implemented slice `HEAD` in `batch` mode as its
declared base. An integration slice has the declared integration-branch `HEAD`,
never the target merely because it is convenient. The Core adapter's
`planning_commit` must be carried into the chosen `execution_base`; the
execution branch may be seeded from that planning HEAD only when the declared
base/target ancestry was verified. A later branch may use a receipt-only
coordinator descendant described below, but it must still contain the same
planning baseline and declared code base.

After the clean check, inspect an existing branch ref before switching and
reuse it only when its prefix, declared base, `execution_base`, planning
ancestry, and native-output identity pass. If the exact branch does not exist,
create it from the verified `execution_base`; do not switch to an existing
wrong-base branch. A wrong base is a blocker, not permission to rebase, reset,
merge a convenient target, cherry-pick, or copy planning/source changes. Report
the exact expected and observed SHAs and recover by rerunning the adapter
checkpoint after the project owner authorizes the exact branch creation/reuse
from the approved planning baseline. Do not advance to a slice task while that
blocker holds.

For `single`, keep the existing ordinary feature branch and target-base behavior;
do not add a slice suffix, even when the approved plan has multiple internal
review slices, and still require the planning baseline transfer. Execute those
slices sequentially on that branch and stop at each approved boundary; a single
branch does not remove per-slice classification or required checkpoint
evidence. In batch mode, execute those slices sequentially on that branch and
treat each boundary as an implementation checkpoint only. For every sliced
mode, record the selected slice, execution mode, publication mode, publication
group, prefix, branch, declared base, execution base, planning commit, and
approved snapshot before task selection. Publication remains pending separate
user authorization.

## Queue and task sequence

`slices.md` supplies boundaries only. `tasks.md` is the sole queue and remains
the sole source of task identifiers, dependencies, order, acceptance criteria,
paths, and verification instructions. Every selected task must be one
independently verifiable, reviewable green commit; it is not a TDD-only step.
Setup, red/green behavior checks, implementation, and related docs may stay in
one vertical task when that is what makes the outcome independently reviewable.
Use the project's risk-based testing policy and meaningful checks for the
changed surface. Execute every applicable assembly, concurrency, or recovery
probe recorded for the current behavior-changing slice with its owning task;
the final rollup/outgoing review may confirm integration but cannot substitute
for that probe. The full probe assignment and validation rule lives in the
[Delivery Slice command](../../delivery/commands/speckit.delivery.slice.md); do
not copy or weaken it here. Never add, remove,
reorder, silently merge, or synthesize a task because a slice needs one. A task
spanning slices, a task missing from the approved map, or an appended task not
assigned to an existing approved slice blocks and returns to the Core/Delivery
planning sequence. If Converge reports any `appendedTaskIDs`, even a task
assigned to an existing slice requires the adapter's renewed Delivery Slice
mapping, Analyze result, combined gate, approval writer, and planning
checkpoint; a same-slice label does not preserve stale approval.

### Per-task sequence

In `per-task` mode, repeatedly use the command's normal one-task sequence:

1. Re-read the Spec/Plan/ADR context, the exact run-scoped task receipt,
   and `tasks.md`. Confirm that the approved task IDs/order and slice mapping
   have not changed since the planning checkpoint.
2. Select exactly one incomplete dependency-ready task mapped to this slice,
   preferring task-file order and then the explicit priority. Tasks belonging to
   a later slice wait; do not select them early, reorder them, or merge them
   with another TaskID.
3. Emit the normal task packet, including the exact TaskID and task-file
   position, the independently verifiable vertical outcome, project risk-based
   test expectation, `docs_refresh_required`, and the current `DOCS_REFRESH`
   receipt or reason. Run the Quality Brief and implement only that task. The
   worker does not edit `[ ]` or create the closure commit.
4. Run the task's meaningful checks, `speckit.quality.check`,
   `speckit.review.standards`, and independent
   `speckit.review.run scope=task task=<id>` using
   `.specify/extensions/review/templates/reviewer.md`. Preserve the existing
   review-fix budget and finding IDs; a fixer cannot self-approve a finding.
5. Require the existing `RALPH_TASK_GATE: PASS`, including the independently
   verifiable green task outcome, acceptance evidence, all project risk-based
   checks, current Quality/Standards/Review passes, six-dimensional review
   coverage, unchanged content/requirements snapshot, unchanged task-start
   `HEAD`, allowed paths, a current non-blocked `DOCS_REFRESH` when required
   (otherwise an explicit not-applicable reason), and available policy/check
   tools.
6. Only then mark `[X]`, persist the task receipt including applicable
   `DOCS_REFRESH` under the exact `.specify/delivery/<delivery_run>/task-verdicts.yml`,
   stage only verified task and declared state paths, create exactly the existing
   per-task commit, and verify the new `HEAD` and a clean execution-relevant
   worktree (declared run operational records excepted). Do not stage
   local runtime/coordinator bookkeeping.

If the current slice still has incomplete tasks, begin another iteration only
from that clean committed state. If its tasks are complete, stop task selection
and execute the per-task boundary below before considering any later slice.

The configured Ralph iteration/retry limits and Delivery review-repair budget
remain in force. Slice handling does not create another closure loop or waive
Quality, Standards, independent six-dimensional Review, task receipts, or
per-task Git semantics.

### Batch sequence

In `batch` mode, follow the same selection, dependency, allowed-path, and task-
commit rules, with these substitutions:

1. Before editing, run `task-start` with the exact branch and allowed paths.
2. Implement only the selected task and run its meaningful targeted development
   checks. Do not invoke formal task-scoped `speckit.quality.check`,
   `speckit.review.standards`, or `speckit.review.run`, and do not create
   `task-verdicts.yml`, `slice-verdicts.yml`, or formal docs-refresh receipts.
3. Mark the selected task `[X]`, stage only allowed task paths and declared
   task-state/progress files, commit with the task ID, verify the clean
   worktree, and run `task-implement --run <delivery_run> --task <TaskID>
   --commit <SHA>`. The runtime verifies the implementation commit, allowed
   paths, and checkbox-only queue transition; it does not claim formal closure.
4. If the slice has more tasks, continue from the clean committed state. Once
   every task mapped to the slice has an `implemented` runtime record, use the
   batch boundary transition below before another slice.
5. After the final task, the Feature workflow runs formal outgoing Quality,
   Standards, and independent Review once on the complete candidate, then
   `batch-gate` binds every implementation record and the final owners. Never
   claim formal closure from a task commit or targeted check alone.

## Per-task slice boundary verification

In `per-task` mode, run this only after every task mapped to the current slice has a passing,
commit-associated task receipt and the worktree is clean of execution-relevant
paths (declared run operational records excepted). Re-read the canonical
slice plan and approval before checking it; a changed plan or snapshot blocks.

- `standalone`: use an isolated temporary worktree or throwaway branch from the
  slice plan's declared cumulative verification base (the target only when the
  plan declares it), apply all lower verified slice commits plus the current
  slice, and run the exact declared target-branch build/test commands. Preserve
  the planning baseline and declared prefix/base while selecting that range;
  never substitute the target for an integration base. Record the base, head,
  and commit set. A failed check is
  `SLICE_PREFIX_CHECK: blocked`; write the blocked receipt, do not emit
  `SLICE_READY`, and return to slice planning for reclassification or a real
  flag/abstraction.
- `flagged`: verify the named flag, its default and kill switch, flag-off
  behavior, the flag-off regression test, and then the flag-on path. Missing or
  failed flag evidence blocks; do not infer safety from a passing task review.
- `integration-only`: run the exact declared checkpoints against the declared
  integration branch and record their results, even when `Execution mode:
  single` keeps task execution on the ordinary Ralph branch. Do not claim
  target-branch prefix safety or silently replace the integration checkpoint
  with the ordinary branch's task checks.
- `unknown`: block. An approved execution mode may not continue with unknown
  boundary evidence.

### Receipt persistence and the next-slice transition

Write a strict JSON candidate under the current run's `runtime/` directory.
Include `delivery_run`, `slice`, `status` (`pass` or `blocked`),
`verified_head`, approved execution/publication modes and group, and original
check execution identity. Each item in `checks` supplies `command`, integer
`exit_code`, project-relative `evidence` path, and its `sha256`. Preserve
additional class-specific evidence, base, and prefix commit identities. A
passing receipt needs real zero-exit checks.
Use distinct log paths for each slice and each attempt so a retry preserves
the original boundary logs of other slices.

Run the installed Delivery runtime `slice-record --run <delivery_run> --file
<run>/runtime/<candidate>.json` from the project root. This validates the
candidate and its evidence hashes, binds the current task HEAD, and atomically
maintains the exact `.specify/delivery/<delivery_run>/slice-verdicts.yml` as
JSON-compatible YAML with one entry per slice. Keep the candidate local and
apply the approved `artifact_policy` to the canonical output. Do not write
YAML directly or use a Feature-derived path. If existing block-style YAML
needs to be read, use the verified Spec Kit Python environment with PyYAML.
For a passing receipt, the runtime checks the task IDs in the canonical slice
table and verifies that its recorded HEAD contains every committed task in the
slice and is itself one of those task commits.

For `artifact_policy: tracked`, use this authorization-aware transition after
every boundary receipt, including a blocked receipt:

1. Require pre-existing project Git authorization for a coordinator receipt
   commit. Ralph may not create that authorization, alter ignore rules, or turn
   a tracked receipt into an ignored/local file to silence the clean check.
2. After the helper writes the exact `.specify/delivery/<delivery_run>/slice-verdicts.yml`
   path, stage only that path, run the staged
   whitespace check, and create a separate coordinator commit containing only
   that exact run receipt. This is not the task-closure commit and must not
   include source, tests, `tasks.md`, planning artifacts, or runtime state.
3. Verify that the receipt commit advanced `HEAD`, contains only the exact run
   receipt, and leaves `git status --short --untracked-files=all` free of
execution-relevant dirt (declared operational records excepted). Record
   the receipt's original `verified_head`/check identity and the separate
   receipt-commit association; never relabel the checks as if they executed on
   the receipt commit. A receipt-only commit may be the next branch's
   coordinator descendant, but it does not replace the declared code base or
   the original checked HEAD.

If pre-existing authorization is missing, report the exact receipt path and
required project decision and stop. The concrete recovery is for the project
owner to authorize the exact receipt-only commit or to rerun with an already
approved ephemeral artifact policy; do not stage a broader path, add an ignore,
reset, stash, or continue to another slice. An explicitly approved ephemeral
policy may use its existing project-local receipt projection, but Ralph must
not switch policies during the run and the native clean-worktree preflight still
runs before the next slice.

After the receipt persistence transition and clean verification, run
`slice-check --run <delivery_run> --input <slice-id>` against the canonical
receipt. Only a passing machine check permits `SLICE_READY: <slice-id>` and
selection of a later slice after a clean branch preflight. A failed, missing, stale, unknown,
unauthorized, or dirty boundary never permits the next slice, and
`ALL_TASKS_DONE` is valid only when every task is closed and every slice receipt
is ready. Coordinator/runtime bookkeeping remains in the local run runtime
area and is not appended to this receipt merely to record a transition.

Ralph does not create, push, or merge a PR, mutate a remote, or silently extend
the approved slice/publication plan. Handoff consumes the approved publication
groups, and the separately authorized PR outcome owns remote transitions.

## Batch slice boundary and next-slice transition

In `batch` mode, do not run the standalone, flagged, or integration-only
classification checks at an intermediate slice boundary, do not write a
`slice-verdicts.yml` receipt, and do not call `slice-record` or `slice-check`.
The runtime rejects those per-slice receipt operations in batch mode. The
serializer freezes the whole Feature candidate for final outgoing Quality,
Standards, and independent Review; `batch-gate` then verifies every task
implementation commit is reachable and all formal owners bind the same final
snapshot. Classification-specific behavior remains part of the final review
and acceptance checks rather than disappearing.

After every task mapped to the current slice has an `implemented` runtime record:

1. Re-read the approved slice plan and verify its snapshot is unchanged.
2. Require a clean worktree (declared run operational records excepted) and
   confirm `require --kind task-implementation` still holds for completed work
   when the final slice is reached; at intermediate boundaries, verify the
   runtime task records for this slice directly rather than treating a later
   slice's unchecked tasks as failure.
3. For `single`, remain on the ordinary Ralph branch and continue with the next
   slice mapped to that branch.
4. For `stacked`, obtain and verify the next slice branch from the current
   implemented `HEAD` using the approved prefix, slice base, planning baseline,
   and execution-mode rules above. Do not switch to a stale branch, rebase,
   merge a convenient target, or cherry-pick. The next slice starts from this
   clean implementation head; every later stacked slice remains an ancestor of
   the final candidate.
5. Continue task selection only after the next slice preflight passes. Do not
   emit `SLICE_READY`, because the slice is implemented but not yet formally
   verified. If the current slice was the final slice, stop Ralph and emit
   `ALL_TASKS_DONE` only after `require --kind task-implementation` succeeds.

For `integration` execution in batch mode, block unless the approved base is
already one candidate checkout containing every task commit; otherwise require
`per-task` closure or an approved re-plan. At final completion, the Feature
workflow runs outgoing Quality/Standards/Review, `batch-gate`, and
`require --kind task-closure` before Evidence/Handoff.
