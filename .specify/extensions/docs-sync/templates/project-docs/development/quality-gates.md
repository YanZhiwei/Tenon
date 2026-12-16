<!--
初始化模板：由 speckit.delivery.init 根据已核实的 manifest、脚本、CI 和工具配置
实例化到 docs/development/quality-gates.md。写入前删除本注释，替换全部 [占位符]；
未配置的命令写为“未配置”或 UNRESOLVED，不能编造命令或把未执行写成通过。
-->

# [PROJECT_NAME] 质量门

本文件拥有项目的实际检查入口、前提、责任边界和已知限制。语言语义约定放在
`docs/development/` 的同级文档，机械阈值以仓库原生工具配置为准。

## 1. 本地验收入口

从仓库根执行。以下命令、前提和平台限制必须来自已核实的 manifest、脚本或 CI：

| 范围 | 命令 | 前提 | 说明 |
| --- | --- | --- | --- |
| 全部或聚合入口 | `[VERIFIED_AGGREGATE_COMMAND]` | [工具和版本] | [包含与不包含的检查] |
| 格式与 lint | `[VERIFIED_FORMAT_LINT_COMMAND]` | [实际配置路径] | [自动修复是否开启] |
| 类型检查 | `[VERIFIED_TYPECHECK_COMMAND]` | [实际配置路径] | [严格度与例外] |
| 受影响测试 | `[VERIFIED_TEST_COMMAND]` | [测试环境和依赖] | [单元、集成和端到端分层] |
| 文档与治理 | `[VERIFIED_DOCS_COMMAND]` | [Python/Git/宿主前提] | [结构、链接和空白检查] |

没有可执行入口的检查必须明确写为未配置、未执行或 blocked，并记录原因和拥有者；
空脚本、零测试或无命令的说明不能算通过。命令变化时同步更新本文件和 Quality
配置，避免两处分别维护不同事实。
安装器拥有的 `.specify/extensions/`、宿主命令目录和构建缓存不进入项目源码检查
范围，除非任务本身在验证这些安装资源。

## 2. 规则拥有者

| 规则类型 | 执行或审查拥有者 | 权威来源 |
| --- | --- | --- |
| 格式、lint、类型、复杂度、测试收集 | 项目原生工具与 CI | `[NATIVE_TOOL_CONFIGS]` |
| 测试边界、替身与覆盖策略 | 各语言测试约定与质量检查 | `[LANGUAGE_CONVENTION_DOCS]` |
| DRY、职责、依赖方向、公共契约 | Standards Review、Simplify 或 ADR | `docs/README.md`、`docs/architecture/`、`docs/decisions/README.md` |
| 需求与任务验收 | Spec、Plan、Tasks 与项目验收流程 | `[FEATURE_AND_TASK_PATHS]` |
| README 与长期文档结构 | Docs Sync 与文档结构守卫 | `docs/README.md`、`.specify/extensions/docs-sync/docs-sync-config.yml` |
| 交付证据与例外 | Delivery 或项目证据拥有者及审批规则 | `.specify/memory/constitution.md`、`[EVIDENCE_POLICY]` |

机械检查与语义审查必须分别记录；机械通过不能替代架构、安全、产品判断或远端验证。

## 3. SDD 与交付门禁

- Feature、Bugfix 和 Lightweight 的路线选择、计划与审批遵守 Constitution 和
  `AGENTS.md`；Spec、Plan、Tasks 与 Evidence 按项目 artifact policy 管理。
- [INSTALLED_DELIVERY_CONFIG_AND_HOOKS]：记录实际安装的 Delivery 配置、宿主入口、
  必选与可选 Hook，以及未启用能力的限制。
- [SLICE_AND_REVIEW_POLICY]：记录本项目实际采用的切片、审查、修复轮次和合并能力；
  未核实的 Stack、Merge Queue 或 Feature Flag 能力保持 manual/未启用。

## 4. CI 与已知限制

- CI 工作流、触发条件、runner 和平台范围：[VERIFIED_CI_AND_RUNNERS]。
- 依赖缓存、外部服务和权限边界：[VERIFIED_CI_DEPENDENCIES_AND_PERMISSIONS]。
- 当前不可在本机或 CI 执行的检查、原因和补做条件：
  [KNOWN_UNEXECUTED_OR_BLOCKED_CHECKS]。

本机通过和远端 CI 通过必须分别报告；平台缺失、工具缺失、`skip`、权限不足或零测试
不得写成通过。检查范围和证据要求变化时同步更新本文件与 Quality Profile。
