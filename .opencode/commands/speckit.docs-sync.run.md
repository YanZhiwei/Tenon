---
description: Synchronize authoritative documentation sources, manifests, inbound links, and generated projections
---


<!-- Extension: docs-sync -->
<!-- Config: .specify/extensions/docs-sync/ -->
# Documentation Sync

README content is owned by the unified
`.specify/extensions/docs-sync/templates/readme-contract.md` and
`speckit.docs-sync.package-readme`: preserve introduction/background, user and
developer paths, and adopted language pairs. Projection being disabled does not
disable those independent README policies; do not launch a repository-wide
README inventory or create another editorial contract from this node.

Read documentation configuration. When disabled or absent, or when the caller
explicitly passes `with_docs_sync=false`, report `not configured` and make no
changes. When called inside an already reserved Review Fix attempt (`repair=1` plus its
`attempt=<n>`), restrict work to surfaces affected by that repair/attempt; never
use the repair to perform unrelated documentation sync. Record the run/lane/scope,
attempt, and actual checked inputs so a later repair can reuse only an exact-content
result. Identify documentation impact from the final diff and update the authoritative source. Never edit a generated projection as the source of truth. Authored README edits follow the README contract owned by `speckit.docs-sync.package-readme`, including its deterministic structure guard: rewrite or split the owning section instead of appending a trailing section.

When documents move or publication status changes, update the source, publication manifest, and inbound links atomically. Run the configured synchronization command, then the verification command. Distinguish authored changes from generator output in the report.

When editing an adopted governance document, preserve its `sd-governance` and
`sd-section` markers and the tagged heading hierarchy. Use the project's Delivery
template structure check when installed. Refer structural drift or a template
revision change to `speckit.delivery.sync`.

The command is complete when sources, manifest, links, and generated projection agree, or when it reports a concrete configuration/tool blocker. Report `DOCS_SYNC: synced | unchanged | not-configured | blocked` with `INPUT_IDENTITY`, the run/lane/scope, actual source and generated paths, commands/results, and any reused exact-content identity. Documentation publication or remote mutation needs separate authorization.