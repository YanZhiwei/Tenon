# Decision Memory

Keeps architectural decisions durable while Spec Kit feature artifacts evolve.
Configure ADR roots and context paths in the installed `decision-config.yml`.

New decisions always start from the same [ADR template](templates/adr.md).
中文项目可参考 [Python ORM 选型 ADR 示例](examples/python-orm-selection.md)，其中展示
代码职责、Repository 依赖方向、事务边界、迁移风险、长期不变量和设计漂移检测的写法。
该文件是教学示例；实际使用时必须替换为项目已经核实的路径、契约、版本和测试。
Extract a durable decision from the native Spec, Plan, and relevant supporting
files only when it changes a long-lived contract or mechanism. Do not create
an ADR just to record a Feature, or duplicate an applicable existing decision.
Existing records retain their format and history.

The template uses [MADR](https://github.com/adr/madr/blob/develop/template/adr-template.md)
for decision drivers, considered options, and confirmation; the
[Cosmos SDK ADR collection](https://github.com/cosmos/cosmos-sdk/tree/main/docs/architecture)
for the distinction between specification and decision rationale; and its
[ORM decision](https://github.com/cosmos/cosmos-sdk/blob/main/docs/architecture/adr-055-orm.md)
for explicit compatibility, cost, and reference evidence. SD keeps these ideas
without adopting Cosmos SDK's separate consensus workflow or changelog section.

## Native Spec Kit integration

Installing Decision registers automatic read-only hooks for native Spec Kit:

- `before_plan` runs `speckit.decision.context` before native Plan. It reads
  the active Spec and relevant Git-tracked ADRs and returns applicable
  constraints inline. Plan records applicable constraints in `plan.md` for
  Tasks and implementation to reuse. A search with no applicable ADR can
  continue directly to planning.
- `before_bug_fix` reuses `speckit.decision.context` before official Bug Fix
  with the caller's exact Assessment. It applies only when the defect
  concretely affects architecture, data, auth, persistent or public contracts,
  or an existing ADR.
- `after_plan` runs `speckit.decision.suggest` after native Plan completes. It
  inspects the actual completed Plan and referenced existing decisions and
  returns a brief inline indication when a material long-term decision appears
  unrecorded or replaced. It does not create, approve, or change ADR status;
  `speckit.decision.propose` remains manual.

Hooks run whether the native command is reached through `$sd` or invoked
directly. Set `enabled: false` on a specific entry under its hook event in the
project's `.specify/extensions.yml` to disable it for that installation. A
replacement command that omits native hook dispatch, such as the Spec Kit 1.2.3
Lean Plan preset, skips the affected hooks; use the standalone command when
needed.
See the [official Plan command](https://github.com/github/spec-kit/blob/v1.2.3/templates/commands/plan.md#pre-execution-checks).

## Commands

- `speckit.decision.context`: the read-only `before_plan` and `before_bug_fix` hook, also available for a standalone inquiry.
- `speckit.decision.suggest`: the read-only `after_plan` hook that returns a brief inline indication of a material unrecorded or replaced long-term decision without creating or changing ADRs.
- `speckit.decision.propose`: extract and template an ADR-worthy decision as a Proposed record without accepting it.
- `speckit.decision.finalize`: reconcile a Proposed decision with reviewed code at HEAD and the authorized decision owner's actual confirmation.
- `speckit.decision.check`: detect broken links, stale citations, contradictory active decisions, lifecycle authority gaps, and implementation drift.

Final ADRs are self-contained and never depend on ignored Spec or Bug reports, task IDs, review rounds, or conversation history. The decision owner—not a review pass, tests, CI, or an AI reviewer—owns acceptance and lifecycle authority. Only Git-tracked ADR records are durable decisions; an untracked file under a configured root is a local draft or abandoned leftover, not an active governing reference.
