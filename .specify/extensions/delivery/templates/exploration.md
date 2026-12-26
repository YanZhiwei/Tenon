# Evidence for native Spec Kit planning

Use this guidance when the request needs investigation, design research, or
explicit analysis. Keep conclusions in the relevant native Spec Kit artifact
or in the requested analysis.

## Establish the baseline

- Identify the desired observable outcome, known scope, constraints, and
  applicable repository rules. Check existing behavior before assuming that
  a new implementation is needed. A defect's reproduction and diagnosis
  belong in the official assessment when using the Bug extension.
- Read the relevant entry points, code, tests and configuration. Verify owners,
  public boundaries and existing verification. Reuse applicable ADR context
  from the native hooks and read the cited clauses as needed. Use repository
  history or external references when they inform a material choice.
- Compare viable options when they differ in cost, compatibility, ownership,
  or verification. Record the deciding constraint and how to test it. Keep
  unverified explanations provisional. Resolve material ambiguity with the
  user or project owner and continue unaffected work.

### Applicable language conventions

Map affected paths to their applicable language and project rules, including
nested instructions. Reader-facing prose follows the shared
[language contract](language.md). Preserve required commands, identifiers and
machine-readable fields in native artifacts.

### Project context for Spec Kit stages

Start from the actual request or current native artifacts. Follow the applicable
`AGENTS.md`, Constitution, configured `context_files`, documentation index, and
accepted ADRs. Cite project-relative paths and specific rules. Use verified
Harness entry points and avoid carrying secrets or machine-local values into
planning documents.

### Native Feature artifacts

| Native artifact | Project context to carry into it |
| --- | --- |
| `spec.md` | Observable behavior, acceptance scenarios, terminology and binding product constraints. |
| `plan.md` | Applicable Constitution, architecture, language and ADR constraints with the design response and verification. |
| `quickstart.md` | Actual prerequisites, entry point, working directory, steps and observable results for the relevant scenarios. |
| `tasks.md` | Task paths, dependencies and planned checks tied to the applicable Plan constraints. Preserve native IDs and checkboxes. |
| `research.md`, `data-model.md`, `contracts/` | Native supporting files for trade-offs, persistent data and interface contracts when applicable. |

## Bugfix assessment traceability

Connect the reported symptom, actual reproduction and failure path, expected
behavior, affected boundary, and regression scenario. Use the official
`speckit.bug.assess` for diagnosis and `speckit.bug.test` for regression evidence.
Record the actual results and any gap.

### ADR disposition in Bugfix

Cite the accepted ADR and clause that the fix preserves. If the repair changes
how the existing decision is explained, preserve its status, authority and
rationale. If it changes the decision itself, obtain the project owner's
approval and record the new decision through the ADR process.

## Feature design decisions and research

In the native Plan, link material choices to the applicable accepted ADR or
repository evidence, chosen design, and verification. Use research for
unfamiliar mechanisms or material trade-offs. Record the actual source and
revision, why the idea applies, and any residual limitation.

Use the project's ADR policy and the [Decision extension](../../decision/README.md)
for suggestions, proposals, and finalization. When requirements or design change
from implementation evidence, amend the affected native document and reconcile
only the dependent Tasks and verification.

For explicitly requested historical or workflow performance analysis, see
[focused audit guidance](focused-audits.md).
