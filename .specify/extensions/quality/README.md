# Project Quality Gate

Runs project-local quality policy and reports actual check results. It is generic:
the target repository owns its tools, commands, path globs, and standards in
`quality-config.yml`; this extension supplies the execution and blocking
contract.

## What it enforces

- Applicable formatter, lint, type, test, complexity, and similar executable
  checks.
- A blocking result when changed source paths have no quality profile, or a
  configured required check cannot run.
- Reuse of a passing hook only when original checked-input/configuration
  fingerprints, HEAD, and scope match exactly; missing identity means rerun.

It does not replace semantic design review. DRY, redundant APIs, unclear
ownership, and dependency boundaries remain findings for Simplify, Review, and
(when durable) ADRs. Directory layout becomes a mechanical gate only when the
project supplies an explicit checker (for example `pnpm check:test-layout`);
otherwise it remains a Standards Review finding.

For Feature work, the Brief also records which existing test covers each key
acceptance item, whether the task extends that test or needs a new regression,
and which existing architecture owner or entry point the implementation should
use. Review carries the test decision into acceptance traceability. Standards
and Review inspect architecture deviations through their existing verdicts.

## Configure a project

Run `speckit.delivery.init`, then review
`.specify/extensions/quality/quality-config.yml`. Add a profile for each
language or code family and use commands already proven by the repository's
CI, hooks, or documented local workflow. Do not copy the commented examples
unchanged: select the project package manager and test paths deliberately.

See [the configuration guide](../../QUALITY-GATE.md) for field semantics,
language-specific style ownership, and complete Python, TypeScript, Go, Java,
and .NET examples.

Invoke `speckit.quality.brief task=T014 files=backend/services/api.py` before
editing to give the worker the applicable rules. Invoke
`speckit.quality.check task=T014` after the focused change, or without a task
identifier for the outgoing-diff gate. Ralph uses the returned verdict before
it closes a task. For an explicitly identified Bugfix/task, Brief can also carry
the configured optional diagnosis/testing method; it remains analysis and does
not replace official Bug assessment, test execution, or task closure.

The [Quality Check command](commands/speckit.quality.check.md) owns execution
identity and original check receipts. Staged-only hooks must have checked bytes
identical to the reviewed worktree; same HEAD/paths cannot prove this. Callers
must not stamp a new checkout fingerprint on an old hook result.

The packaged `scripts/quality_profile.py` is a deterministic selector and
optional runner for the same project-owned profiles. `plan` reports applicable
profiles and required commands without mutation; `check` executes those
commands as written and returns a mechanical pass/block result. It does not
install tools, create Hooks, infer language defaults, or replace native
test-count and receipt requirements. Existing Hook files are reported as
optional reuse candidates only.
