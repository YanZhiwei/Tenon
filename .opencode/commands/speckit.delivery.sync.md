---
description: Reconcile existing project SDD governance, host instructions, and engineering gates with verified repository facts
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Sync Project Governance and Harness

Read `$ARGUMENTS`. Accept `mode=check|apply` (default `check`) and
`target=all|sdd|harness` (default `all`). Reject unknown values. Run from the
project root with native Spec Kit and Delivery installed. Sync reconciles
existing project governance and uses optional extensions only where adopted
under the shared contract.

Read `.specify/extensions/delivery/templates/project-sync.md` in full. It owns
discovery, rule ownership, approval boundaries, and verification for both Init
and Sync. Read only the relevant packaged baselines and project owners it names;
never regenerate all existing documents from templates.

## 1. Inspect and reconcile

Follow the shared contract's discovery and reconciliation sequence for the
selected target. Record the actual baseline, source paths, affected consumers,
and findings. Include cross-target dependencies even for a narrow target; do not
silently modify its unselected owners.

Check affected governance owners against the shared template structure.
Report adopted revisions, actionable section drift, and any proposed legacy
adoption. Propose section-level diffs for existing files and preserve
project-owned material. Use the shared merge preview when an exact previous
render is available. In `mode=check`, leave all project files untouched.

Reconcile the adopted or equivalent testing-policy and Harness owners using the
shared documentation-applicability and gate coverage inventory. When a project
has user-facing CLI, API, browser, or desktop paths, reconcile the optional
verification-map owner and its scenario coverage as well. Missing new default
filenames alone does not justify rebuilding an established project.
Check important test/host claims, native rule sources, actual checker coverage,
CI selection/aggregate status and evidence; do not convert recommended optional
architecture/API/security/restore controls into newly required checks.

For missing foundational governance, recommend `speckit.delivery.init` rather
than inventing a second bootstrap. Preserve existing project choices and content.
Distinguish a stale fact or broken reference from a proposed new engineering
policy. A new formatter, analyzer, CI gate, or remote setting is a separate
opt-in proposal, not an automatic synchronization repair.

## 2. Review and apply

In `mode=check`, remain read-only and return findings, proposed exact paths, and
the next action. Do not request an approval or apply the proposal in this mode.
In `mode=apply`, present one consolidated review of the exact diffs, ownership
changes, policy choices, deferred gaps, and required verification. Stop and wait
for the user's actual approval before writing. If the approved inputs changed,
renew the affected proposal. Apply only approved in-target changes; preserve
unrelated work and installed upstream resources.

If no repair is necessary, do not rewrite files, add timestamps, increment the
Constitution version, or ask for a redundant approval. Report `unchanged`.
Do not commit, push, create a PR, install/upgrade tools or components, modify
remote settings, or fix product source code without separate authorization.

## 3. Verify and report

Follow the shared verification sequence using the project's actual configured
checks and documentation commands. Keep the selected target's result separate
from overall project readiness: an unrelated existing gap does not make a
completed narrow repair disappear, and a narrow pass does not establish
whole-project readiness. No Delivery Runtime or separate Doctor state is created.

Return exactly one plain-text `PROJECT_SYNC` line:

```text
PROJECT_SYNC: unchanged | drift | synced | blocked
MODE: check | apply
TARGET: all | sdd | harness
BASELINE: <actual HEAD and relevant working-tree inputs>
RULE_OWNERS:
- <rule>: <one authoritative source and referring consumers>
DOCUMENTATION_OWNERS:
- <role>: <existing/equivalent/approved-new owner, or gap/omitted with reason>
GATE_COVERAGE:
- <rule/source, affected paths, native owner/definition, obligation, execution state and evidence or reason>
FINDINGS:
- <id>: <fact-drift|duplicate-rule|broken-reference|host-entry|gate-mismatch|policy-gap|template-drift> — <source evidence, impact, proposed repair>
CHANGED_PATHS:
- <exact approved path, or none>
VERIFICATION:
- <command, working directory, exit code, result, or unverified with reason>
PROJECT_READINESS:
- installed: ready | blocked | unverified
- configured: ready | blocked | unverified
- executable: ready | blocked | unverified
DEFERRED:
- <unapproved policy expansion, cross-target repair, or unrelated maintenance>
NEXT_ACTION: <specific action or none>
```

`drift` means check found actionable repairs without writing. `synced` requires
the approved repair and its applicable verification to complete. Missing
required evidence, unresolved ownership/policy conflicts, or failed verification
is `blocked`. Explicitly accepted non-blocking gaps remain visible. The command
does not create a delivery run, task queue, approval receipt, or second evidence
ledger.

Report gate obligations separately from execution state as defined by the shared
contract. Preserve required checks and accepted exceptions; defer unapproved new
controls and cross-target repairs. Do not use a new proposed control to block a
completed narrow sync, or an unchanged narrow target to imply project readiness.