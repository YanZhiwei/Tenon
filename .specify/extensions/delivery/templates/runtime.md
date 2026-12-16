# Delivery runtime protocol

This is the single owner of the portable coordinator checkpoint and conditional
workflow transport. It supplements the native Quality, Standards, Reviewer,
Slice, and Core contracts; their semantic judgments remain authoritative.
`tasks.md` remains Feature's only execution queue. Reader-facing prose and gate
presentations follow `.specify/extensions/delivery/templates/language.md`;
runtime transport never decides the artifact language.

## Locations and execution

Run from the project root with Python 3.11 or later:

```text
<python> .specify/extensions/delivery/scripts/delivery_runtime.py <operation> --run <id>
```

Portable workflows take a `runtime_python` input, defaulting to `python`. The
project must pass a verified invocation (`python`, `python3`, or Windows `py -3`)
and repair its own shell startup failures; the runtime does not edit global shell
configuration or silently substitute another interpreter. Direct invocations do
the same.

The helper uses only Python's standard library and Git. It never invokes a model,
executes project tests, edits product code/tasks, commits, or contacts a tracker.
A failing operation exits nonzero with a concrete recovery action. Boolean
`needs` operations print exactly `true` or `false` without a newline, for Workflow
conditions; an invalid checkpoint is an error, never a passing/skip decision.

Portable workflows add `--workflow-run {{ context.run_id }}` to every helper
mutation. The helper reads that exact engine state, checks the run identity and
active occurrence, and records an idempotent operation key. If the host dies after
the helper persisted a ticket/attempt/result but before the engine recorded the
step, replaying the same authored step returns the same ticket/attempt/result
instead of allocating a second one. A new loop occurrence or different engine run
gets a new key; never reuse a key to make a real new round look completed. Direct
CLI callers may supply an explicit stable `--operation-id` instead.

The canonical root is `.specify/delivery/<delivery_run>/`. Operational state,
inputs, and normalized transport results live in its `runtime/` directory. Init
adds that exact directory and Spec Kit's operational `.specify/workflows/runs/`
ledger to Git's local `info/exclude`, preserving existing entries. Tracked files
remain tracked; a tracked dirty workflow ledger still requires explicit recovery. Project-owned evidence and approved planning artifacts retain their
existing tracked/ephemeral policy. A missing runtime checkpoint alongside older
artifacts is a legacy run: status reports it without inventing a pass or resetting
repair history. Recover/import the original identity and counters before starting
a new protocol run; do not give interrupted work a new run ID to reset budgets.

## Start, bind, and resume

1. `init --run <id> --lane feature|bugfix|lightweight` creates one checkpoint or
   validates the same existing identity. A Bugfix run also requires its explicit
   lowercase kebab-case `--bug-slug`; other lanes reject one. Init does not
   fabricate final evidence.
2. After Core Specify, the coordinator runs `bind --run <id> --feature-dir <path>`
   with the **actual** Feature path returned by Core. A portable workflow may instead
   use `bind --run <id> --feature-from-packet <run>/exploration.md` only when that
   packet contains exactly one explicit `FEATURE_DIR:`/`FEATURE_PATH:` marker emitted
   by Core. This binds its `spec.md`, `plan.md`, and `tasks.md`; missing later-stage
   files may be bound before they exist, but consumers must require them when needed.
   Bugfix uses `bind --run <id> --assessment <exact-path>`. `--input <path>` adds a
   governed input not otherwise visible to Git (for example an ignored policy file).
3. `phase --run <id> --name <phase>` records the current owner phase, not semantic
   completion. Use `exploration`, `planning`, `tasks`, `execution`, `verification`,
   or `handoff`. A terminal outcome cannot be overwritten by a phase update.
4. `status [--run <id>] [--json]` is read-only. With no ID it lists runs rather
   than guessing one. `resume --run <id> [--json]` returns the same authoritative
   status plus the pending owner/action. Neither command executes that action or
   reopens valid approvals. Unfinished reservations and missing/stale results are
   explicit blockers or next actions, not an empty budget.
5. `active` (no `--run`) is read-only run discovery for the argument-less Spec
   Kit hook adapters in `templates/hooks.md`. It returns `selection:
   single|none|ambiguous`, full status for every non-terminal run under
   `active`, and terminal/absent/corrupt runs under `inactive`. Exactly one
   active run may be selected; `none` makes a hook a no-op and `ambiguous`
   requires an explicit user choice, never recency. `verification-required` and
   `legacy` runs stay visible with their blockers so the caller stops for
   recovery instead of selecting another run. `active` takes no `--run`; use
   `status --run <id>` for a known run.
6. `export --run <id> --file <archive.zip>` creates a digest-bound transfer
   packet containing the run workspace, coordinator state, and matching Spec Kit
   Workflow ledger. It records the source HEAD and complete worktree snapshot.
   `import --run <id> --file <archive.zip>` only succeeds in a destination
   worktree at the same HEAD whose resulting snapshot is byte-identical. It
   rewrites the local root binding, records migration provenance, preserves the
   run ID and attempt counters, and refuses to overwrite an existing run or a
   conflicting Workflow ledger.
7. `metrics --run <id>` returns stable counters for CI or local telemetry when
   the caller has the local Run state. The result describes status, phase, stage
   verdicts, blockers, approvals, attempts, acceptance rows, and migration
   provenance. Its `telemetry` block also reports elapsed time, per-stage
   duration and repeat counts, human approval/rejection counts, and bounded
   repair resolution efficiency. It is observational and makes no semantic
   readiness decision.
   A clean publication checkout should use the JSON result from
   `verify-publication`, which does not require local Run state.

For Core Tasks/Analyze/Converge, also read the installed
`.specify/extensions/delivery/templates/core-adapter.md`.

## Doctor admission

Direct Workflows capture `speckit.delivery.doctor` and immediately run
`--workflow-run <engine-run> require --run <delivery-run> --kind doctor`.
The helper reads the completed Doctor output from that exact engine checkpoint.
Exactly one `SD_DOCTOR_VERDICT: pass` line is required. A blocked, missing,
ambiguous, or partial report stops before the next lane step. After fixing the
problem, start the installed Workflow again with the same Delivery run ID to
capture a fresh Doctor result. A resume at the failed guard retains the old report.
Inline Route must likewise stop for a blocked or missing Doctor verdict.

## Present and record an actual decision

Before a human gate, `present --run <id> --name <gate> --input <path> ...` stores
exact hashes of the files being shown. After the gate, `decide --run <id>
--name <gate> --choice approve|reject --source workflow-gate|user-reply|imported`
verifies those same bytes and records the actual supplied choice plus its source.
A portable Workflow uses `workflow-gate`; a shared-session reply uses
`user-reply` and must include `--quote "<the user's exact words>"`. `imported`
is for an explicitly migrated historical decision; `unspecified` is legacy and
is reported as missing provenance. `workflow-gate` requires the actual
`--workflow-run` engine identity; do not use it for an inline self-approval. A
changed file requires a fresh presentation;
do not replace the pre-gate fingerprint to make an old choice fit.

The native scope/design/Slice writer still records its required receipt and
semantic input manifest. Runtime decision receipts record what was presented and
chosen; they do not grant authority to later changed scope/design. Present bound
requirements with `--binding spec|plan|tasks|assessment` when their real paths are
already bound.

For Feature design, `present --name design` includes the bound Spec and Plan,
existing `research.md`, `data-model.md`, `quickstart.md`, and all regular files
under the Plan's `contracts/` directory. The coordinator writes this run's
`runtime/design-inputs.json` with a `paths` array of exact project-relative files
for any other reviewed inputs, including the cited policy and Proposed ADR
baseline. Use an empty `paths` array when there are no additional files. Pass
the exact file with `present --file` so the receipt binds the list and its
contents. Show the files from the pending receipt and verify their hashes before
asking for the design decision. Runtime status exposes those hashes under
`approval_provenance.design.inputs`. Direct Workflows bind the decision to their own
`design-present` output. Changing, adding, or removing a design file requires a
fresh presentation and a new actual approval. A revised receipt cannot make a
previous Workflow choice cover different bytes. To resume a stopped Workflow on
an updated design, use the shared-session route to present the new files and
record the user's actual new `user-reply` approval, then resume the same Workflow.
Feature execution checks the
design files again, allowing the canonical exploration packet to accumulate
its later planning bookkeeping.

A workflow begins `checkpoint`, dispatches Delivery Route `action=checkpoint`,
and records its normalized result before `require --kind planning`. The native
handoff evidence is exactly
`.specify/delivery/<delivery_run>/runtime/core-handoff.md`; the checkpoint result
references it as `report`, and Ralph reads that same file before task selection.
The coordinator
may create a planning commit only under already established project Git
permission for the exact displayed paths. The helper verifies that this operation
changed no reviewed input bytes and that the committed range contains only the
explicit approved planning files; it associates those unchanged Analyze inputs
with the resulting HEAD. Missing authorization, unrelated dirtiness, changed
approvals, or incorrect branch/base blocks. A script never authorizes or creates
its own commit.

## Structured owner results

Ralph uses `slice-record` to write the canonical run-local `slice-verdicts.yml`
from the native JSON candidate and `slice-check` to validate the persisted
receipt before announcing slice readiness in `per-task` mode. `batch` mode
rejects both operations and defers verification to `batch-gate`; use the Ralph
slice template for the exact arguments and staging contract. Handoff uses `handoff-check` for
the native PR body before emitting readiness, and `phase --name handoff`
enforces the same byte-level validation when it binds the body to the snapshot.

When a command receives `runtime_stage=<stage>` and `runtime_result=<path>`, the
coordinator follows this sequence. The independent reviewer remains read-only.

1. A workflow `begin --stage <stage>` writes
   `runtime/input-<stage>.json`. Resume reuses an unfinished input only with the
   explicit `--resume` flag and unchanged inputs; otherwise inspect the pending
   stage and recover it. Do not silently replace it.
2. Read that input file. Execute the native owner contract. Preserve native
   findings, reports, and original check receipts.
3. The coordinator writes the result JSON at the supplied exact path (normally
   `runtime/result-<stage>.json`) and the separate machine `native_receipt`. Both
   use the exact stage, `scope`, ticket, and input fingerprint from the begin
   file and reference the real native report; the receipt additionally binds its
   exact HEAD, `evidence` list, and `data`. The owner never upgrades an
   incomplete/blocked native report to pass.
4. Workflow `record --stage <stage>` validates and consumes that result. Missing,
   malformed, stale, mismatched-run/lane/stage/ticket, conflicting native verdict,
   or tampered report/receipt/evidence references stop the workflow even when the
   host CLI exited zero. A resumed consumer does not rely on another process's
   conversation or stdout.

Instead of hand-writing the envelope and receipt, a coordinator may run:

```text
<python> .specify/extensions/delivery/scripts/delivery_runtime.py owner-result --run <id> \
  --stage <stage> --report <native-report> --data <data.json> --verdict <verdict> \
  [--output runtime/result-<stage>.json] [--receipt runtime/native-receipt-<stage>-<ticket>.json] \
  [--record-result]
```

`owner-result` copies the exact pending ticket, scope, input fingerprint, lane,
and input HEAD into both files, hashes the real report bytes, and collects
evidence recursively from `data`. A data evidence value may use
`{"path": "...", "sha256": ""}` to ask the helper to hash that run-local file;
nonempty hashes are preserved and still validated. `--record-result` delegates to
the same `record` validation described below; it is not a bypass. Workflows that
already declare adjacent `begin` and `record` steps should build without
`--record-result` and keep that explicit transition. The native owner still
supplies the verdict and semantic report; the helper makes no quality judgment.

Envelope (exact keys; no extras):

```json
{
  "schema_version": 1,
  "delivery_run": "run-01",
  "lane": "feature",
  "stage": "review",
  "scope": "outgoing-diff",
  "ticket": "copy from input-review.json",
  "input_fingerprint": "copy from input-review.json",
  "verdict": "pass",
  "report": {"path": ".specify/delivery/run-01/reviews/outgoing-diff/review-<ticket>.yml", "sha256": "hex SHA-256 of original bytes"},
  "native_receipt": {"path": ".specify/delivery/run-01/runtime/native-review-<ticket>.json", "sha256": "hex SHA-256 of receipt bytes"},
  "data": {}
}
```

The normalized envelope is transport, not the native report. The owner also
writes exactly one machine receipt that binds its actual output:

```json
{
  "schema_version": 1,
  "receipt_type": "delivery-native-owner",
  "delivery_run": "run-01",
  "lane": "feature",
  "stage": "review",
  "scope": "outgoing-diff",
  "ticket": "copy from input-review.json",
  "input_fingerprint": "copy from input-review.json",
  "verdict": "pass",
  "report": {"path": "same report reference as the envelope", "sha256": "same hash"},
  "head": "actual output HEAD for checkpoint, otherwise the pending input HEAD",
  "evidence": [{"path": "...", "sha256": "..."}],
  "data": {}
}
```

`receipt_type`, `head`, `evidence`, and the exact identity/verdict/report/data
values prevent a fresh envelope from relabeling an old/blocked/native report.
`evidence` is the ordered list of every `{path,sha256}` reference found under
`data`, and no other evidence may be added. A machine-readable native verdict
header (`QUALITY_VERDICT`, `STANDARDS_VERDICT`, `REVIEW_VERDICT`,
`ANALYZE_VERDICT`, `CONVERGE_VERDICT`, `CLARIFY_VERDICT`, `SIMPLIFY_VERDICT`,
`SIMPLIFY_VERIFY_VERDICT`, or `SD_CORE_HANDOFF`) must agree with the envelope.
`report`, `native_receipt`, and evidence references must be real regular files
within this run; source bytes are hashed, not re-labeled. Fields under `data`
depend on stage:

| Stage | Verdicts | Required data |
| --- | --- | --- |
| `quality` | `pass`, `blocked` | `checks`: array of `{command, exit_code, evidence:{path,sha256}}`; a pass requires integer zero for each check. `required_checks` must list every configured command for every applicable profile, and `tests_required` must match whether those commands include a profile `test` command. Mark test checks with `kind: test`. Original runner evidence must show positive execution, using an optional `test_report:{path,sha256}` for a separate report. An empty passing list requires `applicability: not-applicable` and a concrete policy-backed `reason`. |
| `standards` | `pass`, `blocked`, `incomplete` | `coverage`: `complete` or `incomplete` |
| `review` | `pass`, `blocked`, `incomplete` | `dimensions`: all six native dimension keys; `coverage`; `independence`: `independent`, `accepted-self-review`, or `self-review`; `findings`: `{id,status,blocking,evidence?}` array; `repairable`: boolean; `governance_traceability`: nonempty row list on new results. Accepted self-review also needs an `acceptance` file reference to the actual user decision. A pass needs current passing Quality/Standards records, full coverage, all axes pass, accepted independence, complete passing governance traceability, and no unresolved blocker. Every previously unresolved finding must be explicitly accounted for; resolved/dismissed findings need evidence references. Feature acceptance rows follow `requirement_test_gate` in `delivery-config.yml`, which defaults to `mode: required` with the shipped ID prefixes and may set `mode: off` or disallow `not-applicable`; a required gate blocks a pass until every identified requirement has current relevant test evidence. |
| `converge` | `converged`, `tasks-appended`, `blocked` | `appended_tasks`: exact appended Task IDs. Only append-only changes to the bound `tasks.md` are allowed; converged leaves it byte-identical. |
| `clarify` | `ready`, `blocked` | `needs_approval`: boolean, true only for an actual remaining/material requirements decision; the bound Spec is its only permitted non-workspace mutation |
| `analyze` | `pass`, `blocked`, `incomplete` | `coverage`: complete/incomplete; actual blocking findings still block execution |
| `simplify` | `none`, `candidates`, `blocked` | `candidates`: unique array of candidate IDs; no source or Task mutation during the scan |
| `simplify-verify` | `pass`, `fail`, `not-applicable`, `blocked` | `accepted_candidates`: exact IDs from the immutable proposal and actual same-run Simplify decision receipt; an accepted candidate cannot close as not-applicable; `fail` records a real failed verification and blocks closure. Native verification covers actual lane-owned application. |
| `checkpoint` | `pass`, `blocked` | `planning_stage`: `initial`, `converge`, `simplify`, or `outgoing-repair`; `approved_paths`: exact subset of this checkpoint ticket's native `runtime/planning-inputs-<ticket>.json` manifest; `branch`: actual verified branch; `base_head`: the pending checkpoint's entry HEAD; `authorization`: actual project policy/user decision citation; optional `planning_commit`, `task_ids`, `slice_mapping`, and association identity. A pass needs a clean execution entry, unchanged passing Analyze inputs, and only approved manifest paths in any intervening commit. Declared run operational records (`runtime/`, `reviews/`, `receipts/`, task/slice verdicts, `evidence.md`, PR bodies) and Spec Kit's workflow-run ledger do not block; source, planning, test, policy, or unrelated paths do. The manifest lists each exact path and `source_owner` (`core`, `decision`, or `adr`). Markdown Proposed ADRs may be nested beneath configured ADR roots. Decision-owned companions are limited to root README indexes or exact Markdown Decision `context_files`, with current hashes in this run's approved native `design` input map and the actual changes covered by the design gate. Accepted ADRs cannot enter as companions. |

Six review keys are `requirements`, `code_quality`, `architecture`, `correctness`,
`security_compatibility`, and `test_effectiveness`, using the native Reviewer
contract. This transport does not replace the full native report or pretend to
verify its semantic truth. It makes completeness, identity, freshness, and the
existing judgments executable instead of equating process success with approval.

Newly recorded Reviews also include `governance_traceability`: an array of rows
with exact keys `source`, `authority`, `clause`, `requirement`, `dimension`,
`applies_to`, `assessment`, `evidence`, `finding_ids`, and `note`. The runtime
checks row shape, allowed values, evidence presence, finding references, and
verdict consistency: `violation` requires a blocked named dimension and overall
Review plus an unresolved blocking finding; `unavailable` prevents pass in its
dimension and overall Review; and `evidence` is required for every assessment
other than `unavailable`. The runtime does not judge whether the Reviewer read
or interpreted a project rule correctly. Existing stored Reports recorded
before this field existed remain readable; when the field is present, it is
also validated on reuse.

Fingerprints include HEAD, Git-tracked and relevant untracked files (bytes and
modes), explicitly bound ignored inputs, root `AGENTS.md`, applicable nested
`AGENTS.md` when tracked/nonignored or bound, Constitution, Delivery config,
Quality config, and these canonical run-root inputs when present: `exploration.md`,
`slices.md`, `decision-context.md`, `code-context.md`, and `simplifications.md`.
Only `runtime/`, `reviews/`, `receipts/`, task/slice verdict files, `evidence.md`,
and rendered PR bodies are excluded coordinator bookkeeping. For the canonical
`slices.md`, the post-gate receipt lines (`SLICE_APPROVAL`,
`Choice / accepted risks`, `Choice`, `Approved by`, `Approved mode / snapshot`,
`Approved mode`, `Approved at`) are declared receipt metadata excluded from the
runtime content hash; `SLICE_PLAN_FINGERPRINT` and all plan content remain
included, so a plan change still invalidates reuse while the required approval
write does not create a false stale state. Approved requirements
and any other meaningful ignored inputs must be bound explicitly. Original
report/check evidence hashes are rechecked on reuse. Product code must not live in
the Delivery workspace. Project checks must leave generated caches/artifacts
ignored (normal `.gitignore` practice); an unignored file written during a
read-only owner stage invalidates that result, and the run must clean/ignore it or
refresh the owner rather than restamp the fingerprint. Do not use this rule to
hide real source changes.

Each result records the snapshot it validated. A stored pass is reusable only
while that snapshot still matches, its native report/evidence bytes are unchanged,
the stage has no unfinished pending ticket, and any declared dependency receipts
remain current. Review depends on current Quality and Standards results.

### ADR verification in final Review

A project opts in by tracking `.specify/adr-review.json`. It maps each
project-relative ADR Markdown path to an array of literal project-relative file
paths or directory prefixes ending in `/`. The ADR file itself is implicit.
Use the repository's target branch as `origin/HEAD` (falling back to
`origin/main`) and keep that remote-tracking ref current before final Review.
Delivery uses the target SHA and its merge base with HEAD. It checks committed,
staged, unstaged and nonignored untracked paths, including both sides of renames.
Editing the map requires reviewing all ADRs registered by the old or new map.

When the pending outgoing-diff input has `adr_review`, it provides `target`,
`base`, and the exact `paths` to review. The native Reviewer returns
`data.adr_review` with this shape, including an empty `checks` array when no
ADR is impacted:

```json
{
  "ticket": "<pending Review ticket>",
  "input_fingerprint": "<pending Review fingerprint>",
  "target": "<target SHA>",
  "base": "<merge-base SHA>",
  "checks": [
    {"adr": "docs/decisions/0022-scheduling.md", "verdict": "pass", "evidence": "<clause, implementation, and test or other verification>"}
  ]
}
```

Use one check per expected path, with `pass`, `blocked`, or `incomplete`.
A final Review pass requires all ADR checks to pass. See the native Reviewer
contract for how to judge alignment. The runtime checks exact scope and
identity when recording and reusing the Review. A new ticket, changed project
snapshot, or moved target requires a fresh native judgment. Task reviews and
projects without this policy continue using the usual Review receipt.

## Task-close transport

Ralph owns task implementation and Git commits. For every SD Feature run,
`delivery-config.yml` supplies `task_closure_mode: batch | per-task`. New
projects default to `batch`; existing configurations that omit the key keep
legacy `per-task`. Runtime `init` freezes the resolved mode in run state, and
`status` reports `task_closure_mode`; changing configuration mid-run never
converts existing task records. Use the project's verified Python invocation
for every helper operation. Machine associations live only under
`runtime/task-closures/<TaskID>.json`; they are evidence for the existing queue,
never a second queue.

`batch` defers formal verification until the complete candidate after code
completion. `tasks.md` and per-task commits track implementation progress;
`runtime/batch-closure.json` records the one current formal closure. `per-task`
preserves task-scoped Quality, Standards, Review, and `task-verdicts.yml`
before each task commit. The two modes never substitute for one another: batch
rejects `task-gate`/`task-record` and per-slice receipts, while per-task rejects
`task-implement` and skips `batch-gate`.

### Per-task mode

1. Before edits, `task-start --run <run> --task T001 --branch <approved-branch>
   --input <allowed-path> ...` requires the selected unchecked Task ID, actual
   branch, clean entry, and exact allowed paths/directory prefixes. It preserves
   the original task-start HEAD and queue. A resumed task cannot reset these.
2. After implementation, use the existing owner `begin`/`record` transport for
   Quality, Standards and Review with runtime `--scope task-T001`. The native
   commands still receive `scope=task task=T001`, their pending input and exact
   result path. Keep each task/ticket's native reports and check evidence immutable.
   All three passes must bind the same current pre-commit code/requirements
   snapshot, complete six-dimensional review, and accepted actual independence.
3. Write `runtime/docs-refresh-T001.json`: either
   `{"required": false, "reason": "concrete applicability reason"}` or
   `{"required": true, "verdict": "pass", "input_fingerprint": "exact pending fingerprint", "report": {"path": "native run-local report", "sha256": "original hash"}}`.
   `updated` and `unchanged` are also accepted passing docs verdicts; blocked or
   stale docs cannot close. Then run `task-gate --run <run> --task T001 --file
   <exact applicability path>`. The helper archives the owner results and reviewed
   Git blob/mode projection without editing the queue or creating a commit.
4. Only after the gate passes may Ralph change that task's checkbox, persist its
   native receipt, stage the verified task paths and create its one-task commit.
   `task-record --run <run> --task T001 --commit <full-SHA>` verifies the sole
   parent, exact Task ID, actual committed blobs/modes, unchanged requirements,
   selected-checkbox-only queue transition and clean execution worktree. It
   associates the original reports with that commit without relabeling them as
   reviews of a later HEAD. It never commits or marks a task itself.
5. Before `ALL_TASKS_DONE`, Converge closure, Evidence and Handoff, run
   `require --run <run> --kind task-closure`. Every checked Task ID must have its
   own complete, reachable, hash-valid committed association in queue order.
   Checkbox-only completion, a final outgoing-diff report, missing/tampered
   native evidence or a mismatched commit cannot replace a task receipt. The
   Feature Workflow invokes `require --kind task-implementation` after every
   Ralph dispatch (which resolves to this closure audit in per-task mode) and
   invokes `require --kind task-closure` before Evidence.

### Batch mode

1. Before edits, use the same `task-start --task T001 --branch ... --input ...`
   contract. It records the task-start HEAD, allowed paths, and exact queue.
2. Implement the task and run its meaningful targeted development checks. Keep
   their actual outputs, but do not create task-scoped Quality, Standards, or
   Review owner receipts, formal docs-refresh records, or per-task receipts.
3. Check only the selected task box, stage allowed paths plus declared
   task-state paths, commit with the Task ID, and verify a clean execution
   worktree. The box means implementation complete in this mode; it is not a
   formal closure verdict.
4. Run `task-implement --run <run> --task T001 --commit <full-SHA>`. It verifies
   the sole-parent commit, exact Task ID, allowed-path change set,
   selected-checkbox-only queue transition, and clean worktree, then stores
   `status: implemented` and the commit's tree identity. It does not approve any
   owner stage. Repeat for every task; `task-implement` is idempotent only for
   the original commit and never resets a failed/recovered task.
5. Do not create per-slice receipts. At each approved slice boundary, use
   Ralph's batch implementation transition: verify the slice's tasks are
   `implemented` with a clean worktree, keep `single` on the ordinary branch, or
   create/reuse the next `stacked` branch from the current implementation HEAD.
   Batch supports linear `single`/`stacked` execution; `integration` requires
   `per-task` unless the approved base is already one candidate checkout that
   contains every task commit.
6. After Ralph, `require --run <run> --kind task-implementation` confirms every
   task box is checked, every task has a unique reachable verified
   implementation commit, task definitions/order are append-only, and the
   worktree is clean. It does not claim final delivery closure. The Feature
   workflow repeats this audit at Converge closure.
7. After code and documentation are complete, the normal Feature workflow runs
   configured Docs Sync, package README judgment, outgoing Quality, Standards,
   and independent Review once against the same
   final candidate snapshot (`scope=outgoing-diff`). Existing exact-input test
   receipts may be reused; changed candidates may not inherit stale passes.
   Then run `batch-gate --run <run>`. In batch mode it verifies all task
   implementations and requires current passing `outgoing-diff` Quality,
   Standards, and Review bound to the same snapshot/tree, including Review's
   exact Quality/Standards dependencies and native pass reports. It writes
   `runtime/batch-closure.json` with the reviewed snapshot, tree, owner receipts,
   and task commit set. In per-task mode the command is an explicit no-op.
8. Before Evidence/Handoff, `require --run <run> --kind task-closure` verifies
   the current `runtime/batch-closure.json` against the unchanged candidate and
   all implementation records. Any relevant code, queue, policy, or requirement
   change makes it stale: refresh affected final owners and rerun `batch-gate`;
   do not restamp the old closure. `phase --name handoff` and `require --kind
   evidence` run the same final audit. The later Evidence/Handoff workflow step
   must not require or fabricate per-task `task-verdicts.yml` or
   `slice-verdicts.yml`.

A legacy run without these original task receipts needs explicit recovery from
its original evidence. Do not fabricate task passes or import a final review as
historical task approvals. A standalone Ralph installation with no Delivery run
retains its native closure contract and must report that it lacks this machine
transport. A current version number or successful installation is not proof that
an existing run used the helper.

## Conditional loops and persistent budgets

`needs --kind review` is true until a complete current pass exists. It never
skips missing/invalid coverage. `needs --kind repair` is true only for a current
blocked Review with confirmed repairable blockers; incomplete evidence requires
recovery, not speculative edits. `require --kind review` is the final machine
guard, followed by the native human review gate.

`reserve --kind review|convergence [--scope <scope>]` persists an attempt before
an edit/execute pass and enforces the configured integer limit (1–3). Default
scope is `outgoing-diff`; Task repairs use `task-<id>`. A pending reservation
survives a new process/HEAD. Per-run state writes use an operating-system lock
and check the current state revision before replacing it. If two callers race,
the one with stale state must read status and recover the pending attempt before
dispatching any work. `reserve --resume <attempt>` returns that same reservation
rather than allocating another; a bare `--resume` is invalid.
Workflows may add `--plain` to print only the reserved integer for a later command.
The three outgoing Workflow repair loops pass that integer to `dispatch-review-fix`.
The helper holds one per-run lock while Spec Kit dispatches the native Review Fix
command. Another resume stops while that dispatch is active. A completed outcome
can be replayed from the same attempt without dispatching again. A failed or
interrupted dispatch leaves the attempt pending and re-enters it with
`resume_attempt=true` so the repair owner can reconcile existing work.
`complete --kind <kind> --attempt <n>` marks its completion; it does not produce a
passing Review.
The native Review Fix owner consumes the reserved attempt, never double-counts
it, and still stops for scope/design changes. A Feature outgoing repair that
changes `tasks.md` or its slice mapping must pass the same Slice → Analyze →
combined gate → approval writer → authorized planning checkpoint → Ralph path
before the repaired queue runs; a source-only repair within the unchanged queue
does not create a planning transition. Because the repair owner is already inside
a bounded review pass, this outgoing-repair checkpoint may be the native nested
form: the Route writes a unique `planning-inputs-outgoing-repair-<attempt>.json`
and native handoff, and performs only the authorized commit; it must not create a
pending runtime checkpoint ticket it cannot record. Ralph consumes the native
handoff. Initial/converge/simplify checkpoints still use the recorded runtime
stage.

Convergence starts with one Core assessment. A `tasks-appended` result may enter
at most the configured number of Analyze→planning checkpoint→Ralph→checks→Core
reassessment passes. Reassessment is included in the reserved pass. At the cap,
unresolved or newly appended work blocks; it is not silently marked converged.
`needs --kind convergence` checks this same state and budget;
`require --kind convergence` requires a current `converged` result.

`needs --kind clarification` / `simplification` expose genuine decision/candidate
results. For Simplify, `present --name simplify --input <canonical-proposal>` saves
the current proposal bytes and candidate IDs. `decide --name simplify` records
the actual choice; rejection skips optional simplification and continues the lane.
`needs --kind accepted-simplification` gates lane-owned application. Keep that
proposal immutable after the decision and put application bookkeeping in runtime;
changed proposals require renewed presentation. Record native `simplify-verify`
and require its pass after application. `needs --kind simplification-verification`
refreshes only accepted candidates when their verified inputs become stale.

`needs --kind quality|standards|review` detects missing/stale owner receipts.
`needs --kind tasks` reads the bound queue for unchecked tasks but does not select,
reorder, or close them. No candidates/appended tasks means downstream model
processes can be skipped. Project-required approvals remain mandatory.

## Handoff and outcome

Before Evidence/Handoff, `require --kind approval-provenance` requires approved
scope, design, and execution for Feature and approved assessment for Bugfix.
Lightweight has no mandatory formal approval. For all lanes every recorded
`approve` must have source `workflow-gate`, `user-reply`, or `imported`.
Legacy `unspecified` receipts must be re-presented and re-recorded; a visible
approval is not treated as proof of an actual user decision.

After native Evidence/Handoff succeed, `require --kind evidence` verifies and
persists the same-run evidence identity; `phase --name handoff` reports
`handoff-ready` only with a current complete Review, current evidence, and the
actual nonempty native `pull-request.md`/`pull-request-<slice>.md` body observed
at that content. This means ready to publish/review, not published or delivered.
Status identifies the external event still pending and reports a previously
observed Evidence/PR body that disappeared or changed as a blocker.

After Close, status checks the recorded Evidence bytes and run/lane identity.
A verified outcome stays closed across later HEAD and working-tree changes.
An active Handoff still requires the original reviewed inputs to be current.

Before terminal native Close writes, `outcome --outcome merged|closed|superseded
--verified --pr <reference>` validates the transition. `unverified` always exits
nonzero without changing state or artifacts. A concrete existing PR cannot be
replaced by a different one; pending may bind to the first verified PR. The
native Close owner still verifies the configured tracker, writes durable evidence,
and applies its exact retirement allowlist; the helper never deletes artifacts.
`--verified` records the native owner's observed fact; it does not query a tracker
or turn a user assertion into observed evidence.

`close-record` also carries the run's decision state into the current outcome
block. Pass `--adr-sync synced|pending|not-applicable` and one `--adr-ref
<project-relative ADR path>` per referenced record. `synced` fails closed unless
every named record is settled (accepted, rejected, superseded, deprecated, or
withdrawn) and requires confirming `speckit.decision.check` first; `pending`
records the exact acceptance follow-up; `not-applicable` is only for a run with
no architecture decision. History outside the current block stays byte-for-byte
unchanged.

### Final publication check

When Git carries the durable Evidence, select the single or final publication
group from the approved slice map. For an intermediate group, identify the
final group that will carry the record. Project CI or the authorized publisher
resolves the actual PR base and source commit from the provider and takes
`reviewed_head` from the run's Review/Handoff. Run the following command from
the repository root with those commits available locally.

```text
<python> .specify/extensions/delivery/scripts/delivery_runtime.py verify-publication --run <id> --lane <lane> --base <pr-base-sha> --head <pr-source-sha> --reviewed-head <reviewed-sha>
```

The read-only check works in a clean checkout without the run's local state.
It reads the canonical Evidence blob from the specified source tree, checks
that this PR adds or updates it relative to its merge base, and verifies its
run, lane, path, reviewed commit and fingerprint fields. Every other tree
entry must match the reviewed commit. A source change requires refreshed
Review and Evidence. Use the actual source SHA even when CI has checked out a
synthetic merge. Preserve the separate publication binding and any archive
needed by Close when the published SHA differs from the reviewed SHA.
