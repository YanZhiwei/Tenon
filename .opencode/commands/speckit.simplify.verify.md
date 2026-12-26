---
description: Verify that an implemented simplification reduced surface area and preserved required behavior
---


<!-- Extension: simplify -->
<!-- Config: .specify/extensions/simplify/ -->
# Verify Simplification

```text
$ARGUMENTS
```

Read the accepted candidate IDs, base/head diff, relevant working changes, and
applicable native artifacts, Bug assessment or bounded request. If the caller
supplies `delivery_run`, validate it as one safe path segment and read
`.specify/delivery/<delivery_run>/simplifications.md`. Otherwise use the supplied
candidates and return the result inline. Never infer acceptance from a report
that merely lists proposals.

Verify real production callers, supported behavior, and actual test evidence.
Check that the result removes surface area or clarifies ownership, and that
obsolete tests, docs and configuration were updated where applicable. Report an
unsupported consumer removal, remaining compatibility conflict, or unverified
behavior as a failure or concrete blocker. When no candidates were accepted,
return `not-applicable`; when a claimed accepted candidate lacks a necessary
record, identify that missing evidence.

Keep source, native artifacts, Git, and acceptance read-only. Return evidence
and any follow-up to the existing owner.

```text
SIMPLIFY_VERIFY: pass | fail | not-applicable | blocked
LANE: <supplied label or standalone>
DELIVERY_RUN: <id or none>
SIMPLIFICATIONS_PATH: <.specify/delivery/<id>/simplifications.md or inline>
ACCEPTED_CANDIDATES: <ids or none>
EVIDENCE:
- <candidate id or none>: <production caller, deletion or ownership, behavior and test evidence>
BLOCKERS:
- <id or none>: <concrete recovery>
NEXT_ACTION: <verify accepted work, route the blocker, or none>
```