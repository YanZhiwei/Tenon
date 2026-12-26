---
description: Validate architecture decision links, lifecycle, citations, and implementation consistency
---


<!-- Extension: decision -->
<!-- Config: .specify/extensions/decision/ -->
# Check Decision Memory

Read configured ADR roots and the final implementation. Only Git-tracked ADR
records are durable decisions; report untracked files under configured ADR roots
as local drafts or leftovers, not as active constraints. Validate tracked records
against the repository HEAD and the project's actual review evidence.

Report blocking failures for broken decision links, missing superseded targets,
multiple accepted owners of the same incompatible decision, accepted records
contradicted by current code, accepted records without decision date or
authority, lifecycle changes without the authorized decision owner's recorded
confirmation, and citations to ignored Spec or Bug reports (including
`.specify/bugs/`) or review/session chronology.

Distinguish an implementation defect from stale documentation. Do not silently
rewrite accepted history. Recommend a new superseding ADR when a later decision
replaced an accepted one.

For a record marked `sd-adr-template`, check the fixed fields and sections
against its packaged template revision. Detect live template slots and absent
decision authority or date in accepted records. A Proposed record may say
approval is pending. Read legacy records using their established project format.

Return `pass` only when all active decision relationships resolve and the records
describe repository HEAD. Otherwise return structured findings with severity,
record, evidence, impact, and remediation.