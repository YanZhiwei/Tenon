# Delivery Review

`speckit.review.run` is an explicit standalone optional review command; default
SD commands do not dispatch it automatically. `scope=task task=<id>` reviews one
explicit task; `scope=outgoing-diff` reviews integrated changes. It checks
applicable semantic standards in the same Review without Quality or Standards
receipt dependencies. Formal Review for a pull request remains owned by the
project's Git/PR process unless a pre-PR Review is explicitly requested.

The full report records exactly one `REVIEW_VERDICT` and the full reviewed head
SHA. `review=<path>` selects an exact report path; an explicit
`delivery_run=<id>` uses `.specify/delivery/<delivery_run>/review.md` as a
legacy-compatible workspace; standalone runs without either use
`reviews/<scope>/review.yml` under artifact policy or return the report inline.
Review creates no run state, tickets, approvals, or caches and makes no semantic
judgment on its own; the independent reviewer owns the judgment. Both scopes use
the shipped [Reviewer contract](templates/reviewer.md), the single policy owner
for:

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
  snapshot freshness, and evidence. The outgoing-diff Feature Review owns the
  complete acceptance matrix; a task-scoped Review checks its task requirements
  rather than every Feature criterion. The table is advisory and does not add
  a hard gate in the current release.
- An advisory architecture and maintainability closeout for every outgoing-diff
  review, covering boundaries, ownership, complexity, test maintenance, and
  integrated behavior. It records evidence and references native finding IDs
  within the same native Review report.
- Stable finding IDs and `open/fixed-pending-review/resolved/dismissed` states.
  Omitted findings do not become resolved; fixers cannot approve their own fixes.
- Reviewer-specific reading inputs with purpose/authority and required/conditional
  sources; missing or stale required context is an evidence gap.
- [Design-deviation analysis](templates/reviewer.md#design-deviation-check) within
  architecture evidence: justified local details, material changes returned to the
  design owner, evidenced Simplify candidates, or unresolved investigation questions.
  Unplanned structure alone is not a defect, and necessary lifecycle/error handling
  cannot be deleted merely because the plan omitted a local detail.

Review is read-only. Write the report to the exact path supplied by the caller,
or return it inline when no workspace is requested. Review references official
Bug assessment/fix/test results or actual project checks instead of duplicating
them into an evidence ledger. If independent review is unavailable, disclose
self-review; without the user's explicit acceptance it is incomplete, not pass.
Review does not repair or close tasks itself: a blocked or incomplete report
returns to the implementation owner for repair, affected verification, a fresh
commit, and fresh Review. Missing findings never count as resolved.

`speckit.review.standards` is an explicit optional standalone task-or-batch
closure review capability, not an automatically dispatched step. It reads
applicable `AGENTS.md`, Constitution principles, configured policy sources,
relevant ADRs, and owning-module documentation, returns
`STANDARDS_VERDICT: pass | blocked`, and does not repeat mechanical quality
commands. It makes DRY, ownership, layer direction, public surface, comment
intent, and ADR impact explicit when invoked. Project hooks, Ruff, pre-commit,
and CI remain the owners of mechanical checks; green checks cannot replace the
six-dimensional analysis or excuse a concrete Plan-mandated defect. An optional
configured review method runs inside the same reviewer context and returns the
native report plus provenance; it cannot dispatch a second reviewer or replace
snapshot/coverage/independence.

Install with `specify extension add --dev /absolute/path/to/extensions/review`
in a clean Spec Kit project or use the pinned Bundle. Invoke through the active
host. Source edits, commits, tracker mutation, publishing, and nested reviewers
are outside the reviewer's authority.
