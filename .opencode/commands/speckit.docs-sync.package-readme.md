---
description: Keep package READMEs true to their package contents for both users and maintainers
---


<!-- Extension: docs-sync -->
<!-- Config: .specify/extensions/docs-sync/ -->
# Package README

Read `$ARGUMENTS`, then
`.specify/extensions/docs-sync/templates/readme-contract.md` in full. It is the
shared editorial owner for project/package reader coverage, bilingual alignment,
scope and completion. Use its English `.specify/extensions/docs-sync/templates/readme.md` or Chinese
`.specify/extensions/docs-sync/templates/readme.zh-CN.md` form and the applicable package/project profile.
Resolve actual project/request language; do not inherit this command's English.

Run after `speckit.docs-sync.run` and before review, or directly when a package
is created or its public surface changes. Inside an already reserved Review Fix
attempt, `repair=1 attempt=<n>` refreshes only affected surfaces before that
attempt's re-review; it is not a new review round. This command owns the
package-level README contract; `speckit.docs-sync.run` still owns manifests,
generated projections, and inbound links. It edits documentation only.

## Input

`scope=outgoing-diff` (default) inspects the change against the repository base.
Explicit `scope=inventory` audits current README contracts for the selected
configured/discovered package roots and project entries; announce the exact
inventory before edits. `package=<path>` limits the package dimension to that
package and permits inspecting its current README even when its diff is empty.
Reject unknown scope values. Do not infer inventory from an empty diff or an
ambiguous "continue". `delivery_run=<id>` may be
supplied for traceability but does not create a new durable record. `lane` may be
`feature`, `bugfix`, or `lightweight`; `repair=1` marks a call made inside an
already reserved Review Fix attempt, with `attempt=<n>` identifying that reserved
round. It refreshes only affected package surfaces at that attempt and does not
add a repair round. `scope=inventory` cannot expand an already reserved repair
scope. `with_docs_sync=false` governs projection sync only; it does
not by itself suppress the package README policy (`package_readme` controls that).

Read `.specify/extensions/docs-sync/docs-sync-config.yml` when present. Honor
`package_readme: auto | required | off` (default `auto` when the key or config
is absent), `package_roots`,
`project_readme: auto | required | off` (default `auto` when the key or config
is absent), `readme_paths`,
`readme_max_lines`, `readme_sections`, and `readme_docs_root`. Evaluate package
and project policies independently: `off` skips only its own dimension, and
both `off` values stop with `not-applicable`. `required` turns applicable missing
reader content or unresolved fact/bilingual gaps into blockers; `auto` reports
them without claiming full content or language parity. Preserve existing choices.

## Detect package surfaces

Resolve the actual outgoing diff. A package is in scope when the change adds or
modifies a package root (`packages/<...>` or another configured root) or any
manifest such as `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`,
`*.csproj`, `pom.xml`, or `build.gradle*`. For each package, read the manifest,
public exports, CLI entry points, configuration keys and defaults, environment
variables, supported runtime versions, dependencies, and the real test/quality
commands.

Do not broaden ordinary diff scope to all existing packages because they have
missing/legacy READMEs. Explicit inventory or a named package uses its current
contents as evidence, not a fabricated public-surface change. In diff mode,
project entries are in scope only for their actual README-affecting outgoing
surface. If neither dimension has an applicable scope, report `not-applicable`;
optional read-only structure checks do not become a full-content audit.

A change is README-affecting when it changes purpose, install or setup, public
API/CLI/config, defaults, compatibility, dependencies, error behavior,
development/test commands, release/versioning, or ownership. An internal-only
change is not README-affecting; record why.

## Contract

Use the unified reader journey: introduction → background/problem → quick start
→ usage → compatibility/limits → development → contributing → documentation map
→ release/versioning → license. This is the new-file template, not a compulsory
rename of existing equivalent sections. Evaluators need to understand why it
exists; users/integrating developers need a working path; maintainers need
verified setup, ownership/boundaries and checks. A README is an index, but not
only an index: retain useful introduction/background, a minimal example and a
developer entry on the page.

Apply the shared contract's optional visual policy: architecture/capability
views after introduction, the shortest use flow beside quick start/usage, and
developer interactions or real screenshots only when useful and evidenced.
Prefer GitHub-native Mermaid or reuse a verified asset. Replace/remove every
template `PLACEHOLDER`, distinguish planned from implemented, and keep both
languages aligned. Missing optional pictures alone is not a gap; present
unsupported/stale visuals or misleading screenshots are. Do not generate fake
captures, install/render/publish implicitly or introduce another architecture
authority.

Use `.specify/extensions/docs-sync/templates/package-readme.md` for the package-specific profile and
`.specify/extensions/docs-sync/templates/project-readme.md` for the whole-product profile. Inspect actual
manifests, public exports/configuration, consumers, owning docs and tooling.
Keep commands, defaults, status, compatibility, errors, dependency boundaries
and license tied to those sources. Omit genuinely inapplicable details with a
reason, not missing core reader content. Do not invent APIs, origin stories,
benchmarks, platform support, owners or independent package build/test commands.
Never append text to the end of a README; the placement rules still apply.

## Chinese and English READMEs

Follow the shared contract's bilingual application. Discover actual full-entry
and redirect filenames from project conventions and `readme_paths`; preserve
the primary language. Maintain both full counterparts only when the request or
project adopts a pair, with reciprocal links to their actual filenames.
Do not create paired READMEs for unrelated packages or turn intentional redirects
into duplicate full copies.

Use the same verified fact inventory for both languages: purpose/background,
scope, capabilities, commands/code identifiers, versions, configuration/defaults,
examples/behavior, limitations, developer entry points and license. Translate
reader-facing prose and headings, not literal APIs or commands. Recheck each
file's own anchors/links; semantic parity is not literal heading equality.
Report one-sided or unavailable facts explicitly and apply the selected policy.

## Project README structure

A README is an index, not a log. `project_readme` governs project entry READMEs
listed by `readme_paths` (default `README.md`); `readme_docs_root` (default
`docs`) names the directory that owns extracted detail.

When the change touches a user-facing surface, edit the README under these rules:

- **One owner per fact.** Keep concise introduction/background, the minimal
  usable example and developer entry; link runtime/install manuals, full API
  catalogs, detailed architecture, release steps and history to their owners.
- **Describe current behavior only.** "Since X" statements belong in the
  changelog. A README edit is not a release note.
- **Three legal moves, in this order:**
  1. rewrite the section that already owns the fact;
  2. move detail to `<readme_docs_root>/<topic>.md`, or to
     `<readme_docs_root>/<area>/<topic>.md` when the topic already has sibling
     pages, and replace the README text with one index row plus a link;
  3. add one new section only when no existing section owns the fact, the table
     of contents is updated in the same edit, and the line budget still holds.
- **Never append.** A trailing paragraph, an unregistered section, or a second
  copy of an existing table is drift even when the content is correct. Moving
  content out of the README is a normal, expected edit; growing it is not.
- **Respect `readme_max_lines` and `readme_sections`.** When the budget is
  exhausted, split first. Raising the budget is a reviewed decision, not a
  convenience.

Run the deterministic guard and quote its output verbatim:

```bash
python .specify/extensions/docs-sync/scripts/readme_structure.py README.md \
  --base <repository base ref> --max-lines <readme_max_lines> \
  --docs-root <readme_docs_root>
```

`SECTIONS:` in that output is the split worklist: move the largest non-index
section out first and keep the README an index of links. The guard treats a
section titled `目录`, `Contents`, or `Table of contents` as the index; pass
`--sections` only when the project fixes its section list. `required` blocks
completion on `README_STRUCTURE: blocked`; `auto` reports the blockers without
blocking. A missing script, git base, or docs root is a reported limitation,
never a pass.

Run the guard for every in-scope full README, including both language files,
using applicable project/package paths and policy. Structural pass does not
prove reader coverage, valid examples or bilingual alignment: report those
separately. If a fixed heading list conflicts with the adopted language pair,
surface the policy conflict instead of disabling or silently translating it.

## New packages: compare before writing

For a new package/project README or an explicitly substantial restructure,
inspect two or three comparable public projects in the same
ecosystem and role, using available README sources. Record each source and what
was adopted or rejected (section order, quick-start depth, API reference style,
maintenance sections), including fixed revision/tag and exact README paths.
Borrow clear positioning, smallest user examples and separate maintainer
navigation, not huge example dumps or repeated installation sections.
Do not copy prose, badges, or marketing claims. If network
or comparable examples are unavailable, write from the actual package contents
and report the research limitation; do not fabricate references.

## Changed packages: judge drift explicitly

For each in-scope package, produce a table of changed surface, README section,
and outcome: `updated`, `unchanged-with-reason`, or `gap`. A change that touches a
README-affecting surface cannot be `unchanged-with-reason` unless the existing
text is still accurate and you cite the lines that remain correct.

## Output

```text
PACKAGE_README_VERDICT: pass | updated | blocked | not-applicable
README_STRUCTURE: pass | blocked | not-applicable
LANE / SCOPE / REPAIR: <supplied lane, package/outgoing scope, repair flag and attempt>
INPUT_IDENTITY: <actual base/head/content/config identity and method used>
PACKAGES:
- <package>: created | updated | unchanged | missing | blocked — <reason> — <README path>
README_MOVES:
- <README path#section>: replaced | split to <doc path> | added (reason) | unchanged-with-reason
READER_COVERAGE:
- <README path / evaluator|user|maintainer>: covered | gap | not-applicable — <actual section and source evidence or reason>
BILINGUAL_ALIGNMENT:
- <full/redirect paths>: aligned | gap | not-applicable | unverified — <common facts, checked differences or limitation>
VISUALS:
- <view / README section>: added | updated | reused | omitted | unverified — <question, source, inline/asset path and check/omission reason>
RESEARCH:
- <source or skipped>: <adopted/rejected or reason>
GAPS:
- <package#section or README#section>: <missing fact and owner>
```

The command is complete when every in-scope package has an explicit outcome,
every new package has either the full contract or named gaps, every reported
command, API, and default was verified against package contents, and every
project README edit either passes the structure guard or reports why it does not
apply. Applicable reader coverage and adopted language pairs must have explicit
outcomes; no structure-only pass or empty diff may imply a complete semantic
audit. Do not commit, push, or publish.