# Tenon 文档规则

本文件拥有项目的文档布局、入口、维护与索引规则；`AGENTS.md` 和
`.specify/memory/constitution.md` 引用本文件，不重复定义。ADR 的编号、状态、批准
与替代规则由 `docs/decisions/README.md` 拥有。

## 1. 文档布局与职责

项目事实以实际代码、manifest、CI 和可验证输出为准。长期共享知识按下列归属放置；
没有真实内容的目录不创建：

| 路径 | 拥有 | 不应包含 |
| --- | --- | --- |
| `README.md`、`README.en.md` | 双语项目入口和索引：目标、设计原则、最短可用路径、能力或文档地图、兼容性摘要 | 发布历史、长篇细节、重复手册 |
| `docs/architecture.md` | 现有架构设计与取舍：定位边界、分层与依赖方向、关键设计决策、工程约定、非目标与已知取舍 | 单次任务流水账、未决推测 |
| `docs/architecture/repository-map.md` | 当前仓库地图、模块职责、公共契约拥有者、外部边界与阅读路径 | 与 `architecture.md` 重复的完整设计手册 |
| `docs/development/quality-gates.md` | 实际质量命令、CI 与门禁、环境限制与未覆盖范围 | 仅写在 Markdown 的机械规则、未经验证的假命令 |
| `docs/development/csharp-conventions.md` | C# 与 .NET 语义约定 | 机械格式规则的第二份定义 |
| `docs/decisions/README.md` 与 `docs/decisions/` | ADR 索引、状态、批准与替代规则、长期架构决定 | 被本地 `specs/` 或会话替代的临时规划 |
| `openspec/` | 现行行为规格与历史变更归档（提案、设计、规格、任务） | 与长期文档重复的第二份权威规则 |
| `docs/README.md` | 文档规则、入口说明与阅读路径 | 与权威文档重复的第二份说明 |

### 目录与命名契约

```text
README.md / README.en.md          # 双语入口，内容对齐并互链
docs/
├── README.md
├── architecture.md               # 现有架构设计与取舍
├── architecture/
│   └── repository-map.md
├── development/
│   ├── quality-gates.md
│   └── csharp-conventions.md
└── decisions/
    ├── README.md
    └── NNNN-<slug>.md
openspec/
├── specs/                        # 现行行为规格
└── changes/archive/              # 历史变更归档
```

- 固定目录名使用小写：`architecture`、`development`、`decisions`；不创建空目录或
  占位页。
- 文件名使用小写 kebab-case，一页拥有一个主题。语言约定固定在 `docs/development/`
  下，当前唯一活跃语言为 C#/.NET，使用 `csharp-conventions.md`。
- ADR 使用四位递增编号和描述性 slug：`NNNN-<slug>.md`，编号不复用，历史不改写。
- `docs/operations/` 仅在出现真实部署或运维内容时创建；当前不存在。

## 2. README 契约

- `README.md`（简体中文）与 `README.en.md`（English）是双语入口配对；两者状态、
  示例、配置、命令、限制和导航必须对齐并互相链接。
- README 是入口和索引，不是日志。一个事实只由一个文档拥有；入口保留简短声明、
  最短可用路径和相关权威文档的链接。
- 只描述当前行为。版本历史、迁移记录和发布说明放入 CHANGELOG 或对应文档，不在
  README 写「自某版本起」式发布流水；当前无独立 CHANGELOG，重大变更以 `openspec/`
  归档与提交说明记录。
- 修改按以下顺序：重写已经拥有该事实的章节；把细节移到 `docs/` 并在入口保留一行
  索引和链接；只有当没有章节拥有该事实时才新增章节，并在同一改动中更新目录或索引。
- 不追加尾部段落，不重复已有表格，不新增没有从入口 README 或其索引可达的长期文档。
  `docs/` 下每个实际存在的新页面都必须登记在适用的入口 README 中。
- 遵循 `.specify/extensions/docs-sync/docs-sync-config.yml` 中的 `readme_paths`
  （`README.md`、`README.en.md`）、`readme_max_lines`（当前未设置）、
  `readme_sections`（当前为空，无固定章节顺序）和 `readme_docs_root`（`docs`）。
  提高行数预算或固定章节列表是需要审核的策略变更，不是普通排版调整。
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
- 当前不存在 Docs Sync 生成器（`docs-sync-config.yml` 中 `enabled: false`）；若未来
  引入生成器，必须同时配置 `generated_roots`、`manifest`、`sync_command` 和
  `verify_command`，不得手工维护双份权威定义。

## 4. 架构决策

ADR 位于 `docs/decisions/`；编号、描述性文件名、背景和取舍记录、状态、批准、
索引及替代规则由 `docs/decisions/README.md` 单独拥有。新增或改变 ADR 时同时更新
索引、相关架构和开发文档以及 Delivery、Decision 配置中的 ADR 根。

## 5. 验证

文档与规则改动至少核对实际 diff、文档结构和本地链接、中英文 README 一致性、
`git diff --check`，以及项目配置的真实检查入口。无法执行的结构守卫或链接检查必须
标为未执行并说明原因，不能写成通过。实际命令、参数和平台限制由
`docs/development/quality-gates.md` 与已安装 Docs Sync 契约拥有。

结构守卫命令（从仓库根执行）：

```bash
python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs
```
