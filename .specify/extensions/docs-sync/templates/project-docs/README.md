<!--
初始化模板：由 speckit.delivery.init 按已核实项目事实实例化到目标项目的文档规则
入口（默认 docs/README.md）。写入前删除本注释，替换全部 [占位符]；不存在的目录或
规则应删除，不要创建空页面或假命令。
-->

# [PROJECT_NAME] 文档规则

本文件拥有项目的文档布局、入口、维护与索引规则；`AGENTS.md` 和
`.specify/memory/constitution.md` 引用本文件，不重复定义。ADR 的编号、状态、批准
与替代规则由 `docs/decisions/README.md` 拥有。

## 1. 文档布局与职责

项目事实以实际代码、manifest、CI 和可验证输出为准。长期共享知识按下列归属放置；
没有真实内容的目录不创建：

| 路径 | 拥有 | 不应包含 |
| --- | --- | --- |
| `[PROJECT_README_PATHS]` | 项目入口和索引：目标、最短可用路径、能力或文档地图、兼容性摘要 | 发布历史、长篇细节、重复手册 |
| `docs/README.md` | 文档规则、入口说明与阅读路径 | 与权威文档重复的第二份说明 |
| `docs/architecture/` | 组件边界、依赖方向、资源所有权、仓库地图、测试边界 | 单次任务流水账、未决推测 |
| `docs/development/` | 质量命令、CI 与门禁、语言或框架约定、环境与迁移说明 | 仅写在 Markdown 的机械规则、未经验证的假命令 |
| `docs/decisions/README.md` 和 `docs/decisions/` | ADR 索引、状态与长期架构决定 | 被本地 `specs/` 或会话替代的临时规划 |
| `[PROJECT_ADDITIONAL_DOC_PATHS_OR_NONE]` | [按项目实际的文档责任] | [明确不适用的内容] |

如果项目采用不同的目录，只保留一套路径契约，并同步更新本表、Docs Sync 的
`readme_docs_root`/`source_roots`、Delivery 和 Decision 的 ADR 根、Quality 的
`policy_sources` 以及入口引用。

### 默认目录与命名契约

```text
docs/
├── README.md
├── architecture/
│   └── repository-map.md
├── development/
│   ├── quality-gates.md
│   ├── python-conventions.md
│   ├── typescript-conventions.md
│   ├── csharp-conventions.md
│   ├── go-conventions.md
│   ├── java-conventions.md
│   └── rust-conventions.md
├── decisions/
│   ├── README.md
│   └── NNNN-<slug>.md
└── operations/                 # 可选，仅有实际部署或运维内容时创建
```

- 固定目录名使用小写：`architecture`、`development`、`decisions`；
  `docs/operations/` 仅在项目有真实运维内容时创建。不要创建没有内容的目录或占位页。
- 文件名使用小写 kebab-case，一页拥有一个主题。架构地图默认
  `architecture/repository-map.md`，质量入口默认 `development/quality-gates.md`。
- 语言约定固定在 `docs/development/`，命名为 `<language>-conventions.md`：
  `python-conventions.md`、`typescript-conventions.md`（TypeScript/JavaScript）、
  `csharp-conventions.md`（C#/.NET）、`go-conventions.md`、
  `java-conventions.md`、`rust-conventions.md`。只创建项目实际使用语言的文档；
  多语言项目按语言分文件，不把互不相关的语言规则堆在一个文件里。
- ADR 使用四位递增编号和描述性 slug：`NNNN-<slug>.md`，编号不复用，历史不改写。
- `docs/README.md` 与 `docs/decisions/README.md` 是必需的规则和索引入口；
  `repository-map.md`、`quality-gates.md` 与语言约定仅在有可核实项目事实或对应
  语言时创建。需要其他主题页时沿用同一 kebab-case 命名并放在对应目录，例如
  `architecture/boundaries.md`、`architecture/testing-policy.md`、
  `development/code-style.md`，只在有真实内容时创建。文件或目录改名时，同时更新
  README 文档地图、Docs Sync 配置、Delivery/Decision/Quality 引用和相关链接，
  不能保留悬空引用。

## 2. README 契约

- README 是入口和索引，不是日志。一个事实只由一个文档拥有；入口保留简短声明、
  最短可用路径和相关权威文档的链接。
- 只描述当前行为。版本历史、迁移记录和发布说明放入 CHANGELOG 或对应文档，不在
  README 写“自某版本起”式发布流水。
- 修改按以下顺序：重写已经拥有该事实的章节；把细节移到 `docs/` 并在入口保留一行
  索引和链接；只有当没有章节拥有该事实时才新增章节，并在同一改动中更新目录或索引。
- 不追加尾部段落，不重复已有表格，不新增没有从入口 README 或其索引可达的长期文档。
  `docs/` 下每个实际存在的新页面都必须登记在适用的入口 README 中。
- 遵循 `.specify/extensions/docs-sync/docs-sync-config.yml` 中的 `readme_paths`、
  `readme_max_lines`、`readme_sections` 和 `readme_docs_root`。提高行数预算或固定
  章节列表是需要审核的策略变更，不是普通排版调整。
- 项目声明多个语言版本入口 README（[PROJECT_BILINGUAL_README_RULE_OR_NONE]）时，
  状态、示例、配置、命令、限制和导航必须对齐并互相链接；安装器或固定上游内容的
  来源约定不自动改写。
- `README_STRUCTURE` 由 `.specify/extensions/docs-sync/scripts/readme_structure.py`
  按配置校验。`required` 下结构阻断会阻止完成，`auto` 报告缺口但不阻断，`off`
  明确报告不检查或 not-applicable；不要用宽松配置掩盖失效链接或未登记页面。

## 3. 内容与维护

- 先写使用者需要的用途、状态、最短可用示例和限制，再写维护者需要的边界、目录、
  开发、测试和发布信息。
- 未实现能力标为计划，未执行检查标为未执行，blocked 和外部环境限制如实说明。
  不保留空模板、失效链接、占位命令或无依据的验证结论。
- 变更 API、事件、配置、依赖、权限、迁移或命令时同步相关文档与契约；变更架构、
  安全或长期依赖决策时更新 ADR。
- 机械规则必须落到项目原生工具配置和真实质量入口，不能只写在 Markdown；语义规则
  由 Standards Review、Simplify 或 ADR 拥有，并在 Quality 配置中记录明确拥有者。
- 生成文档必须从真实来源重新生成，不手工编辑生成投影，也不维护第二份权威定义。
- 文档和交付证据不得包含密钥、令牌、私有连接信息、真实用户或生产数据以及本机私有
  路径；示例使用合成或脱敏内容。
- 共享文档不得依赖被 Git 忽略的 `specs/`、Feature 指针、运行缓存或会话记录。长期
  需求进入正式文档，决策进入 ADR，实际验收进入原生 Evidence 或项目约定的持久记录。
- [PROJECT_SPECIFIC_DOCUMENTATION_RULES_OR_NONE]

## 4. 架构决策

ADR 默认位于 `docs/decisions/`；编号、描述性文件名、背景和取舍记录、状态、批准、
索引及替代规则由 `docs/decisions/README.md` 单独拥有。新增或改变 ADR 时同时更新
索引、相关架构和开发文档以及 Delivery、Decision 配置中的 ADR 根。

## 5. 验证

文档与规则改动至少核对实际 diff、文档结构和本地链接、适用的多语言一致性、
`git diff --check`，以及项目配置的真实检查入口。无法执行的结构守卫或链接检查必须
标为未执行并说明原因，不能写成通过。实际命令、参数和平台限制由项目质量说明与已安装
Docs Sync 契约拥有。
