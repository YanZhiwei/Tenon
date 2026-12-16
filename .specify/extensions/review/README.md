# Delivery Review

`speckit.review.run scope=task task=<id>` reviews one task;
`scope=outgoing-diff` reviews integrated changes. Both use the shipped
[Reviewer contract](templates/reviewer.md), the single policy owner for:

- Requirements, code quality, architecture/design standards, correctness,
  security/compatibility, and test effectiveness.
- Base/HEAD/merge-base and code/requirements fingerprints, including uncommitted
  and relevant untracked files; HEAD alone cannot establish freshness.
- Per-dimension verdicts, explicit coverage, actual reviewer independence, and
  `REVIEW_VERDICT: pass | blocked | incomplete` aggregation.
- Project governance traceability from applicable root/path-scoped `AGENTS.md`,
  Constitution principles and governance clauses, linked policy sources, ADRs,
  and Plan architecture constraints to actual code/test evidence. Missing rules
  or sources remain explicit gaps; violations use the existing dimensions and
  blocking findings, and approved exceptions require recorded authority.
- Feature acceptance traceability from approved criteria to implementation,
  test reuse or new-regression decisions, concrete test cases, result relevance,
  snapshot freshness, and evidence. The table is advisory and does not add a
  hard gate in the current release.
- An advisory architecture and maintainability closeout for every lane's final
  review, covering boundaries, ownership, complexity, test maintenance, and
  integrated behavior. It records evidence and references native finding IDs.
  Evidence and Handoff carry the same summary and reviewed snapshot.
- Stable finding IDs and `open/fixed-pending-review/resolved/dismissed` states.
  Omitted findings do not become resolved; fixers cannot approve their own fixes.
- Reviewer-specific reading inputs with purpose/authority and required/conditional
  sources; missing or stale required context is an evidence gap.
- [Design-deviation analysis](templates/reviewer.md#design-deviation-check) within
  architecture evidence: justified local details, material changes returned to the
  design owner, evidenced Simplify candidates, or unresolved investigation questions.
  Unplanned structure alone is not a defect, and necessary lifecycle/error handling
  cannot be deleted merely because the plan omitted a local detail.

Review is read-only. The coordinator prepares a focused packet and persists the
report under the actual delivery run's `reviews/<scope>/`, honoring artifact
policy. In a runtime-managed Review, each ticket has its own report and the
runtime result points to the current one. If independent review is unavailable, disclose self-review;
without the user's explicit acceptance it is incomplete, not pass.
`speckit.delivery.review-fix` owns one verified repair pass; Review then verifies
the repair and current coverage. Final review remains necessary after task passes.

`speckit.review.standards` is the task-or-batch closure review used immediately
after implementation. It reads applicable `AGENTS.md`, Constitution principles,
configured policy sources, relevant ADRs, and owning-module documentation,
returns `STANDARDS_VERDICT: pass | blocked`, and does not repeat mechanical
quality commands. It makes DRY, ownership, layer direction, public surface,
comment intent, and ADR impact explicit before Ralph may close a task.
In SD batch closure mode it runs with Quality and independent outgoing Review
once on the complete delivery candidate before `batch-gate`; in per-task mode it
runs before each task checkpoint.

Quality owns executable checks; Standards owns documented semantic rules. Reuse
current exact-scope receipts instead of repeating suites, but green checks cannot
replace the six-dimensional analysis or excuse a concrete Plan-mandated defect.
An optional configured review method runs inside the same reviewer context and
returns the native report plus provenance; it cannot dispatch a second reviewer
or replace snapshot/coverage/independence. A repair that changes a public/package
surface must supply current `DOCS_REFRESH` evidence before it can pass.

Install with `specify extension add --dev /absolute/path/to/extensions/review`
in a clean Spec Kit project or use the pinned Bundle. Invoke through the active
host. Source edits, commits, tracker mutation, publishing, and nested reviewers
are outside the reviewer's authority.
