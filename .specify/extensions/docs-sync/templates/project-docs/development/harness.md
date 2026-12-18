<!--
初始化基线：由 speckit.delivery.init 从已安装 integration、宿主入口、指令发现、
Git 策略及实际验证实例化到 docs/development/harness.md。已有等价文档保留原路径。
删除本注释与不适用行，替换所有占位符；安装、可发现、可执行必须分别核实。
-->

# [PROJECT_NAME] Harness 使用契约

本文件拥有本项目编码宿主的入口、指令可达性、共享文件、恢复前提与验证能力。
授权和工程原则分别引用 `AGENTS.md` 与 `.specify/memory/constitution.md`；质量
命令、CI 和限制见 `docs/development/quality-gates.md`，测试分层与隔离见
`docs/development/testing-policy.md`。如果存在用户路径配方，入口索引见
`docs/development/verification-map.md`。不复制规则或原生 Delivery 状态机。

## 1. 实际宿主与指令入口

| 宿主 / integration | 项目命令或 Skill 入口 | 实际读取的指令与引用 | 发现 / 执行证据 |
| --- | --- | --- | --- |
| `[VERIFIED_ACTIVE_HOST]` | `[VERIFIED_HOST_ENTRY_PATHS]` | `[VERIFIED_INSTRUCTION_DISCOVERY_AND_LINKS]` | [installed / discovered / executed / unverified，附真实来源] |

只记录实际支持的宿主，不承诺全部宿主能力等价。`AGENTS.md`、`CLAUDE.md` 或其他
入口的读取与优先级从真实宿主核实；文件存在不证明被读取，命令可发现不证明运行成功。
存在冲突时按项目既定拥有者与优先级处理，不能仅因有 `AGENTS.md` 就删除另一入口。
工具、版本与指令发现无法确认时保持 unverified。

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

## 3. 工作区与权限

本机工具、MCP、网络、提交/推送、PR、发布与其他外部操作只在已有明确授权范围内
使用；具体规则见 Agent 入口和宪法。记录本项目实际能力及限制：
[VERIFIED_TOOL_AND_PERMISSION_BOUNDARIES]。宿主配置不能绕过项目授权。

并行 worktree、跨会话及恢复前提：[VERIFIED_WORKSPACE_AND_RESUME_REQUIREMENTS]。
引用已安装 SD 的原生协议和项目 artifact policy；不要复制状态字段、重建审批、
重置尝试预算或从最近文件猜测活动 Run。未支持的跨工作区恢复明确标注。
秘密与个人绝对路径不进入共享文档或安装示例。

## 4. 可复现验证

| 验证类别 | 实际入口与场景 | 能证明什么 | 不能证明什么 |
| --- | --- | --- | --- |
| 安装 / 入口 smoke | `[VERIFIED_INSTALL_SMOKE_OR_GAP]` | [干净环境、入口、固定资源与配置保留] | 模型执行、真实用户批准、语义质量 |
| 确定性契约测试 | `[VERIFIED_HARNESS_CONTRACT_TESTS_OR_GAP]` | [check 不写入、sync 幂等、路径安全、恢复与证据拒绝等实际覆盖] | 所有宿主与真实模型行为 |
| 真实宿主 / 模型验收 | `[VERIFIED_LIVE_HOST_SCENARIOS_OR_NOT_EXECUTED]` | [对应场景的实际操作、审批和结果] | 未运行平台、其他场景或通用正确性 |

依赖、支持平台/运行时、安装源及外部服务前提从真实配置核对。CI 或 Quality 如需
执行这些检查，复用已验证的项目命令；缺失检查先列为待批准方案，不自动安装工具。
真实宿主验收需要原始输入、实际答复和结果；尚未执行时写 `not-executed`。

## 5. 用户路径配方

当项目有实际用户入口时，使用 `docs/development/verification-map.md` 记录每个
入口的前置条件、启动与就绪判断、只读 Doctor、驱动步骤、可观察结果、副作用核对、
证据位置和清理方式。这里只记录已核实的宿主与工具能力，不复制场景步骤或每次运行
结果。缺少稳定入口、隔离方式或观察手段时，明确写出限制，不把端口可访问或进程存活
当作用户路径通过。

## 6. 维护

宿主入口、指令发现、固定资源、平台或权限变化时，使用项目 Sync 校准本文件与其
消费者。普通文档更新使用 Docs Sync。具体阶段、审批和收口引用原生契约，不另建
工作流；可复现证据进入项目原有证据记录，不在本页追加运行日志。
