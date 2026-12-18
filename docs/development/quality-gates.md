# Tenon 质量门

本文件拥有 Tenon 的实际检查入口、前提、责任边界和已知限制。语言语义约定见
`docs/development/csharp-conventions.md`，机械配置以 `src/.editorconfig`、
`src/common.props` 和项目文件为准。

## 1. 本地验收入口

从仓库根执行。`format`/`style`/`analyzers` 使用 `--no-restore`，需要先完成还原或
构建（质量 Profile 中 `build` 先运行；CI 显式执行 restore）：

| 范围 | 命令 | 前提 | 说明 |
| --- | --- | --- | --- |
| 构建、编译类型与 analyzer 错误 | `dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json` | .NET SDK 支持 `net9.0`（CI 使用 9.0.x；本机已验证 11.0.101 SDK） | 构建解决方案 56 个源码项目、12 个示例项目、3 个测试项目（共 71 个）；当前 0 错误、294 个警告（主要是可空性与 XML 注释）。`RestoreSources` 屏蔽与本项目无关的本地 NuGet 源配置 |
| 格式（空白与布局） | `dotnet format whitespace src/Tenon.sln --verify-no-changes --no-restore` | 已还原/构建；`src/.editorconfig` | 校验缩进、尾随空白、换行与 C# 布局；当前基线通过 |
| 代码样式 | `dotnet format style src/Tenon.sln --verify-no-changes --no-restore` | 同上 | 当前校验字段/属性/方法/事件访问不加 `this.` 等样式规则（`warning`）；`src/common.props` 启用 `EnforceCodeStyleInBuild` |
| 选定 Analyzer 规则 | `dotnet format analyzers src/Tenon.sln --verify-no-changes --no-restore --severity error` | 同上 | `src/.editorconfig` 将选定 .NET analyzer 规则设为 `error`：`CA1825`、`CA1849`、`CA1854`、`CA2016`、`CA2211`、`CA5350`、`CA5359`、`CA5364`；`dotnet build` 同样会因这些规则失败 |
| 单元测试 | `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json` | 同上；无需外部 Redis/MySQL/Consul 服务 | 3 个 xUnit 测试项目共 39 个测试，2026-12-16 本机实测全部通过：`Tenon.Caching.InMemoryTests` 6、`Tenon.Caching.Interceptor.CastleTests` 28、`Tenon.Infra.ConsulTests` 5 |
| 文档与治理 | `python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs` | Python 3.11+、Git | 校验 README 标题、目录、本地链接、新增 `docs/` 页面登记；并执行 `git diff --check` |
| 质量 Profile 校验 | 用 Spec Kit CLI 的已验证 Python 运行 `.specify/extensions/quality/scripts/quality_profile.py validate` 与 `plan --file <path>` | 已安装 Specify CLI 环境（3.11+ 且含 PyYAML） | 校验 `.specify/extensions/quality/quality-config.yml` 的 Profile、发现文件与变更路径选择；普通系统 Python 缺少 PyYAML 时报告 blocked，不得视为通过 |
| 打包（手动） | `.github/workflows/nuget_publish.yml` 的 Release 构建/打包/推送步骤 | .NET 9 SDK、Windows runner、`NUGET_API_KEY` | 手动触发，排除 Sample/Tests；未在初始化中执行发布验证 |

没有可执行入口的检查必须写为未配置、未执行或 blocked，并记录原因与拥有者；空脚本、
零测试或无命令不能算通过。命令变化时同步更新本文件与 `.specify/extensions/quality/quality-config.yml`。
安装器拥有的 `.specify/extensions/`、`.opencode/`、构建缓存与无关本地 AI 目录不进入
项目源码检查范围，除非任务本身在验证安装资源。

## 2. 规则拥有者

| 规则类型 | 执行或审查拥有者 | 权威来源 |
| --- | --- | --- |
| 格式、代码样式、选定 analyzer、编译类型、测试收集 | 项目原生工具与 CI（`dotnet format`、`dotnet build`、`dotnet test`） | `src/.editorconfig`、`src/common.props`、`src/nuget.props`、`src/version.props`、各 `*.csproj`、`src/Tenon.sln` |
| 测试边界、替身与覆盖策略 | Testing Policy、测试运行器与质量检查 | `docs/development/testing-policy.md`、`docs/development/csharp-conventions.md`、`src/Tenon.sln` |
| 宿主入口、共享文件与恢复边界 | Harness 与 Delivery | `docs/development/harness.md`、`.specify/extensions/delivery/` |
| DRY、职责、依赖方向、公共契约 | Standards Review、Simplify 或 ADR | `docs/README.md`、`docs/architecture.md`、`docs/architecture/repository-map.md`、`docs/decisions/README.md` |
| 需求与任务验收 | Spec、Plan、Tasks 与项目验收流程 | Spec Kit Feature 工件（`ephemeral` 本地管理） |
| README 与长期文档结构 | Docs Sync 与文档结构守卫 | `docs/README.md`、`.specify/extensions/docs-sync/docs-sync-config.yml` |
| 交付证据与例外 | Delivery 或项目证据拥有者及审批规则 | `.specify/memory/constitution.md`、`.specify/extensions/delivery/` |

机械检查与语义审查分别记录；机械通过不能替代架构、安全、产品判断或远端验证。

## 3. SDD 与交付门禁

- Feature、Bugfix、Lightweight 的路线选择、计划与审批遵守 Constitution 和 `AGENTS.md`；
  Spec、Plan、Tasks 与 Evidence 按 `ephemeral` artifact policy 管理。
- 已安装 Bundle `speckit-delivery v0.10.3`：Delivery、Decision、Ralph、Review、Simplify、
  Evidence、Quality、Docs Sync、Diagram 扩展与 Feature/Bugfix/Lightweight 三个 Delivery
  Workflow（另有核心 Full SDD Cycle workflow）；OpenCode 入口为 `/sd` 与完整
  `/speckit.delivery.route`，命令目录位于 `.opencode/commands/`，v0.10.3 新增
  `speckit.delivery.sync` 与 `speckit.delivery.pr-status` 命令。
- 项目配置：`.specify/extensions/delivery/delivery-config.yml` 使用
  `artifact_policy: ephemeral`、`task_closure_mode: batch`、
  `max_convergence_rounds: 3`、`max_review_fix_rounds: 3`、`docs_sync: auto`，
  `requirement_test_gate` 为 `required`（前缀 `FR/NFR/AC/SC/US`，
  `allow_not_applicable: true`）；`method_adapters` 全部为 `builtin`；
  `skill_routes` 绑定 Bundle 内置固定版本资源（`fallback: block`）。
- `.specify/extensions/ralph/ralph-config.yml` 与 Delivery 一致使用
  `artifact_policy: ephemeral`；Ralph 顺序执行、逐任务提交、分支前缀 `ralph/`。
- `.specify/extensions/decision/decision-config.yml` 的 ADR 根为 `docs/decisions`；
  `.specify/extensions/docs-sync/docs-sync-config.yml` 关闭生成器（`enabled: false`），
  `package_readme` 与 `project_readme` 均为 `required`，入口 README 为 `README.md`
  与 `README.en.md`。
- 切片与合并策略：`pr_slicing: auto`、`slice_warn_files: 20`、`slice_warn_lines: 400`、
  `slice_requires_approval: true`、`stack_provider: manual`；`merge_policy` 为
  `slice: squash`、`final: merge-commit`、`sync: merge`、`use_queue: false`、
  `delete_branch: true`、`freeze_before_final: true`。项目未验证 GitHub 原生 stack、
  Merge Queue 或 Feature Flag 能力，因此保持手动 stack provider 且不启用 merge queue。
- 项目未配置 Git hook（`pre-commit`/`pre-push` 未配置）；不存在的 hook 不能作为通过
  证据。
- `pull_request_template` 为 `null` 且 `install_pull_request_template: true`；项目已按
  SD 的 `templates/pull-request.md` 安装 `.github/pull_request_template.md` 作为 GitHub
  静态 PR 模板，Handoff 仍按每次变更生成动态正文并通过 `--body-file` 提交。

## 4. CI 与已知限制

- **CI 构建与检查**：`.github/workflows/dotnet.yml` 在推送到 `dev` 或向 `dev` 提交 PR
  时在 `ubuntu-latest` 使用 .NET 9.0.x：`src/` 下执行 `dotnet restore`、
  `dotnet build --no-restore --nologo`、`dotnet test --no-build --nologo -v minimal`，
  随后从仓库根执行 `dotnet format` 的 whitespace、style 与 analyzers
  （`--severity error`）校验；使用 `actions/checkout@v4`、`actions/setup-dotnet@v4`。
- **工具配置归属**：`src/.editorconfig` 定义空格/布局、样式与选定 analyzer 规则；
  `src/common.props` 启用 `Nullable`、`ImplicitUsings`、`EnableNETAnalyzers` 与
  `EnforceCodeStyleInBuild`；`src/version.props`/`src/nuget.props` 管理版本与打包元数据；
  `src/Tenon.sln` 决定纳入构建/测试的项目范围。
- **NuGet 发布**：`.github/workflows/nuget_publish.yml` 为手动 `workflow_dispatch`，
  在 `windows-latest` 以 Release 构建、打包并排除 Sample/Tests 后推送到 nuget.org，
  需要 `NUGET_API_KEY` secret；未在初始化中执行。
- **依赖/外部服务边界**：CI 未缓存 NuGet；示例中的部分项目需要 Redis、MySQL、SQLite、
  Consul、RabbitMQ 等外部服务，CI 只构建/运行不依赖外部服务的单元测试。
- **已知限制**：
  - 编译器可空性与 XML 注释警告（当前约 294 个）仍作为警告报告，尚未作为错误门禁。
  - `.editorconfig` 只强制选定的一组 analyzer 规则；未全量启用 CA2007、CA1062、CA1848
    等推荐规则（存量违规较多，需要后续分批治理）。
  - Redis/MySQL 等外部服务集成测试未纳入当前受跟踪测试工程，尚未在 CI 运行；需在
    隔离环境补齐测试工程并配置依赖服务。
  - NuGet 发布需要 secret 与人工授权触发，未在 CI 自动执行。

本机通过和远端 CI 通过必须分别报告；平台缺失、工具缺失、`skip`、权限不足或零测试
不得写成通过。检查范围和证据要求变化时同步更新本文件与 Quality Profile。
