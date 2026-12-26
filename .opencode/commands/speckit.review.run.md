---
description: Independently review task or outgoing changes across six dimensions, with snapshot-bound findings and coverage
---


<!-- Extension: review -->
<!-- Config: .specify/extensions/review/ -->
# Delivery Review

## Input

```text
$ARGUMENTS
```

`speckit.review.run` is an explicit standalone optional review command; default
SD commands do not dispatch it automatically. Never combine review with edits.

Supported request options:

- `scope=task task=<id>` reviews one explicit task scope.
- `scope=outgoing-diff` reviews the integrated outgoing change; default to it
  only when the actual base and complete change set are known, never HEAD~1 by
  assumption.
- `review=<path>` writes the report to that exact repository-relative path.
- `delivery_run=<id>` is an explicit legacy-compatible report location: validate
  it as one safe single path segment and use
  `.specify/delivery/<delivery_run>/review.md`. Never derive the path from a
  Feature or Bug slug.
- Without `review` or `delivery_run`, write the report under
  `reviews/<scope>/review.yml` according to the project's artifact policy, or
  return it inline when no run workspace is in use.

The report is the durable output: it records one
`REVIEW_VERDICT: pass | blocked | incomplete`, the full reviewed `head`, target/base
SHAs, complete diff scope, findings, and actual verification. Do not create
normalized result JSON, a receipt, tickets, evidence copies, or run state.

Use the actual repository instructions, Constitution, accepted Git-tracked ADRs,
Spec/Plan/Tasks or the bounded change request, and actual project checks. Only
Git-tracked ADR records govern; an untracked file under a configured ADR root is
a local draft, not an active constraint. If official Bug reports were produced,
consume `assessment.md` and `fix.md`/`test.md`, checking that regression and root
cause are supported. For a Feature, consume Story acceptance, Plan constraints,
and project checks. For a bounded Lightweight change, use its request and project
rules. Applicable semantic standards are checked in this same Review; separate Quality
and Standards receipts are not required. Do not infer check success from
a configured Hook or claim remote CI passed. Report actual results and remaining
gaps. A blocker returns to the caller's implementation owner for repair and a
fresh Review of the new commit; material architecture or ADR lifecycle changes
return to the design and decision owner.

Never fabricate a report or treat a successful model/host exit as a review pass.
The report and its evidence must stand on their own; this command writes no
approval or run state.

Read the installed `.specify/extensions/review/templates/reviewer.md` (or
`.specify/extensions/review/templates/reviewer.md` under the resolved extension root). It is the single
reviewer contract for input preparation, six-dimensional analysis, findings,
coverage, snapshot identity, and the structured report. Do not replace it with
an implementer's self-review or a checklist of test successes.

1. Resolve the lane or request context and scope. `scope=task task=<id>` is a
   focused task review; `scope=outgoing-diff` is the integrated outgoing review.
   Include committed, staged, unstaged, and relevant untracked files. When an
   explicit `delivery_run=<id>` or `review=<path>` is supplied, honor that exact
   report workspace across re-reviews; do not silently switch to a Feature path
   or forget previous findings when resuming.
2. Prepare the template's evidence packet, including approved
   requirements/design/exploration where they exist; exact applicable governance
   sources and reading anchors (root and path-scoped `AGENTS.md`, Constitution
   version and relevant principles/sections, configured Quality policy
   sources/standards, relevant ADRs, and approved Plan `Architecture
   constraints`) plus the project's declared precedence and exception authority;
   real diff and caller context; verification evidence; and previous finding
   state. A missing, unreadable, or stale required governance source is an
   evidence gap to state explicitly, not a source to skip or replace with generic
   advice. Use official Bug assessment evidence when present, and the bounded
   request rather than a forced Spec for a Lightweight change.
   For a Feature, connect language rules selected in the approved Plan to the
   changed paths and actual checks in `governance_traceability`. Apply the rules
   for each affected component in a mixed-language candidate.
   For outgoing Review, follow Feature design decisions and research for a
   Feature whose Plan uses that section, or ADR disposition in Bugfix for a
   Bugfix. Both sections are in the installed
   `.specify/extensions/delivery/templates/exploration.md` when present. Compare
   the approved dispositions with candidate ADR paths and sections, changed code,
   and actual verification. Include any disposition that needs confirmation in
   the report. When the caller supplies an explicit `adr_review` input, verify
   every listed ADR.
   An absent `method_adapters.review` or builtin selection uses this native
   contract directly, with no additional review/model round or Delivery
   dependency. For an explicitly configured external method, read the installed
   `.specify/extensions/delivery/templates/method-adapter.md` when present to
   validate selection, local resources, and fallback/block policy before
   dispatch. A missing helper uses only the explicit fallback/block policy; never
   install it automatically.
3. Prefer a fresh reviewer context independent of the implementer. Pass the
   packet and source paths, not the entire implementation conversation or
   instructions to suppress particular defects. A task needs one scoped reviewer,
   not a fan-out of nested reviewers. Final review remains broad across tasks.
   When an external method is selected, give that same reviewer the native
   Reviewer contract and verified resource/config packet. It applies the method
   inside this context and returns the native report plus its method receipt; do
   not run an extra provider review in the coordinator or dispatch another
   reviewer from inside the helper. If independent execution is unavailable,
   report `independence: self-review`; it is incomplete unless the user
   explicitly accepted that degradation for this scope. Do not silently equate
   self-review with independent review.
4. The reviewer reads and returns the structured report from the template.
   Review is read-only: do not edit source, task state, index, branches, commits,
   or tracker resources. Do not dispatch additional reviewers from the reviewer.
   Do not create, update, or reference `observations/result.md`; a focused browser
   probe may write only an explicit review-specific transcript under the supplied
   review workspace when the caller authorizes it. Use official Story acceptance,
   Bug reports, or actual project checks for the exact reviewed inputs. Reference
   the original checks in support of the review and execute additional checks only
   for required verification or a concrete gap. When official Bug reports exist,
   verify that the reported reproduction and post-fix regression results match the
   candidate. For a bounded Lightweight change, summarize the targeted checks
   actually performed and any remaining gap. Independently judge all six
   dimensions.
   At `scope=outgoing-diff`, apply the template's Architecture and maintainability
   closeout within this same review for every lane. Return its advisory
   `architecture_maintainability` summary within the native report.
   Return the `governance_traceability` rows required by the template for
   every applicable project rule or constraint. A confirmed unresolved violation
   requires a blocked verdict and an open blocking native finding in its named
   dimension; an `unavailable` row or missing traceability prevents pass. Use
   `exception-approved` only with the authorized decision evidence and
   conditions. For a Feature `outgoing-diff` Review, also return the complete
   `acceptance_traceability` matrix for the approved criteria; a task-scoped
   Review checks its task requirements and does not need every Feature row.
   When a repair affected any README-affecting surface defined by package-readme
   (public API/CLI/config/default, compatibility, dependencies, error behavior,
   development/test commands, release/versioning, ownership), verify its
   `DOCS_REFRESH` result against current contents and configured Docs Sync
   policy; a required blocked or stale refresh is a compatibility/documentation
   coverage gap.
5. The coordinator checks the report, records it, and presents findings and
   per-dimension verdicts to the user, including the outgoing architecture and
   maintainability summary. An older report without that summary is presented
   as unavailable with its reason. Apply the existing verdict and coverage rules.
   Verify that `governance_traceability` covers the applicable `AGENTS.md`,
   Constitution, linked policy, ADR, and Plan constraints, that each assessment
   has the required evidence, and that violations and unavailable gaps match
   native findings and verdicts. Do not collapse an unresolved rule conflict or
   missing source into generic prose or a passing summary.
   Validate the `method_receipt` when an external method was selected:
   status/provider, entrypoint, origin/revision, resource hashes, fallback reason,
   restrictions, and input identity must match the verified selection; a missing
   or mismatched receipt is an incomplete report, not a pass. Preserve stable
   finding IDs and account for unresolved IDs from the preceding repair report
   when this Review follows repair.
   Write the current report to the exact supplied path, or to
   `.specify/delivery/<delivery_run>/review.md` when that explicit workspace was
   supplied. A subsequent review after repair replaces that mutable report. Use
   `reviews/<scope>/review.yml` or inline output for a standalone Review without
   an explicit report path. Honor artifact policy. Exclude only declared review
   workspace bookkeeping from the reviewed-content fingerprint, not
   source/tests/spec/policy changes.
6. Reconcile every earlier unresolved finding explicitly. Missing from this
   output does not mean resolved. A changed HEAD, worktree content, requirements,
   relevant caller, or selected method/config resource identity invalidates reuse;
   same-HEAD reruns can still review new uncommitted contents. A method receipt
   alone never supplies the native verdict, coverage, or independence evidence.
   A malformed report, missing axis, coverage gap, stale snapshot, or required
   evidence/independence gap cannot return pass.
## Discipline checks

Apply these discipline checks to the changed code:

- **Behavior, not implementation.** A test must call the code the way its user
  does and assert what that user observes. If every changed function could
  return nothing and the new tests still pass, the tests do not cover the
  behavior.
- **Cause, not symptom.** A guard, retry, or fallback that only hides a
  reproduced failure is not a fix. Name the reproduced cause and the test that
  pins it.
- **Subtract before adding.** New branching, state, indirection, or an
  abstraction needs a reason the pre-change design could not express. When the
  change adds surface without removing any, ask why.
- **Verifiable units.** Each task must be independently checkable. A change
  that only works together with later work, or that cannot be verified at the
  reported HEAD, is a finding.

Prioritize defects over style. Inspect consumers and callers, not only changed
functions. With a fresh project `.codegraph/` index, use impact/caller analysis
and cite verified source. Report graph gaps and use targeted source/test fallback;
an unavailable index alone is not incomplete review if that fallback establishes
the required coverage. Use the Reviewer template's finding contract.

Return `REVIEW_VERDICT: pass | blocked | incomplete` using the template's
aggregation rules. Read-only review never fixes or closes a task. The caller
returns confirmed findings to the implementation owner for repair and fresh
re-review. A final review does not pass merely because all individual tasks or
mechanical checks passed.