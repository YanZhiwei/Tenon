# Spec Kit Delivery Core

Delivery establishes and maintains a project Harness and provides `sd` as a
shortcut for using the official Spec Kit commands through the active host.
Git, native Spec Kit artifacts, and the project's tests, hooks, CI, and PR/MR
review carry the work from planning through integration.

## Commands and installation

Install with the version-pinned Bundle or add this extension root using
`specify extension add --dev /absolute/path/to/extensions/delivery` in a target
Spec Kit project. The core Harness setup uses official Spec Kit plus Delivery,
Decision, and Ralph; Spec Kit's official Bug extension is relevant when the
project uses Bug Assess/Fix/Test, while Review, Simplify, Quality, Docs Sync,
and Diagram remain optional. The version-pinned Bundle remains the full
composition; it is not split into a separate core Bundle. Invoke extension
commands through the active host.

| Command | Purpose |
| --- | --- |
| `speckit.delivery.route` (`sd`) | Use applicable native Spec Kit commands and project checks. |
| `speckit.delivery.init` | Set up missing project rules, Constitution, Harness, native project checks, and shared Git rules from verified project facts; optional extension settings only when adopted. |
| `speckit.delivery.sync` | Reconcile existing governance, host entries, native checks, and adopted optional extension settings. |
| `speckit.delivery.audit` | Measure CI and workflow bottlenecks without changing the project. |
| `speckit.delivery.pr-status` | Read the head, checks, review threads, merge status and blockers for an explicit GitHub PR. |
| `speckit.delivery.method` | Apply an explicitly configured design, diagnosis, or review method inside its owning phase. |
| `speckit.delivery.skill` | Run a pinned external Skill within a named implementation or verification scope. |
| `speckit.delivery.tasks-check` | Read-only check for explicit critical acceptance, contract, or ADR gaps in native Plan, Spec, and Tasks. |

See [host entries](../../skills/README.md#installed-router-and-shortcut) for
shortcut spellings and the [installed prompt](commands/speckit.delivery.route.md)
for routing and explicit `sd` operations.

## Native delivery

Use the current Spec Kit artifacts and apply feedback to the affected documents.
Use native Specify, Plan and Tasks for work that needs design, Clarify for a
material ambiguity, and Implement for ordinary execution. For complex work
that benefits from Story checkpoints, [Ralph](../ralph/README.md) can execute
the same `tasks.md` in place of Implement. For defect diagnosis and repair, use
the official Bug extension's Assess, Fix and Test. Under the default `ephemeral`
policy, its reports stay local during work; see
[Delivery record lifecycle](#delivery-record-lifecycle). Make bounded mechanical and
documentation changes directly.

Use [Decision](../decision/README.md) for durable architectural choices. Run
project checks on the affected changes and report actual results and remaining
gaps. Project rules determine review, CI and integration. The separately
invoked [Review](../review/README.md) and [Quality](../quality/README.md)
extensions are available when the project needs them.

[Native planning guidance](templates/exploration.md) shows how to carry applicable
Harness, ADR and verification context into the official artifacts. New prose
follows the [language contract](templates/language.md).

## Native task check

Installing Delivery registers `speckit.delivery.tasks-check` as an automatic
read-only `after_tasks` hook. After native Tasks generates `tasks.md`, it
inspects the actual native Plan, Spec, and Tasks for explicit critical
acceptance, contract, or ADR gaps and returns targeted findings inline. It does
not rerun Core Analyze, write project files or state, grant approvals, or add a
separate review, wrapper, or artifact. Set `enabled: false` on the Delivery
entry under `hooks.after_tasks` in the project's `.specify/extensions.yml` to
disable it for that installation; a command that omits native hook dispatch
also skips it.

## Project governance and Harness maintenance

Init and Sync share the [project reconciliation contract](templates/project-sync.md).
Delivery packages the governance baselines under
[`templates/project-docs/`](templates/project-docs/README.md), retaining the
existing template IDs and target owner paths. Init establishes missing
foundations within one setup review; Sync preserves existing project choices
and proposes repairs for evidenced drift. Both use project-owned native checks,
hooks, and CI directly, so they remain usable when the optional Quality and
Docs Sync extensions are absent. Docs Sync owns authored documentation, the
README content contract and structure guard, package README maintenance, and
projections; Quality owns profiles. Their configuration and helpers are
integrated only when the extension is installed and explicitly
adopted or configured. Missing optional extensions do not block setup; an
explicitly adopted required check stays required and reports a gap when its
executable is missing.

New governance owners follow the structure of the shipped Agent instructions,
Constitution, and Delivery project governance baselines. Init fills their
sections from verified project facts. Sync reports missing sections and older
template revisions and proposes targeted changes while preserving local rules,
paths, and custom content. Equivalent existing documents can keep their layout,
and previously installed managed documents reconcile idempotently against the
preserved template IDs and owner paths. The installed
[`governance_template.py`](scripts/governance_template.py) supports `list`,
`render`, `check`, and a read-only three-way `merge` preview when the exact prior
rendered defaults are available. Otherwise Sync proposes changes by section.

Invoke `speckit.delivery.sync mode=check target=all` through the active host or
use `/sd sync`. Use `mode=apply` to review and approve specific repairs.
`target=sdd|harness` narrows the owners that may change. Results include
`PROJECT_SYNC: unchanged|drift|synced|blocked`, rule owners, evidence, exact paths,
checks and deferred controls. A scoped sync describes only the inspected scope.

Init proposes evidence-backed testing policy and Harness documentation and
preserves equivalent owners and custom paths. Compatibility, security and
recovery documentation depends on project needs. `DOCUMENTATION_OWNERS` records
adopted owners and omissions. `GATE_COVERAGE` records existing requirements,
advisory and proposed controls, and actual execution evidence. Checks continue
to run through the project's own entry points; Quality profile validation and
Docs Sync README structure checks run only when those extensions are installed
and explicitly adopted or configured.

On initial setup or after a relevant upgrade, the Git policy helper can verify
shared entry and governance trackability with `check --artifact-policy <policy>
--shared-path <exact existing file>`. Repeat `--shared-path` for more files.
Applying a policy preserves already tracked files and reports conflicting tracked
paths as a rejection instead of untracking them.
Use a clean clone to verify restoration and the active host to verify execution.
For projects that adopt host hooks, the [host Harness hook guide](harness/README.md)
connects context recovery and pre-tool checks to the same project-owned evidence.

## Optional method adapters

`method_adapters` in `delivery-config.yml` configures external design, diagnosis,
and review guidance. The default `builtin` uses the existing owner. A configured
`skill` provider supplies a reviewed local entry point, immutable revision,
resource paths and verified SHA-256 digests. The
[method contract](templates/method-adapter.md) defines selection, provenance and
fallback, with profiles for [design](templates/method-design.md),
[diagnosis](templates/method-diagnose.md), and [review](templates/method-review.md).
An adapter returns analysis to its owner within the same scope and artifacts.

## Direct mature Skill routes

`skill_routes` lets an existing owner explicitly invoke a selected external
Skill. Follow the [direct execution contract](templates/skill-execution.md).
Builtin remains the default. To opt in, copy only the desired entry from the
[pinned examples](skill-routes.opt-in.yml). Bundled resources remain available
for existing explicit bindings. Existing project configuration is preserved
on upgrade.

| Purpose | Scope |
| --- | --- |
| `implement` | Owner-authorized source, test and documentation changes. |
| `test` | A named regression or acceptance check. |
| `simplify` | Read-only suggestions for the selected simplification owner. |
| `observe` | Explicit browser verification using the agreed scenario and evidence location. Capture screenshots only when requested. |

## Delivery record lifecycle

Init aligns Delivery and Ralph on the selected `artifact_policy`. New projects
use `ephemeral` unless they request `tracked` for shared native planning files
and official Bug reports. Explicit `tracked` remains supported and files already
tracked are preserved; applying `ephemeral` rejects paths already tracked under a
local-only rule instead of untracking them. Under default `ephemeral`, `specs/`,
`.specify/bugs/`, and `.specify/delivery/` stay local: official Bug
`assessment.md`, `fix.md`, and `test.md` reports remain available locally during
work and are not deleted automatically, and they are not required in the PR/MR.
Resume and cross-worktree work need the same local reports or an approved
transfer; durable links must not depend on ignored paths. Long-term design truth
belongs in Git-tracked ADRs, with project rules in the Constitution, public
behavior in docs, regression in tests, and actual checks plus the outcome in the
same PR/MR; ADRs are not the only evidence, and not every defect requires an ADR.
Before cleaning up local reports, translate any actual impacted ADR explanation
or decision through the existing [Decision](../decision/README.md) lifecycle and
project decision authority; proposals and acceptance are not automatic. Upgrade
preserves project-owned settings. Native planning artifacts, Git commits and
actual check results remain with their existing owners. See the
[artifact lifecycle](../../LIFECYCLE.md).

### Sync ADR status

Use `/sd sync adr` or `delivery_check.py sync-adr --json` to inspect configured
ADR roots. The inventory reports coverage, scanned and healthy counts, issues
and their `fix_status`. Untracked files are local drafts. Only Git-tracked ADRs
can govern project work.

With `mode=apply`, use the owning Decision command for confirmed changes and
recheck before claiming `fixed`. Report blocked and deferred changes with their
causes. `/sd sync` without `adr` checks project governance and Harness settings.
