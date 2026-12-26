<!--
初始化基线：由 speckit.delivery.init 从已安装 integration、宿主入口、指令发现、
Git 策略及实际验证实例化到 docs/development/harness.md。已有等价文档保留原路径。
删除本注释与不适用行，替换所有占位符；安装、可发现、可执行必须分别核实。
-->

<!-- sd-governance: harness@5 -->
# [PROJECT_NAME] Harness 使用契约

本文件拥有本项目编码宿主的入口、指令可达性、共享文件、恢复前提与验证能力。
授权和工程原则分别引用 `AGENTS.md` 与 `.specify/memory/constitution.md`；质量
命令、CI 和限制见 `docs/development/quality-gates.md`，测试分层与隔离见
`docs/development/testing-policy.md`。如果存在用户路径配方，入口索引见
`docs/development/verification-map.md`。不复制规则或原生 Delivery 状态机。

<!-- sd-section: hosts-and-entrypoints -->
## 1. 实际宿主与指令入口

| 宿主 / integration | 项目命令或 Skill 入口 | 实际读取的指令与引用 | 发现 / 执行证据 |
| --- | --- | --- | --- |
| `[VERIFIED_ACTIVE_HOST]` | `[VERIFIED_HOST_ENTRY_PATHS]` | `[VERIFIED_INSTRUCTION_DISCOVERY_AND_LINKS]` | [installed / discovered / executed / unverified，附真实来源] |

只记录实际支持的宿主，不承诺全部宿主能力等价。`AGENTS.md`、`CLAUDE.md` 或其他
入口的读取与优先级从真实宿主核实；文件存在不证明被读取，命令可发现不证明运行成功。
存在冲突时按项目既定拥有者与优先级处理，不能仅因有 `AGENTS.md` 就删除另一入口。
工具、版本与指令发现无法确认时保持 unverified。

<!-- sd-section: installation-and-shared-files -->
## 2. 安装、共享文件与缓存

- 版本和安装来源：[VERIFIED_PINNED_INSTALL_AND_RESTORE_SOURCE]。
  使用实际安装器流程恢复入口；保留项目配置，不手工改写安装器文件或固定上游资源。
- 需共享的指令、命令、Skill 或配置：[VERIFIED_SHARED_HOST_PATHS]。
  按项目跟踪策略核对；若显式选择重新生成，必须有固定来源和干净项目恢复证据。
- 本机缓存、凭据与运行态：[VERIFIED_LOCAL_ONLY_PATHS]。
  按用途区分，不能把整个宿主根目录都视为缓存。共享入口的有效 Git 忽略规则、已跟踪
  状态和干净克隆后的存在性分别检查；trackable 不等于 committed 或可恢复。
- 安装、升级、卸载与配置保留的已验证范围：
  [VERIFIED_INSTALL_LIFECYCLE_OR_LIMITATIONS]。当前没有证据的能力不得写成通过。

<!-- sd-section: workspace-and-permissions -->
## 3. 工作区与权限

本机工具、MCP、网络、提交/推送、PR、发布与其他外部操作只在已有明确授权范围内
使用；具体规则见 Agent 入口和宪法。记录本项目实际能力及限制：
[VERIFIED_TOOL_AND_PERMISSION_BOUNDARIES]。宿主配置不能绕过项目授权。

项目支持的并行隔离、跨会话和恢复方式见 [VERIFIED_WORKSPACE_AND_RESUME_REQUIREMENTS]。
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
| 安装 / 入口 smoke | `[VERIFIED_INSTALL_SMOKE_OR_GAP]` | [干净环境、入口、固定资源与配置保留] | 模型执行、真实用户批准、语义质量 |
| 确定性契约测试 | `[VERIFIED_HARNESS_CONTRACT_TESTS_OR_GAP]` | [check 不写入、sync 幂等、路径安全、恢复与证据拒绝等实际覆盖] | 所有宿主与真实模型行为 |
| 真实宿主 / 模型验收 | `[VERIFIED_LIVE_HOST_SCENARIOS_OR_NOT_EXECUTED]` | [对应场景的实际操作、审批和结果] | 未运行平台、其他场景或通用正确性 |

依赖、支持平台和运行时、安装源及外部服务前提从真实配置核对。本地检查与 CI 复用
项目已验证的命令。Quality 或 Docs Sync 仅在项目采用并已核实其入口时登记。
真实宿主验收需要原始输入、实际答复和结果；尚未执行时写 `not-executed`。

<!-- sd-section: user-paths -->
## 5. 用户路径配方

当项目有实际用户入口时，使用 `docs/development/verification-map.md` 记录每个
入口的前置条件、启动与就绪判断、驱动步骤、可观察结果、副作用核对、
证据位置和清理方式。这里只记录已核实的宿主与工具能力，不复制场景步骤或每次运行
结果。缺少稳定入口、隔离方式或观察手段时，明确写出限制，不把端口可访问或进程存活
当作用户路径通过。

<!-- sd-section: maintenance -->
## 6. 维护

宿主入口、指令发现、固定资源、平台或权限变化时，使用项目 Sync 校准本文件与其
消费者。普通文档更新遵循项目的文档规则；采用 Docs Sync 的项目按已启用能力执行。
交付阶段和审批引用原生契约与项目规则。可复现证据进入项目原有证据记录。

对重复出现的 Agent 错误，先复现并定位到负责的仓库地图、局部指令、架构规则、测试
或质量入口。把修复放到该拥有者，增加能复现问题的负例，确认发现或执行行为已改变。
根入口提供阅读顺序和索引。采用模块级指令前核对实际宿主的发现顺序、作用范围与覆盖证据。
工具升级、目录迁移、检查入口变化以及已批准例外到期时，通过项目 Sync 复核相关拥有者。
