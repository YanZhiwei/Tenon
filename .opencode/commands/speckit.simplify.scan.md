---
description: Find evidence-backed simplifications within an explicitly selected scope
---


<!-- Extension: simplify -->
<!-- Config: .specify/extensions/simplify/ -->
# Simplification Scan

```text
$ARGUMENTS
```

Use the supplied diff or the current outgoing diff, and the relevant native
Spec Kit artifacts, Bug assessment, or bounded request. Inspect the entire
repository only when explicitly asked. If a caller supplies `delivery_run`,
validate it as one safe path segment and write only
`.specify/delivery/<delivery_run>/simplifications.md`. Otherwise return the
report inline. A supplied `lane` is a descriptive label only.

1. Verify the actual base, HEAD, relevant working changes, and applicable rules
   before judging a deliberate seam. Inspect production callers, registration,
   tests, documented uses, external contracts and configuration before claiming
   a capability is unused.
2. Look for duplicate representations and logic, speculative generality,
   obsolete compatibility machinery, or an unnecessary custom implementation.
   Use history where it establishes why the code was introduced and whether the
   original need remains. Count real deletions and remaining compatibility cost.
   For each candidate, show the change, production/non-production/ambiguous
   consumers, evidence, trade-off, verification and net deletion estimate.
3. Recommend where accepted work belongs. Add an in-scope cleanup to the native
   Tasks, official Bug repair, or current bounded edit when appropriate. Send
   changed requirements or design to the affected Spec or Plan, and durable
   architectural choices to the ADR owner. Keep out-of-scope ideas as proposals.
4. Return the report and IDs. With no supported candidate, report `none`. The scan
   does not edit source, tests, docs, assessments or Tasks, or accept candidates.
   The implementation owner can apply candidates within the user's authorized
   scope and verify the result with project checks.

```text
SIMPLIFY_SCAN: candidates | none | blocked
LANE: <supplied label or standalone>
DELIVERY_RUN: <id or none>
SIMPLIFICATIONS_PATH: <.specify/delivery/<id>/simplifications.md or inline>
CANDIDATES:
- <id>: <candidate, consumer classification, evidence, trade-off, net deletion>
ROUTES:
- <id or none>: <existing owner and applicable next action>
APPROVAL: pending
BLOCKERS:
- <id or none>: <concrete recovery>
```