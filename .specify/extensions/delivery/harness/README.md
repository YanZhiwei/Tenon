# Host Harness hooks

Adopt these project-local hooks when a coding agent needs to resume from the
actual worktree after a long task, a session restart, or context compaction.
Delivery installation ships the adapters without enabling them. The same
read-only helper supplies context and checks supported calls for all three hosts.
The project's native commands, evidence, host permissions, Git hooks, and CI
continue to own execution and integration.

## Upgrade and adoption

Updating the Bundle or Delivery extension replaces the packaged helper and
adapters under `.specify/extensions/delivery/harness/` and preserves existing
project settings. It does not add or merge hook entries into `.opencode/`,
`.claude/`, or `.codex/` automatically. Adopt the hook entries once per project
and host; reuse the same entries after later upgrades. Init or
`speckit.delivery.sync` can include them in an approved project proposal.

## Set up an active host

From an initialized Git worktree with Delivery installed, provision the helper's
Python 3.11+ environment with `uv`. This call only reads local project context.

```sh
# In PowerShell, replace printf '%s\n' with Write-Output.
printf '%s\n' '{"hook_event_name":"SessionStart"}' | uv run --quiet --script .specify/extensions/delivery/scripts/delivery_harness.py
```

The adapters use `--offline` after this step. Repeat provisioning in each host
environment that uses a separate uv cache. Use the same `uv` and project checkout
in the host process. Review the exact project entries before enabling them.

| Host | Project entry | Events |
| --- | --- | --- |
| OpenCode V2 | Copy [`opencode/index.js`](opencode/index.js) to `.opencode/plugins/sd-harness/index.js`. The plugin uses the session location on every call. | `context` and `execute.before` |
| Claude Code | Merge the groups in [`claude-settings.json`](claude-settings.json) into `.claude/settings.json`. Use a version supporting command hooks with `args`. | `SessionStart` including `compact`, and `PreToolUse` |
| Codex | Merge the groups in [`codex-hooks.json`](codex-hooks.json) into `.codex/hooks.json`. Review and trust the hook using `/hooks` when prompted. The launcher uses the current Git root in the host shell. | `SessionStart` including `compact`, and `PreToolUse` |

Preserve existing groups and permissions. Reuse identical entries on upgrade.
Keep the project entry only in worktrees where the packaged helper is available.
If removing the integration, remove only the added groups or OpenCode plugin.
Host trust, available events, and actually executed checks should be recorded in
the project's Harness owner through the usual Init or Sync review.

## Behavior at the action boundary

- Context is rebuilt from the current Git root, branch, HEAD, working changes,
  project entry points, and an exact native Feature binding when present. The
  helper prints paths and live facts without copying project documents or
  reading transcripts. Native files identify where to recover actual results.
  They do not establish approved scope, completed stages, or verified checks.
- Supported file-edit tools reject an explicit path belonging to another Git
  checkout. Local scratch paths outside a repository remain subject to the host's
  usual permissions. The guard checks literal `git commit`, `git push`,
  `gh pr create`, `gh pr merge`, and `gh release create` calls in the active
  worktree. Run these as individual shell calls with the correct tool working
  directory. Commit and push retain the project's normal Git hooks.
- For `gh pr create`, the helper reads the current `pull_request_template` from
  Delivery configuration, the repository's `pull_request_template.md` in
  `.github/`, the root, or `docs/`, then the packaged fallback. Use a filled
  Markdown file with `--body-file` or `-F`. Required outer ATX headings must
  appear in template order. Mark an optional heading with
  `<!-- sd-pr: optional -->` on the preceding line. A heading check cannot
  establish the accuracy of the body. Read the PR back through the provider
  and report the actual check and review state.
- Projects that already require outgoing Review may set
  `harness_hooks.pr_review_report` in their installed `delivery-config.yml` to
  the exact worktree-relative native YAML Review report. PR creation then
  requires a passing outgoing Review naming the current HEAD and a clean visible
  candidate, allowing the exact untracked Review report. Keep the PR body in an
  ignored location or outside the checkout when this check is enabled. This
  catches stale HEAD and dirty-candidate changes at the same HEAD. The Review
  owner still verifies the target and the complete content and requirement
  fingerprints, including any relevant ignored inputs. CI and provider rules
  govern remote review and merge outcomes.

Hook results can deny an action or supply context. They do not authorize tool
calls, run project tests or publish anything. Use the project's native guard and
branch protection for requirements that also apply to humans, CI, shell scripts,
MCP or API paths. This adapter covers the listed direct tool calls and common
literal shell syntax. It does not interpret arbitrary scripts, aliases or shell
substitutions. A configured hook can be missed or disabled by the host. Verify
its execution and preserve the distinction between local checks and remote policy.

## Verify activation

In a disposable checkout, open the active host and check that the session receives
its actual worktree and HEAD. Use a fake `gh` on the test shell's PATH and ask the
agent to create a PR with an inline body. The hook should deny the call before
that fake executable runs. After compaction, repeat with a body file that follows
the current template and confirm the fake sees the expected arguments. Exercise a
second worktree, a same-HEAD working edit with an adopted Review, and an unrelated
read-only command. No remote write is needed to verify this adapter.

- [OpenCode plugin hooks](https://opencode.ai/docs/build/plugins/server/)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)
- [Codex hooks](https://developers.openai.com/codex/hooks)
