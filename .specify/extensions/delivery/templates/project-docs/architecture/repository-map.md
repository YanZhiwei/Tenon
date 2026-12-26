<!--
初始化模板：由 speckit.delivery.init 从已核实的目录、manifest、入口和依赖事实
实例化到 docs/architecture/repository-map.md。写入前删除本注释，替换全部 [占位符]；
无法确认的职责或规划能力写为 UNRESOLVED 或删除，不要猜测。
-->

<!-- sd-governance: repository-map@1 -->
# [PROJECT_NAME] 仓库地图

本文件是长期架构地图，记录当前真实结构和阅读路径；产品目标与最短启动方式在入口
`README.md`，跨功能原则在 `.specify/memory/constitution.md`，决策背景在
`docs/decisions/`，文档整体规则在 `docs/README.md`。

<!-- sd-section: structure-and-ownership -->
## 1. 当前结构与职责

| 路径 | 职责 | 边界或不负责 | 主要入口 |
| --- | --- | --- | --- |
| `[PRIMARY_SOURCE_ROOT]` | [已核实的职责] | [明确不负责的内容] | [入口、公开导出或命令] |
| `[TEST_ROOT]` | [测试类型与范围] | [不在该目录承载的测试] | [实际运行方式] |
| `[DOCS_OR_SCHEMA_ROOT]` | [契约、迁移或文档职责] | [不是权威来源的副本] | [消费者或检查] |

按实际仓库填写，删除不适用行。局部模块的职责以其拥有文档为准，不在本表复制完整
模块手册。

<!-- sd-section: dependencies-and-boundaries -->
## 2. 依赖方向、数据与外部边界

- 模块和层级的依赖方向：[VERIFIED_DEPENDENCY_RULES_AND_PATHS]。
- 公共契约拥有者（API、事件、配置、schema）：[PUBLIC_CONTRACT_OWNERS]。
- 持久化、缓存与数据所有权：[DATA_STORES_AND_OWNERSHIP]。
- 外部服务、模型或第三方系统适配边界：[EXTERNAL_ADAPTER_BOUNDARIES]。
- 后台任务、并发和资源生命周期拥有者：[RUNTIME_AND_RESOURCE_OWNERS]。

只记录已经由 manifest、导入关系、代码或权威文档核实的边界。未确定的架构选择链接
到 Proposed ADR 或明确标为未决，不能写成既定实现。

<!-- sd-section: reading-paths -->
## 3. 角色化阅读路径

| 角色或任务 | 先读 | 再看 | 验证与核对 |
| --- | --- | --- | --- |
| 新贡献者或 Agent | `README.md`、`AGENTS.md`、Constitution | 本文件、`docs/README.md` | 实际质量入口与仓库状态 |
| 架构或边界变更 | 本文件、相关 ADR、架构文档 | 受影响模块及消费者 | 架构审查、兼容性与迁移证据 |
| 日常实现与缺陷修复 | 适用语言约定与 `docs/development/quality-gates.md` | 相关模块和测试 | 格式、lint、类型、测试与专项检查 |
| 交付与发布 | `docs/development/quality-gates.md`、ADR 索引 | CI、证据与发布文档 | 实际运行结果、未覆盖范围与授权 |

<!-- sd-section: gaps-and-plans -->
## 4. 当前缺口与规划

- [KNOWN_ARCHITECTURE_GAPS_OR_UNRESOLVED_DECISIONS]。
- [PLANNED_AREAS_AND_REFERENCES]：明确标为计划，不把规划目录写成现有能力。

没有缺口时写“当前没有已记录的架构缺口”，并在架构变化时同步更新本文件。
