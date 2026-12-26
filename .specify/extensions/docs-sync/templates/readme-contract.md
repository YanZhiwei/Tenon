# Unified README Content Contract

This is Docs Sync's single editorial owner for project and package READMEs.
`readme.md` and `readme.zh-CN.md` are the English and Chinese forms of one
template. `project-readme.md` and `package-readme.md` are scope profiles, not
separate rulebooks. The package README command owns application and verdicts;
projection sync retains manifests, generators and inbound-link maintenance.

## 1. Reader journey and evidence

Use this default sequence for a new or explicitly restructured README. Existing
section names and approved layouts remain valid when the same content is
reachable; map roles to their actual sections instead of imposing ten headings.

| Role | English heading | 中文标题 | Required content and source |
| --- | --- | --- | --- |
| introduction | Introduction | 项目介绍 | What it is, who it serves, core approach and scope; actual implementation/public surface |
| background | Background and problem | 背景与问题 | Current user context, concrete pain, how this project addresses it, and non-goals; verified use cases/design docs, not invented origin stories |
| quick-start | Quick start | 快速开始 | Actual prerequisites, installation/setup, smallest working example and observable result; manifest, public entry and verified usage |
| usage | Usage | 使用指南 | Real scenarios, essential API/CLI/configuration and defaults, next documentation links; current exports/commands/configuration |
| compatibility | Compatibility and limits | 兼容性与限制 | Stability, supported runtimes/platforms, dependencies, relevant errors/limits and migration links; actual manifests/contracts |
| development | Development | 开发指南 | Maintainer setup/build/test/non-fixing quality entry points, working directory, layout, ownership/dependency boundaries and verification limits; actual tooling/CI/owning docs |
| contributing | Contributing | 参与贡献 | Actual change/review route, issue/security reporting and ownership; existing contribution/security policy |
| documentation | Documentation map | 文档地图 | Reachable durable guides and their unique owners; real files/URLs |
| release | Release and versioning | 发布与版本 | Current versioning/publication contract and changelog/migration links; actual release configuration, not a release diary |
| license | License | 许可证 | Actual license and source; do not assume MIT or a package-wide license |

Serve three reader perspectives: an evaluator deciding whether it fits, a user
or integrating developer trying to use it, and a maintainer changing it.
Application developers belong in Usage; contributor/build instructions belong
in Development. A statement that the README is only an index must not remove its
introduction, background/problem explanation, smallest example or developer entry.
Keep these concise but useful on the page; link detailed manuals, API catalogs,
architecture, quality policy and history to their existing owners.

Background explains the present problem and design rationale, not release
chronology. Do not invent founder stories, user counts, benchmark improvements,
production readiness or unsupported capabilities. Separate implemented, planned,
locally verified and remotely verified facts. A relevant missing fact is a named
gap, not filler. Omit genuinely inapplicable details with a reason; do not omit a
core reader perspective merely because headings or files already exist.

### Optional visuals

Add a visual only when it answers a concrete reader question better than prose.
Keep simple packages text-only when a diagram adds no information; the optional
slots are not required sections, a default image quota or a new workflow step.

- Overall architecture/capabilities belongs after Introduction: show real
  responsibilities, public entries and verified dependency boundaries.
- The shortest use flow belongs beside Quick start/Usage: show actual input,
  entry and observable result without replacing the runnable example.
- Developer dependency/sequence views belong in Development only when they
  clarify real calls, ordering, ownership or extension points.
- Screenshots belong in Usage only for an actual interface. Capture a real run,
  redact sensitive data and use descriptive alt text, a caption and a verified
  relative asset path; never substitute a generated mockup for execution proof.

Prefer inline GitHub-native Mermaid for small graphs; SVG or another static
asset is optional for a complex view or a verified screenshot. Reuse an existing
authoritative diagram when it answers the question. If rendering is requested,
invoke the project's deliberately selected native Diagram/renderer owner; do
not reimplement rendering, install dependencies, require the Diagram extension
for ordinary Markdown, or add a fixed hook/model step.

The template's Mermaid blocks are clearly labeled skeletons, not implementation
evidence. Replace or remove every `PLACEHOLDER` before using a block in an actual
README. Derive each node, edge and message from code/contracts and durable owning
docs; do not infer runtime topology from package or filename names. Label planned
views explicitly rather than presenting them as implemented. Keep one
authoritative architecture definition and a concise caption/question plus source
reference; a diagram neither grants approval nor replaces tests or review.

Keep Chinese/English graph topology, node IDs, technical identifiers and source
facts aligned; translate only reader labels/captions. Shared neutral assets may
be reused, and localized assets derive from the same graph/source. Verify links,
asset license/provenance and Git sharing/restoration policy. Existing file
presence alone does not prove a screenshot is real or a diagram is accurate.
Refresh affected visuals with the same scoped code/doc change; do not overwrite
unrelated images, expose secrets or publish/upload assets without authorization.

## 2. Scope and safe maintenance

Default `scope=outgoing-diff` covers only actual README-affecting changes.
An explicit `package=<path>` selects that package's current README contract;
explicit `scope=inventory` audits the selected configured roots, or discovered
package roots and project entry READMEs. State the exact inventory before edits.
An empty diff, a successful structure check, or an ambiguous "continue" does not
authorize rewriting every existing package or expanding to unrelated docs.
Inventory findings do not authorize product changes, installs or publication.

Preserve existing useful examples, custom paths and project policy. Rewrite the
section that owns a changed fact first; split excessive detail into its owning
docs and retain a concise explanation/example plus navigation. Add a section only
when no existing section owns the content, its index is updated and the configured
budget permits it. Never append a trailing changelog or generic compliance block.
Do not silently raise line budgets, change fixed section policy, or copy a large
external README wholesale. No content change means no rewrite.

For project READMEs, present the whole product and navigation to real packages.
For package READMEs, keep package-specific purpose, manifest/public surface,
dependency/ownership boundaries and its real development context. Do not repeat
the entire repository handbook or fabricate a separate package test/publish
command when the workspace owns it.

## 3. Bilingual application

Resolve the project's explicit language convention and the user's actual request
before writing. Use Delivery's installed language contract when available;
standalone Docs Sync uses the same project-convention/request fallback. Template
language never overrides the project's output language.

When the request or project declares a Chinese/English pair, maintain both full
READMEs in the same scoped edit. Discover actual filenames, for example
`README.md` and `README.en.md`, without assuming the primary file's language.
Create a missing counterpart only when that pair is requested/adopted; do not
create English files for every unrelated package. Preserve intentional redirect
pages and validate their destination instead of converting them into full copies.
Add reciprocal language navigation using the actual sibling filenames.

Use one verified fact inventory for both languages: purpose/background,
capabilities/non-goals, prerequisite versions, install commands, public identifiers,
configuration keys/defaults, examples and expected behavior, errors/limits,
developer commands, stability and license must agree. Translate reader-facing
explanations and headings; keep literal commands, code identifiers, paths and
machine values unchanged. Examples may be localized only when their behavior is
equivalent and checked. Meaning is aligned by role, not literal heading equality.
Check links and table-of-contents anchors independently in each file.

A translated heading or a link to the other language is not proof of parity.
Report missing facts, one-sided claims and unverified example behavior. Preserve
applicable fixed-section policy; if its single heading list conflicts with the
adopted pair, surface the conflict for approval instead of disabling the guard.

## 4. Research and completion

For a new package/project README or an explicit substantial restructure, inspect
two or three comparable mature READMEs in the same role/ecosystem when available.
Record repository, fixed revision/tag, exact file, adopted structure and rejected
guidance. Prefer clear positioning, a small runnable path and separate user and
maintainer navigation. Do not copy badges, marketing claims, platform assumptions,
long examples or redundant installation sections. Missing network/references are
honest research limitations; local package facts remain authoritative.

Run `readme_structure.py` on every in-scope full README, using its applicable
line/section/docs policy and a real Git base when available. Structural pass
proves headings, links, index and placement checks only; it does not establish
content completeness, valid API examples or bilingual equivalence.

In the command's native report include:

- `READER_COVERAGE`: each evaluator/user/maintainer role and its actual section,
  source evidence, `covered|gap|not-applicable` plus reason.
- `BILINGUAL_ALIGNMENT`: `aligned|gap|not-applicable|unverified`, exact full/redirect
  paths, common fact sources and checked differences.
- `VISUALS`: `added|updated|reused|omitted|unverified`, actual view/placement,
  question, source evidence, inline/asset path and validation or omission reason.
- Existing structure, research, scope, changed-surface and verification results.

Optional absence alone is not a blocker. A present unsupported/stale visual,
unresolved template placeholder or misleading screenshot must be repaired,
removed within scope, or reported as a gap under the applicable README policy;
do not silently discard user-owned assets to make a check pass.

Under `required`, applicable missing reader content or unresolved bilingual fact
gaps block completion. `auto` reports them without pretending they passed; `off`
applies only to its own project/package dimension. No applicable scope returns
`not-applicable`, not a claimed full-content audit. Documentation-only changes
do not require unrelated product builds/tests; execute examples only when safe
and authorized, and distinguish source inspection from actual execution.
