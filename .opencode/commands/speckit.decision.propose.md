---
description: Create or revise Proposed ADRs after a Spec Kit plan establishes an implementation baseline, and record Delivery's pre-gate design snapshot when requested
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# Propose Architecture Decision

## Input

```text
$ARGUMENTS
```

Read the current Spec, clarified requirements, Plan, decision context, and existing same-topic ADRs. Create an ADR only for a decision that will constrain multiple implementation points or future work: ownership boundaries, public contracts, durable formats, security policy, storage/cache consistency, long-lived dependencies, or supersession of an accepted approach.

Write the record to the configured ADR directory with status `Proposed`. Include context, decision, strongest alternatives, consequences, constraints, and relationships to existing ADRs. Use `Supersedes` only when the new decision actually replaces the old one; use `Depends on` for a governing decision that remains active.

Do not promote local implementation details or an index of several ADRs into an ADR.
When the Feature workflow supplies `delivery_run` and the canonical `exploration`
packet, establish the Proposed ADR baseline before preparing the design snapshot.
Follow the installed Plan checkpoint for the packet's presented fingerprint and
the Delivery runtime contract at `.specify/extensions/delivery/templates/runtime.md`
for the design inputs file. The Workflow presents the resulting bound files at
the existing design gate.

Finish when each material open decision is represented by a Proposed ADR or
explicitly classified as not ADR-worthy, and the requested snapshot and inputs
file exist or the exact blocker is reported.