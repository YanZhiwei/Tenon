# Tenon Harness 使用契约

本文件拥有本项目编码宿主的入口、指令可达性、共享文件、恢复前提与验证能力。授权和
工程原则分别引用 `AGENTS.md` 与 `.specify/memory/constitution.md`；质量命令、CI 与
限制见 `docs/development/quality-gates.md`，测试分层与隔离见
`docs/development/testing-policy.md`。当前没有单独的用户路径配方页，原因见第 5 节。
本文件不复制规则定义或原生 Delivery 状态机。

## 1. 实际宿主与指令入口

| 宿主 / integration | 项目命令或 Skill 入口 | 实际读取的指令与引用 | 发现 / 执行证据 |
| --- | --- | --- | --- |
| OpenCode（`.specify/integration.json` 记录 `opencode`，脚本 `ps`，调用分隔符 `.`） | `.opencode/commands/sd.md` 与 `.opencode/commands/speckit.*.md`（含 delivery、decision、quality、docs-sync、review、simplify、evidence、ralph、bug、diagram 命令） | 项目级受跟踪 Agent 入口为 `AGENTS.md`，通过链接指向 Constitution、`docs/README.md` 及其各唯一拥有者；仓库未另建 `CLAUDE.md`、`GEMINI.md` 或 `opencode.json` 第二套指令入口 | installed：Specify CLI 1.5.1 与 speckit-delivery v0.10.3 已安装（`specify version`、`specify bundle list`）；discovered：`.opencode/commands/` 是共享命令入口而非缓存；executed：本机仅验证文件与 CLI 可发现，未执行真实 OpenCode 模型/命令调用，宿主读取行为保持 unverified |

只记录实际支持的宿主，不承诺其他 Agent 宿主能力等价。`AGENTS.md` 等项目入口存在只
证明文件可发现；OpenCode 实际加载、命令调度和模型行为仍以真实运行证据为准。若未来
引入其他宿主入口，必须按项目授权和规则拥有者显式核对，不因已有 `AGENTS.md` 就删除
或假定其他入口等价。

## 2. 安装、共享文件与缓存

- 安装与恢复来源：Specify CLI 1.5.1；Bundle `speckit-delivery` 固定为 v0.10.3，
  catalog 地址固定在 `.specify/extension-catalogs.yml`、
  `.specify/workflow-catalogs.yml` 与 `.specify/bundle-catalogs.yml` 的 v0.10.3 标签。
  当前安装记录在 `.specify/bundle-records.json` 与 `.specify/extensions/.registry`；
  受控刷新使用 `specify bundle update speckit-delivery`，不手工改写安装器拥有的
  `.specify/extensions/**` 与 `.opencode/commands/**`。
- 共享入口与配置：`.opencode/commands/**`、`.specify/**`（除下列本机状态）、
  `AGENTS.md`、`docs/**`、`.github/workflows/**` 与 `.github/pull_request_template.md`
  是应被 Git 跟踪的共享内容；
  `.opencode/commands/` 是命令发现入口，不属于缓存。当前有效 Git 规则与安装的
  Git 策略检查均未将这些代表性共享路径判为忽略；升级新增的入口文件仍须纳入提交
  才能在干净克隆中恢复。
- 本机缓存与运行态：根 `.gitignore` 忽略构建输出与 `.codex/`、`.cursor/`、
  `.claude/`、`.codegraph/` 等本地 AI 工具目录，以及 SD 管理的 `specs/`、
  `.specify/delivery/*/runtime/` 和运行态工件；`.specify/.gitignore` 忽略
  `feature.json`、`extensions/*/local-config.yml` 与本地集成包缓存。仓库
  `.git/info/exclude` 没有额外规则，也未配置全局 excludes 文件；共享入口和缓存按
  用途区分，不把整个宿主根目录当作忽略对象。
- 安装生命周期：本次从 `speckit-delivery v0.10.1` 受控升级到 v0.10.3，项目自有
  Delivery、Ralph、Decision、Quality、Docs Sync 配置未被覆盖，Bundle 组件清单与
  workflow 注册表已刷新。干净克隆后按固定 catalog 重新安装/更新的完整恢复流程尚未
  在本机验证，标为 unverified；安装器临时文件不构成项目规则来源。

## 3. 工作区与权限

- 工具、MCP、网络、提交/推送、PR、发布与其他外部操作只在用户明确授权范围内使用；
  具体授权、敏感信息与例外规则由 `AGENTS.md` 和
  `.specify/memory/constitution.md` 拥有。宿主配置或可读命令文件不能绕过项目授权。
- 本机可核实能力：.NET SDK 包含 9.0.x、10.0.x 与 11.0.x，已验证 .NET 9 构建、测试
  与格式检查；Git 2.55 可用；Specify CLI 1.5.1 可用。Quality Profile helper 需要
  PyYAML，应使用 Spec Kit CLI 的已验证 Python 环境运行；普通系统 Python 缺少
  PyYAML 时 helper 报告 blocked，不能视为通过。
- 工作区与恢复：Delivery 与 Ralph 的 artifact policy 均为 `ephemeral`，`specs/`、
  运行态与规划工件按各扩展的原生规则保留在本地并忽略；`tasks.md` 是唯一执行队列。
  将活动 Run 迁移到另一个 worktree/session 时必须一并转移原始输入和运行态，不能从
  本机文件推测或重建；跨 worktree 恢复尚未验证，标为 unverified。具体状态字段、
  审批与恢复协议引用已安装 Delivery 原生契约，不在本文件复制。

## 4. 可复现验证

| 验证类别 | 实际入口与场景 | 能证明什么 | 不能证明什么 |
| --- | --- | --- | --- |
| 安装 / 入口 smoke | `specify version`、`specify bundle list`、`specify extension list`；`delivery_git_policy.py check --artifact-policy ephemeral --shared-path <path>`；本机检查共享入口未被忽略 | CLI 与 Bundle 组件版本、文件可发现、项目策略与 Git 忽略规则一致 | 真实 OpenCode 调度、模型执行、干净克隆恢复或远端 CI 状态 |
| 确定性契约测试 | 使用 Spec Kit Python 运行 `quality_profile.py validate` 与 `plan --file ...`；运行 `readme_structure.py`；按 `docs/development/quality-gates.md` 执行 build/test/format 校验 | Profile 配置和发现文件有效、代表性路径选择正确、README 结构与本地机械门禁可执行 | 所有宿主行为、真实模型语义判断、外部服务集成或产品业务正确性 |
| 真实宿主 / 模型验收 | 本轮安装与文档初始化未执行真实 `/sd` 或 Delivery 通道运行 | 无；尚未取得真实命令调度、人工审批与交付工件证据 | 未运行的平台、增量变更、用户路径或通用正确性 |

依赖、支持平台/运行时与外部服务前提以 `docs/development/quality-gates.md` 和实际
配置为准。CI 或 Quality 需要新增检查时先按项目流程批准，不自动安装工具或修改远端
设置。真实宿主验收需要保留原始输入、实际回答与结果；尚未执行时保持 `not-executed`。

## 5. 用户路径配方

当前项目是 NuGet 基础设施库，`samples/` 是示例而非受支持的产品用户入口；这些示例
依赖 Redis、MySQL、Consul、RabbitMQ 或 Windows 桌面等外部条件，且没有为本项目建立
可核实、可隔离、可清理的统一用户入口验证契约。因此当前不创建
`docs/development/verification-map.md`，也不把示例可启动或进程存活当作验证通过。
出现具备稳定启动、就绪判断、只读 Doctor、可观察结果、副作用核对与清理边界的真实
入口时，再按原生模板建立该页并链接本文件。

## 6. 维护

宿主入口、指令发现、固定安装来源、共享文件、平台或权限边界变化时，使用
`speckit.delivery.sync` 校准本文件与受影响消费者；普通文档更新使用 Docs Sync。验证
结果和单次运行记录归项目原生 Evidence 拥有，本页只维护宿主与 Harness 约束，不追加
运行日志或第二套状态机。
