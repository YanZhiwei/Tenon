# Tenon 文档规则

本文件拥有 Tenon 的文档布局、入口、维护与索引规则；`AGENTS.md` 与
`.specify/memory/constitution.md` 引用本文件。ADR 的编号、状态、批准与替代规则由
`docs/decisions/README.md` 拥有。

## 1. 文档布局与职责

项目事实以实际代码、项目文件、CI 和可验证输出为准。长期共享知识按下列归属放置；
没有真实内容的目录不创建：

| 路径 | 拥有 | 不应包含 |
| --- | --- | --- |
| `README.md`、`README.en.md` | 双语入口：定位、设计原则、最短可用路径、能力/包清单、使用示例、项目结构、示例与构建发布摘要 | 发布历史、长篇架构细节、重复手册 |
| `docs/architecture.md` | 架构设计与取舍：定位边界、周边仓库、分层依赖、关键设计决策、工程约定、非目标和新增能力清单 | 单次任务流水账、未决推测 |
| `docs/architecture/repository-map.md` | 当前仓库地图：模块分组与职责、公共契约/数据/外部边界、阅读路径、已知缺口 | 与 `architecture.md` 重复的完整设计推导 |
| `docs/development/quality-gates.md` | 本地构建/测试命令、质量规则拥有者、SDD 交付门禁、CI 与已知限制 | 仅写在 Markdown 的机械规则、未经验证的假命令 |
| `docs/development/csharp-conventions.md` | C#/.NET 类型、注册模式、并发、数据与测试语义约定 | 机械格式规则的第二份定义 |
| `docs/decisions/README.md` 与 `docs/decisions/` | ADR 索引、状态、批准与替代规则、长期架构决定 | 被本地 `specs/` 或会话替代的临时规划 |
| `openspec/` | 现行行为规格（`specs/`）与历史变更归档（`changes/archive/`） | 与长期文档冲突的第二份权威规则 |
| `docs/README.md` | 文档规则、入口说明与阅读路径 | 重复其他权威文档的内容 |

### 目录与命名契约

```text
README.md / README.en.md          # 双语入口，内容对齐并互链
docs/
├── README.md
├── architecture.md               # 架构设计与取舍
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
  占位页。`docs/operations/` 仅在出现真实部署/运维内容时创建，当前不存在。
- 文件名使用小写 kebab-case，一页拥有一个主题。当前唯一活跃源码语言是 C#/.NET，
  语言约定固定为 `docs/development/csharp-conventions.md`。
- ADR 使用四位递增编号和描述性 slug：`NNNN-<slug>.md`；编号不复用，已接受决定的
  历史不改写。
- `docs/architecture.md` 是已有架构设计主文档；`docs/architecture/repository-map.md`
  只维护当前结构地图与缺口，不复制架构取舍全文。

## 2. README 契约

- `README.md`（简体中文）与 `README.en.md`（English）是双语入口配对；两者状态、
  示例、配置、命令、限制和导航必须对齐并互相链接。
- README 是入口和索引，不是日志。同一事实只由一个文档拥有；README 保留能力表、
  最短可用路径和链接，长篇细节放在 `docs/` 并由 README 索引。
- 只描述当前行为；版本历史、迁移记录和发布说明放入对应文档或 `openspec/` 归档，
  不写「自某版本起」式发布流水。当前没有独立 CHANGELOG。
- 修改顺序：先重写拥有该事实的章节；需要展开时移到 `docs/` 并在现有索引位置保留
  链接；不追加尾部段落，不重复已有表格，不新增没有从入口 README 可达的长期文档。
- 遵循 `.specify/extensions/docs-sync/docs-sync-config.yml`：`readme_paths` 为
  `README.md` 与 `README.en.md`，`readme_docs_root` 为 `docs`，
  `readme_max_lines` 未设置，`readme_sections` 为空（无固定章节列表）。
  `package_readme` 与 `project_readme` 均为 `required`。
- `README_STRUCTURE` 由 `.specify/extensions/docs-sync/scripts/readme_structure.py`
  校验：检查重复标题、陈旧目录、发布流水措辞、本地链接和新增 `docs/` 页面登记。
  `required` 下结构阻断阻止完成；不得用宽松配置掩盖失效链接或未登记页面。

## 3. 内容与维护

- 先写使用者需要的用途、状态、最短可用示例和限制，再写维护者需要的边界、目录、
  开发、测试与发布信息。
- 未实现能力标为计划，未执行检查标为未执行，blocked 和环境限制如实说明；不保留空
  模板、失效链接、占位命令或无依据的验证结论。
- 变更 API、事件、配置、依赖、权限、迁移或命令时同步相关文档与契约；变更架构、
  安全或长期依赖决策时更新 ADR 或 `docs/architecture.md`。
- 机械规则必须落到项目原生工具配置和真实质量入口，不能只写在 Markdown；语义规则
  由 Standards Review、Simplify 或 ADR 拥有，并在 Quality 配置中记录明确拥有者。
- 引入 Docs Sync 生成器前 `enabled` 保持 `false`；若引入生成器必须同时配置
  `generated_roots`、`manifest`、`sync_command` 和 `verify_command`，不手工编辑生成
  投影，也不维护第二份权威定义。
- 文档和交付证据不得包含密钥、令牌、私有连接信息、真实用户或生产数据以及本机私有
  路径；示例使用合成或脱敏内容。
- 共享文档不得依赖被 Git 忽略的 `specs/`、Feature 指针、运行缓存或会话记录。长期
  需求进入正式文档，决策进入 ADR，实际验收进入原生 Evidence 或项目约定的持久记录。

## 4. 架构决策

ADR 位于 `docs/decisions/`；编号、文件名、背景与取舍、状态、批准、索引和替代规则
由 `docs/decisions/README.md` 拥有。当前没有 ADR；既有架构取舍先记录在
`docs/architecture.md`，需要固化为长期决定时按该文件规则新增 ADR 并同步索引、架构
文档以及 Delivery/Decision 配置中的 ADR 根。

## 5. 验证

文档与规则改动至少核对实际 diff、README 结构守卫、本地链接、中英文一致性、
`git diff --check` 以及新文件内容/尾部空白；无法执行的结构或链接检查标为未执行并说明
原因，不能写成通过。实际命令和限制由 `docs/development/quality-gates.md` 拥有。

```bash
python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs
git diff --check
```
