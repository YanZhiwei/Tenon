---
description: Render a durable pull-request handoff from final requirements, decisions, review, and evidence
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Delivery Handoff

## Input and run/output binding

Read `$ARGUMENTS`. A direct delivery workflow must supply
`lane=feature|bugfix|lightweight` and an explicit `delivery_run=<id>`. Validate
the id as one safe path segment and use only the exact canonical
`.specify/delivery/<delivery_run>/` run root and its supplied slice/exploration
paths. Never infer another active Feature/run from recency, branch, or directory
contents and never relocate a packet after Feature/Bug identity is known. A
standalone invocation without `delivery_run` renders the body inline only; it
must not discover or create a Feature path. Report `PR_BODY_PATH: inline` in that
case.

Per-run operational state/results belong under
`.specify/delivery/<delivery_run>/runtime/`, while
`exploration.md`, `slices.md`, `decision-context.md`, `code-context.md`,
`simplifications.md`, and `evidence.md` remain at the run root. Use the central
runtime owner at
`.specify/extensions/delivery/templates/runtime.md`. When either `runtime_stage` or `runtime_result` is supplied, require the
canonical `delivery_run`, read `.specify/extensions/delivery/templates/runtime.md`
in full, and follow that runtime contract; do not invent helper flags, paths, or
result schemas. With neither argument, do not create runtime state here.

If `delivery_run=<id>` is supplied, use its canonical run reports/checkpoint and
exploration reference; validate the safe id and do not silently select another
Feature/run's pass. Include Bugfix continuation evidence when repairs followed
the original official fix/test reports.

Resolve the final `base_revision`/`reviewed_head` diff and read the durable
Issue, accepted ADRs, final review verdict, evidence report, documentation
status, compatibility impact, and rollback path. Keep the historical
`reviewed_head` explicit in the handoff. If a published PR head is already
verified, record it separately as `original_pr_head`/`published_head`; otherwise
say that publication has not yet established it. Handoff must never invent or
substitute a future `merged_revision`.

When local AI Code Review was part of this run, inspect the canonical run-local
review reports, runtime owner results/receipts, and retained repair or re-review
records that actually exist under this run. Reconcile them by scope, reviewed
content identity, finding ID, and repair attempt. Summarize only verified rounds
that bear on the final outgoing diff; preserve unresolved findings and disclose
missing or partial history. A current native Review pass is not evidence that an
unrecorded AI round happened, and an AI round is not a substitute for native
Review, Quality, Standards, or human approval.

Carry the current final Review's advisory `architecture_maintainability`
summary from the same Evidence snapshot into the selected template's
architecture/maintainability section, Verification, or Review focus.
Follow the closeout contract owned by
`.specify/extensions/review/templates/reviewer.md`. Preserve the reviewed
identity, material changes, dispositions, native finding IDs, and safe evidence
references. Include supported suggestions and any recorded destinations.
Present a legacy report's missing summary as unavailable with its reason.
The existing Review and Handoff rules govern readiness.

When Evidence contains the optional observe companion result, carry its
`observed`/`not-run`/`unavailable` status, scenario, fixed Skill route,
artifact paths/digests, screenshot status, and limitations into the selected
template's UI/manual flow or Verification section. Use the captures verified
for that scenario and choice in Evidence. Keep a text-only observation valid
on its own. Observation supplements native Review, Quality, Standards, and
acceptance traceability.

## Template resolution

Use the first applicable source, and never mix sections from two:

1. `pull_request_template` from
   `.specify/extensions/delivery/delivery-config.yml` when it names an existing
   file (project-relative or absolute);
2. `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE.md`, or
   `docs/pull_request_template.md`;
3. the installed Delivery fallback
   `.specify/extensions/delivery/templates/pull-request.md`;
4. the section contract below.

A configured path that does not exist is a reported gap, not a reason to
invent a template.

The selected template controls structure and its fixed headings. New body prose
follows the artifact language resolved by
`.specify/extensions/delivery/templates/language.md` unless the project has an
explicit convention for PR prose; keep paths, commands, identifiers, machine
fields, and quoted evidence literal. Do not mix languages for style.

The selected template is a formatting contract for the body rendered here. It
does not install a GitHub pull-request template: GitHub UI and `gh pr create`
without `--body-file` read the target repository's `.github` template. Only
`speckit.delivery.init`, with explicit user approval, may install a static
project template; this command always renders the current change.

## Slice and publication modes

Read the approved
`.specify/delivery/<delivery_run>/slices.md` when present. The Delivery Slice
command owns the resolved `Execution mode`, `Publication mode`, and explicit
publication-group map; Handoff only renders that approved plan and must not
choose single versus stacked, create a late rollup, or repartition slices to
match observed PRs.

Require both modes, the requested `pr_slicing` value, the complete group map,
and the unchanged slice approval/snapshot before rendering. A missing, stale,
`undecided`, or classification-inconsistent value blocks. Slice approval is not
remote publication authorization.

Cross-check the coverage summary and approval against the group map. Verify
each slice's assigned group, the groups' order and branch topology, and which
group publishes the final record. If the summary says one group and approval
lists several, return to Delivery Slice to reconcile the plan and renew its
approval before rendering any affected body.

- `slice=<id>`: render the approved internal layer/review artifact. State its
  User Story ID(s) from `spec.md`, story statement, real entry point,
  demonstration setup, ordered acceptance walkthrough, expected observable
  result, actual observed result when evidence exists, base branch, dependencies,
  reviewed task range, "not in this layer" deferrals, classification/probe
  evidence, flag or migration behavior, merge method, publication group, and
  rollback. Include the stack map when available. Under `Publication mode:
  single`, this artifact is an internal boundary summary; it is not a separate
  PR request.
- `mode=rollup`: render the approved integration-to-target publication group
  only when the plan contains a `rollup` group. List every mapped slice and its
  review evidence, aggregate CI/review evidence,
  green checkpoints, sync state, final merge method, and whole-feature rollback.
  State plainly that slice-level reviews are linked internal evidence or linked
  PRs according to the approved publication groups, and do not request a second
  review of unchanged lines.
- `mode=auto`: follow the approved publication groups: one ordinary PR for
  `Publication mode: single`, one layer body per group for `stacked`, and the
  approved slice groups plus rollup for `integration`. This mode renders; it
  never resolves a missing mode or amends the plan.
- If the execution/publication mode, publication groups, slice approval, or exact
  `slices.md` path is missing or stale, stop. Do not infer a stack from branch
  names, a rollup from the outgoing diff, or single publication from a one-slice
  observation.

The body must include a **Slice / stack** table for each approved layer or
internal boundary and a **Rollup** table for the final integration group when
one exists. Lower published layers use `Part of #<issue>`; only the final
published group uses `Closes #<issue>`. Never cite internal task IDs as the
requirement source.

## Required sections

Render a self-contained body with a concise core and conditional detail. The
selected template is a presentation contract, not a request to fill every
placeholder with boilerplate.

Always include:

- **Summary and motivation**, including the linked Issue or an explicit reason
  there is none; state the final behavior/contract and the excluded scope.
- **Change type** and a compact **what changed** table, one row per module or
  contract rather than the raw diff.
- **Verification**: actual commands/scenarios and results, with evidence; list
  every unexecuted or uncovered check and its reason.
- **Impact**: include only applicable public API/config, persistence/migration,
  compatibility, security, performance, dependency, or release impact. For a
  reviewed non-applicable category, write "none" with the reason.
- **Review identity**: `base_revision`, `reviewed_head`, content and
  requirements fingerprints, native report references, and verified
  `original_pr_head`/`published_head` when available. State plainly that these
  are historical identities; `merged_revision` is absent until Close verifies
  the tracker outcome.
- **Local AI Code Review and repair history**: if local AI review was actually
  run, summarize each verified same-run round that is relevant to the final
  scope: tool/method, reviewed version or scope, material findings and their
  state, repair performed, and independent re-review conclusion. If it was not
  run or the run records do not identify it, say so explicitly; never infer a
  tool, round, result, or fix from the host, a conversation, or an implementer's
  claim. This history is supplementary and never replaces the native Review
  verdict or its snapshot/coverage contract.
- **Review focus**, **rollback**, and a short **submission checklist**.

When the body will be used by a downstream CI template, keep these literal
machine fields at the top of the body and bind them to the same run:

```text
Delivery-Run: <delivery_run>
Delivery-Lane: <lane>
Delivery-Reviewed-Head: <reviewed_head>
Delivery-Evidence: .specify/delivery/<delivery_run>/evidence.md
```

Do not fill a field from a different run, a later merge commit, or an
unverified tracker observation.

Include these sections only when applicable:

- **Bugfix**: reproduction, root cause, regression coverage, and the repair
  history described below when the same defect required repeated attempts.
- **Architecture/design/ADR**: current design, ownership/dependency direction,
  invariant, design change, ADR links, and a Mermaid/committed SVG when useful.
- **Slice / Stack**: approved layer goal, base/dependencies, merge order,
  deferrals, and rollback.
- **User Story / Direction check** for a slice artifact: the existing `US#`
  identity, user-facing entry, demonstration setup, acceptance walkthrough,
  expected result, observed result, and an advisory `Direction check` of
  `not-run`, `aligned`, `needs-clarify`, or `needs-replan`. Use `aligned` only
  when a real scenario was exercised against the reviewed revision. Green
  automated tests alone do not establish this status. Route `needs-clarify`
  through Clarify or Scope, `needs-replan` through Plan/ADR or Tasks, and
  implementation-only gaps through Converge.
- **Rollup**: mapped slices, aggregate evidence, final merge method, and
  whole-feature rollback.
- **UI/manual flow** supports reproducible steps and actual results. When visual
  evidence was selected and is available, include the verified captures.
  Present before/after screenshots or recordings only when both capture states
  have comparable scenarios, inputs, and environments. Label each revision and
  relevant accessibility/platform details. For a requested comparison with no
  prior screen or available capture, disclose the reason. Generate no captures
  during Handoff.
- **Documentation/release/migration**: source/generated docs, release notes,
  migration, recovery, and rollback details.

Omit empty conditional tables and headings from the rendered body. Do not
weaken required provenance or evidence merely to make the body shorter.

### Bugfix repair history

For Bugfix, read the exact run-bound Bug identity and approved `assessment.md`,
original `fix.md`/`test.md`, and the continuation records explicitly referenced
by that run's checkpoint. Their owner contract is
`.specify/extensions/delivery/templates/bugfix-review-repair.md`; its per-attempt
records live at `.specify/bugs/<slug>/review-repairs/<delivery-run>/round-<n>/`.
Verify Bug/run identity before using those records. Review reports and runtime
receipts provide finding dispositions and reserved/completed attempt facts.
The existing owners retain all writes, finding lifecycle, and attempt budgets;
Handoff reads these sources without rewriting them or creating another ledger.

When a defect needed multiple fixes, summarize the initial correction and each
recorded follow-up in a compact table: attempt, Bug/Issue/finding identity and
trigger, changed code revision/content identity and correction, actual regression
result, and reviewer disposition. Preserve unsuccessful and interrupted attempts
and unknown outcomes; a reserved attempt is not proof of a completed fix. Keep
review rounds distinct from repair attempts and do not count a no-op or replay as
another fix. Reference the AI review table rather than repeating the same facts.
Feature/Lightweight review repairs use their existing lane-owned records and AI
review table; do not require Bugfix artifacts for those lanes.

Use the native Reviewer's stable finding IDs and dispositions: a still-open
finding after a repair is the same unresolved issue; only evidenced recurrence
after verified resolution is a reopened issue. A distinct defect introduced by a
repair needs its own finding identity and relationship. Explain why a previous
repair failed or the diagnosis changed only when supported; otherwise state that
the cause remains unknown. `fixed-pending-review` is not `resolved`, and green
regression tests alone do not prove reviewer closure. A missing report or a new
HEAD does not close earlier findings; the final handoff guard still applies.

Keep this summary understandable without private local paths. Inline the material
facts and use publicly accessible code/CI/report references where available;
identify retained local-only evidence as such without presenting it as a working
remote link. Disclose missing history and do not invent rows or total counts from
commit messages, filenames, or chat. Include an earlier delivery run only through
an explicit verified reference to that Bug/Issue, labeling its separate run and
scope; never infer continuity from a matching slug or the newest directory.

## Merge plan

For a sliced delivery, include the approved execution/publication plan from
`slices.md` and the project's `merge_policy`:

- resolved execution mode and Ralph branch/topology;
- publication mode and the exact slice-to-publication-group map;
- order and base branch of every slice;
- slice merge method (default `squash`) and final merge method (default
  `merge-commit` for integration, never `squash`);
- target-to-integration sync method (default `merge`, never rebase a shared
  branch);
- merge queue/freeze/delete-branch behavior;
- per-slice, per-group, and whole-feature rollback;
- issue-closing rule (`Part of` versus `Closes`);
- explicit statement that publication/merge still requires separate user
  authorization.

For a manual stack with parent-branch deletion enabled, list the open PRs
whose base is the parent being retired. In the merge plan, retarget each
dependent to its approved surviving base and verify that it remains open
before an authorized merge that auto-deletes the parent, or before a separate
deletion. Retain the parent when the retarget cannot be verified. Recheck the
dependent's actual base, diff and required checks before its own merge.

Emit suggested commands only when they are applicable to the verified provider.
A native stack command, a manual bottom-up rebase sequence, and an integration
rollup command are alternatives, not a script to run blindly. Do not execute
`git push`, `gh pr create`, `gh pr merge`, or a queue mutation; publishing and
merging require separate user authorization. If the repository requires linear
history, do not recommend a final merge commit; report the policy conflict
instead of silently choosing a squash that destroys slice boundaries.

## Output

When `delivery_run` is supplied, write the complete body only to the exact run
workspace path, honoring `artifact_policy`:

- single, final, or rollup: `.specify/delivery/<delivery_run>/pull-request.md`
- one approved layer or internal boundary: `.specify/delivery/<delivery_run>/pull-request-<slice>.md`

For `Publication mode: single`, a `pull-request-<slice>.md` file is an internal
review/boundary artifact and the run-level `pull-request.md` is the only body
eligible for the separately authorized one-PR publication. Overwrite only the
same mode/slice's prior body, and never clobber unrelated records. When no run is
supplied, render the complete body inline and do not create or discover a Feature
directory; use `PR_BODY_PATH: inline`.

Write literal UTF-8 Markdown. On PowerShell, keep Markdown backticks and dollar
signs out of expandable strings. Use a single-quoted here-string for fixed
Markdown or a file writer with data passed separately from its template.
Use LF or CRLF line endings. With a run ID, invoke the installed runtime
`handoff-check --run <delivery_run> --file <exact-body-path>` after rendering
and before reporting `HANDOFF_READY: ready`. A failed byte-level check returns
to the native writer for a clean render. The runtime also validates the body
when it records the Handoff observation.

Handoff readiness is distinct from terminal Delivery. A successful render emits
`HANDOFF_READY: ready`, but this command never writes a delivered/abandoned/
superseded terminal outcome, never changes the Close-owned current outcome block,
and never publishes, merges, closes, or mutates a tracker/PR. Before a concrete
PR is observed, the truthful state is `waiting-for-publication`; after a concrete
PR is recorded but before its merged/closed outcome is verified, it is
`waiting-for-outcome`. If an already terminal record is merely read, report
`terminal-recorded` with its observed status and do not alter it. A blocked or
stale input emits `HANDOFF_READY: blocked` and names the exact refresh or
approval needed.

When rendering validation gaps or limitations, label each one with its
`observed_at` snapshot and `reviewed_head`. For example, write "CI was awaiting
at the 2026-11-05 snapshot for reviewed_head=<sha>" rather than an unscoped
current claim that can contradict a later merge. Preserve the historical wording
in `evidence.md`; Close's unique current outcome block is the only place that
states the current terminal result.

A current Review pass that carries non-blocking follow-ups is handoff-ready only
when every follow-up names a durable owner, destination, and actual acceptance
authority. Missing disposition is unresolved work, not a passing limitation; block
handoff and return it to the Review owner. Follow-ups never waive a blocker or
substitute for current coverage.

Before reporting `HANDOFF_READY: ready`, require the actual repository check
status for `reviewed_head`: every required check is successful and none is
pending/failing. Local Quality receipts or a green local test suite are not a
substitute. If provider checks are unavailable, record the exact limitation and
obtain its acceptance at the existing Handoff gate; do not silently omit it.
A failing `Governance`, `Quality Gate`, or equivalent repository check blocks
Handoff until fixed or explicitly accepted by its owner.

Print:

```text
HANDOFF_READY: ready | blocked
DELIVERY_STATUS: waiting-for-publication | waiting-for-outcome | terminal-recorded | blocked
PR_BODY_PATH: <actual path or inline>
REVIEWED_HEAD: <historical reviewed SHA or unresolved>
ORIGINAL_PR_HEAD: <verified historical PR head, pending, or unresolved>
PR_CREATE_HINT: <run-bound verified gh pr create --body-file hint, or omitted>
PR_CLOSE_HINT: <after verified outcome, run speckit.delivery.close with this lane/run/ref, or omitted>
NEXT_ACTION: <one exact next action; publication or close only after its stated precondition>
```

Use the verified provider, target branch, head branch, and title. If any field
cannot be verified, print the body path/inline body and unresolved fields rather
than a fabricated command. `PR_CREATE_HINT` is omitted when its fields are not
verified; with no run, omit both command hints and make `NEXT_ACTION` the request
to rerun with an explicit `lane` and `delivery_run`. The hints are never executed
and publication/merging/closing still require separate user authorization. The
next action must say whether the user must publish first or wait for and then
verify the outcome before invoking Close.

The rendered body is run workspace, not a second durable record. Under
`artifact_policy: ephemeral`, keep the body local and publish it through
`--body-file`; the durable summary belongs in the canonical run-root
`evidence.md`.

For projects that share Evidence through Git, name that file, its lane and
the reviewed commit in the single or final PR body. Include the Evidence file
in that publication after review, even when working artifacts are ephemeral.
An intermediate group's body identifies the final group responsible for the
file. Once the provider supplies the actual PR base and source head, the
publisher or project CI runs the “Final publication check” in
`.specify/extensions/delivery/templates/runtime.md` before merge.
Until then report the check as pending. A later evidence-only
Close update follows the Close contract for the original run.

## Boundaries

Before final handoff, require the Review template's complete current
`REVIEW_VERDICT: pass` across six dimensions with coverage, accepted actual
independence, and verified prior-finding closure. Compare content/requirements
fingerprints including uncommitted files, not just HEAD. Keep the native Review
report's `reviewed_head` and content fingerprint immutable. If a publication head
is later different, require an explicit `published_head` binding and
content-equivalence/bookkeeping proof; do not stamp the merged revision onto the
Review report. If ADR finalization, documentation, evidence generation, or
another late step changed governed inputs, refresh review/check evidence; only
explicitly declared report bookkeeping may be excluded. Stale, blocked, or
incomplete results stop handoff even if a human clicked the earlier gate. Do not
reset the repair budget to obtain a pass.

Do not cite ignored Spec/Plan files, task identifiers, internal agent IDs,
conversation history, or obsolete command output. It is permitted and useful to
summarize verified local AI review rounds and repair/re-review outcomes by the
user-facing tool or method name, provided each row is bound to an actual
same-run report/receipt and the final reviewed scope. Do not expose private
prompts, credentials, raw transcripts, or unsupported claims. Link durable Issues,
ADRs, native reports, and safe evidence references instead.

With a run, write the body locally and report its exact `PR_BODY_PATH`; without
one, report the inline body and `PR_BODY_PATH: inline`. Publishing or creating
the PR requires separate user authorization. The command is complete when every
statement reflects the actual reviewed contents, all evidence links or commands
are resolvable, and the local file (when one exists) contains the same rendered
content.