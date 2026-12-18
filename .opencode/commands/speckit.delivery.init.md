---
description: Discover project governance and initialize project-local Spec Kit Delivery configuration
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Initialize Delivery

Read `$ARGUMENTS`. Accept an optional `artifact_policy=ephemeral|tracked` as a
requested choice for the setup proposal. Run this from the project root after
Bundle installation. This is project configuration outside any delivery run.

Read `.specify/extensions/delivery/templates/project-sync.md` in full and use
its discovery, rule-ownership, Harness, approval, and verification contract
within the single setup sequence below. Init owns first-time creation and the
defaults below; an already initialized project needing reconciliation should use
`speckit.delivery.sync`. Do not dispatch a second Sync approval round.

Use the packaged governance baselines when drafting missing project rules:

- `.specify/extensions/delivery/templates/init/agents.md`
- `.specify/extensions/delivery/templates/init/constitution.md`
- `.specify/extensions/docs-sync/templates/project-docs/README.md`
- `.specify/extensions/docs-sync/templates/project-docs/decisions/README.md`

These files provide reusable structure and rules, not project facts. Replace
every placeholder from verified repository evidence, remove template-only
guidance and inapplicable sections, and mark missing decisions unresolved. Do
not import another repository's product names, technologies, commands, ADR
numbers, paths, or status claims. Preserve existing project governance and
configuration. Write target governance in the project's explicit documentation
language; when the project has no convention, follow the request language while
preserving the baseline structure and clauses.

## 1. Discover the project

Inspect existing agent instructions, Constitution, contribution docs, CI, build/test/lint configuration, documentation generators, entry READMEs, documentation layout, issue tracker instructions, ADR locations, and Spec artifact policy. Read the installed Delivery, Ralph, Decision, Quality, and Docs Sync configurations, their templates, and Git tracking/ignore rules. Prefer existing project facts over distributed defaults. Verify Git is available and identify the project Git root. If the project has no repository, include Git initialization in the setup proposal. Never initialize Git inside an unrelated enclosing repository or create a commit on the user's behalf without authorization.

## 2. Prepare a single proposal

- **Agent instructions.** Preserve existing `AGENTS.md` and any authoritative
  host-specific instructions. When `AGENTS.md` is missing, draft a concise root
  entry from `.specify/extensions/delivery/templates/init/agents.md` with
   verified project entry points, quality and evidence owners, and links to the
   Constitution, documentation rules, existing agent instructions, and other
   policy owners. Keep the template's precedence, lane entry, baseline and
   delivery checklist; link detailed principles, architecture, testing, Harness,
   language and quality rules to their single owners rather than repeating them;
  delete inapplicable sections and replace every placeholder from verified
  repository evidence. Add only reviewed links to existing files. Do not invent
  module maps, commands, or status claims.
- **Constitution.** Inspect `.specify/memory/constitution.md`. Treat a missing
  file or a Core template with unresolved governance placeholders (for
  example `[PROJECT_NAME]` or `[PRINCIPLE_1_NAME]` in live text) as uninitialized.
  Read the installed Core Constitution command and template for their authoring
  and consistency requirements. When uninitialized, draft it from
  `.specify/extensions/delivery/templates/init/constitution.md` plus the Core
  contract: retain the five cross-feature principles, replace architecture,
  data, security, workflow, quality, and evidence placeholders with verified
  project rules, and leave missing facts explicitly unresolved. Do not copy
  another project's product constraints or claim ratification before the user
  approves the setup. Include the Sync Impact Report required by the installed
  Core Constitution contract and fill ratification dates only after approval.
  Keep an existing project Constitution and surface any unresolved principles
  for review.
- **Documentation rules and Docs Sync.** Inspect entry READMEs, `docs/`,
  manifests, source and configuration file types, CI, documentation generators,
  ADR locations, and
  `.specify/extensions/docs-sync/docs-sync-config.yml` with its installed
  `config-template.yml`. Read
  `.specify/extensions/docs-sync/templates/project-docs/README.md`,
  `.specify/extensions/docs-sync/templates/project-docs/decisions/README.md`,
  `.specify/extensions/docs-sync/templates/project-docs/architecture/repository-map.md`,
  `.specify/extensions/docs-sync/templates/project-docs/development/quality-gates.md`,
  `.specify/extensions/docs-sync/templates/project-docs/development/testing-policy.md`,
  `.specify/extensions/docs-sync/templates/project-docs/development/harness.md`,
`.specify/extensions/docs-sync/templates/project-docs/development/verification-map.md`,
  the language baselines under
  `.specify/extensions/docs-sync/templates/project-docs/development/`
  (`python-conventions.md`, `typescript-conventions.md`,
  `csharp-conventions.md`, `go-conventions.md`, `java-conventions.md`,
  `rust-conventions.md`),
   `.specify/extensions/docs-sync/templates/readme-contract.md`,
   the applicable English `.specify/extensions/docs-sync/templates/readme.md` or
   Chinese `.specify/extensions/docs-sync/templates/readme.zh-CN.md` form, and
   `.specify/extensions/docs-sync/templates/project-readme.md`. Preserve
  existing documentation rules, README structure, ADR paths, and explicit
  config choices. When any default documentation file is missing, draft it
  from its packaged project-docs baseline and adapt it to verified project
  facts: always `docs/README.md` and `docs/decisions/README.md` for the default
  layout; `docs/architecture/repository-map.md` when architecture facts exist;
  `docs/development/quality-gates.md` when command and CI facts exist;
  `docs/development/testing-policy.md` when actual tests/code families or a
  confirmed intended language provide evidence; `docs/development/harness.md`
  from the installed active integration; and
`docs/development/verification-map.md` when the project has at least one
verified user-facing CLI, API, browser, desktop, or other driveable entry with
an observable result and a cleanup boundary; and
  `docs/development/<language>-conventions.md` for active or confirmed
  languages. If facts are insufficient, omit the page and report the gap
  instead of leaving placeholders or fake content. For a new setup with no
  established documentation policy (the governance files are uninitialized, or
  the Docs Sync config is absent or unchanged from its stock template), propose
  the canonical layout and naming contract owned by the project-docs README:
  `docs/README.md` owns documentation rules and the index;
  `docs/decisions/README.md` owns ADR numbering, status, approval,
  supersession, and index rules; `docs/architecture/repository-map.md`,
  `docs/development/quality-gates.md`, and
  `docs/development/<language>-conventions.md` hold durable architecture,
  quality, and language rules; `docs/development/testing-policy.md` owns test
layering/selection/isolation; `docs/development/harness.md` owns host
discovery/shared entries/restoration and tool capabilities; and the optional
`docs/development/verification-map.md` owns user-facing entry-point recipes,
observable outcomes and cleanup boundaries. Evidence remains the owner of each
run's actual result.
  Preserve reachable equivalent owners in established projects. An absent test
  baseline or unverified host invocation is a recorded limitation, not invented
  code, commands or a pass. `docs/operations/` is optional and only exists
  for real operational content; the root README is the entry index. Detect
  active languages from verified manifests, source files, and CI, then include
  only their matching language convention docs. For a new project with no code
  yet, include only languages selected in the request or confirmed by the user,
  not every template. Do not create docs for absent languages, empty
  architecture/development pages, fake commands, or example ADRs. Existing
  projects keep their verified documentation paths. Link each new or existing
  documentation page from the entry README or its documentation map in the same
  proposal, following the README rules rather than appending a trailing
  section. Propose
  `.specify/extensions/docs-sync/docs-sync-config.yml` values consistent with
  that layout: `source_roots: [docs]`, `readme_docs_root: docs`,
  `readme_paths` set to verified entry READMEs, and, for the new setup,
  `package_readme: required` and `project_readme: required`; keep `enabled:
  false` and generated-projection fields unset unless a verified generator is
  configured. If no entry README exists, include a minimal README from
  `.specify/extensions/docs-sync/templates/project-readme.md` in the proposal
   using the unified content template in the actual project/request language.
   Preserve/adapt an adopted bilingual pair together; do not infer that an
   English template means English output or create pairs for unrelated packages.
   Otherwise explain why the README policy stays `auto` or `off`. Preserve explicit
  existing values such as
  `auto`, `off`, or custom paths; show any policy change for approval. Wire
  only existing or approved paths into `delivery-config.yml`
  `context_files`/`adr_directories`, `decision-config.yml`
  `adr_directories`/`context_files`, and Quality `policy_sources`/standards.
  For a new setup, use `docs/decisions` as the default ADR root across
  Delivery, Decision, and documentation.
- **Conditional documentation.** Use the shared project-sync applicability
  contract for public API/package compatibility, actual trust/data/tool
  boundaries, and operational/workspace recovery. Draft only evidence-backed
  adopted content, preserve existing owners and do not create empty compatibility,
  security, recovery or dependency-rule pages merely to fill a directory tree.
  Identify omitted pages and their reason in the same proposal.
- **Artifact policy.** Preserve the existing Delivery and Ralph policy when
  configured consistently. For a new setup with no established policy use
  `ephemeral`. If freshly installed defaults conflict with a documented project
  policy, or Delivery and Ralph disagree, present both values and their evidence
  for explicit resolution. Show any requested switch to `tracked` or
  `ephemeral` for approval. Record the selected value in both configurations.
  For `ephemeral`, explain local resume and the need to transfer the original
  inputs and runtime state when moving an active run to another worktree.
- **Task closure mode.** Read `task_closure_mode` from the packaged
  `config-template.yml` and an existing `delivery-config.yml`. For a new setup
  use the packaged default `batch`: tasks and commits track implementation,
  then final outgoing Quality, Standards, Review, and `batch-gate` record one
  formal closure after code completion. Preserve an existing explicit
  `batch` or `per-task` choice. If an existing project omits the key, retain
  legacy `per-task` behavior unless the user explicitly approves changing it.
  Batch mode supports `single` and `stacked` execution; an `integration` plan
  requires `per-task` unless its approved base is one candidate checkout
  containing every task commit. Explain this tradeoff instead of silently
  switching an active run's mode; runtime `init` freezes the choice per run.
- **Shared Git rules.** From the project root use a verified Python 3.11+ invocation
  of `.specify/extensions/delivery/scripts/delivery_git_policy.py preview
  --artifact-policy <policy>`. Review the exact change to the SD-managed block in
  root `.gitignore` and the byte-preserving Skill resource rule in
  `.gitattributes`. For apply/check, pass an exact `--feature-dir` or
  `--delivery-run` when available. In an existing repository check project-specific ADR directories
  and custom Spec paths separately with `git check-ignore --no-index`. A tracked local-only path
  or an existing rule hiding a required shared path is a setup conflict. Show
  it for resolution. Never untrack existing files or change other ignore rules
  as part of the generated block.
- **Quality Profile.** Discover candidate profiles in this order: existing
  quality policy, repository build/tool configuration, CI commands, local
  hooks, and documented developer commands. Preserve existing valid profiles.
  For each changed-code family record the applicable globs, verified commands,
  and authoritative architecture/style paths. Mechanical rules belong to
  Quality, while semantic rules name Standards Review, Simplify, or ADR as
  their owner. Leave unresolved commands unset with a reason. Keep
  `unprofiled_changed_paths: block` for new configurations unless explicitly
  changed by project policy. Use the installed
  `.specify/extensions/quality/scripts/quality_profile.py validate` helper to
  check the saved profile shape and discovery files, then use its `plan`
  operation with representative real paths to confirm that only applicable
  profiles are selected. Do not add a language profile from a filename alone.
- **Hook integration.** Discover existing pre-commit, Git hook, CI, or task-runner
  checks and record them as optional reuse candidates. Do not install, enable,
  rewrite, or require a Hook as part of Init. Keep `reuse_passing_hooks` aligned
  with the project's explicit choice; a Hook result is reusable only when
  Quality can prove the same checked bytes, command, configuration, scope and
  repository identity.
- **Engineering gate inventory.** Apply the shared project-sync gate coverage
  inventory. Show actual required checks, advisory checks, justified
  not-applicable rows and proposed new controls separately from execution state.
  Include test discovery/assertions, governance references and membership,
  applicable architecture/API/generated artifacts/security checks, and supported
  clean-checkout/host/negative-contract verification. Map each to a native
  executable or semantic owner. Reuse verified project entry points in Quality
  and CI; missing recommended controls are explicit proposals, not silently
  installed tools, generated snapshots, product baseline fixes or remote changes.
  Preserve existing required checks and approved exceptions.

In `delivery-config.yml` retain configured project choices. Wire existing or approved context paths, ADR paths, verification entry points, documentation sync settings, loop bounds, and active integration capability. Keep the ADR directory aligned with `decision-config.yml` and the documentation rules. Do not keep a stock context path that the project neither has nor plans to create.

Include the shared project-sync contract's rule-owner map, active-host entry
portability, host-instruction conflicts, and local/Quality/CI coverage matrix in
this same proposal. Default required shared host entries to tracked, not caches.
Keep a verified explicit regeneration policy when already established. Separate
existing drift repairs from opt-in new tooling, CI gates, remote settings, and
product-code fixes; those are not implied by initialization.

Also discover and record the delivery slicing/publication policy: whether the project can use native stacked pull requests, a merge queue, feature flags/kill switches, and branch protection that requires linear history. Draft `pr_slicing`, `slice_warn_files`, `slice_warn_lines`, `slice_requires_approval`, `stack_provider`, and `merge_policy` from verified project facts. Accept `pr_slicing: off|single|auto|stacked|integration`: `off` preserves one internal slice/one PR; `single` permits multiple risk-based internal review slices on the ordinary Ralph branch while keeping one eventual PR; `auto` derives the publication grouping before execution; `stacked` and `integration` request their protected topologies. Default to `pr_slicing: auto` with `slice: squash`, `final: merge-commit`, and `sync: merge`; leave a capability unset or explicitly `manual` when it cannot be verified. Do not assume GitHub stack support, flag infrastructure, or a merge queue exists.

Discover the project's existing GitHub PR template (`pull_request_template`), if any, and record its path. If none exists, ask whether to install the packaged static fallback at `.github/pull_request_template.md`; only with explicit approval and `install_pull_request_template: true` may you create it. Never overwrite an existing template. State clearly that this static template affects the GitHub UI, while `speckit.delivery.handoff` still writes the per-change body and the `--body-file` command that must be used to submit it.

Draft `method_adapters` for `design`, `diagnose`, and `review` only when the project
already has a corresponding skill/method it wants to use. Default a missing phase
to `builtin` and preserve any existing explicit provider; do not reset a configured
entry to builtin. For an explicit external provider, record origin, fixed revision,
local entrypoint/resources, SHA-256 digests, and fallback only from verified files.
Never install or fetch a skill during initialization, and never invent hashes.

## 3. Review, apply, and verify

Present the proposed content or diffs, policy choice, and remaining gaps as one
setup review. Include any required setup commit and its exact paths in that
review so the user can authorize it alongside the file changes. Show the
governance baseline used and the project-specific replacements when proposing
`AGENTS.md`, the Constitution, documentation rules, or ADR rules. Wait for the
user's actual approval before writing governance,
configurations, or shared ignore rules. Initialize Git if the approved proposal
requires it, then verify the approved Git change
using the Git policy script with `apply --artifact-policy <policy>`. If the
project already has equivalent shared rules and needs no managed block, use
`check --artifact-policy <policy>` instead. Resolve any failed Git checks before
changing the configured policy. Apply the remaining approved changes, using
the installed Core Constitution contract for its approved content.

Reread the saved Delivery, Ralph, Decision, Quality, and Docs Sync configs.
Use the shared project-sync verification sequence within this setup review.
Run the Git policy helper's `check --artifact-policy <policy>` with repeated
`--shared-path <exact existing project-relative file>` for required shared host
entries and governing documents. A required entry hidden by an ignore rule,
unverified host discovery, or a missing required execution capability must not
be reported as ready. Preserve unused optional capabilities as limitations.
Confirm the same inputs would produce no further repair; do not write timestamp
sections or renew an unchanged Constitution merely to mark setup complete.
Check the two artifact-policy values agree, the Constitution has substantive
governing principles, approved references resolve, ADR directories agree, and
applicable Quality Profiles are executable. When the default documentation
contract is adopted, verify each detected or confirmed language has its
convention document or a recorded existing owner/reason. Verify configured Docs Sync paths:
when `project_readme` is not `off`, `readme_docs_root` and each configured
`readme_paths` entry must resolve; when `package_readme` is not `off`, each
configured nonempty `package_roots` entry must resolve. Run the installed
`.specify/extensions/docs-sync/scripts/readme_structure.py` for every configured
`readme_paths` entry against the configured docs root when those README files
exist, adding `--base HEAD` when a Git baseline commit exists, and report its
literal `README_STRUCTURE` and `BLOCKERS` results. Under `required`, a missing
README or `README_STRUCTURE: blocked` is a setup blocker; under `auto`, report
it as a gap; under `off`, report not-applicable.
Verify a Git baseline exists and report pending setup paths that would block
Ralph's clean entry. Commit only the reviewed setup paths if authorized.
Run standalone `speckit.delivery.doctor` for the intended lane. Report
`PROJECT_SETUP: ready` only when Doctor passes, the selected Git rules match the
project policy, the setup paths are ready for the intended lane, and no
documentation check is blocked under `required` (gaps under `auto` are reported
without blocking, and `off` reports not-applicable). Otherwise report
`PROJECT_SETUP: blocked` with the specific remaining files, rules, commands, or
decisions.

Include `DOCUMENTATION_OWNERS` and `GATE_COVERAGE` from the shared project-sync
reporting contract in the setup result, with actual verification and deferred
unapproved controls. A documented command, installed host entry or proposed
checker is not execution evidence. Missing adopted required documentation or
unavailable existing required checks cannot be reported as ready; unadopted
optional filenames and recommended future tooling alone do not block setup.