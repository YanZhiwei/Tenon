# Diff-Driven Evidence

Selects verification from the actual outgoing diff instead of imposing one universal local test suite. CI remains responsible for the exhaustive platform matrix.

`speckit.evidence.collect` is independently installable and owns the durable,
same-run evidence summary. Direct workflows pass `lane`, `delivery_run`, the
exact project-relative `.specify/delivery/<run>/evidence.md` path, and the
Feature/Bugfix exploration path when that packet exists. The command validates
those identities before writing; it never chooses a newest file or relocates a
record when a Feature or Bug identity becomes known.

Feature evidence may consume its approved exploration and Spec/Plan inputs.
Bugfix evidence consumes the explicit assessment and original fix/test reports;
Lightweight consumes its bounded request and does not require Feature artifacts
or exploration. Quality owns execution receipts, Standards/Review own their
verdicts, and `speckit.delivery.close` owns the actual PR outcome. See the
[Evidence command contract](commands/speckit.evidence.collect.md) for safe-id
validation, the explicit active-Feature-only legacy fallback, fingerprint
binding, and same-run append/update rules.

Feature Evidence also carries the validated acceptance traceability table from
the final Review. Each row connects a stable criterion to its implementation,
test reuse or new-regression decision, specific test case or observed
verification, result relevance, snapshot freshness, and evidence reference.
Skipped cases, unrelated passing cases, and stale-snapshot results remain
visible and cannot be upgraded during Evidence collection. A Feature Review
pass requires every identified criterion to be verified or explicitly
not-applicable.

Every lane also carries the final Review's advisory architecture and
maintainability summary into the validation snapshot. It preserves evidence,
dispositions, native finding IDs, and the reviewed identity for Handoff.
Legacy reports with a missing summary are presented as unavailable with a reason.
The [Reviewer contract](../review/templates/reviewer.md#architecture-and-maintainability-closeout)
owns the checks and existing verdict rules.

The optional Playwright companion writes browser results under the same run's
`observations/` directory. Evidence records the scenario, fixed Skill route,
artifact digests, and observation status beside native Review. Screenshot
status and any verified captures follow the
[run's evidence choice](../delivery/templates/skill-execution.md#browser-observation-and-screenshots).
