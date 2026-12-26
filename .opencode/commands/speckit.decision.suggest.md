---
description: Flag material design decisions in the current Plan that may need an ADR
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# ADR Suggestions

```text
$ARGUMENTS
```

1. Read the actual `plan.md` from the Feature directory resolved by the calling
   `speckit.plan`. For standalone use, accept an explicit Plan path or use the
   verified native Feature binding. If the current Plan is missing or
   ambiguous, report `ADR_SUGGESTION: unverified` and stop. Use the ADR-worthy
   criteria in the authoring note of the installed
   `.specify/extensions/decision/templates/adr.md`.
2. Compare the Plan's material choices with its cited ADRs and current Decision
   Context. Read the cited sections as needed. Check same-topic records only
   when existing evidence leaves a gap about a specific choice, and reuse a
   matching Accepted decision or Proposed record. An untracked draft can avoid
   a duplicate suggestion but does not govern the design. Report only a new
   durable choice or an intentional replacement supported by the actual Plan.
3. Return `ADR_SUGGESTION: consider` with the exact Plan section, the durable
   rule or trade-off, and any relevant ADR ID or relationship. If there is no
   applicable candidate, return `ADR_SUGGESTION: none`. If evidence is missing,
   identify the gap rather than treating it as absence of an ADR.

Return inline to the calling Plan. The project can explicitly use
`speckit.decision.propose` to write a Proposed ADR. This hook does not create or
edit files, decide ADR status, require approval, or rerun the planning search.