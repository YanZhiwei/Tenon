---
description: Select, run, and report the narrowest credible verification for the actual outgoing diff
---


<!-- Extension: evidence -->
<!-- Config: .specify/extensions/evidence/ -->
# Delivery Evidence

## Input

```text
$ARGUMENTS
```

Direct delivery workflows pass an explicit identity and output contract. Treat
these arguments as transport, not as a suggestion to discover a different run:

- `lane=feature|bugfix|lightweight`
- `delivery_run=<safe-id>`
- `evidence=.specify/delivery/<delivery_run>/evidence.md`
- optional `with_observe` and `capture_screenshots` for the current run's
  browser evidence choice
- optional `observation=.specify/delivery/<delivery_run>/observations` for
  browser or operator-flow artifacts produced by the final observe companion
- `exploration=.specify/delivery/<delivery_run>/exploration.md` for Feature and
  Bugfix only
- the lane's request text (Feature spec, Bugfix report, or Lightweight change);
  Bugfix must also pass its explicit `bug_slug` and official assessment path
- optional `pr=<number|url>` when a pull-request reference is already known

## Execution sequence

### 1. Establish the run and canonical output

For a direct workflow, require `lane`, `delivery_run`, and `evidence`. Accept
only a lane named above. Validate `delivery_run` as one safe path segment matching
`[A-Za-z0-9][A-Za-z0-9._-]*`; reject separators, `..`, absolute paths, traversal,
and reserved device names. The host engine's run id and a Feature slug are not a
substitute for this value.

Resolve paths from the project root and require the supplied `evidence` value to
be the project-relative, normalized, forward-slash path exactly equal to
`.specify/delivery/<delivery_run>/evidence.md`. Reject an absolute path, a path
that escapes the project, a symlinked/out-of-root destination, or a path derived
from a later Feature location or Bug slug. This exact path is authoritative for
both reading and writing; never move a packet after identity becomes known.

Feature and Bugfix direct workflows must also pass the exact project-relative
`exploration=.specify/delivery/<delivery_run>/exploration.md` path. Verify that
packet's recorded run identity before using it. Lightweight deliberately has no
exploration requirement and must not create or require Feature Spec/Plan/tasks or
an exploration packet. For Bugfix, require the explicit safe `bug_slug` and exact
project-relative `assessment=.specify/bugs/<slug>/assessment.md`; verify that
assessment exists, belongs to this run's packet, and record its content hash. They
identify the requirement source, not the Delivery output directory. Missing or
mismatched Bug identity blocks rather than choosing another Bug.

The independently installed command has one narrow legacy fallback: only when
no `delivery_run` was assigned may an explicitly supplied `feature=<safe-id>` be
used, and only when the host/project has already established that exact Feature
as the one active Feature and its matching record is present. Use the matching
`.specify/delivery/<feature>/evidence.md` path and record that legacy identity.
A bare feature name, branch name, directory scan, newest file, or single
candidate is not an established identity. If the active Feature cannot be
resolved unambiguously, stop with concrete guidance to rerun with
`delivery_run=<safe-id> evidence=.specify/delivery/<safe-id>/evidence.md` (and the
exact `exploration` path for Feature/Bugfix). Never use this fallback when an
assigned `delivery_run` exists.

If an existing canonical file's identity conflicts with the supplied lane, run,
canonical path, Feature identity, or Bug slug, stop. Do not relocate, overwrite,
choose the newest record, or repair the mismatch by changing metadata.

When `with_observe=false`, record `not-run` and leave earlier observation
artifacts out of this snapshot. Otherwise, when `observation` is supplied,
require the exact project-relative path `.specify/delivery/<delivery_run>/observations`
and read its `result.md` using the installed Delivery
`.specify/templates/skill-execution.md` contract. Verify the recorded run, lane,
reviewed HEAD, content fingerprint, and referenced artifact digests before
carrying `observed`. When a requested result is missing, stale, or
unverifiable, report `unavailable` with the reason. A legacy call with no
observation request and no result is `not-run`.

### 2. Bind evidence to this reviewed change

Resolve the live base, `reviewed_head`, merge-base, outgoing diff, and changed
paths, including staged, unstaged, deleted, and relevant untracked content. Read
the applicable project verification configuration, CI definitions, hooks, and
changed code. Map every material surface to the narrowest credible evidence:
build or typecheck for compiled code, focused tests for behavior, integration or
migration checks for data boundaries, contract checks for APIs, browser evidence
for user flows, documentation/link checks for docs, and security checks for
trust-boundary changes. Record commands, working directory, relevant environment,
exit status, and concise results, including disclosed CI or human follow-up gaps.

`reviewed_head` is the exact historical revision whose bytes the native Review
and Evidence consumed. Record it explicitly; do not leave only a generic `HEAD`
label. It is immutable review provenance and must never be replaced with a later
squash or merge commit. Before publication, `original_pr_head` is
`pending`/`not-yet-published`. Once a verified PR publication observation exists,
record its `head_revision` as `original_pr_head`; that value remains historical
and is not the effective delivered head. If publication changes the PR head after
review, bind the tracker head explicitly as `published_head` and record the
content-equivalence or exact bookkeeping/archive proof; never silently absorb a
source change into the old review.

Read the actual requirement source for the lane: Feature's approved exploration
and Spec/Plan/ADR inputs, Bugfix's exact exploration and assessment plus the
original official fix/test reports, or Lightweight's bounded request and
applicable policy. Do not make Bugfix or Lightweight depend on Feature artifacts.
Use the final Review and Standards reports as evidence consumers, not as a reason
to create another review or task queue.

For every lane, carry the final Review's `architecture_maintainability` summary
into this validation snapshot using the Reviewer-owned
`.specify/extensions/review/templates/reviewer.md` closeout contract.
Preserve its areas, constraints, actual changes, evidence, dispositions, and
native finding IDs together with the source report reference and reviewed
identity. Record an older report's missing summary as unavailable with its
reason. Keep suggestions and evidence gaps explicit under the existing verdict
and freshness rules. This summary is advisory.

Carry the current observation's scenario, route, text artifacts, command
results, and status into the same validation snapshot. Carry screenshot
references only when the current run's `capture_screenshots=true` and the
current result verifies those captures. Without that choice, record
`screenshot_status: not-requested` and leave prior or incidental image
captures out of the snapshot. If the user requested screenshots but none can
be verified, record `unavailable` with the reason. A legacy result without
screenshot provenance can still supply verified text results. Observation
evidence supplements Quality, Standards, Review, and acceptance traceability.

For Feature, read the current final Review's `acceptance_traceability` rows and
carry them into the same validation snapshot. Preserve each row's criterion,
implementation, test decision, existing test, new-regression reason, test case,
result, relevance, snapshot, status, and evidence references. Do not infer a row
from a green command, replace `unrelated-pass`,
`skipped`, or `stale-snapshot` with `verified`, or create a new acceptance
criterion during Evidence collection. If the current Review has no table, record
the traceability section as unavailable with the exact reason in the snapshot's
limitations. The runtime validates the carried rows, and a Feature Review cannot
pass while an identified criterion remains `skipped`, `unrelated-pass`,
`stale-snapshot`, `failed`, or `not-run`.

Record deterministic identities for the evidence:

- `base_revision`, `reviewed_head`, merge-base, scope, changed-path/mode
  manifest, and a content fingerprint of the reviewed bytes;
- `original_pr_head` (or explicit pending/not-yet-published before publication)
  and, only when the PR head differs after review, explicit `published_head` plus
  its proof reference;
- the requirements/design/policy inputs and a requirements fingerprint, including
  the selected optional method config/resource identity when one was used;
- `lane`, `delivery_run`, and the exact `evidence_path`;
- the actual pull-request number or URL when known, or an explicit pending/not-yet-
  published value when publication has not happened.

The fingerprints must cover actual reviewed content and requirements, not HEAD
alone. A new commit, relevant working-tree change, changed requirement, or changed
policy invalidates stale evidence. Do not invent a squash merge, a future
`merged_revision`, or an effective post-merge head here. If a supplied `pr=`
conflicts with the existing same-run record, stop.

### 3. Reuse checks without relabeling old work

Read the installed Quality Check receipt contract. Reuse a passing hook or check
only when its original checked-input/content identity, configuration identity,
scope, command, working directory, relevant environment, and execution commit
still match this run. Preserve the original Quality receipts and their source;
HEAD/path-only evidence is insufficient. Missing identity, changed inputs, or a
receipt that cannot prove same-content execution requires rerunning the affected
check or reporting the concrete gap. Never stamp current hashes onto an old hook
result, relabel an old hook as this run, or silently dismiss an environment
failure.

Repository check status: before Handoff, record the actual provider check runs for
`reviewed_head` (provider, run/job name, conclusion, and URL or ID), or explicitly
record `not-run`/`unavailable` with the reason. A failing or pending required check
blocks Handoff; local Quality receipts, a green local test suite, or a command
exit code does not substitute for repository CI. If the provider is unavailable,
the limitation must be accepted at the existing Handoff gate, not omitted.

Evidence does not own Quality, Standards, Review, task closure, repair routing, or
PR publication. It consumes their current, scope-bound records and reports gaps;
it does not edit `tasks.md`, review findings, official Bugfix reports, or old
receipts.

For an outgoing Review with an ADR verification receipt, summarize its ADR
paths, verdicts, and verification citations in the same validation snapshot.
Use the current passing Review verified by Delivery's existing Review gate.
Carry over only the reviewed identity and evidence; a stale or missing required
receipt must return to Review before Evidence can be completed.

### 4. Write one durable same-run record

Before publication, create or update only the exact canonical `evidence` path.
For human-readable prose in `evidence.md` and the completion summary, follow the
project's explicit output-language convention first; otherwise use the language
of this run's request text, not the language of this command prompt. For example,
a Chinese request without a project override gets Chinese scope descriptions,
result summaries, failure explanations, limitations, and follow-up actions/owners.

Keep machine-readable field names, status/enum values, block markers, identifiers,
paths, commands, hashes, and original logs/receipts unchanged. Explain raw output
in the selected language rather than translating the source evidence. A language
change applies only to new prose or an Evidence-owned editable pre-publication
summary; never translate or rewrite historical snapshots, original reports, or
the Close-owned current outcome block.

The first record must include unambiguous metadata in this form (omitting only
lane-specific fields that do not apply):

```text
- **delivery_run**: <run id, or the explicitly recorded legacy Feature identity>
- **lane**: feature | bugfix | lightweight
- **evidence_path**: .specify/delivery/<run id>/evidence.md
- **exploration_path**: .specify/delivery/<run id>/exploration.md  # Feature/Bugfix
- **base_revision**: <base SHA used by this validation snapshot>
- **reviewed_head**: <exact SHA reviewed by native Review and Evidence>
- **original_pr_head**: pending | not-yet-published | <verified historical PR head SHA>
- **content_fingerprint**: <method and digest>
- **requirements_fingerprint**: <method and digest>
- **method_identity**: <selected builtin or external config/resource receipt, or not-applicable>
- **repository_checks**: <provider, run/job names, conclusions and URL/ID, or not-run/unavailable with the accepted limitation>
- **bug_slug**: <safe slug for Bugfix, or not-applicable>
- **assessment_path**: .specify/bugs/<slug>/assessment.md # Bugfix
- **assessment_hash**: <hash and method> # Bugfix
- **pull_request**: <number or URL, or explicit pending value>
```

For every lane, include an Architecture and maintainability section after the
metadata and validation summary. Render the Reviewer summary as a compact table
with area, constraint/change, evidence, disposition, finding IDs, and note.
Keep unavailable or inapplicable areas visible with their reasons. Cite the
source native report and its snapshot. When consuming a legacy report without
this summary, state that it is unavailable and explain the missing source.

When `observation` was supplied, append an Observation section beside the
architecture summary:

```markdown
## User/operator observation

- `observation_path`: `.specify/delivery/<run>/observations`
- `status`: `observed` | `not-run` | `unavailable`
- `scenario`: <approved scenario and real entry point>
- `skill_route`: <SKILL_ROUTE and fixed resource identity>
- `artifacts`: <current text artifact paths and SHA-256 digests, or none>
- `commands`: <actual browser commands and results>
- `screenshot_status`: `not-requested` | `captured` | `unavailable`
- `screenshots`: <if captured, each path, SHA-256, and revision>
- `limitations`: <missing environment, credentials, or comparison evidence>
```

Keep an absent optional observation explicit as `not-run` or `unavailable`.
Do not convert an observation artifact into an acceptance-traceability
`verified` row unless the native Review's current snapshot and criterion
mapping support that conclusion.

For a Feature record, append this human-readable table after the metadata and
validation summary:

```markdown
## Acceptance traceability

| ID | Source / criterion | Implementation | Test decision | Test basis | Result | Relevance | Snapshot | Status | Evidence / note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-003 | `spec.md:FR-003` — <criterion> | `src/example.py:handle` | reuse | `tests/test_app.py::test_handle_rejects_empty` | pass | direct | current | verified | `<path or digest>` |
```

Include one row for every key Feature acceptance criterion. Keep rows with
`skipped`, `unrelated-pass`, `stale-snapshot`, `failed`, `not-run`, or
`not-applicable` visible and explain the status in the final column. A Feature
Review pass requires every identified criterion to be `verified` or explicitly
`not-applicable`.

Every applicable field above is mandatory; omitting one is an invalid record, not
an acceptable local shorthand. A green local suite or Quality receipt cannot
replace `repository_checks`. A failing/pending required repository check blocks
Handoff even when all local checks pass.

For an existing file, validate these fields before writing. A missing or
malformed same-run identity is a blocking ambiguity, not permission to infer or
relabel. For a matching run, append an immutable **historical validation
snapshot** with `observed_at`, `reviewed_head`, the requirements/content
identities, results, and limitations, or update only the Evidence-owned
pre-publication summary while preserving prior history and the original Quality
receipts. Every limitation such as "awaits CI" or "not merged" must be scoped to
that snapshot; do not write an unscoped sentence that can contradict a later
Close outcome. A later Feature location or Bug identity is metadata inside this
record; it never changes the canonical path.

If a PR publication changes the head, add the verified `published_head` binding
and its exact content-equivalence/archive proof to the historical snapshot. Do
not overwrite `reviewed_head`, native Review report heads, or old limitations.
Do not fabricate an archive from a fingerprint: an archive proof must identify
its base, PR head, changed paths/modes and bytes/patch plus a digest. When used,
keep the exact bindings in `reviewed_diff_archive`,
`reviewed_diff_archive_sha256`, `reviewed_diff_archive_base`,
`reviewed_diff_archive_head`, and `reviewed_diff_archive_reviewed_head`.

Do not write or change the Close-owned `status`, `outcome`,
`outcome_recorded_at`, `merged_revision`, `effective_head`, `superseded_by`, or
the retirement reason here. The durable record stays active until
`speckit.delivery.close` verifies the actual PR outcome and writes the unique
`DELIVERY_CURRENT_OUTCOME_BEGIN` / `DELIVERY_CURRENT_OUTCOME_END` block. Close
updates only that current block; it retains these validation snapshots and
original reports unchanged.

## Completion

Print the exact `EVIDENCE_PATH`, `DELIVERY_RUN`, `LANE`, `reviewed_head`,
`original_pr_head`/publication state, content and requirements identities,
pull-request reference state, verification results, and follow-up gaps. The
command is complete only when every material changed surface has credible
evidence or a clearly owned disclosed gap, the on-disk record is at the
validated canonical path, and its metadata matches the same run. A blocked
identity or unverifiable receipt returns concrete recovery guidance instead of a
new or guessed record. Evidence completion is not a merge claim and never
changes the Close-owned current outcome block.