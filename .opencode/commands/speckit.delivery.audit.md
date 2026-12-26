---
description: Measure delivery and CI bottlenecks without creating a delivery run or changing project files
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Delivery Audit

## Input

```text
$ARGUMENTS
```

Use this command for requests that ask why CI, Actions, SD, or an existing
Delivery run is slow, or that ask for optimization options without yet
authorizing implementation.

Keep the audit read-only. Inspect existing artifacts, Git and CI records.
Source changes, implementation and remote updates require their own request.

## Execution sequence

1. Establish the observation window and scope from the request. If the request
   names an existing run or session, use that identity; otherwise inspect only
   the current repository and its available CI/Delivery evidence. State which
   facts are measured, which are reported by existing records, and which are
   unavailable.
2. Check repository status and HEAD, native command availability, Workflow status
   when the request names a run, recent local timing records, and available CI or
   Actions timing sources. Record missing tools or evidence.
3. Break down observed time across implementation, waiting, tool dispatch,
   repeated checks, and recovery. Count repeated stages when records support it.
4. Identify up to three bottlenecks by observed cost or confidence. For each,
   give the evidence, likely owner, expected benefit, risk, and a small reversible
   change that would test the hypothesis.
5. Report the next action as `report-only`, `direct-edit`, `native-bug`, or
   `native-spec`. Name the applicable owner without starting implementation.

## Completion criteria

Return exactly one machine-readable summary block in addition to the report:

```text
SD_AUDIT_VERDICT: ready | blocked
SD_AUDIT_SCOPE: <scope summary>
SD_AUDIT_NEXT: report-only | direct-edit | native-bug | native-spec
SD_AUDIT_CONFIDENCE: measured | mixed | limited
```

The human-readable report must include an evidence table, a cost breakdown,
confirmed facts versus hypotheses, limitations, and a recommended next action.
A `ready` audit is not a Quality, Review, or Delivery pass and does
not authorize source changes, commits, PRs, or remote actions.