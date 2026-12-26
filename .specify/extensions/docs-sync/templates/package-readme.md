# Package README Profile

Use the [unified content contract](readme-contract.md) and its
[English](readme.md) or [Chinese](readme.zh-CN.md) template. This file preserves
the package-template entry point; it is not a second full README skeleton.

Apply the unified reader journey to the selected package:

- Derive identity, purpose/background, install/setup, public API/CLI/configuration,
  defaults and compatibility from its actual manifest, exports and consumers.
- Keep package ownership, dependency direction, errors/limits and non-goals
  specific to this package; do not copy the whole repository handbook.
- Distinguish users/integrating developers from maintainers. For a workspace-owned
  build/test/publish flow, reference its real entry and working directory rather
  than inventing independent package commands.
- Use actual package-relative links and adopted language-pair filenames. Do not
  create bilingual files for unrelated packages.
- Preserve useful existing examples and section names; map roles and report
  genuine gaps under the shared contract rather than rewriting only for form.

The command still owns scope, approval boundaries, structure verification and
the `PACKAGE_README_VERDICT`; this profile grants no install/publication rights.
