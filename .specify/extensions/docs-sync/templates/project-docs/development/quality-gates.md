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
| 测试分层、发现、选择与隔离 | 测试策略与原生 runner | `docs/development/testing-policy.md` 或已有等价文档 |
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
- [QUALITY_PROFILE_SELECTION]：记录各源码族的 Quality Profile、匹配路径、发现文件、
  实际命令和 `required / advisory / not-applicable` 状态。配置存在不等于命令已执行；
  可重用 Hook 必须由 Quality 用当前输入和配置指纹证明。
- [SLICE_AND_REVIEW_POLICY]：记录本项目实际采用的切片、审查、修复轮次和合并能力；
  未核实的 Stack、Merge Queue 或 Feature Flag 能力保持 manual/未启用。

## 4. CI 与已知限制

- CI 工作流、触发条件、runner 和平台范围：[VERIFIED_CI_AND_RUNNERS]。
- 依赖缓存、外部服务和权限边界：[VERIFIED_CI_DEPENDENCIES_AND_PERMISSIONS]。
- 本地、Quality Profile、Hook 与 CI 的覆盖矩阵：

  | 检查 | 权威命令或配置 | 本地 / Quality | CI / 远端强制 | 环境差异与限制 |
  | --- | --- | --- | --- | --- |
  | [实际检查] | [定义路径与入口] | [已配置 / 已执行 / 未执行] | [已执行 / required / 未核实] | [工作目录、工具版本、restore 源、服务或 skip] |

  不在此复制机械阈值；用实际配置证明启用范围。CI 绿色不等于测试或 analyzer 已执行，
  也不等于分支保护已设为必选。尚缺的工具、门禁和源码基线修复先列为待批准方案。
- 当前不可在本机或 CI 执行的检查、原因和补做条件：
  [KNOWN_UNEXECUTED_OR_BLOCKED_CHECKS]。

本机通过和远端 CI 通过必须分别报告；平台缺失、工具缺失、`skip`、权限不足或零测试
不得写成通过。检查范围和证据要求变化时同步更新本文件与 Quality Profile。

## 5. 门禁覆盖与采纳状态

| 规则与权威来源 | 影响路径 | 原生检查或语义拥有者 | 义务 | 实际状态与证据 |
| --- | --- | --- | --- | --- |
| [实际规则及定义路径] | [适用路径] | [已有命令定义或 Reviewer] | required / advisory / not-applicable / proposed | executed / configured / unavailable / not-configured，附原因或原始证据 |

这是规则与能力索引，不是新配置 Schema、Task 队列或逐 Run 账本。`required` 来自
实际项目策略，`proposed` 仍待批准；配置存在不等于已执行，不适用必须有具体理由。
新工具、规则或门禁不能通过文档同步隐式采纳，也不能把已有必需检查改为 advisory。

按实际风险覆盖：基础格式/lint/类型/构建/测试；治理引用与 manifest/solution 成员；
明确的架构依赖/循环/公开类型边界；公开 API/schema/生成物及包/锁文件兼容；
密钥/依赖/安全分析；干净 checkout、宿主安装/恢复与负向契约测试。
没有可信自动化机制的语义规则由 Review/ADR 等已有拥有者判断，不能虚构脚本或快照。
不适用或未采纳的控制只说明原因与后续方案，不为所有项目安装一套通用工具。

Quality 与 CI 复用项目原生脚本、manifest 或任务入口，非修改检查与修复命令分开。
CI 的触发条件、路径过滤、矩阵与合法 skip 必须覆盖实际义务；存在必选汇总状态时，
核对失败、缺失与不适用如何汇总，以及远端是否真的要求该状态。一个绿色 Job 不能
代替未执行的必需检查。测试发现与有效断言见测试策略，Harness 验证层次见对应文档。
