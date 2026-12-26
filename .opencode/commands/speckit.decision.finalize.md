---
description: Finalize Proposed ADRs against reviewed implementation at repository HEAD
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# Finalize Architecture Decision

## Input

```text
$ARGUMENTS
```

Read the Proposed ADR, relevant code, tests, configuration, public contracts, and
the actual review evidence supplied for the work at repository HEAD. Use the
project's own Git and PR/MR review record and the caller's reported verification;
this command does not require or create a separate run workspace or review
report. If the review evidence is missing or inconclusive, state the gap and
recovery needed instead of inventing support.

Require the authorized decision owner's actual confirmation before changing a
record's status to `Accepted`, recording its decision date or authority, or
approving a lifecycle change. A review pass, tests, opening a PR/MR, branch
integration, CI success, and an AI reviewer carry no decision authority on their
own. Keep new decisions `Proposed` during implementation. Update status to
`Accepted` only when the implementation and evidence support the confirmed
disposition. Revise the Proposed record while it is still proposed when
implementation details changed without changing the decision. Reject it and
create an accurate replacement when the chosen architecture materially changed.
If this work changes no ADR, report `not-applicable`. If a changed decision has
no confirmed disposition from the decision owner, return it to that owner.

Only Git-tracked ADR records are governing decisions. An untracked file under a
configured ADR root is a local draft; do not accept it as a durable decision or
claim it is governing. Record the finalized content in the repository's tracked
ADR and let the project's normal Git/PR flow commit it.

For a record using `.specify/extensions/decision/templates/adr.md`, fill the
decision date and authority from the confirmed disposition and retain the
template's structure, identifiers, and custom content. Preserve the established
format of historical records while applying the confirmed changes.

Preserve durable rationale, alternatives, consequences, compatibility obligations,
and conditions for reconsideration. Use maintained code, contracts, tests or the
project's durable change record as evidence. Remove dependencies on ignored
`specs/` or `.specify/bugs/` reports, task IDs, review chronology, conversation
turns, and temporary file locations.

The command is complete when a future reader can understand the final decision
from tracked repository content alone, with the decision owner's authority
recorded.