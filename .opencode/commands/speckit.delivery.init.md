---
description: Initialize project-local Spec Kit governance, host entry points, and native verification
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Initialize Delivery

Read `$ARGUMENTS`. Accept an optional `artifact_policy=ephemeral|tracked` for
review in the setup proposal. Run from the target project root with native Spec
Kit and Delivery installed. Establish the project Harness once. The project's
own checks and PR process handle per-change verification.

Read `.specify/extensions/delivery/templates/project-sync.md` in full. It owns
shared discovery, rule ownership, optional integration adoption, approval, and
verification. Use its contract within the sequence below. Use
`speckit.delivery.sync` for reconciliation of already initialized governance.
Do not dispatch a second Sync approval round.

## 1. Discover the project

Inspect the actual host entries, agent instructions, Constitution, documentation
and ADR layout, Git policy, build/test/lint commands, hooks, task runners, and CI.
Identify their project owners and applicable scopes from repository evidence.
Use the shared adoption rules before proposing work for Quality or Docs Sync.
Preserve existing settings and report unavailable required capabilities with
source and scope. Verify the project Git root. If Git initialization is needed,
include it in the proposal for the actual project root.

## 2. Prepare one setup proposal

- **Agent instructions and Constitution.** Preserve existing applicable owners.
  For missing instructions use `.specify/extensions/delivery/templates/init/agents.md`.
  Link verified project commands, checks, ownership, and native Spec Kit entry
  points. If `.specify/memory/constitution.md` is missing or has Core scaffold
  placeholders such as `[PROJECT_NAME]` and `[PRINCIPLE_1_NAME]`, use
  `.specify/extensions/delivery/templates/init/constitution.md` with the installed
  Core Constitution contract. Include its Sync Impact Report. Use actual
  project facts and fill ratification dates only after approval.
- **Governance documentation.** Use the Delivery baselines under
  `.specify/extensions/delivery/templates/project-docs/` through
  `governance_template.py list` and `render`. Apply the shared applicability
  and structure rules. Preserve equivalent existing paths. For the default
  layout propose `docs/README.md` and `docs/decisions/README.md`. Use verified
  facts to select the applicable architecture and development baselines,
  including `development/testing-policy.md`, `development/harness.md`,
  `development/quality-gates.md`, and the conditional
  `development/verification-map.md`. Add language conventions only for actual
  or confirmed languages. Keep template IDs and sections in the published
  draft, resolve placeholders from project evidence, and surface missing facts
  without inventing commands or scaffolding empty pages. Use the declared
  artifact language. Link the owners from the project entry or documentation
  index. If a project README is needed, include its actual purpose, usage and
  existing checks that can be verified. Preserve an adopted bilingual pair.
- **Project settings and ADRs.** Wire verified context files, active host and
  ADR roots into the applicable project configuration. Use `docs/decisions`
  for new default layouts and align it with `decision-config.yml` when Decision
  is installed. The project's ADR policy owns decisions and their approval.
  Keep existing artifact policy; for a new setup without a policy use
  `ephemeral`. Explain that `specs/`, `.specify/bugs/`, and Delivery scratch
  files stay local and ignored under this policy. Keep active work artifacts
  available until verification and durable knowledge handoff are complete.
  `tracked` permits sharing the native planning and Bug reports. When Ralph is
  installed, align its artifact policy
  with Delivery. Present disagreements or a requested policy switch in the
  proposal and keep durable project rules and ADRs trackable.
- **Shared Git rules and host portability.** Use a verified Python 3.11+
  invocation of `.specify/extensions/delivery/scripts/delivery_git_policy.py
  preview --artifact-policy <policy>` to propose the exact managed `.gitignore`
  and `.gitattributes` changes. Pass the exact native `--feature-dir` for
  `apply` or `check` when available. Check custom Spec paths, ADR roots and
  required host entries with effective Git rules. Keep the project's verified
  regeneration policy or propose tracking its required shared entries.
- **Engineering gate inventory.** Record project's actual native test,
  formatter, lint, build and review entry points, along with their scope,
  prerequisites, required/advisory status and observed verification. Relate
  local checks, hooks and CI through the shared inventory. Preserve existing
  required checks and approved exceptions. Record absent coverage or tooling
  as a gap or proposal. Setup does not authorize new hooks, tooling, product
  changes or remote settings.
- **Adopted extension configuration.** Apply the shared adoption rules. For
  an installed, adopted Quality extension, preserve its valid profiles and
  connect any approved profile, discovery files, `policy_sources` and checks
  to the verified project definitions. For an installed, adopted Docs Sync
  capability, preserve the chosen README and projection policies and propose
  only needed path or configuration fixes. Use the extension's stock settings
  for newly adopted options unless the project's approved policy differs.
  In particular, adding project documentation does not make its package or
  project README check `required`. Without adoption, the proposal contains
  no Quality or Docs Sync setup. Report an adopted unavailable check using
  the shared obligation rules.
- **Other explicit choices.** Preserve an existing GitHub PR template. Offer
  the packaged fallback only when none exists, and copy it only with explicit
  approval and `install_pull_request_template: true`. Preserve configured
  method adapters. Set up a new external method only when the project selects
  it and its local resources, fixed revision and digests can be verified.

## 3. Review, apply, and verify

Present the governance drafts, exact paths and configuration diff, owner map,
coverage inventory, optional capabilities, policy choices and gaps in one
review. Include any required setup commit and exact paths for authorization.
Wait for actual approval before writing. Initialize Git only if approved,
then apply the approved Git policy with `apply --artifact-policy <policy>`,
or use `check` when the project already has equivalent rules. Apply the
remaining edits, following Core's contract for approved Constitution content.

Reread saved rules and configuration and follow the shared verification sequence.
Use `check --artifact-policy <policy>` with repeated `--shared-path <exact existing
project-relative file>` for required host entries and governing files, including
any adopted configuration the project requires to share. Verify the native
command surface, constitution, references, ADR roots and Git policy. Run the
applicable native checks and adopted Quality or Docs Sync verifiers. Verify that
the same inputs produce no further repair and keep existing versions and
ratification dates when the approved content is unchanged. Report the Git
baseline and any pending setup changes. Commit reviewed paths only if authorized.

Report `PROJECT_SETUP: ready` when the applicable setup requirements are met or
`PROJECT_SETUP: blocked` with the exact unresolved requirement. Include
`DOCUMENTATION_OWNERS` and `GATE_COVERAGE`, distinguishing actual evidence from
configured, unverified and deferred checks. An optional extension that the
project has not adopted is not a blocker. Leave an unavailable adopted required
check visible as a blocker. Setup does not create a Delivery Run or readiness
state file.