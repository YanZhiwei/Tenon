# Tenon 文档规则

本文件只拥有 Tenon 的文档布局、入口与维护规则；工程原则由
`.specify/memory/constitution.md` 拥有，Agent 操作由 `AGENTS.md` 拥有，架构与质量事实
由下列文档各自拥有，不在本文件重复定义。

## 1. 文档所有权

每个事实只由一个文档拥有，其他文档只链接、不复制定义：

| 路径 | 唯一拥有 | 不负责 |
| --- | --- | --- |
| `README.md`、`README.en.md` | 双语项目入口：定位、能力/包清单、快速开始、使用示例、示例项目与构建发布摘要 | 架构细节、逐条质量规则、发布历史 |
| `docs/architecture.md` | 架构定位、周边关系、分层与设计取舍、关键设计决策、非目标与新增能力清单 | 当前文件清单与命令 |
| `docs/architecture/repository-map.md` | 当前项目分组与文件地图、公共契约/数据/外部边界、运行时边界、阅读路径、已知缺口 | 完整设计论证 |
| `docs/development/quality-gates.md` | 实际质量命令、工具配置映射、规则拥有者、SDD 交付门禁、CI 与限制 | 语言语义规则的定义 |
| `docs/development/testing-policy.md` | 测试分层、发现/选择、夹具与外部环境隔离、回归验收策略 | 工程原则定义、机械命令清单或每次 Run 的流水账 |
| `docs/development/harness.md` | 编码宿主入口、指令可达性、共享文件、安装恢复与验证能力 | 原生 Delivery 状态机、测试配方或单次运行日志 |
| `docs/development/csharp-conventions.md` | C# 类型、注册模式、EF Core/多租户、异步资源与测试语义约定 | 命令清单与机械规则第二份定义 |
| `docs/decisions/README.md` 与 `docs/decisions/` | ADR 编号、状态、批准与替代规则及索引 | 临时规划、任务队列 |
| `openspec/` | 现行行为规格（`specs/`）与历史变更归档（`changes/archive/`） | 长期共享规则的第二份定义 |
| `docs/README.md` | 文档布局、入口、维护、README 契约与索引规则 | 项目架构或质量事实 |

## 2. 目录与命名契约

```text
README.md / README.en.md          # 双语入口，内容对齐并互链
docs/
├── README.md
├── architecture.md               # 架构设计与取舍
├── architecture/
│   └── repository-map.md
├── development/
│   ├── quality-gates.md
│   ├── testing-policy.md
│   ├── harness.md
│   ├── verification-map.md       # 存在可核实用户入口时才创建（当前不创建）
│   └── csharp-conventions.md
└── decisions/
    ├── README.md
    └── NNNN-<slug>.md
openspec/
├── specs/                        # 现行行为规格
└── changes/archive/              # 历史变更归档
```

- 固定目录名小写；不创建空目录或占位页。只有出现真实部署/运维内容时才创建
  `docs/operations/`（当前不存在）。`docs/development/verification-map.md` 只在存在
  可核实、可隔离且可清理的用户入口时创建；当前项目没有这种入口，因此不创建占位页。
- 文件名使用小写 kebab-case，一页一个主题；当前活跃源码语言为 C#/.NET，语言约定
  固定为 `docs/development/csharp-conventions.md`。
- ADR 使用四位递增编号与描述性 slug（`NNNN-<slug>.md`）；编号不复用，已接受决定
  不改写历史。
- 既有架构设计由 `docs/architecture.md` 拥有；`docs/architecture/repository-map.md`
  只记录当前结构和缺口，不复制设计论证。

## 3. README 契约

- `README.md`（简体中文）与 `README.en.md`（English）是双语配对；能力、示例、配置、
  命令、限制和导航必须对齐并互相链接。两者只描述当前行为，版本历史与迁移记录放入
  对应文档或 `openspec/` 归档。
- README 是入口与索引，不是日志。同一事实只出现于一个章节；详细规则放 `docs/`
  并在现有位置保留链接，不追加尾部段落、不重复已有表格，不新增不可从入口到达的
  长期文档。
- 修改顺序：先重写拥有该事实的章节；需要展开时迁移到 `docs/` 并链接；只有无章节
  拥有该事实时才新增章节，同时更新目录或索引。
- 文档同步配置在 `.specify/extensions/docs-sync/docs-sync-config.yml`：入口 README
  为 `README.md`、`README.en.md`，文档根为 `docs`，无行数预算与固定章节列表；
  `package_readme` 与 `project_readme` 均为 `required`。
- 结构守卫（`.specify/extensions/docs-sync/scripts/readme_structure.py`）检查重复
  标题、陈旧目录、发布流水措辞、本地链接与新增 `docs/` 页面登记；`required` 下结构
  阻断阻止完成。具体命令与前提由 `docs/development/quality-gates.md` 拥有。

## 4. 内容维护规则

- 先写使用者需要的用途、状态、最短可用示例与限制，再写维护者需要的边界、目录、
  开发、测试与发布信息。
- 未实现能力标为计划，未执行检查标为未执行，blocked 和环境限制如实说明；不保留空
  模板、失效链接、占位命令或无依据的验证结论。
- 变更 API、配置、依赖、权限、迁移或命令时同步受影响的拥有文档；架构/长期依赖
  变化更新 `docs/architecture.md` 或 ADR。
- 机械规则必须落到原生工具配置与质量门，不能只写在 Markdown；语义规则由 Standards
  Review、Simplify 或 ADR 拥有，并在 Quality 配置中记录 owner。
- 当前没有 Docs Sync 生成器（`enabled: false`）；若引入生成器，必须同时配置来源、
  生成根与校验命令，不手工编辑生成投影或维护双份权威定义。
- 文档与证据不得包含密钥、令牌、私有连接信息、真实用户/生产数据或本机私有路径。
- 共享文档不得依赖被忽略的 `specs/`、Feature 指针、运行缓存或会话记录；长期需求
  进入正式文档，决策进入 ADR，实际验收进入原生 Evidence 或项目约定的持久记录。

## 5. 验证

文档改动核对实际 diff、README 结构守卫、本地链接、中英文一致性、`git diff --check`
与新文件空白/换行。验证命令以 `docs/development/quality-gates.md` 为准；无法执行的
检查标为未执行并说明原因。
