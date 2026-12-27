# Project Governance and Harness Reconciliation

This is the shared policy owner for `speckit.delivery.init` and
`speckit.delivery.sync`. Init creates missing foundations using its packaged
baselines and setup defaults; Sync reconciles existing project-owned content.
Delivery provides the governance templates and checks host entry points, shared
Git rules, and project-owned verification. Projects can also use Docs Sync for
README checks and generated projections, and Quality for profile-based checks.
The project's declared requirements determine which checks apply.

## 1. Discover verified inputs

Record the project Git root, HEAD, branch, and relevant working-tree changes.
Preserve user work. Inspect the installed manifests/registries, active
integration, actual host command/Skill paths, and project configuration; never
infer installation or execution from a directory or version string alone.

For `target=sdd`, read the applicable root and scoped agent instructions,
Constitution, documentation index, architecture and language owners, ADR index,
entry READMEs, and existing Delivery, Ralph, and Decision configuration. Inspect
any Quality and Docs Sync configuration or project references as evidence of use,
including configuration retained after an extension is removed. Verify facts
against manifests, solution/workspace membership, source and test entry points,
dependency declarations, native tool configuration, and CI.
Distinguish disk files, included projects, generated caches, planned capabilities,
and actual implementation. Trace important document claims to exact sources;
do not guess project counts or copy another project's facts.

For `target=harness`, inspect the active host's actual instruction discovery and
entry format, other host-specific instructions already present, Git tracking
and effective ignore rules, project check commands, local hooks, and CI definitions.
Check command discovery separately from command execution and direct Workflow
dispatch. If host behavior cannot be verified, report `unverified`; never assume
all hosts read `AGENTS.md` or treat a readable command file as execution proof.

Use the project's explicit artifact language or the request language as defined
by `.specify/extensions/delivery/templates/language.md`. Existing project paths
and explicit choices take precedence over defaults. Read Delivery's packaged
baselines only for missing content or a relevant comparison. Fill placeholders
from verified project facts.

### Optional project integrations

Identify adoption separately from installation. Evidence of adoption includes the
user's explicit setup choice, project governance or CI that invokes the capability,
or project configuration that selects it (for example an active Quality Profile,
a required Docs Sync README policy, or an enabled documentation projection).
An unmodified installer default alone does not establish adoption. Consult the
installed registry and actual helper files to verify availability.

- When Quality or Docs Sync is installed and adopted for the selected scope, use
  its existing policy, configuration, and verifier. Propose configuration changes
  only when needed for the approved work. Use the saved values as the baseline.
- When an extension is unadopted, continue with the project's native checks and
  governance templates. Leave the extension configuration and checks outside the
  proposal. Its absence does not block setup or Sync.
- When an adopted check is unavailable, record the exact check, policy source,
  missing capability, and recovery. Preserve its required or advisory status.
  A required check that cannot be verified blocks readiness in its applicable
  scope; an advisory check remains a reported gap. Follow the selected target
  boundary for cross-target findings.

## 2. Reconcile one owner per rule

Map each durable rule to one authoritative owner and its referring consumers.
Use existing verified paths; the following default layout is not a rename order:

| Owner | Owns | Other files should do |
| --- | --- | --- |
| `AGENTS.md` or verified agent entry | Reading order, scope and authorization, native command entry, links and delivery checklist | Link principles and detailed rules, not redefine them |
| `.specify/memory/constitution.md` | Cross-feature engineering principles, MUST constraints, exceptions and amendment governance | Keep commands, counts and mutable implementation maps in their owners |
| `docs/README.md` | Documentation ownership, layout, index and maintenance | Link architecture, quality, language and ADR owners |
| Existing architecture/design docs | Current boundaries, dependency direction and design rationale | Avoid a second conflicting architecture definition |
| `docs/architecture/repository-map.md` | Evidence-backed implementation inventory and owner/path map | Link existing design rationale; do not copy it |
| Architecture boundaries or equivalent | Active module, dependency, contract and data constraints | Cite accepted ADRs and native verification; link from applicable Feature Plan rows |
| Code governance or equivalent | Cross-language design, maintenance, refactoring and review rules | Link to it from Agent instructions and adopted Quality `policy_sources` |
| Technical debt policy or equivalent | Adopted historical issue comparison, exceptions and exit criteria | Link the native baseline and issue tracker; keep issue state in its existing owner |
| `docs/development/quality-gates.md` | Command index, prerequisites, check coverage, CI/hook mapping and limitations | Reference executable definitions rather than duplicate thresholds |
| `docs/development/testing-policy.md` or an existing equivalent | Test layers, discovery/selection, fixture isolation and regression acceptance | Link Constitution principles and native runner configuration |
| `docs/development/harness.md` or an existing equivalent | Actual host entry/discovery, shared files, restoration and verification capabilities | Link authorization and native runtime contracts; no second state machine |
| `docs/development/verification-map.md` or an existing equivalent | User-facing verification scenarios, entry-point coverage, observations and cleanup recipes | Link Harness and Testing Policy; no second queue or run ledger |
| Native tool configuration and CI | Executable checks and thresholds | Docs describe scope and limitations; adopted Quality Profiles invoke the same verified commands |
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

### Governance template structure

Use the packaged templates as the structure contract for newly created or
explicitly adopted governance owners. Run the following read-only helper from
the project root with the verified Python interpreter:

```text
python .specify/extensions/delivery/scripts/governance_template.py list
python .specify/extensions/delivery/scripts/governance_template.py check <template-id> <owner-path>
python .specify/extensions/delivery/scripts/governance_template.py render <template-id> <facts.json>
python .specify/extensions/delivery/scripts/governance_template.py merge <template-id> <owner-path> <previous-defaults.md> <new-defaults.md>
```

`list` reports each template's source, default owner path, revision and required
sections and slots. Use the actual discovered owner path, including approved custom
paths. Scope checks to applicable owners under the selected target: SDD covers
the Agent entry, Constitution, documentation and ADR indices, architecture,
testing and language owners; Harness covers the Harness and verification map.
Native check coverage may touch both. Report an out-of-target dependency and
leave its owner unchanged.

- **New owner.** Start from the applicable template. Keep the
  `<!-- sd-governance: <template-id>@<revision> -->` immediately above its H1
  and each `<!-- sd-section: <section-id> -->` immediately above its heading.
  Keep tagged headings' meaning, order, levels and parents, and the template's
  tables and required fields. Translate reader-facing headings and column
  labels into the chosen project language. Render from the shipped defaults
  using a JSON object of advertised slot names mapped to complete Markdown
  values from verified project facts. Match the slot's surrounding syntax
  (for example, a plain path inside a code span or one cell in a table).
  `render` returns the draft as `content`
  without changing the project. Preserve the default prose and rule strength
  outside the slots. Translate prose faithfully when required and adapt only
  documented conditional content or verified project references. Show any
  conflict between a default clause and existing policy in the review.
  A generic assertion such as "Verified from ... repository evidence: SLOT"
  is still an unfilled fact. Supply the actual repository fact, path, command
  or an explicit absence and reason. Select one real obligation and execution
  state for each gate-coverage row rather than retaining the template's options.
  Replace template-only examples and authoring instructions. Keep a required
  section even when a capability is absent; record the reason and any next
  decision. Untagged sections may hold additional project details or repeatable
  scenario recipes. Applicability still controls whether a page is created.
- **Existing owner.** `legacy` means the owner has no template markers. Keep an
  equivalent legacy owner valid. When the project adopts the template, map its
  existing content to the tagged sections. Reuse suitable headings and add
  only missing material. Keep custom content, ADR history, paths, links and
  anchors; if a heading must change, include affected references in the same
  review. Record any unresolved mapping instead of guessing the owning section
  or replacing a legacy file wholesale.
- **Adopted owner.** `update` identifies an older template revision. Compare
  the current file with the installed baseline and propose only the missing or
  changed requirements. When the exact previous rendered defaults are available,
  use `merge` with the previous defaults, current owner, and new defaults
  filled with equivalent project facts. Use the approved project language for
  both default inputs. Preview overlapping edits as conflicts and resolve them
  in the existing review. Verify reported input digests before carrying an
  approved clean merge into the project. An unverified previous copy cannot
  serve as the merge base. Use the original render or the adoption revision
  in Git when it preserves those exact defaults. Use a reviewed section-level patch when the exact
  rendered base is unavailable. For a retired section, retain relevant project-owned
  text and remove or remap its marker in the approved patch. Keep local text,
  custom headings and rules that are unaffected. Show any move or policy
  change explicitly in the diff. Advance the marker only in the approved,
  verified patch. Treat `newer` as an installed-version mismatch; preserve the
  document and use a compatible installation before reconciling it. Report
  `blocked` structure findings by exact owner and section. If the recorded
  owner in the Git baseline was adopted, use `--require-managed` while checking
  its current file, including when all markers have been removed. Report a
  missing adopted owner or unapproved move as drift.

Before reviewing a creation, adoption or repair, run `check` on the draft with
`--require-managed` using a scratch file outside the project. After approval,
repeat against the saved owner. Require `pass` for newly created, adopted or
reconciled marked owners. A `legacy` result accepts a layout, while the semantic
ownership and reference checks still apply. A structural pass checks markers,
order, nesting, nonempty sections, table shape and visible template slots.
Confirm headings and columns retain their intended meaning and claims, links,
ratification and commands satisfy the owning contracts. Reformatting or a
template marker revision alone does not change the Constitution's policy version
or ratification date. Apply the installed Core amendment contract when policy
changes.

When maintaining a packaged template, keep section IDs stable and bump its
document marker revision for changed required sections, tables or normative
requirements. Keep cosmetic and example-only edits at the same revision.

### Documentation applicability

For a new setup, propose testing-policy content when tests, code families or a
confirmed intended language provide real facts; an absent test baseline is a
recorded fact, not fabricated commands or directories. Propose Harness content
from the installed active integration even when invocation is unverified; keep
installed, discovered and executed separate. Use Delivery's packaged
`templates/project-docs/development/testing-policy.md`, `harness.md`, and the
conditional `verification-map.md` baseline. Preserve existing equivalent owners
and custom paths rather than creating duplicate pages. When facts are insufficient,
report the gap without an empty page or unresolved live placeholders.

Compatibility docs are conditional on an actual public API/package/schema;
security docs on actual trust/data/tool boundaries; recovery docs on real
operational or workspace-recovery needs. Use the packaged architecture boundaries
baseline for verified module or dependency constraints when no equivalent owner
exists, code governance for maintained source, and technical debt when actual
debt or an adopted baseline policy exists. Reuse native implementations and
issue tracking; make no new check mandatory through document creation.
Architecture dependency rules stay in their existing owner and split only when
justified. Do not scaffold all optional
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

When the project explicitly adopts Delivery's host hooks, read the installed
`.specify/extensions/delivery/harness/README.md` for the active host. Include
only the approved project-local hook entries in the existing setup or Sync
proposal and preserve unrelated settings. Verify the actual context and
pre-tool events in a disposable worktree. Record an unverified or unavailable
event separately from a packaged or configured adapter.

Map local and CI checks, including adopted extension checks, by exact command or definition, working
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
  setup, readiness check, action, observable result, side-effect check,
  evidence path, and cleanup. A documented route or a healthy process is not
  execution evidence.
- Language and code-family quality coverage: verify actual check commands,
  scope, configuration and required/advisory status per applicable code family.
  When the project uses Quality Profiles, verify selection through its installed
  helper using representative real paths. Do not infer a checker from a filename.

Use project-owned scripts, manifests or an existing task runner as executable
sources. Local checks and CI should invoke the same verified commands or document
an intentional environment difference. Keep fixing commands separate from checks.
Discover and verify existing hook and CI configuration. Preserve required hooks
and checks, and leave installation or enablement to explicitly approved setup.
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
   policies and applicable language owners. Verify the selected policy for
   `specs/`, `.specify/bugs/`, and any custom working directories. Keep ADRs and
   other durable owners trackable. Existing tracked reports that conflict with
   `ephemeral` require a separate migration; do not untrack or delete them.
   Check important claims against their recorded sources and confirm that rule
   ownership is unambiguous.
   Include the adopted/equivalent testing and Harness owners, gate obligations
   and deferred optional controls; do not require unadopted default filenames.
   Run the governance template check for the applicable owners as defined above.
2. Check actual host entries and shared Git paths with the installed
   `.specify/extensions/delivery/scripts/delivery_git_policy.py check
   --artifact-policy <selected policy> --shared-path <exact file>` command.
   Repeat `--shared-path` for other required files. Trackable is not committed:
   report pending setup paths and clean-clone portability separately.
3. Run applicable project-owned checks, including configured documentation and
   link checks. Record working directory, command, exit code, scope and
   limitations. Reuse evidence only for the same checked inputs. Use verified
   non-fixing checks in check mode. Record an unavailable safe check as
   `unavailable` or `unverified` with its reason.
   - For adopted Quality Profiles, run the installed
     `.specify/extensions/quality/scripts/quality_profile.py validate` and
     `plan --file <representative-path>` with the project's configuration.
     Check that selected profiles match the actual paths and sources. A profile
     plan is configuration evidence; actual commands establish execution.
   - For adopted Docs Sync policies, check the applicable configured paths
     and treat `off`, `auto`, and `required` independently for project and
     package READMEs. Use the installed
     `.specify/extensions/docs-sync/scripts/readme_structure.py` on the
     applicable project README paths with configured `--docs-root`,
     `--max-lines`, and `--sections`, and pass `--base HEAD` when a Git baseline
     exists. Report `README_STRUCTURE` and `BLOCKERS`. Use configured read-only
     verification for applicable package and projection checks. README refresh
     and projection generation stay with their Docs Sync owners and require
     approval of the affected paths. `required` failures or unavailable required
     checks block their scope; `auto` reports gaps and `off` is not applicable.
4. Summarize `installed`, `configured`, and `executable` separately from those
   findings. An unavailable required capability cannot establish whole-project
   readiness.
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
evidence or limitation. These are native report sections, not new config keys or
independently persisted state.
Installation/bootstrap/sync maintenance does not create a Feature, task queue,
or parallel evidence ledger. Do not commit, push,
publish, install/upgrade, modify remote settings, or repair product source without
separate authorization.

## 5. Lifecycle triggers

Init uses this contract before its setup verdict. Run explicit Sync after a
controlled upgrade or when governance, manifests, CI/native tools, host
configuration, or implementation boundaries materially change. In normal
delivery, use it only for evidenced relevant drift before the owning review;
ordinary document updates use the project's documentation process, including
Docs Sync where adopted. Sync stays a maintenance operation outside task execution.
