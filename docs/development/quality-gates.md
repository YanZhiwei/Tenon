# Tenon 质量门

本文件拥有项目的实际检查入口、前提、责任边界和已知限制。语言语义约定放在
`docs/development/csharp-conventions.md`，机械阈值以仓库原生工具配置为准。

## 1. 本地验收入口

从仓库根执行。以下命令、前提和平台限制来自已核实的 manifest、项目文件和 CI：

| 范围 | 命令 | 前提 | 说明 |
| --- | --- | --- | --- |
| 构建与编译类型检查 | `dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json` | .NET SDK 支持 `net9.0`（CI 使用 9.0.x；本机已验证 11.0.101 SDK 可构建） | 构建解决方案内 55 个 `src/` 项目、示例和 3 个测试项目；当前 294 个警告、0 个错误（2026-12-16 本机实测）。`RestoreSources` 用于绕开与本项目无关的本地 NuGet 源配置 |
| 单元测试 | `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json` | 同上；无需外部 Redis/MySQL/Consul | 当前 3 个测试项目共 39 个测试，2026-12-16 本机实测全部通过：`Tenon.Caching.InMemoryTests` 6、`Tenon.Caching.Interceptor.CastleTests` 28、`Tenon.Infra.ConsulTests` 5 |
| 格式与 lint | 未配置 | 项目未启用 `dotnet format`、第三方 analyzer 或 lint CI | 已知缺口；`src/.editorconfig` 仅包含一条 `IDE0058` 偏好，不能当作强制格式门禁 |
| 文档与治理 | `python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs` | Python 3.11+、Git | 校验 README 标题、目录、本地链接、新增 docs 页面登记；另执行 `git diff --check` |
| 打包（手动） | `.github/workflows/nuget_publish.yml` 中的 Release 构建与打包步骤 | .NET 9 SDK、Windows runner、`NUGET_API_KEY` | 手动触发；当前未在本机执行发布验证 |

没有可执行入口的检查必须明确写为未配置、未执行或 blocked，并记录原因和拥有者；
空脚本、零测试或无命令的说明不能算通过。命令变化时同步更新本文件和 Quality 配置，
避免两处分别维护不同事实。
安装器拥有的 `.specify/extensions/`、`.opencode/` 和宿主命令目录，以及构建缓存不
进入项目源码检查范围，除非任务本身在验证这些安装资源。

## 2. 规则拥有者

| 规则类型 | 执行或审查拥有者 | 权威来源 |
| --- | --- | --- |
| 格式、lint、编译类型、测试收集 | 项目原生工具与 CI（格式/lint 未配置） | `src/common.props`、`src/nuget.props`、`src/version.props`、`src/.editorconfig`、各 `*.csproj`、`src/Tenon.sln` |
| 测试边界、替身与覆盖策略 | 各语言测试约定与质量检查 | `docs/development/csharp-conventions.md`、`docs/architecture.md` |
| DRY、职责、依赖方向、公共契约 | Standards Review、Simplify 或 ADR | `docs/README.md`、`docs/architecture.md`、`docs/architecture/repository-map.md`、`docs/decisions/README.md` |
| 需求与任务验收 | Spec、Plan、Tasks 与项目验收流程 | Spec Kit Feature 工件（`ephemeral` 本地管理） |
| README 与长期文档结构 | Docs Sync 与文档结构守卫 | `docs/README.md`、`.specify/extensions/docs-sync/docs-sync-config.yml` |
| 交付证据与例外 | Delivery 或项目证据拥有者及审批规则 | `.specify/memory/constitution.md`、`.specify/extensions/delivery/` |

机械检查与语义审查必须分别记录；机械通过不能替代架构、安全、产品判断或远端验证。

## 3. SDD 与交付门禁

- Feature、Bugfix 和 Lightweight 的路线选择、计划与审批遵守 Constitution 和
  `AGENTS.md`；Spec、Plan、Tasks 与 Evidence 按项目 artifact policy 管理。
- 已安装 Delivery Bundle `speckit-delivery v0.10.1`：Delivery、Decision、Ralph、
  Review、Simplify、Evidence、Quality、Docs Sync、Diagram 扩展与 Feature/Bugfix/
  Lightweight 三个 Workflow；OpenCode 入口为 `/sd` 与完整
  `/speckit.delivery.route`，命令目录位于 `.opencode/commands/`。
- 项目配置：`.specify/extensions/delivery/delivery-config.yml` 使用
  `artifact_policy: ephemeral`、`task_closure_mode: batch`、
  `max_convergence_rounds: 3`、`max_review_fix_rounds: 3`、`docs_sync: auto`，
  `requirement_test_gate` 为 `required`（前缀 `FR/NFR/AC/SC/US`，
  `allow_not_applicable: true`）；`method_adapters` 全部为 `builtin`；
  `skill_routes` 绑定 Bundle 内置固定版本资源（`fallback: block`）。
- `.specify/extensions/ralph/ralph-config.yml` 与 Delivery 一致使用
  `artifact_policy: ephemeral`；Ralph 采用顺序执行、逐任务提交、分支前缀 `ralph/`。
- `.specify/extensions/decision/decision-config.yml` 的 ADR 根为 `docs/decisions`；
  `.specify/extensions/docs-sync/docs-sync-config.yml` 关闭生成器
  （`enabled: false`），但 `package_readme` 与 `project_readme` 策略均为 `required`，
  入口 README 为 `README.md` 与 `README.en.md`。
- 切片与合并策略：`pr_slicing: auto`、`slice_warn_files: 20`、`slice_warn_lines: 400`、
  `slice_requires_approval: true`、`stack_provider: manual`；
  `merge_policy` 为 `slice: squash`、`final: merge-commit`、`sync: merge`、
  `use_queue: false`、`delete_branch: true`、`freeze_before_final: true`。
  项目未验证 GitHub 原生 stack、Merge Queue 或 Feature Flag 能力，因此保持手动
  stack provider 且不启用 merge queue。
- 当前项目没有配置 Git hook（`pre-commit`/`pre-push` 未配置）；不得把不存在的 hook
  当作快速反馈通过证据。
- `pull_request_template` 为 `null` 且 `install_pull_request_template: false`，项目
  当前没有 `.github/pull_request_template.md`；Handoff 仍生成每次变更的动态 PR 正文。

## 4. CI 与已知限制

- CI 工作流、触发条件、runner 和平台范围：`.github/workflows/dotnet.yml` 在推送到
  `dev` 或向 `dev` 提交 PR 时在 `ubuntu-latest` 上使用 .NET 9.0.x，于 `src/` 目录执行
  `dotnet restore` 与 `dotnet build --no-restore`。
- NuGet 发布：`.github/workflows/nuget_publish.yml` 为手动触发（`workflow_dispatch`），
  在 `windows-latest` 上以 Release 构建、打包并排除 Sample/Tests 后推送 nuget.org，
  需要 `NUGET_API_KEY` secret。
- 依赖缓存、外部服务和权限边界：CI 未缓存 NuGet；示例文件夹中的部分项目需要 Redis、
  MySQL、SQLite、Consul、RabbitMQ 等外部服务，CI 只构建不启动外部服务。
- 当前不可在本机或 CI 执行的检查、原因和补做条件：
  - 格式/lint/静态分析：项目尚未配置相应工具与 CI 步骤；需要先选定工具和规则后
    加入 Quality Profile。
  - 测试 CI 步骤：`dotnet.yml` 当前未运行 `dotnet test`；本机已验证 39 个单元测试，
    远端 CI 测试结果尚未覆盖。
  - Redis/MySQL 等外部服务集成测试：当前受跟踪测试工程未包含这些测试；需要在隔离
    环境补齐测试工程并配置依赖服务。
  - NuGet 发布：需要 secret 与人工授权触发，未在初始化中执行。

本机通过和远端 CI 通过必须分别报告；平台缺失、工具缺失、`skip`、权限不足或零测试
不得写成通过。检查范围和证据要求变化时同步更新本文件与 Quality Profile。
