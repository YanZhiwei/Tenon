<!-- sd-governance: harness@5 -->
# Tenon Harness 使用契约

本文件拥有本项目编码宿主的入口、指令可达性、共享文件、恢复前提与验证能力。
授权和工程原则分别引用 `AGENTS.md` 与 `.specify/memory/constitution.md`；质量
命令、CI 和限制见 `docs/development/quality-gates.md`，测试分层与隔离见
`docs/development/testing-policy.md`。如果存在用户路径配方，入口索引见
`docs/development/verification-map.md`。不复制规则或原生 Delivery 状态机。

<!-- sd-section: hosts-and-entrypoints -->
## 1. 实际宿主与指令入口

| 宿主 / integration | 项目命令或 Skill 入口 | 实际读取的指令与引用 | 发现 / 执行证据 |
| --- | --- | --- | --- |
| `OpenCode（.specify/integration.json 记录 integration=opencode、脚本 ps、调用分隔符 .）` | `.opencode/commands/sd.md 与 .opencode/commands/speckit.*.md（共 36 个命令文件，含 delivery、decision、quality、docs-sync、review、simplify、ralph、bug、diagram）` | `AGENTS.md（项目入口，引用 .specify/memory/constitution.md、docs/README.md、docs/decisions/README.md 及治理文档）；当前无 CLAUDE.md、GEMINI.md 或 opencode.json 第二套指令入口` | installed：Specify CLI 1.5.1 与 speckit-delivery v0.13.2 已按发布 catalog 更新（.specify/bundle-records.json、.specify/extensions/.registry）；discovered：.opencode/commands/ 下存在 sd.md 与 35 个 speckit.*.md 命令，.opencode/plugins/sd-harness/index.js 已注册 Harness 插件，AGENTS.md 位于项目根；executed：通过 CLI 校验版本、安装清单、文件与 Git 规则，离线 Harness SessionStart/PreToolUse 调用退出码 0，未在真实 OpenCode 会话执行 /sd；unverified：宿主实际加载与模型执行行为尚待真实会话验证 |

只记录实际支持的宿主，不承诺全部宿主能力等价。`AGENTS.md`、`CLAUDE.md` 或其他
入口的读取与优先级从真实宿主核实；文件存在不证明被读取，命令可发现不证明运行成功。
存在冲突时按项目既定拥有者与优先级处理，不能仅因有 `AGENTS.md` 就删除另一入口。
工具、版本与指令发现无法确认时保持 unverified。

<!-- sd-section: installation-and-shared-files -->
## 2. 安装、共享文件与缓存

- 版本和安装来源：Specify CLI 1.5.1（PyPI specify-cli 当前环境已安装）；Bundle `speckit-delivery` v0.13.2，三个 catalog 地址固定到 v0.13.2 标签并保存在 `.specify/extension-catalogs.yml`、`.specify/workflow-catalogs.yml`、`.specify/bundle-catalogs.yml`。安装记录在 `.specify/bundle-records.json`（delivery/decision/ralph/review/simplify/quality/docs-sync/diagram/performance-audit 均 0.13.2；bug 请求 1.0.1，实际使用较新的内置 1.0.2）。受控刷新使用 `specify bundle update speckit-delivery`，不手工改写安装器拥有的 `.specify/extensions/**` 与 `.opencode/commands/**`。v0.13.2 附带 Harness 适配器（`.specify/extensions/delivery/harness/` 与 `scripts/delivery_harness.py`），已在本地注册 OpenCode（`.opencode/plugins/sd-harness/index.js`，跟踪）、Claude Code（`.claude/settings.json`，Git 忽略）与 Codex（`.codex/hooks.json`，Git 忽略，需 `/hooks` 信任）；离线 `SessionStart`/`PreToolUse` 助手调用退出码 0，真实宿主加载与执行保持 unverified。
  使用实际安装器流程恢复入口；保留项目配置，不手工改写安装器文件或固定上游资源。
- 需共享的指令、命令、Skill 或配置：`AGENTS.md`、`docs/**`、`README.md`、`README.en.md`、`.github/workflows/**`、`.github/pull_request_template.md`、`.opencode/commands/**`（含 `sd.md` 与 `speckit.*.md`）、`.specify/**`（排除本机运行态）。`.opencode/commands/` 是共享命令发现入口，不是缓存。
  按项目跟踪策略核对；若显式选择重新生成，必须有固定来源和干净项目恢复证据。
- 本机缓存、凭据与运行态：根 `.gitignore` 继续忽略构建输出、`.codex/`、`.cursor/`、`.claude/`、`.codegraph/`，并按 `ephemeral` 策略忽略 `specs/`、`.specify/bugs/`、`.specify/delivery/`、`.specify/workflows/runs/`；`.specify/.gitignore` 忽略 `feature.json`、`extensions/*/local-config.yml`、`integrations/packages/`、`integrations/packages.json` 与 `.workflow-install.lock` 运行锁。`.git/info/exclude` 与全局 excludes 未添加自定义规则；共享入口与缓存按用途区分。
  按用途区分，不能把整个宿主根目录都视为缓存。共享入口的有效 Git 忽略规则、已跟踪
  状态和干净克隆后的存在性分别检查；trackable 不等于 committed 或可恢复。
- 安装、升级、卸载与配置保留的已验证范围：
  本轮先按 v0.13.0 发布地址安装完整 Bundle 与 `performance-audit` Workflow，再按 v0.13.2 发布地址执行 `specify bundle update speckit-delivery` 升级；项目配置已写入并保留 Delivery、Decision、Quality、Docs Sync 与 PR 模板。尚未在干净克隆上执行恢复、升级或卸载 smoke，相关能力保持 unverified；本次未验证真实 OpenCode、Claude Code 或 Codex 会话加载配置。当前没有证据的能力不得写成通过。

<!-- sd-section: workspace-and-permissions -->
## 3. 工作区与权限

本机工具、MCP、网络、提交/推送、PR、发布与其他外部操作只在已有明确授权范围内
使用；具体规则见 Agent 入口和宪法。记录本项目实际能力及限制：
本机可用 .NET SDK（9/10/11，目标 `net9.0`）、Git、Python（Specify CLI 环境 3.13.5 且含 PyYAML）、Specify CLI 1.5.1；已验证记录包括 build、39 个测试、whitespace、style、analyzers、README 结构与 Quality Profile validate/plan。网络与外部服务用于读取已发布的 v0.13.2 catalog、组件与 NuGet restore；提交、推送与 PR 按项目授权执行。

项目支持的并行隔离、跨会话和恢复方式见 当前无额外 worktree 或自动化运行状态。`ephemeral` 下 `specs/` 与 `.specify/bugs/` 保存在本地，跨 worktree 或 session 恢复前需核对原工作区、分支、Spec/Bug 工件和 Git 提交；具体状态字段引用已安装 Delivery 原生契约。当前仅支持单工作区串行修改，未验证并行 Agent 隔离。
恢复普通交付时，核对原工作区、分支、Spec Kit 工件、当前任务与已完成的 Git 提交。
缺陷修复沿用实际的官方评估与回归记录。显式使用 Spec Kit Workflow 的工作以原生运行
记录为准。

`ephemeral` 下从原工作区或项目约定的交接位置获取 Spec 和 Bug 工作工件；
`.specify/bugs/` 的报告在后续修复、回归或交接仍需要时保留。`tracked` 下可从 Git 获取
已跟踪工件。切换工作区前核对 Git 基准和实际可恢复的输入，列出缺失材料及影响。
共享文档和安装示例使用脱敏或项目相对路径。

<!-- sd-section: reproducible-verification -->
## 4. 可复现验证

| 验证类别 | 实际入口与场景 | 能证明什么 | 不能证明什么 |
| --- | --- | --- | --- |
| 安装 / 入口 smoke | `specify version、specify bundle list、specify extension list、delivery_git_policy.py check（安装器存在且 Git 规则一致）；尚未在干净项目重放完整安装步骤` | 可证明已安装版本与 catalog 固定、命令入口存在；不证明干净克隆恢复 | 模型执行、真实用户批准、语义质量 |
| 确定性契约测试 | `本地已执行 governance_template.py check --require-managed、delivery_git_policy.py check、quality_profile.py validate/plan 与 readme_structure.py；未运行安装器自带的 harness 负向、幂等、恢复与证据拒绝契约测试。` | 已执行治理模板检查和文档/质量脚本；未执行独立 harness 负向、幂等、恢复与证据拒绝契约测试 | 所有宿主与真实模型行为 |
| 真实宿主 / 模型验收 | `not-executed：本轮通过 CLI 和静态文件核验 /sd 入口与安装版本，尚未在真实 OpenCode 会话执行 /sd 或记录模型行为、审批和结果。` | 未执行（not-executed）：未在真实 OpenCode 会话运行 /sd 或 Delivery 流程，未取得模型答复与审批证据 | 未运行平台、其他场景或通用正确性 |

依赖、支持平台和运行时、安装源及外部服务前提从真实配置核对。本地检查与 CI 复用
项目已验证的命令。Quality 或 Docs Sync 仅在项目采用并已核实其入口时登记。
真实宿主验收需要原始输入、实际答复和结果；尚未执行时写 `not-executed`。

<!-- sd-section: user-paths -->
## 5. 用户路径配方

Tenon 是面向 NuGet 与源码复用的 .NET 基础库，没有独立 CLI、桌面产品或稳定的最终用户运行入口；`samples/` 是为演示能力而存在的示例工程，部分依赖 Redis、MySQL、Consul、RabbitMQ、Hangfire 或 Windows 桌面，未被确立为可隔离、可清理的统一用户路径验收契约。因此当前不创建 `docs/development/verification-map.md`，也不把示例可启动、端口可访问或进程存活当作验证通过。实际质量验证以 `docs/development/quality-gates.md` 中的构建、测试与格式命令为准。

当项目出现稳定启动方式、就绪判断、可观察结果、副作用核对与清理边界的真实用户入口时，再按原生模板建立验证地图并在本节登记。

<!-- sd-section: maintenance -->
## 6. 维护

宿主入口、指令发现、固定资源、平台或权限变化时，使用项目 Sync 校准本文件与其
消费者。普通文档更新遵循项目的文档规则；采用 Docs Sync 的项目按已启用能力执行。
交付阶段和审批引用原生契约与项目规则。可复现证据进入项目原有证据记录。

对重复出现的 Agent 错误，先复现并定位到负责的仓库地图、局部指令、架构规则、测试
或质量入口。把修复放到该拥有者，增加能复现问题的负例，确认发现或执行行为已改变。
根入口提供阅读顺序和索引。采用模块级指令前核对实际宿主的发现顺序、作用范围与覆盖证据。
工具升级、目录迁移、检查入口变化以及已批准例外到期时，通过项目 Sync 复核相关拥有者。
