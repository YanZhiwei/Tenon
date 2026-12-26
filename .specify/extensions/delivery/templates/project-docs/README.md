<!--
初始化模板：由 speckit.delivery.init 按已核实项目事实实例化到目标项目的文档规则
入口（默认 docs/README.md）。写入前删除本注释，替换全部 [占位符]；不存在的目录或
规则应删除，不要创建空页面或假命令。
-->

<!-- sd-governance: documentation@5 -->
# [PROJECT_NAME] 文档规则

本文件拥有项目的文档布局、入口、维护与索引规则；`AGENTS.md` 和
`.specify/memory/constitution.md` 引用本文件，不重复定义。ADR 的编号、状态、批准
与替代规则由 `docs/decisions/README.md` 拥有。

<!-- sd-section: layout-and-ownership -->
## 1. 文档布局与职责

项目事实以实际代码、manifest、CI 和可验证输出为准。长期共享知识按下列归属放置；
没有真实内容的目录不创建：

| 路径 | 拥有 | 不应包含 |
| --- | --- | --- |
| `AGENTS.md` 或项目实际 Agent 入口 | 阅读顺序、授权边界、交付入口与规则链接 | 重复的工程原则、质量命令、架构或语言规则 |
| `.specify/memory/constitution.md` | 跨功能工程原则、绑定约束、例外与修订治理 | 易变的项目数量、依赖清单、命令或实现地图 |
| `[PROJECT_README_PATHS]` | 项目入口和索引：目标、最短可用路径、能力或文档地图、兼容性摘要 | 发布历史、长篇细节、重复手册 |
| `docs/README.md` | 文档规则、入口说明与阅读路径 | 与权威文档重复的第二份说明 |
| `docs/architecture/` 和已存在的架构文档 | 组件边界、依赖方向、设计取舍和实现地图，按主题明确唯一拥有者 | 第二份冲突的架构定义、单次任务流水账、未决推测 |
| `docs/architecture/boundaries.md` 或已有等价文档 | 当前生效的架构规则及其来源、范围与验证 | 重复保存 ADR 的决策背景和取舍 |
| `docs/development/` | 质量命令、CI 与门禁、语言或框架约定、环境与迁移说明 | 仅写在 Markdown 的机械规则、未经验证的假命令 |
| `docs/development/code-governance.md` 或已有等价文档 | 跨语言设计、重构与长期代码维护规则 | 重复的宪法原则、语言和分析器配置 |
| `docs/development/technical-debt.md` 或已有等价文档 | 已采纳的基线比较、例外与退出策略 | 问题跟踪器中的逐项状态或已复制的基线数据 |
| `docs/development/testing-policy.md` 或已有等价文档 | 测试分层、发现与选择、夹具隔离和回归验收 | 重复的宪法原则、命令表或逐 Run 结果 |
| `docs/development/harness.md` 或已有等价文档 | 实际宿主入口、指令可达性、共享文件、恢复前提与工具能力 | 第二套授权规则、状态机或未经执行的能力声明 |
| `docs/development/verification-map.md` 或已有等价文档 | 面向用户的可重现验证场景、入口覆盖、观察结果和清理配方 | 第二套测试策略、逐 Run 证据或交付状态机 |
| `docs/decisions/README.md` 和 `docs/decisions/` | ADR 索引、状态与长期架构决定 | 被本地 `specs/` 或会话替代的临时规划 |
| `[PROJECT_ADDITIONAL_DOC_PATHS_OR_NONE]` | [按项目实际的文档责任] | [明确不适用的内容] |

如果项目采用不同的目录，同步更新本表、入口引用、现有 ADR 根和已采用工具中
实际引用这些目录的配置。保留项目已有的权威路径。

已有架构文档拥有设计定位与取舍时，`repository-map.md` 只维护经源码、manifest、
solution/workspace 核实的当前路径和实现地图，并引用已有设计来源。发现文档互相
定义同一规则时，先明确拥有者，再将消费者改为链接；不以复制模板或追加章节消除漂移。

<!-- sd-section: directory-and-naming -->
### 默认目录与命名契约

```text
docs/
├── README.md
├── architecture/
│   └── repository-map.md
├── development/
│   ├── quality-gates.md
│   ├── testing-policy.md
│   ├── harness.md
│   ├── verification-map.md   # 有可核实用户场景时按需创建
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
- 测试策略默认 `development/testing-policy.md`，Harness 契约默认
  `development/harness.md`。只根据实际测试/代码或已确认语言、已安装 integration
  建立事实与限制；已有等价文档保留原路径，不因默认文件名不同重复创建。
  宿主安装、入口发现、真实执行与未验证能力分别说明。
- 如果项目存在 CLI、API、Web、Desktop 或其他实际用户入口，并且需要可重跑的用户
  路径验收，使用 `development/verification-map.md` 维护场景配方。它是条件性页面；
  没有可核实入口或驱动方式时不创建空页。Harness 记录如何启动和驱动，Verification
  Map 记录用户路径与可观察结果，每次交付的 PR/MR、CI 与验收记录承载实际运行结果。
- ADR 使用四位递增编号和描述性 slug：`NNNN-<slug>.md`，编号不复用，历史不改写。
- `docs/README.md` 与 `docs/decisions/README.md` 是必需的规则和索引入口；
  `repository-map.md`、`quality-gates.md` 与语言约定仅在有可核实项目事实或对应
  语言时创建。需要其他主题页时沿用同一 kebab-case 命名并放在对应目录，例如
  `architecture/boundaries.md`、`development/code-governance.md`、
  `development/technical-debt.md`，只在适用且没有等价拥有者时创建。文件或目录改名时，同时更新
  README 文档地图、Delivery 和 Decision 的适用引用，以及已采用的 Quality 或 Docs Sync
  配置中实际受影响的路径。

公共 API/包/schema 存在时才考虑 `development/compatibility.md`；有真实信任、数据
或工具边界时才考虑 `security/threat-model.md`；有真实运维或恢复需求时才考虑
`operations/recovery.md`。依赖规则按现有架构拥有者维护，必要时再拆独立页。
这些是条件性主题，不是必建目录；既有路径与项目批准优先。必需文档与检查的缺失
按项目策略报告，未采纳的可选页面不能单凭文件名缺失阻断。

<!-- sd-section: readme-contract -->
## 2. README 契约

- README 是入口和索引，不是日志。一个事实只由一个文档拥有；入口保留简短声明、
  最短可用路径和相关权威文档的链接。
- 入口不能只剩链接：应保留项目介绍、当前背景与具体问题、最小可用示例、使用/集成
  导航和开发者入口。新建或明确重构时按介绍、背景、快速开始、使用、兼容与限制、
  开发、贡献、文档地图、发布/版本、许可证组织；已有等价章节保留，不强制改标题。
  背景解释当前问题与设计理由，不编造起源故事、指标或生产成熟度。
- 只描述当前行为。版本历史、迁移记录和发布说明放入 CHANGELOG 或对应文档，不在
  README 写“自某版本起”式发布流水。
- 修改按以下顺序：重写已经拥有该事实的章节；把细节移到 `docs/` 并在入口保留一行
  索引和链接；只有当没有章节拥有该事实时才新增章节，并在同一改动中更新目录或索引。
- 不追加尾部段落，不重复已有表格，不新增没有从入口 README 或其索引可达的长期文档。
  `docs/` 下每个实际存在的新页面都必须登记在适用的入口 README 中。
- README 路径、行数预算与必需章节采用项目已批准的规则。项目采用 Docs Sync 时，
  这些设置从 `.specify/extensions/docs-sync/docs-sync-config.yml` 读取。变更行数预算或
  必需章节属于项目策略调整。
- 项目声明多个语言版本入口 README（[PROJECT_BILINGUAL_README_RULE_OR_NONE]）时，
  状态、示例、配置、命令、限制和导航必须对齐并互相链接；安装器或固定上游内容的
  来源约定不自动改写。
- 中英文共用经核实的事实来源，介绍/背景、能力/非目标、版本/前提、默认值、示例行为、
  开发入口和许可证不能分叉；代码/API/命令标识保持字面，各文件独立检查目录锚点。
  只为已采纳的双语范围维护对应文件；保留有意的跳转页，不给无关包批量新建翻译。
  结构检查通过不代表语义完整、示例真实可执行或双语事实一致。
- 图示按需放在已有读者章节：介绍后的整体架构、快速开始/使用的最短流程、
  开发指南中的真实依赖/时序，以及使用指南中的真实截图。小图优先 Mermaid；
  图的节点、关系与图注须来自实际代码/契约和权威文档，不能形成第二份架构定义。
  中英文结构和事实保持一致，仅翻译说明。模板占位骨架必须替换或删除；
  简单包缺图不阻断，不用生成图片冒充实际运行，不自动安装渲染器或上传资源。
- 使用项目已采用的 README 检查。采用 Docs Sync 时，由 `readme_structure.py` 按配置
  报告 `README_STRUCTURE`。`required` 的阻断项按项目规则处理，`auto` 报告缺口，
  `off` 记为不适用。检查仍需覆盖项目要求的链接可达性与文档登记。

<!-- sd-section: content-and-maintenance -->
## 3. 内容与维护

- 先写使用者需要的用途、状态、最短可用示例和限制，再写维护者需要的边界、目录、
  开发、测试和发布信息。
- 未实现能力标为计划，未执行检查标为未执行，blocked 和外部环境限制如实说明。
  不保留空模板、失效链接、占位命令或无依据的验证结论。
- 变更 API、事件、配置、依赖、权限、迁移或命令时同步相关文档与契约；变更架构、
  安全或长期依赖决策时更新 ADR。
- 机械规则由项目原生工具与检查入口执行。语义规则记录在实际拥有者处，例如项目评审
  规则或 ADR。采用 Quality 时，在它的配置中引用适用的规则来源。
- 生成文档必须从真实来源重新生成，不手工编辑生成投影，也不维护第二份权威定义。
- 文档和交付证据不得包含密钥、令牌、私有连接信息、真实用户或生产数据以及本机私有
  路径；示例使用合成或脱敏内容。
- [PROJECT_SPECIFIC_DOCUMENTATION_RULES_OR_NONE]

<!-- sd-section: delivery-artifact-handoff -->
### 从当次交付沉淀长期内容

完成当次工作前，从实际的 Spec、Plan、Tasks，以及 Bug 的 `assessment.md`、`fix.md`、
`test.md` 和代码差异中核对需要长期保留的变化，按下表更新现有资料。ADR 维护长期设计
约束及其理由，项目规则、产品文档、测试和 PR/MR 分别维护各自的事实。

| 需要长期保留的事实 | 维护位置 |
| --- | --- |
| 已确认的公开行为、接口、配置与限制 | 已有用户文档、接口契约或入口 README |
| 已接受的长期设计决定、理由与取舍 | `docs/decisions/` 或项目现有 ADR 根，处置规则见 ADR 索引 |
| 需要持续回归的验收场景 | 已有测试。需要人工或宿主驱动的可重跑场景同时关联验证地图 |
| 当次范围、验收结果、未覆盖项与实际 PR／CI 结果 | 同一 PR/MR 及其 CI 与仓库变更记录 |

Bug 修复后核对适用 ADR：恢复既有决定时保持记录；路径、验证或解释失实但决定不变时，
按授权修正对应说明；改变长期决定时，按 ADR 索引的提案、批准及替代规则处理。

`ephemeral` 下 `specs/` 和 `.specify/bugs/` 是本地工作材料，官方命令仍在原目录内读写。
运行、复验和交接尚需这些材料时保留它们。长期 ADR 和文档引用可共享的代码、契约、
测试或 PR/MR，不依赖被忽略的规划和 Bug 报告。完成知识交接后再按项目策略清理本地
材料。`tracked` 允许共享这些工作产物；已跟踪文件的迁移单独处理。

<!-- sd-section: architecture-decisions -->
## 4. 架构决策

ADR 默认位于 `docs/decisions/`；编号、描述性文件名、背景和取舍记录、状态、批准、
索引及替代规则由 `docs/decisions/README.md` 单独拥有。新增或改变 ADR 时核对
索引及受影响的架构、开发文档。ADR 根目录迁移时，同步更新 Delivery、Decision
及其他适用配置中的路径。

<!-- sd-section: verification -->
## 5. 验证

文档与规则改动至少核对实际 diff、文档结构和本地链接、适用的多语言一致性、
`git diff --check`，以及项目配置的真实检查入口。无法执行的结构守卫或链接检查必须
标为未执行并说明原因。实际命令、参数和平台限制由既有项目检查拥有者维护。
