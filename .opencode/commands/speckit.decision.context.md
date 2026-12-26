---
description: Retrieve applicable architecture decisions for native Plan, Bug Fix, or a standalone inquiry
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# Decision Context

```text
$ARGUMENTS
```

## Resolve the scope

Select the input from the current invocation:

- **`before_plan`** uses the Plan request and the active Feature's `spec.md`.
  The hook runs before Plan setup. Use the explicit Feature directory or the
  verified `SPECIFY_FEATURE_DIRECTORY` / `.specify/feature.json` binding. If
  the artifact is unavailable, use the caller's established scope and report
  the gap. Never select a Feature by recency.
- **`before_bug_fix`** uses the exact `.specify/bugs/<slug>/assessment.md`
  already resolved by native Bug Fix in this session. Use its proposed repair,
  likely paths and boundaries. If the assessment is unavailable, invalid, or
  lacks a bounded repair scope, report the gap and return without searching.
  Search only when the assessment references an applicable ADR or the repair
  affects ownership, an inter-module boundary, a data invariant, a public
  contract, authorization, or a security rule. Otherwise return
  `DECISION_CONTEXT: inline` with the reason
  discovery was skipped. Leave diagnosis and repair scope with native Bug Fix.
- **Standalone** uses the supplied request and scope.

Read `.specify/extensions/decision/decision-config.yml` when present. Use its
ADR roots and status settings, or the extension defaults. Read relevant
Constitution, agent instructions, and configured context files to identify
affected paths, boundaries, and explicitly linked governing decisions.

## Find applicable decisions

1. Enumerate Git-tracked files under the ADR roots using `git ls-files`. Search
   the tracked ADR titles and bodies for relevant paths, components, APIs,
   config keys, storage formats, and terms from the scoped request or artifact. Include
   decisions linked by applicable project rules. Read each candidate's real
   clauses before deciding whether it applies.
2. Verify each candidate's status using the project settings. Accepted records
   can govern within their scope. Proposed records describe open decisions.
   Follow replacement and dependency links where applicable, and treat
   superseded, rejected, deprecated, or withdrawn records as history. Untracked
   drafts cannot govern. If tracking, a status, or a material relationship
   cannot be verified, report the missing evidence.
3. Return only applicable constraints, relevant historical context, conflicts,
   and open decisions. For each applicable constraint, give the ADR ID, status,
   path and section, affected area, and concrete implication. Cite exact
   project-rule sections when they constrain this scope. Preserve artifact
   language and reference identifiers and omit private configuration values.
   Reuse verified context for the same inputs and refresh affected results only
   when scope or relevant ADRs change.

## Return to the caller

Return `DECISION_CONTEXT: inline`, the scope and ADR roots searched, and the
applicable results. If no governing ADR was found, say so for that searched
scope. A no-match result needs no extra confirmation. Report material conflicts
and unresolved required decisions to the project decision owner.

Return the result to the caller in the current session. Native Plan records
applicable constraints in `plan.md`. Native Bug Fix uses them within the
assessed repair and records relevant evidence in its normal fix report. When a
conflict requires a scope or design decision, surface it to the caller before
work on the affected boundary. Hooks leave project files unchanged. In
standalone use, write a result only to an exact path explicitly requested by
the caller.