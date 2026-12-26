---
description: Create or revise Proposed ADRs from a Spec Kit plan or explicit decision request
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# Propose Architecture Decision

## Input

```text
$ARGUMENTS
```

Read the readable Spec Kit `spec.md` for the problem and acceptance constraints,
`plan.md` for the choice and rationale, and only relevant `research.md`,
`data-model.md`, or `contracts/` for alternatives and compatibility facts when
those artifacts exist. For a request without native planning files, use the
supplied design evidence, including the current Bug reports when applicable,
and inspect the affected code. Reuse the Plan's ADR references and any relevant
Decision Context or suggestion for the
same scope. Check same-topic ADRs when those inputs leave a material gap.

Use the ADR-worthy criteria in the installed ADR template's authoring note.
Keep the Spec, Tasks, and implementation detail in their native artifacts. If
available inputs do not establish a choice or its material trade-offs, return to
the design owner or Plan. Use the Plan's new and superseding decisions for
this command. Carry references and explanation-only amendments through the
approved design and implementation work.

For a new ADR, start from `.specify/extensions/decision/templates/adr.md`. Preserve
its fixed fields, section order, and default guidance. Fill the slots from the
actual decision evidence and use the project's artifact language for headings and
prose. Save it under the configured ADR root with the configured Proposed status.
Use `Supersedes` only when the new decision actually replaces the old one, and
`Depends on` for a governing decision that remains active. A new file is not a
governing decision until it is Git-tracked; only Git-tracked ADRs are durable
records. Do not mark the record Accepted or claim decision-owner approval.

For an existing Proposed ADR, update affected facts and fields in place. Keep its
identifier, links, custom content, and established format. Check marked records
against the template before returning the proposal. Refer accepted decisions
needing replacement to the existing supersession process and its decision owner.

Return the paths of the Proposed records and any unresolved decisions or blockers.
A material decision must have a matching proposal or a concrete reason why a
proposal is unnecessary or cannot yet be written.