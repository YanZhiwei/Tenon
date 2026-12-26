# Documentation Projection Sync

Keeps project and package READMEs useful and true to their actual contents, with
optional authored-source/projection synchronization. README policies are
independent of the generator being enabled; generated projections remain outputs,
never manually maintained sources.

## Commands

- `speckit.docs-sync.run`: update authored sources, the publication manifest,
  inbound links, and generated projections.
- `speckit.docs-sync.package-readme`: create or refresh a package README from the
  package's real manifest, exports, CLI, configuration, dependencies, and test
   commands, and align adopted Chinese/English entries.

## Package README contract

The README node runs after projection sync and before review. One
[content contract](templates/readme-contract.md) serves evaluators deciding if
it fits, users/integrating developers trying to use it, and maintainers changing
it. Its default reader journey is introduction, background/problem, quick start,
usage, compatibility/limits, development, contributing, documentation map,
release/versioning and license. Keep useful context and a minimal example on the
page; move complete manuals and history to their owners.

The unified template is available in [English](templates/readme.md) and
[Chinese](templates/readme.zh-CN.md). [Package](templates/package-readme.md) and
[project](templates/project-readme.md) profiles adapt scope, not duplicate policy.
Existing equivalent headings and useful examples remain valid. Maintain actual
adopted language pairs together, using common source facts and reciprocal links;
preserve intentional redirects and do not create pairs for unrelated packages.

Optional visuals live inside those same reader sections: overall architecture
after Introduction, a minimal use flow by Quick start, developer interactions
in Development, and real screenshots in Usage. GitHub-native Mermaid is the
default small-graph format; an existing/static asset or deliberate native
renderer may be used when appropriate. The template blocks are labeled skeletons,
never implementation evidence. Replace/remove placeholders, verify source facts
and bilingual topology, and report `VISUALS` with evidence or an omission reason.
Simple packages need no pictures; fake screenshots, stale diagrams and implicit
renderer installation are not allowed.

For a new package, the command compares two or three comparable public projects
and records what it adopted or rejected. For a changed package, it judges each
changed surface and reports `updated`, `unchanged-with-reason`, or `gap`; it never
invents commands, defaults, or APIs. The packaged
[package profile](templates/package-readme.md) applies the shared structure, and `package_readme`
in `docs-sync-config.yml` controls whether gaps block (`required`) or are only
reported (`auto`).

Default `scope=outgoing-diff` does not become a repository-wide rewrite when the
diff is empty. Use an explicit `package=<path>` for one existing package, or
`scope=inventory` for the announced configured/discovered inventory. Package and
project `auto|required|off` policies operate independently. No applicable scope
is `not-applicable`, not proof that every README meets the content contract.

## README structure contract

A README is an index with useful reader context, not a log. `project_readme` in `docs-sync-config.yml`
(default `auto` when the key or config is absent) extends the same contract to project entry READMEs listed by
`readme_paths`, with `readme_max_lines`, `readme_sections`, and
`readme_docs_root` bounding how much lives in the entry point.

The contract allows exactly three moves, in order: rewrite the section that owns
the fact; move detail to `<readme_docs_root>/<topic>.md` and keep one index row
plus a link; or add a section that is registered in the table of contents in the
same edit. Appending a trailing paragraph, adding an unregistered section, or
duplicating an existing table is drift even when the content is correct.

[`scripts/readme_structure.py`](scripts/readme_structure.py) is the
deterministic guard. It fails on duplicate headings, a stale or broken table of
contents, release-anchored prose, a broken local link, an exceeded line budget,
a new document the index never links, and a section appended at the end of the
file. Its `SECTIONS:` output is the split worklist. The packaged
[project profile](templates/project-readme.md) preserves real product navigation
and documentation owners. `READER_COVERAGE` and `BILINGUAL_ALIGNMENT` report
content and language results separately: structural pass alone proves neither
complete reader coverage nor valid API examples or bilingual equivalence.

## Project governance templates and documentation ownership

Delivery, not Docs Sync, packages the project governance baselines. The
documentation layout, README, maintenance, and decision-link rules live in
[`../delivery/templates/project-docs/README.md`](../delivery/templates/project-docs/README.md),
and ADR numbering, status, approval, supersession, and index rules live in
[`../delivery/templates/project-docs/decisions/README.md`](../delivery/templates/project-docs/decisions/README.md).
`speckit.delivery.init` and `speckit.delivery.sync` use these templates and the
shared Delivery
[governance template contract](../delivery/templates/project-sync.md#governance-template-structure)
without requiring Docs Sync to be installed. Docs Sync owns the README reader
contract and its English/Chinese templates, the optional project and package
README profiles, the deterministic `scripts/readme_structure.py` structure
guard, authored-source synchronization, and generated projections. Integration
with Docs Sync happens only when it is installed and explicitly adopted;
`speckit.delivery.init` then follows the separate
[`project-readme.md`](templates/project-readme.md) profile for the project
README.

The canonical new-project layout is `docs/README.md` for the documentation rules
and index; `docs/architecture/repository-map.md` for verified structure and
boundaries; `docs/development/quality-gates.md` and
`docs/development/<language>-conventions.md` for quality and language rules;
`docs/decisions/README.md` plus `NNNN-<slug>.md` for ADRs; and optional
`docs/operations/` only for real operational content. Packaged language
baselines cover Python (`python-conventions.md`), TypeScript/JavaScript
(`typescript-conventions.md`), C#/.NET (`csharp-conventions.md`), Go
(`go-conventions.md`), Java (`java-conventions.md`), and Rust
(`rust-conventions.md`). `speckit.delivery.init` includes only languages detected
from verified project facts or explicitly confirmed by the user.

For maintained products, the [architecture boundaries](../delivery/templates/project-docs/architecture/boundaries.md)
template indexes binding rules, their ADR sources and verification. The
[code governance](../delivery/templates/project-docs/development/code-governance.md)
template provides defaults for cross-language design, refactoring and review.
[Technical debt](../delivery/templates/project-docs/development/technical-debt.md)
records the project's adopted historical comparison and exit policy. These
templates reuse equivalent owners, checks and work tracking already in the
project.

The [testing-policy baseline](../delivery/templates/project-docs/development/testing-policy.md)
owns test layers, discovery/selection, isolation and acceptance; the
[Harness baseline](../delivery/templates/project-docs/development/harness.md)
owns actual host entries, instruction reachability, shared files, restoration
and verification capabilities. When a project has user-facing paths that need
a repeatable walkthrough, the optional
[verification map](../delivery/templates/project-docs/development/verification-map.md)
owns those scenario recipes and entry-point coverage; it does not replace
Harness, Testing Policy, or Quality. Init adapts these documents only from real
facts, including an explicitly absent test baseline or unverified invocation,
and preserves equivalent existing owners. The quality-gates baseline indexes
adopted versus proposed checks without introducing a second executable policy.
Compatibility, security and recovery pages are conditional; no empty or
unverified capability pages are required.

When Docs Sync is installed and explicitly adopted during setup, new projects
initialized by `speckit.delivery.init` keep its stock `package_readme: auto`
and `project_readme: auto` settings unless the project's approved policy
differs; blocking README checks require an explicit `required` choice. Existing
projects preserve their explicit configuration.
