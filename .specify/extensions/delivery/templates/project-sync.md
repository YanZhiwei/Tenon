# Project Governance and Harness Reconciliation

This is the shared policy owner for `speckit.delivery.init` and
`speckit.delivery.sync`. Init creates missing foundations using its packaged
baselines and setup defaults; Sync reconciles existing project-owned content.
Doctor checks readiness read-only. Docs Sync retains authored documentation,
README, and generated-projection maintenance; Quality and Review retain their
native verdicts. Reconciliation does not replace those owners or expand approval.

## 1. Discover verified inputs

Record the project Git root, HEAD, branch, and relevant working-tree changes.
Preserve user work. Inspect the installed manifests/registries, active
integration, actual host command/Skill paths, and project configuration; never
infer installation or execution from a directory or version string alone.

For `target=sdd`, read the applicable root and scoped agent instructions,
Constitution, documentation index, architecture and language owners, ADR index,
entry READMEs, and Delivery/Ralph/Decision/Quality/Docs Sync configurations.
Verify facts against manifests, solution/workspace membership, source and test
entry points, dependency declarations, native tool configuration, and CI.
Distinguish disk files, included projects, generated caches, planned capabilities,
and actual implementation. Trace important document claims to exact sources;
do not guess project counts or copy another project's facts.

For `target=harness`, inspect the active host's actual instruction discovery and
entry format, other host-specific instructions already present, Git tracking
and effective ignore rules, Quality commands, local hooks, and CI definitions.
Check command discovery separately from command execution and direct Workflow
dispatch. If host behavior cannot be verified, report `unverified`; never assume
all hosts read `AGENTS.md` or treat a readable command file as execution proof.

Use the project's explicit artifact language or the request language as defined
by `.specify/extensions/delivery/templates/language.md`. Existing project paths
and explicit choices take precedence over defaults. Read packaged Init and Docs
Sync baselines only for missing content or a relevant comparison; placeholders
are authoring guidance, never repository facts.

## 2. Reconcile one owner per rule

Map each durable rule to one authoritative owner and its referring consumers.
Use existing verified paths; the following default layout is not a rename order:

| Owner | Owns | Other files should do |
| --- | --- | --- |
| `AGENTS.md` or verified agent entry | Reading order, scope/authorization, lane entry, links and delivery checklist | Link principles and detailed rules, not redefine them |
| `.specify/memory/constitution.md` | Cross-feature engineering principles, MUST constraints, exceptions and amendment governance | Keep commands, counts and mutable implementation maps in their owners |
| `docs/README.md` | Documentation ownership, layout, index and maintenance | Link architecture, quality, language and ADR owners |
| Existing architecture/design docs | Current boundaries, dependency direction and design rationale | Avoid a second conflicting architecture definition |
| `docs/architecture/repository-map.md` | Evidence-backed implementation inventory and owner/path map | Link existing design rationale; do not copy it |
| `docs/development/quality-gates.md` | Command index, prerequisites, check coverage, CI/hook mapping and limitations | Reference executable definitions rather than duplicate thresholds |
| `docs/development/testing-policy.md` or an existing equivalent | Test layers, discovery/selection, fixture isolation and regression acceptance | Link Constitution principles and native runner configuration |
| `docs/development/harness.md` or an existing equivalent | Actual host entry/discovery, shared files, restoration and verification capabilities | Link authorization and native runtime contracts; no second state machine |
| `docs/development/verification-map.md` or an existing equivalent | User-facing verification scenarios, entry-point coverage, observations and cleanup recipes | Link Harness, Testing Policy and Evidence; no second queue or run ledger |
| Native tool configuration and CI | Executable checks and thresholds | Quality invokes verified commands; docs describe scope and limitations |
| Language convention docs | Project-specific language/framework semantics | Reference principles and native mechanical settings |
| ADR index and records | Decision lifecycle and durable tradeoffs | Preserve existing approvals/status; do not rewrite Accepted history |
| Installed host entries | Host-specific invocation and instruction reachability | Share policy through verified references, not copied rulebooks |

Surface semantic duplication and conflicts, not just identical paragraphs.
Keep principles in the Constitution, executable thresholds in native config, and
mutable facts in their owning documents. An agent entry may include a short
action reminder with a link; it must not become another authority for the rule.
Do not delete project-specific constraints merely to shorten a file. Moving or
clarifying a Constitution clause follows the installed Core Constitution
contract, including its Sync Impact Report and justified version change;
unchanged content does not need a new version.

For every stale fact, duplicate rule, missing link, instruction conflict, or gate
mismatch, record source evidence, affected consumers, one proposed owner, and the
smallest exact repair. When paths/commands change, update approved consumers
atomically. A selected target cannot silently repair another target's owners.

### Documentation applicability

For a new setup, propose testing-policy content when tests, code families or a
confirmed intended language provide real facts; an absent test baseline is a
recorded fact, not fabricated commands or directories. Propose Harness content
from the installed active integration even when invocation is unverified; keep
installed, discovered and executed separate. Use the packaged Docs Sync
`templates/project-docs/development/testing-policy.md`, `harness.md`, and the
conditional `verification-map.md` baseline. Preserve existing equivalent owners
and custom paths rather than creating duplicate pages. When facts are insufficient,
report the gap without an empty page or unresolved live placeholders.
Preserve existing equivalent owners and custom paths rather than creating
duplicate pages. When facts are insufficient, report the gap without an empty
page or unresolved live placeholders.

Compatibility docs are conditional on an actual public API/package/schema;
security docs on actual trust/data/tool boundaries; recovery docs on real
operational or workspace-recovery needs. Architecture dependency rules stay in
their existing owner and split only when justified. Do not scaffold all optional
pages or invent automated enforcement. Missing new default filenames alone is
not a blocker for an established project with equivalent reachable owners.
An adopted required document, missing binding policy or broken required reference
still blocks. `target=sdd` reconciles testing/architecture/governance owners;
`target=harness` reconciles host/portability owners. Gate coverage spans both:
report dependent unselected repairs instead of making them implicitly.

## 3. Reconcile host portability and engineering gates

Classify host files by purpose, not by their parent directory. Shared command
entries such as OpenCode's `.opencode/commands/` are not caches.
For a new setup, propose tracking the active host's required command/Skill
entries. Keep machine caches, credentials, local state, and runtime ignored.
Never blanket-ignore `.opencode/`, `.claude/`, `.github/`, or another host root
without checking its shared contents. Existing explicit regeneration policies
may remain only when the version-pinned restoration path and clean-project
entry discovery are verified; report unavailable reproduction as `unverified`.

Check effective rules using `git ls-files` and
`git check-ignore --no-index`, including global/local excludes. For paths that
must remain shared, run the installed Git policy helper's `check` with one
`--shared-path <exact existing project-relative file>` per required host entry
and governing document. This supplements, not replaces, the selected artifact
policy and custom ADR/Spec-path checks. Never untrack files or alter unrelated
ignore rules automatically.

Preserve each host's actual discovery requirements. If `CLAUDE.md` or another
entry conflicts with project governance, propose a verified thin entry/reference
or explicit reconciliation. Do not delete it simply because `AGENTS.md` exists.
Do not hand-edit installer-owned commands or pinned third-party Skill bytes;
stale installations require the normal controlled update with configuration
preservation.

Build a local/Quality/CI coverage matrix: exact command/definition, working
directory, runtime/tool version, restore/dependency sources, selected paths,
environment/services, failure behavior, and actual execution evidence.
Distinguish configured, locally executed, remotely enforced, skipped and
unverified checks. An intentional environment difference is documented, not
blindly replaced. A successful build does not prove lint, tests, or analyzers ran.
Branch protection and required checks are remote facts: observe read-only when
available and never infer enforcement from green CI.

Missing formatter/analyzer/test/CI coverage is a policy gap, not permission to
add tooling, rewrite code, or change remote settings. Present those expansions
separately for opt-in authorization; retain accepted limitations and avoid
lowering an existing required check to manufacture readiness.

### Gate coverage inventory

Keep one report-only inventory of actual obligations and proposals, not a new
configuration schema or execution queue. Each row records rule/source owner,
affected paths, native checker or semantic reviewer, exact non-fixing command
definition when present, working directory, environment, original evidence,
and obligation `required|advisory|not-applicable|proposed`. Record execution
separately as `executed|configured|unavailable|not-configured`, with a reason.
Never interpret `proposed` as approved or `configured` as executed.

Cover these families proportionately:

- Existing formatting, lint/types, build and meaningful tests: retain all
  configured required commands; verify actual test discovery/counts and relevant
  assertions, not only exit status. Reuse the native requirement/test mapping.
- Governance/document references and verified membership: connect docs, manifests,
  actual solution/workspace membership and host entries. Structural checks cannot
  prove all semantic rule ownership; Review retains that judgment.
- Narrow architecture dependencies/cycles/public-type boundaries: use a credible
  project checker only for approved constraints and explicit exceptions; otherwise
  record semantic review or an unapproved enforcement proposal.
- Public API/schema/generated artifacts and package/lockfile compatibility:
  inspect existing sources/generators, comparison baselines and checks. Do not
  invent snapshots or regenerate files during read-only inspection.
- Secret/dependency/security analysis: distinguish active blocking policy,
  accepted historical baseline and advisory findings. Do not enable every
  analyzer or suppress an existing required finding to manufacture readiness.
- Clean-checkout/host lifecycle and negative contract tests: record fixed-source
  restoration, supported platforms/runtimes, and actual check-mode immutability,
  sync idempotence, path safety, approval/receipt rejection and resume behavior.
  Fake-consumer or installation tests do not establish real model behavior.
- User-facing acceptance paths: when a real CLI/API/browser/desktop entry exists,
  map each supported entry to one executable or manually driveable recipe with
  setup, Doctor, action, observable result, side-effect check, evidence path, and
  cleanup. A documented route or a healthy process is not execution evidence.
- Language and code-family quality coverage: for each actual changed-code family,
  verify the project-owned Quality Profile, discovery files, command strings,
  path matching and required/advisory status. Use the installed deterministic
  profile helper for selection when available; do not infer a checker from a
  filename or add a default language tool.

Use project-owned scripts, manifests or an existing task runner as executable
sources. Quality and CI should invoke the same verified checks or document an
intentional environment difference. Keep fixing commands separate from checks.
Existing Hook managers and CI jobs are optional reuse mechanisms unless the
project explicitly makes them required. Init and Doctor may discover and verify
their configuration, but they must not install or enable them implicitly.
Inspect CI triggers, path filters, supported matrix cells, skip conditions and
the stable required aggregate status when present. A skipped/missing required
check cannot become success just because another job is green; remote required
status enforcement needs actual observation. Do not add a new runtime Gate,
Quality config key, tool dependency or remote rule through this inventory.

## 4. Review, apply and verify

Before writing, present one consolidated review with exact paths/diffs,
ownership moves, policy choices, accepted/deferred gaps, and verification.
Wait for the user's actual approval. An approval applies to those unchanged
inputs only. Apply the smallest approved change, preserve unrelated work, and
rerun affected checks. Init integrates this reconciliation in its own review
and verification; it must not dispatch a second Sync approval round.

Verify:

1. Reread saved owners and configuration. Resolve references, ADR roots, artifact
   policies and applicable language owners. Check important claims against their
   recorded sources and confirm that rule ownership is unambiguous.
   Include the adopted/equivalent testing and Harness owners, gate obligations
   and deferred optional controls; do not require unadopted default filenames.
2. Check actual host entries and shared Git paths with the installed
   `.specify/extensions/delivery/scripts/delivery_git_policy.py check
   --artifact-policy <selected policy> --shared-path <exact file>` command.
   Repeat `--shared-path` for other required files. Trackable is not committed:
   report pending setup paths and clean-clone portability separately.
3. Run existing applicable Quality commands and README structure/link checks;
   record working directory, command, exit code, scope and limitations. Reuse
   current exact-input evidence under its native owner, not relabeled results.
   In check mode and Doctor, use verified non-fixing check variants only. Do not
   run auto-formatters, generators, mutating hooks or tests with external writes;
   an unavailable safe check remains `unverified`, not permission to modify files.
4. Run standalone Doctor. Report `installed`, `configured`, and `executable`
   separately. A required unavailable capability remains `unverified` and cannot
   establish whole-project readiness; unused optional capabilities remain
   explicit limitations rather than unconditional blockers.
5. Confirm idempotence: against the same inputs, reconciliation has no remaining
   actionable repair, leaves file bytes unchanged, adds no timestamp/log section,
   and does not renew approvals or versions. Missing evidence cannot be hidden
   by an `unchanged` claim. Deterministic checks prove structural behavior, not
   live-model semantic judgment.

Keep selected-target repair completion separate from whole-project readiness.
An existing required check with unavailable/failing evidence is blocking; a
proposed new check or optional page stays deferred until adopted. Never waive a
binding rule by relabeling it as advisory. In `mode=check`, a safely verifiable
actionable repair yields `drift`; an unavailable required input yields `blocked`.
In `mode=apply`, `synced` requires the approved affected obligations to be current.

Report inline unless an existing project evidence owner requests a record.
Use `DOCUMENTATION_OWNERS` to report each role's existing/equivalent/approved-new
path or gap/omission reason. Use `GATE_COVERAGE` for the inventory's rule/source,
affected paths, native owner/definition, obligation, execution state and actual
evidence or limitation. These are native report sections, not new config keys,
runtime receipts or independently persisted state.
Installation/bootstrap/sync maintenance does not create a Feature, delivery run,
runtime ticket, task queue, or parallel evidence ledger. Do not commit, push,
publish, install/upgrade, modify remote settings, or repair product source without
separate authorization.

## 5. Lifecycle triggers

Init uses this contract before its setup verdict. Run explicit Sync after a
controlled upgrade or when governance, manifests, CI/native tools, host
configuration, or implementation boundaries materially change. In normal
delivery, use it only for evidenced relevant drift before the owning review;
ordinary document updates stay with Docs Sync. Do not add a fixed Sync/model
slot to every task or reset an active run's approvals, closure mode, or attempts.
