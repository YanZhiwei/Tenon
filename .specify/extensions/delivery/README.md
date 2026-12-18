# Spec Kit Delivery Core

Creates project-local delivery configuration, checks installed components,
investigates and scopes a request, plans internal review slices plus an
execution/publication policy, routes delivery, and renders slice or rollup PR
handoffs. Distributed defaults do not assume a framework, ADR path,
stack provider, or check; reader-facing artifact prose follows the project's
explicit convention or the request language through the shared
[language contract](templates/language.md).

## Commands and installation

Install this root with `specify extension add --dev /absolute/path/to/extensions/delivery`
in a clean target Spec Kit project, or install the version-pinned distribution.
Invoke commands through the active host, not as shell executables:

- `speckit.delivery.init`: review and initialize agent instructions, the
  Constitution, documentation rules and Docs Sync settings, shared Git rules,
  and project Quality Profiles from the packaged governance baselines.
- `speckit.delivery.sync`: reconcile existing SDD governance, active-host
  instructions/entries, and local/Quality/CI coverage against verified facts.
- `speckit.delivery.doctor`: run a standalone project readiness check, separating
  installed, configured, and executable evidence, then detect missing or stale
  components, profiles, and rule owners.
- `speckit.delivery.explore`: establish the current implementation baseline; investigate code, history, and references; show candidate scope.
- `speckit.delivery.method`: apply a configured design, diagnosis/testing, or review method inside the existing phase.
- `speckit.delivery.skill`: run a pinned mature Skill inside the existing owner scope.
- `speckit.delivery.slice`: plan internal review slices, classify trunk safety, and resolve execution/publication modes.
- `speckit.delivery.context`: optionally assemble an implementation-context brief.
- `speckit.delivery.route`: orchestrate the selected lane and user approvals.
- `speckit.delivery.lightweight`: perform a bounded mechanical change.
- `speckit.delivery.review-fix`: coordinate one verified, lane-owned repair pass.
- `speckit.delivery.handoff`: render an evidence-backed PR body locally.
- `speckit.delivery.pr-status`: read the current GitHub PR head, checks, review
  threads, merge state, and blockers without mutating remote state.
- `speckit.delivery.close`: record the actual PR outcome and retire abandoned
  run-workspace artifacts.

Starting with `0.4.0`, the manifest declares `sd` as an alias of
`speckit.delivery.route`. The installer creates `/sd` in OpenCode,
`$speckit-sd` in Codex Skills mode, and `/speckit-sd` in Claude Code from the
same router source, with the same request input and Delivery ownership. Installing
this extension directly or through the Bundle supplies the alias; refresh and
removal manage both entries together. No facade skills need to be copied.

## Project governance and Harness maintenance

Init and Sync share the [project reconciliation contract](templates/project-sync.md).
Init establishes missing foundations within one setup review; Sync preserves
existing project choices and repairs evidenced drift. Doctor remains read-only,
and Docs Sync retains ordinary authored/README/projection maintenance.

Invoke `speckit.delivery.sync mode=check target=all` through the active host
(`/sd sync` is the router shortcut). Check is the default and makes no changes.
Use `mode=apply` to review and approve exact repairs; `target=sdd|harness` narrows
the owners that may change. Results are `PROJECT_SYNC: unchanged|drift|synced|blocked`,
with rule owners, evidence, exact changed paths, checks and deferred policy gaps.
A narrow sync result is separate from overall project readiness.

Init proposes evidence-backed testing-policy and Harness documentation, preserving
equivalent existing owners and custom paths. Compatibility, security and recovery
pages are conditional, not an empty default scaffold. `DOCUMENTATION_OWNERS`
records adopted/equivalent owners and omissions; `GATE_COVERAGE` separates actual
`required|advisory|not-applicable|proposed` obligations from execution evidence.
Architecture/API/security/host checks use verified native mechanisms or explicit
semantic owners. This report does not add config keys, dependencies or runtime
gates; missing unadopted filenames and future tooling alone cannot block a repair.

Run after a controlled upgrade or relevant governance, manifest, CI/tool, host
or architecture changes, not as a fixed step after every task. Shared host entries
are not caches; new setups propose tracking them. The installed Git policy
helper's `check --artifact-policy <policy> --shared-path <exact existing file>`
verifies effective ignore rules for each required shared entry/document.
Repeated `--shared-path` arguments cover additional files. Trackability does not
prove commitment or a clean-clone restore; those need separate evidence.

Synchronization neither copies rulebooks into `AGENTS.md` nor resets configured
policies. It does not create a Run, queue or evidence ledger. New tooling, source
baseline fixes, component upgrades, remote settings and Git publication require
separate authorization. Structural checks do not prove live-host execution or
semantic review.

The router owns lane transitions and approval; Explore owns investigation, not
implementation or Bug assessment; Slice owns internal review boundaries,
execution/publication planning, and policy,
not execution. Core Spec Kit continues to own spec, plan, and tasks; Decision
owns ADRs.

## Evidence-first exploration

Explore follows the single execution contract in
[its command](commands/speckit.delivery.explore.md), using the shipped
[scope packet template](templates/exploration.md). It distinguishes existing
capability, new capability, and defect investigations from delivery lanes, and
records the discussion type: feature change, architecture/mechanism change,
defect, or idea/unknown. It establishes an evidence-backed current implementation
baseline—state, entry points, runtime/data flow, ownership/extension points,
tests, binding constraints, and gaps—before external research. Investigations
include relevant source/tests, current-project Issues/PRs/commit diffs, and
proportionate GitHub reference research with fixed versions/SHAs and actual
implementation paths. References are tied to recorded gaps; unrelated external
material is context, not a candidate. New capabilities get external research by
default; new mechanisms/architecture choices also need it. Small understood
extensions may skip with a reason. Bugfixes prioritize local evidence and
implicated upstream history. Unavailable research is a limitation, not a
fabricated success.

The packet separates the desired outcome, symptom, and proposed mechanism, asks
only material unanswered questions, and compares viable alternatives without a
fixed option count. For new capabilities, new mechanisms, and
architecture/mechanism changes, it includes an architecture direction comparison
using gap IDs; a small understood extension may state why that comparison
is unnecessary. Consequential choices include counterevidence and credible
indirect effects, with hypotheses kept distinct from observed behavior. It also
bounds concepts, adjacent owners and research questions, preserves rejected
hypotheses, reconciles conflicting sources, and states when research can stop.
Authorized read-only research is sized by independent questions and resource
limits; repeated citations from multiple agents are not independent evidence.
Decision-critical gaps still block readiness.

Explicit requests for broader history, newcomer-comprehension, PR-performance, or
recurring-defect audits load [focused audit guidance](templates/focused-audits.md).
It defines coverage/time cohorts, separates delivery delay from runtime slowness,
checks whether historical constraints still apply, and returns supported prevention
proposals to existing owners. These are optional prompt methods, not automatic
telemetry, cross-run correlation, or permission to refactor/adopt project rules.
Ordinary delivery keeps its bounded research and existing packet/approval path.

The user sees the current implementation baseline and candidate change tree in
the conversation, both repository-relative and including tests. The baseline
precedes reference research; candidate paths are marked new, modify, reuse,
no-change, or uncertain. Complex relationships may use Mermaid/SVG; directory
trees remain required, and AI image generation is not used.

## Checkpoints and handoff

Feature runs Doctor and decision discovery, then Explore and a **scope gate before
specify**. Core stages then run one at a time with a **reading review** after
each: Specify shows `spec.md`; Clarify shows the final spec and checklist; Plan
shows `plan.md` plus the actual research/data-model/contracts/quickstart files
before the **plan gate**; Tasks shows `tasks.md`; Analyze shows its report and
task coverage before the combined execution/slice gate. Each review reproduces
every required file in full, checks the recorded artifact language, and stops for
the user's actual continue/revise choice. A revision reopens the affected stage
and downstream gates.

These are reading reviews, not new Delivery approvals. The three formal gates
remain scope before Specify, design after Plan, and execution/slice after
Analyze. The stage review confirms the user saw the current Spec Kit artifact;
it does not approve design, execution, or implementation. Material expansion
renews its owning approval rather than silently growing the task queue.

The [Plan checkpoint](templates/exploration.md#architecture-constraints) also owns
an `Architecture constraints` table in the actual feature's `plan.md`: source and
authority, affected paths, design response, verification owner/mechanism, and
existing/planned/semantic-only/unsupported coverage. The same design gate reviews
it; Tasks/Analyze carry its IDs and verification work, and Brief/Standards/Review
consume the applicable rows. Binding-rule exceptions follow project governance;
accepting a check limitation does not waive a rule. Doctor reports unreachable
applicable policy sources and rules with no owner/mechanism, rather than requiring
a particular architecture filename or treating an empty source list as coverage.

The same template owns [phase handoff](templates/exploration.md#phase-handoff):
role/outcome, required and conditional reading with purpose/authority, approved
input identity, permitted operations, known gaps, and expected return evidence.
Ralph owns the implementation packet and Review owns reviewer inputs; current
Decision/Code Context and Quality Brief outputs are reused where relevant.
Hashes establish identity, not comprehension. The
[cooperation/context plan](templates/exploration.md#cooperation-and-context-plan)
is part of the existing design approval and snapshot, with dependencies carried
into Tasks/Analyze. It separates research concurrency from implementation
isolation, names integration verification and review independence, and scales
down to a short sequential plan for simple work. These are prompt contracts,
not an automatic multi-agent scheduler or a new runtime receipt schema.

## Spec Kit hooks

The manifest registers argument-less `speckit.delivery.hook-*` adapters so a
direct Core/Bug command invocation keeps the active run's governance instead of
bypassing it. The shared [hook contract](templates/hooks.md) owns run
resolution, reuse, and limits. Each adapter resolves the single active run with
the read-only `delivery_runtime.py active` operation: no active run is a no-op,
multiple active runs require a user choice, and a lane that does not own the
surrounding command is skipped.

| Event | Adapter | Optional | Native preparation (reused when current) |
| --- | --- | --- | --- |
| `before_specify` | `hook-explore` | no | Decision discovery + exploration packet; records the actual direct-path scope choice |
| `after_specify` | `hook-bind-feature` | no | Bind the actual Core Feature directory |
| `before_plan` | `hook-plan-context` | no | ADR resolution + gap-only code context |
| `after_plan` | `hook-propose` | no | Proposed ADR baseline + pre-gate design snapshot |
| `after_tasks` | `hook-slice` | no | Slice plan mapped to real Task IDs |
| `after_converge` | `hook-slice` | no | Renewed mapping for appended Task IDs |
| `before_implement` | `hook-brief` | yes | Pre-edit quality/architecture brief |
| `after_implement` | `hook-simplify` | yes | Read-only simplification scan |
| `after_bug_assess` | `hook-bind-assessment` | no | Bind the actual Bug assessment |
| `before_bug_fix` | `hook-brief` | no | Assessment-bound pre-edit brief, including repair rounds |
| `after_bug_test` | `hook-simplify` | yes | Read-only scan on current repaired contents |

Hooks are prompt-level and may be skipped or disabled; they are never evidence
of completion. They create no runtime tickets or attempt budgets, record no
design/assessment/execution/simplify/review approval, and replace no quality,
review, or closure gate. Portable workflows keep their explicit steps and reuse
hook-produced native artifacts (ADR baseline, slice plan, candidate scan,
brief) rather than repeating the work; runtime transport and every gate stay
with the workflow and Delivery Route. Lightweight has no Core command event, so
its explicit brief/simplify steps are unchanged, and Ralph's per-task brief
remains the Feature execution path.

## Optional method adapters

`method_adapters` in `delivery-config.yml` can select external design, diagnosis,
and review methods for the existing Core Plan, worker, or reviewer context. The
default is `builtin`: no extra skill, model round, or artifact is required, and
SD works fully without an external method. An explicit `skill` provider must name
a reviewed local entrypoint, immutable revision, resource list, and SHA-256 digests;
the shared [method contract](templates/method-adapter.md) validates selection and
returns scope-bound analysis with provenance. Invalid configuration always blocks;
an unavailable valid resource may use `fallback: builtin` only when explicitly
chosen, otherwise it blocks.

Adapters return analysis only. They do not write a second plan/report, add an
approval or queue, edit tasks/ADRs/Git/tracker state, dispatch reviewers, or
decide closure. The owning phase persists the receipt and applies its normal
verification. Profile guidance is in
[design](templates/method-design.md), [diagnosis](templates/method-diagnose.md),
and [review](templates/method-review.md). The checkpoint remains usable without
them. See the pinned [method review](../../REFERENCE-REVIEW.md#architecture-skill-methods)
for adopted and rejected guidance; external skills are not automatically installed.

## Direct mature Skill routes

`skill_routes` in `delivery-config.yml` lets an existing implementation owner
use a mature Skill directly. It does not create a second workflow. The shared
[direct execution contract](templates/skill-execution.md) validates the local
entrypoint, immutable revision, resource digests, allowed paths, fallback, and
result block.

| Route | Native owner | Bound mature Skill |
| --- | --- | --- |
| `implement` | Ralph task or approved lane implementation | Matt Pocock `tdd` at `4ae2317d` |
| `test` | named regression or acceptance owner | Superpowers `writing-good-tests` at `2ce8aa15` |
| `simplify` | Lightweight Simplify scan and approval | Sentry `code-simplifier` at `a582c51e` |
| `observe` | Optional final acceptance observation before Evidence | Playwright CLI at `2bd93655` |

New Delivery configurations bind these four fixed revisions with
`provider: skill` and `fallback: block`. The exact entrypoints and relative
references are shipped under
`.specify/extensions/delivery/templates/skill-resources/`; clean Bundle
installation makes them available before the first workflow, together with the
upstream licenses and attribution notice in the corresponding resource folders.
Doctor verifies
their SHA-256 digests without fetching or installing mutable instructions.
Existing project configurations keep their current route selection until they
are explicitly updated. Invalid configuration blocks.

The direct route can edit only the owner-provided source, test, documentation,
or evidence paths. It cannot edit Spec/Plan/Tasks, runtime records, approvals,
ADRs, branches, commits, or PRs. Ralph still owns task gates and commits.

In the existing requirements or scope discussion, SD recommends browser
verification when a user scenario benefits from it. The user can skip it,
keep text-only results, or choose screenshots of an agreed screen. Direct
workflow runs use `--input with_observe=true` for browser verification and
add `--input capture_screenshots=true` only when the operator chooses images.
Both inputs default to `false`. Playwright needs an available CLI, a supported
browser, and a reachable scenario. The observe companion runs before Evidence
and writes to the same run's `observations/` directory. See the
[observation policy](templates/skill-execution.md#browser-observation-and-screenshots).
Lightweight still runs its configured simplification, Quality, Standards,
Review, Evidence, and Handoff steps after the Skill returns.

Bugfix runs the same structural exploration before official `bug.assess`, which
retains ownership of reproduction, diagnosis, and red evidence. Its existing
assessment gate reviews fault path, both trees, repair/test scope, and limitations.
The assessment is enough for a bounded fix; multiple files alone do not force a
Feature spec. Critical evidence gaps block progression. Direct workflows stop
and explain a required lane change; the router can resume the appropriate lane
with the same evidence.

Lightweight states relevant paths and runs targeted checks without full
exploration, external research, or two approval rounds. Its native implementation
node remains responsible for the change. The native Simplify scan is the default
Lightweight owner; set `with_mature_skill_simplify=true` to opt into the pinned
`speckit.delivery.skill purpose=simplify` companion before that scan. Bugfix keeps
the official `bug.test` node after the optional `purpose=test` companion. Historical `0.1.x`
release notes described gates as guided human checkpoints; current `0.6.x`
transport is conditional and machine-checked for identity/freshness/completeness,
while native owners and required user gates retain semantic readiness authority.

## Runtime state, resume, and conditional dispatch

The portable coordinator is installed with the extension at
`.specify/extensions/delivery/scripts/delivery_runtime.py`; its central contract is
[`templates/runtime.md`](templates/runtime.md). Run it from the project root with
Python 3.11 or later and Git on `PATH`. It uses the standard library and Git only:
it never invokes a model, runs project tests, edits product code/tasks, creates
commits, or contacts a tracker.

Initialize a run with an explicit safe `delivery_run` and lane. The canonical
root is `.specify/delivery/<delivery_run>/`; Feature or Bug slugs are metadata and
must not select or relocate it. The helper stores pending owner inputs, normalized
results, approval receipts, phase, fingerprints, and bounded-attempt counters only
under the exact `.specify/delivery/<run>/runtime/` directory. Each approval
receipt records its actual source (`workflow-gate`, `user-reply`, `imported`, or
legacy `unspecified`) and, for a shared-session reply, the user's exact quoted
words. A workflow gate cannot be represented as a user reply, and an inline
reply cannot omit its quote. `init` adds that
exact directory and Spec Kit's operational `.specify/workflows/runs/` ledger to
Git's local `.git/info/exclude`, preserving existing entries; tracked files stay
tracked. Exploration, slices, code-context, simplifications, receipts, and
`evidence.md` keep their canonical run-root `artifact_policy`. They also remain
freshness inputs: changing one invalidates a stored Review/receipt that consumed it.

The `/sd` control surface supports the run-safe actions below:

- `action=help` explains the selected lane, records, gates, runtime location, and
  next safe action without starting a lane or invoking a model.
- `action=status delivery_run=<id>` is read-only; without a run it lists runs and
  never guesses from recency.
- `action=resume delivery_run=<id>` recovers the same run's pending owner action,
  input ticket, approval, or reserved attempt without resetting identity or
  allocating a replacement.
- `action=stage-review delivery_run=<id> stage=specify|clarify|plan|tasks|analyze|converge`
  is the read-only Spec Kit stage walkthrough. It reproduces the stage's actual
  files in full, reports paths/hashes/HEAD, checks the recorded artifact
  language, and leaves the continue/revise choice to its gate. It never edits a
  file or records approval.
- `action=checkpoint delivery_run=<id> stage=initial|converge|simplify|outgoing-repair`
  follows the [Core/Ralph adapter](templates/core-adapter.md), checking approved
  paths, fingerprints, Git authorization, the current Analyze result, and a clean
  execution entry. The coordinator may commit only the exact approved planning
  paths under already established project Git authorization; the helper never
  commits. It cannot stage unrelated work, approve design, or start Ralph from a
  dirty entry.
- `action=phase delivery_run=<id> name=<phase>` records the current owner phase;
  it is not a completion assertion. Handoff readiness requires current Review and
  same-run Evidence.

The installed helper also supports cross-worktree and telemetry operations:

- `export --run <id> --file <archive.zip>` writes a digest-bound packet with the
  run workspace, coordinator state, matching Workflow ledger, source HEAD, and
  complete snapshot.
- `import --run <id> --file <archive.zip>` restores the same run into another
  worktree only when its HEAD and resulting snapshot match exactly. It never
  overwrites an existing run or a conflicting Workflow ledger.
- `metrics --run <id>` returns stable status, phase, stage, blocker, approval,
  attempt, acceptance, and migration counters for the environment that owns
  the local Run. Its telemetry block adds elapsed time, repeat checks, human
  interventions, stage durations, and repair resolution efficiency. A clean
  publication checkout should consume the JSON output from
  `verify-publication` instead of invoking local-Run metrics.

Shell conditions consume newline-free `needs` booleans. A false need skips the
conditional owner/model branch entirely; there are no fixed no-op model slots. A
missing, stale, malformed, or tampered native result blocks even when its host
process returned zero. Review and Converge reservations persist across resume and
new HEAD; the native repair owner consumes the reserved attempt, and the final
`require` guard rejects cap exhaustion while blockers or incomplete evidence
remain. Runtime checks identity, freshness, completeness, report/evidence hashes,
and the exact machine owner receipt that binds a normalized result to its native
report, HEAD, verdict, and evidence; Quality, Standards, Reviewer, Core, and Ralph
remain the semantic owners. A valid envelope or exit code is not automatic
semantic judging. `delivery_runtime.py owner-result` builds both files from the
pending ticket, native report, and a stage data JSON; it can fill empty evidence
hashes and optionally delegate to the normal `record` transition, removing manual
ticket/fingerprint/hash copying without weakening those checks.

Feature execution reads the SD-scoped Core compatibility contract at
[`templates/core-adapter.md`](templates/core-adapter.md). Core Tasks/Analyze/
Converge and Ralph retain their owners, `tasks.md` remains the only queue, and the
clean planning-to-execution checkpoint requires explicit approved paths,
fingerprints, Git authorization, and a clean execution entry. After slice planning,
Analyze resolves blocking map/coverage findings before the one combined
Analyze/execution/Slice gate; the Delivery writer records the actual choice before
Ralph consumes the queue. Handoff reports readiness for separately authorized
publication, not a terminal outcome; Close records only a verified external
outcome. [Doctor](commands/speckit.delivery.doctor.md) uses the current run
phase/checkpoint when judging missing Evidence, allowing a legitimate pre-Evidence
absence only when no Evidence was recorded and the required packet/checkpoint
exists. Missing post-Evidence or final-phase Evidence blocks; unrelated runs are
maintenance findings. Reusing a planning approval or Evidence record requires
unchanged relevant bytes and the same requirements/policy fingerprint; a
project-authorized planning commit may be associated only when it is content-
equivalent and limited to approved paths. Changed inputs require fresh
presentation/approval, never a restamped digest.

## Delivery slices and publication policy

After plan approval and task generation, `speckit.delivery.slice` binds the real
task IDs to independently reviewable internal slices and writes
`.specify/delivery/<run>/slices.md`. It does not create a second queue:
`tasks.md` remains Ralph's only execution source, and `slices.md` may not add,
remove, or reorder tasks.

Feature behavior slices reuse the `US#` identifiers already present in the
Spec Kit `spec.md`. Prefer one user story per behavior slice and record its
story statement, real entry point, demonstration setup, acceptance walkthrough,
and expected observable result. Foundation, design, and release slices state
which stories they enable. This keeps the decomposition aligned with Spec Kit
while leaving the existing task queue and slice approval model intact.
When one User Story still exceeds one independently demonstrable Slice, split
that work into a separate Feature/spec and relate it through the owning roadmap
or Issue before generating another large task queue.

## Requirement-to-test gate

`delivery-config.yml` can make Feature acceptance traceability a project policy
instead of an implicit convention:

```yaml
requirement_test_gate:
  mode: required # required | off
  id_prefixes: [FR, NFR, AC, SC, US]
  allow_not_applicable: true
```

`required` is the backward-compatible default when the block is absent. The
runtime identifies numbered requirements with the configured prefixes and
requires each one to carry a current relevant test and evidence row before a
Feature Review can pass. Set `allow_not_applicable: false` when every
requirement must have a concrete test decision. This policy changes Review
coverage only. Slice User Story identity, task mapping, acceptance walkthroughs,
and publication grouping remain owned by Delivery Slice.

Internal review boundaries and remote PR grouping are separate. The configured
`pr_slicing` request is `off|single|auto|stacked|integration`:

- `off` preserves one internal slice and one eventual PR;
- `single` permits multiple risk-based internal slices on the ordinary Ralph
  branch and maps all of them to one eventual PR;
- `auto` derives the publication grouping from evidence and policy before Ralph;
- `stacked` requires a target-safe linear stack with a verified provider/manual
  fallback;
- `integration` requires the declared integration branch, protected merge policy,
  and the exact integration checkpoints.

Each internal slice is classified as `standalone`, `flagged`,
`integration-only`, or `unknown`, with executable evidence. The Slice command is
the single policy owner: it resolves both the Ralph `Execution mode` and remote
`Publication mode`, records the explicit slice-to-publication-group map, and
blocks unresolved or incompatible plans. A `single` publication plan may have
multiple internal boundaries but keeps the ordinary Ralph branch; it does not
turn an `integration-only` slice into a target-safe prefix. No final handoff may
amend this choice.

Analyze runs against the planned slices before the one combined
Analyze/execution/Slice gate so blocking task map/coverage findings are resolved
first. That gate approves boundaries, order, classification, execution/publication
modes, publication groups, merge method, and accepted risks; a Delivery-owned
approval writer then records the actual choice and unchanged fingerprint in
`slices.md`. Ralph stops at each internal boundary and verifies the declaration:
a standalone slice gets a target-branch prefix build/test, a flagged slice gets
flag-off and flag-on evidence, and an integration-only slice gets its declared
checkpoint. Applicable assembly, concurrency, and recovery probes run with the
behavior-changing task/slice; a final rollup is not their first execution. A
failed check returns to slice planning for reclassification.

In `task_closure_mode: batch`, internal slice boundaries are implementation
checkpoints: Ralph commits each task with `task-implement` and does not record
per-slice verification receipts. Final outgoing Quality, Standards, and Review
cover the integrated candidate, and `batch-gate` validates all task commits and
current final owners together. Batch supports linear `single`/`stacked`
execution; `integration` requires `per-task` unless the approved base is already
one candidate checkout containing every task commit.

`speckit.delivery.handoff` consumes the approved publication groups and renders
an internal slice artifact, one PR body, stacked layer bodies, or an integration
rollup according to that plan. It writes to
`.specify/delivery/<run>/pull-request.md` (or `pull-request-<slice>.md`) and
prints `PR_BODY_PATH` plus a `gh pr create --body-file` hint. With
`pr_slicing: single`, `handoff slice=<id>` can render boundary evidence but it
does not imply a separate remote PR; final `mode=auto` renders the one approved
PR body. Installing the extension does not change GitHub's UI template: GitHub
reads the target repository's `.github` template unless `--body-file` is
supplied. `speckit.delivery.init` may install a static project template only
with explicit approval; dynamic bodies still come from handoff. Publishing and
merging remain separately authorized. Stacked deliveries merge each layer with
the configured slice method; an integration delivery squash-merges slices into
the integration branch and merges the final rollup with a merge commit. Never
squash the final rollup, never rebase a shared integration branch, and never
merge the target into a stack branch. See the [slice command](commands/speckit.delivery.slice.md)
and [plan template](templates/slices.md).

The [handoff contract](commands/speckit.delivery.handoff.md#required-sections)
renders a concise core with conditional details. A slice artifact also carries
the User Story walkthrough and a direction check. `aligned` requires a real
scenario observation, while `not-run` and `unavailable` keep the evidence gap
visible. `needs-clarify` routes to requirement ownership, `needs-replan` routes
to design or task ownership, and implementation-only gaps route through
Converge. UI evidence shows comparable before/after captures or explains
missing evidence. Repeated Bugfix corrections are summarized from the original
and retained continuation reports, with actual regression/re-review outcomes
and finding identity. History is only as complete as the retained records;
repair attempts are scope-level passes, not a lifetime per-Bug count or
automatic correlation across delivery runs.

## Delivery record lifecycle

New projects default to `artifact_policy: ephemeral`. First-time setup aligns
Delivery and Ralph with the selected policy and verifies the shared Git rules.
Use `artifact_policy=tracked` in `speckit.delivery.init` to request shared
planning and run working files. Upgrades preserve existing project settings.

`evidence.md` is the durable, self-contained record. `exploration.md`,
`decision-context.md`, `slices.md`, `receipts/`, per-task `task-verdicts.yml`
and `slice-verdicts.yml`, `reviews/`, and `pull-request*.md` are run workspace
and follow `artifact_policy`; when it is ephemeral, keep them local instead of
committing them. Batch state under `runtime/` remains local. Bind evidence to
the reviewed head the PR publishes plus the PR
reference, not to a merge commit that does not exist before publication. A
successful Handoff reports `HANDOFF_READY: ready` and a waiting-for-publication
or waiting-for-outcome state; it is not a terminal Delivery result.
Projects sharing Evidence in Git can check the actual single or final PR head
before merge with the read-only [final publication check](templates/runtime.md#final-publication-check).

After the PR merges or closes, run
`speckit.delivery.close outcome=merged|closed|superseded`:

- `merged` → `delivered`, with the PR or merge reference and outcome date;
- `closed` without merge → `abandoned`, with the closed PR and reason; keep one
  self-contained `evidence.md` retirement note and delete that run's workspace
  artifacts;
- `superseded` → `superseded`, with a resolvable `superseded_by` and reason.

If the PR, tracker, credentials, or observed outcome is unavailable, Close
returns `PR_OUTCOME: unverified` and stops before writing terminal status/history
or deleting any workspace. Absence of `status` means active. A record without an
accurate status is not a closed delivery. Close also carries the run's decision
state: run Decision Finalize/Check when the maintainer accepts the design at
closeout, then record `--adr-sync synced|pending` with the referenced
`--adr-ref` records; `synced` fails closed while a referenced record is still
open. Installation, upgrade, and bootstrap records are operational
one-offs, not delivery runs; keep their authoritative copy in the project's
durable evidence root instead of maintaining a second copy under
`.specify/delivery/`. See the
[close command](commands/speckit.delivery.close.md).

## Task closure mode

New projects set `task_closure_mode: batch` in `delivery-config.yml`; existing
configurations that omit it retain `per-task`. Runtime `init` freezes the mode
for a run. `per-task` keeps task-scoped Quality, Standards, Review, and
`task-gate`/`task-record` before each task commit. `batch` uses `tasks.md` boxes
and per-task commits as implementation progress, records them with
`task-implement`, and performs formal verification once after the code is
complete. The Feature workflow then runs outgoing Quality, Standards, and Review
on the complete candidate, executes `batch-gate`, and requires
`task-closure` before Evidence and Handoff. The
[runtime contract](templates/runtime.md#task-close-transport) owns the exact
state, snapshot, and staleness rules; [Ralph's contract](../ralph/README.md)
owns implementation execution.

## Review closure

All lanes use integrated Review across six dimensions: requirements, code
quality, architecture/design standards, correctness, security/compatibility, and
test effectiveness. The [Reviewer contract](../review/templates/reviewer.md)
owns snapshot, independence, coverage, and finding policy; Delivery persists its
reports without making the reviewer a writer or a repair self-approver.
The same contract requires `governance_traceability` from applicable root or
scoped `AGENTS.md`, Constitution principles/clauses, linked policy sources,
ADRs, and approved Plan architecture constraints to concrete code/test evidence.
Unresolved violations use the existing dimensions and blocking findings;
missing or unverifiable required context prevents pass. Project-declared
precedence and approved exceptions are recorded rather than inferred.

The final Review includes an advisory architecture and maintainability closeout
across the integrated change and affected consumers in every lane.
The [Reviewer closeout contract](../review/templates/reviewer.md#architecture-and-maintainability-closeout)
owns its checks and finding references. Evidence retains the summary with the
source snapshot, and Handoff presents it in the selected PR template.
Legacy reports with a missing summary show the reason under existing readiness
rules.

The [review-fix command](commands/speckit.delivery.review-fix.md) owns one repair
pass and lane routing. Feature keeps `tasks.md` as the only execution queue and
does not bypass Ralph's clean-worktree preflight; task repairs do not recurse into
Ralph. Bugfix repairs stay assessment-owned; Lightweight stays mechanical.
Design defects requiring material changes return for scope/Plan/ADR approval.

Each lane workflow conditionally dispatches bounded review/repair work, followed
by a final runtime `require` guard and an aborting gate. The configured
`max_review_fix_rounds` limit (default 3) is also capped by the portable workflow;
attempt reservations persist across resume/new HEAD, and a current complete pass
skips further repair dispatch. Coverage/evidence gaps need investigation, not
speculative patches. Blocked/incomplete or exhausted unresolved findings stop
Delivery. The runtime enforces transport and budget state; native Quality,
Standards, Reviewer, Core, and Ralph contracts—not the YAML engine—judge semantic
correctness. See the [runtime contract](templates/runtime.md) for the owner
boundary rather than duplicating workflow flags here.

Bugfix continuation uses the packaged
[adapter](templates/bugfix-review-repair.md): preserve the approved assessment
and original official fix/test reports; append per-attempt fix/regression records
instead of re-invoking commands that refuse automated report overwrites.

The adapter also preserves all four pre/post fix/test hook phases, actual
mandatory invocation/wait/results, and current round report context. Incompatible
hooks that require stale/overwritten originals block for an integration decision.

After ADR/finalization changes, refresh review if contents or requirements changed.
Handoff again checks actual fingerprints, including uncommitted and relevant
untracked contents. Missing findings never count as resolved.

A Review `pass` may retain only explicitly accepted minor follow-ups with a
durable owner, destination, and acceptance authority. Feature outgoing review
also recomputes the actual diff against approved slice budgets; an unaccepted
overrun is a finding, not a reason to trust the plan's budget statement.

## Outputs, configuration, and safety

`speckit.delivery.doctor` can run outside a Delivery workflow with no
`delivery_run`. Its read-only report always includes `PROJECT_READINESS` with
separate `installed`, `configured`, and `executable` rows. Each row is
`ready`, `blocked`, or `unverified`; an unavailable tool or remote observation
stays `unverified` and cannot be treated as ready. A standalone check does not
create a run or repair project configuration.

Explore emits `EXPLORATION_VERDICT: ready | blocked` and
`SCOPE_APPROVAL: pending`. Ready only permits scope review. The router/workflow
records actual approval, approved scope, and accepted non-critical limitations.
Downstream commands read that packet, not merely the original request. Feature
records the resolved Artifact language in the packet and emits one
`STAGE_REVIEW: pending | blocked` result for each stage walkthrough; neither the
strategy marker nor a stage review is an approval.

New reader-facing prose follows the shared
[language contract](templates/language.md): an explicit project convention or the
request language, never the command prompt or template language by default. Code,
paths, commands, machine fields, and quoted evidence stay literal. A language
change after a gate requires fresh presentation and approval.

Once an actual `delivery_run` identity is known, the record lives at
`.specify/delivery/<run>/exploration.md` under the configured `artifact_policy`;
before that it stays in explicitly preserved context. Do not invent Feature
paths or relocate the packet after a Feature/Bug identity appears. Update the same
record; keep exact design in `plan.md` and durable summaries self-contained when
working records are ephemeral. Resume checks the recorded HEAD and relevant
working-tree changes before reusing evidence or approval. See [artifact lifecycle](../../LIFECYCLE.md).

For direct YAML entry, supply a unique safe `delivery_run` id up front, reusing it
on resume. The canonical run packet must be on disk before Explore exits, even
before Feature identity exists; ephemeral means a local ignored file. All direct
consumers receive its exact path; the next consumer receives and records the
actual gate choice against the reviewed scope/snapshot. Gates do not edit files.
Never move this assigned packet on later Feature/bug identification. Context-only
preservation is available only when the router truly shares one host session.

Direct Bugfix additionally requires a separate explicit normalized `bug_slug`.
Explore records the expected reference, official Assess writes only its own Bug
output, and the coordinator verifies and persists the actual assessment reference
and hash. Fresh output collisions or mismatched/missing assessments stop; the
assessor is not asked to write outside its official output boundary.

CodeGraph and network/credential access are capabilities, not mandatory installs.
Use verified source/test fallback when indexing is unavailable. No silent
indexing, dependency/skill installation, private-data upload, tracker mutation,
publishing, or execution of downloaded reference code is authorized by exploration.

## Optional code context

`speckit.delivery.context` is the optional code-context step: when the project
has a local `.codegraph/` index it reports entry points, callers, and affected
tests for the change; otherwise it degrades to a partial brief with the gaps
named. It never initializes an index and never treats the graph as correctness
evidence. `delivery-config.yml` controls it with `code_context: auto | off`.
