<!-- sd-governance: quality-gates@5 -->
# Tenon 质量门

本文件拥有项目的实际检查入口、前提、责任边界和已知限制。语言语义约定放在
`docs/development/` 的同级文档，机械阈值以仓库原生工具配置为准。

<!-- sd-section: local-checks -->
## 1. 本地验收入口

从仓库根执行。以下命令、前提和平台限制必须来自已核实的 manifest、脚本或 CI：

| 范围 | 命令 | 前提 | 说明 |
| --- | --- | --- | --- |
| 全部或聚合入口 | `dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json` | 仓库根；.NET SDK 9.0.x（CI）或本地 11.0.101（目标 net9.0）；NuGet 源 https://api.nuget.org/v3/index.json | 包含 restore、build、编译类型和 analyzer error；不包含 dotnet test、dotnet format、文档检查与打包发布 |
| 格式与 lint | `dotnet format whitespace src/Tenon.sln --verify-no-changes --no-restore && dotnet format style src/Tenon.sln --verify-no-changes --no-restore && dotnet format analyzers src/Tenon.sln --verify-no-changes --no-restore --severity error` | src/.editorconfig、src/common.props、src/Tenon.sln；需先 restore/build | 否；校验命令使用 --verify-no-changes，不修改文件。需要修复时另用不带 --verify-no-changes 的 dotnet format，由开发者显式执行 |
| 类型检查 | `dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json` | src/.editorconfig、src/common.props、src/Tenon.sln；需先 restore/build | Nullable 与 ImplicitUsings 启用；EnableNETAnalyzers 与 EnforceCodeStyleInBuild=true；CA1825、CA1849、CA1854、CA2016、CA2211、CA5350、CA5359、CA5364 为 error。可空性与 XML 注释警告保留警告，当前构建 294 warning、0 error。 |
| 受影响测试 | `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json` | 仓库根；.NET 9 runtime/SDK（CI 9.0.x；本机 11.0.101 SDK + 9.0.23 runtime）；当前 3 个 xUnit 项目无需 Redis/MySQL/Consul 等外部服务；RestoreSources=nuget.org | 单元：39 个通过（6+28+5）；集成与端到端/安装 smoke：尚未建立，详见测试策略 |
| 文档与治理 | `uv run --with pyyaml python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs --base HEAD && git diff --check` | Python 3.13.5（Specify CLI 环境，PyYAML 6.0.5 通过 uv --with pyyaml）；Git；OpenCode 宿主说明 | README 标题、目录、本地链接、新增 docs 登记与 append-only 检测；脚本不验证语义完整性；git diff --check 检查空白错误 |

没有可执行入口的检查必须明确写为未配置、未执行或 blocked，并记录原因和拥有者；
空脚本、零测试或无命令的说明不能算通过。命令变化时同步更新本文件和引用该命令的
项目配置。项目采用 Quality 时，也核对相关 Profile。
安装器拥有的 `.specify/extensions/`、宿主命令目录和构建缓存不进入项目源码检查
范围，除非任务本身在验证这些安装资源。

<!-- sd-section: rule-owners -->
## 2. 规则拥有者

| 规则类型 | 执行或审查拥有者 | 权威来源 |
| --- | --- | --- |
| 格式、lint、类型、复杂度、测试收集 | 项目原生工具与 CI | `src/.editorconfig`、`src/common.props`、`src/nuget.props`、`src/version.props`、`src/Tenon.sln`、`.github/workflows/ci.yaml` |
| 测试分层、发现、选择与隔离 | 测试策略与原生 runner | `docs/development/testing-policy.md` 或已有等价文档 |
| DRY、职责、依赖方向、公共契约 | 项目评审与 ADR 拥有者 | `docs/README.md`、`docs/architecture/`、`docs/decisions/README.md` |
| 需求、缺陷与任务验收 | 原生 Spec Kit 产物和项目检查 | `specs/` 与 `.specify/bugs/`（原生 Spec/Plan/Tasks 与官方 Bug Assessment/Fix/Test 本地工件，ephemeral 忽略）和实际适用的 Bug 评估 |
| README 与长期文档结构 | 项目既有的文档检查；采用 Docs Sync 时沿用其守卫 | `docs/README.md` 和已采用的文档检查配置 |
| 交付证据与例外 | 项目检查、CI／PR 及例外处理负责人 | `.specify/memory/constitution.md`、`docs/development/quality-gates.md 与项目 PR/CI` |

机械检查与语义审查必须分别记录；机械通过不能替代架构、安全、产品判断或远端验证。

<!-- sd-section: delivery-gates -->
## 3. SDD 与交付门禁

- 按 `AGENTS.md` 和 Constitution 确认要求、使用适用的原生 Spec Kit 命令，并通过项目
  的 PR/MR 评审和 CI 交付。规划工件按项目 `artifact_policy` 管理。
- 按原生 Spec、Plan 或缺陷评估选用项目的验收与回归检查，记录命令、工作目录、结果和
  覆盖范围。集成检查覆盖实际改动涉及的 Story 和模块。远端 CI 结论取自 PR 对应提交。
- Bundle `speckit-delivery` v0.13.2（Specify CLI 1.5.1，OpenCode integration，ps 脚本）：已安装 delivery、decision、ralph、review、simplify、quality、docs-sync、diagram 扩展、官方 bug 1.0.2（bundle 请求固定 1.0.1，安装器采用内置较新补丁并记录实际版本）及 performance-audit workflow。Delivery 配置使用 artifact_policy=ephemeral、issue_tracker=github、docs_sync=auto、ADR 根 docs/decisions、method_adapters/skill_routes=builtin、pull_request_template=null 指向仓库现有 `.github/pull_request_template.md`、install_pull_request_template=true；Ralph 同步 ephemeral。OpenCode 入口为 `.opencode/commands/sd.md` 与 `.opencode/commands/speckit.*.md`（共 36 个命令文件）；v0.13.2 不再包含自定义 Feature/Bugfix/Lightweight Workflow，仅保留官方流程与 performance-audit。安装的 Decision/Delivery 官方 hooks 随安装登记；本地另已注册 Delivery Harness 项目级 Hook：OpenCode `.opencode/plugins/sd-harness/index.js`（跟踪）、Claude Code `.claude/settings.json` 与 Codex `.codex/hooks.json`（被 `.gitignore` 忽略，Codex 需 `/hooks` 信任），离线助手调用已验证，真实宿主加载未验证；项目未配置 Git hooks，pre-commit 与 pre-push 未启用。
- 已采纳 Quality 扩展并配置单一 `dotnet` Profile，匹配 `src/**` 的 `*.cs|*.csproj|*.props|*.sln|*.config|*.json`、`samples/**` 的 `*.cs|*.csproj|*.config|*.json`、`test/**` 的 `*.cs|*.csproj|*.json`；发现文件为 `src/Tenon.sln`、`src/common.props`、`src/nuget.props`、`src/version.props`、`src/.editorconfig`。命令登记 build、format、style、analyzers、test；`docs/**`、`*.md`、`**/*.md`、`.github/**`、`.specify/**`、`.opencode/**` 为 excluded_paths，未匹配路径 block。已执行 `quality_profile.py validate`（valid）与 `plan --file src/Tenon.Caching.InMemory/MemoryCacheProvider.cs`（ready），并分别实际执行 build、format、style、analyzers、test；未执行 quality_profile check 全链路。未纳入解决方案的 `src/Infrastructures/Tenon.Infra.Castle/**` 与 `src/Tenon.AspNetCore.Abstractions/Tenon - Backup.AspNetCore.Abstractions.csproj` 已在 `excluded_paths` 中明确排除，不伪称通过；`quality_profile.py plan` 对这两处遗留路径返回 `not-applicable` 并列入 `excluded_paths`。
- v0.13.2 Delivery 已移除旧自定义切片/合并配置；当前使用原生 `tasks.md` 队列、项目 PR 模板与 GitHub PR/CI 流程。未验证 GitHub Stack、Merge Queue 或 Feature Flag，保持不可用/未启用；Review、Simplify 为按需显式能力，不设自动独立 Reviewer 或固定修复轮次。

<!-- sd-section: ci-and-limitations -->
## 4. CI 与已知限制

- CI 工作流、触发条件、runner 和平台范围：`.github/workflows/ci.yaml`（Build）：在推送到 `dev` 或向 `dev` 打开 PR 时运行，`ubuntu-latest`，`actions/checkout@v4`、`actions/setup-dotnet@v4` 使用 .NET 9.0.x；在 `src/` 执行 restore、build --no-restore、test --no-build，然后在仓库根执行 dotnet format whitespace、style 与 analyzers。Build 还包含 Verify documentation and governance 步骤：checkout 使用 `fetch-depth: 0`，以 PR base SHA、push before SHA 或 HEAD 作为基线运行 `readme_structure.py`，并逐个用 `governance_template.py check --require-managed` 校验 12 个治理模板。`.github/workflows/nuget_publish.yml`（Publish）：仅 workflow_dispatch 手动触发，使用 windows-latest、.NET 9.0.x 构建打包并推送到 NuGet，排除 Sample/Tests；本机未执行发布，本轮未观察远端 CI 运行。
- 依赖缓存、外部服务和权限边界：Build 依赖 nuget.org restore、仓库内测试/示例源码和 Ubuntu 托管 runner；无外部服务、数据库或缓存配置，无路径过滤。文档与治理检查仅使用 runner 自带的 `python3` 和仓库脚本，不需要额外 pip 依赖。Publish 需要 `NUGET_API_KEY` secret 与 NuGet 写权限，工作流未在本地验证。仓库 Actions 已启用且允许全部 action；gh API 观测 `dev` 分支 protection.enabled=false、required_status_checks 为空，因此 CI 结果尚非远端必选门禁。
- 本地检查、Hook 与 CI 的覆盖矩阵。项目采用 Quality 时记录其 Profile：

  | 检查 | 权威命令或配置 | 本地执行 | CI / 远端强制 | 环境差异与限制 |
  | --- | --- | --- | --- | --- |
  | dotnet build | src/Tenon.sln；.github/workflows/ci.yaml Build job | 已执行 | 未核实（CI 已配置；远端非 required） | src 工作目录（CI）或仓库根（本地 profile）；.NET 9.0.x CI / 本地 11.0.101；RestoreSources=nuget.org；无外部服务 |
  | dotnet test | `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json`；src/Tenon.sln | 已执行（本机 --no-build） | 未核实（CI 已配置；远端非 required） | 本机 SDK 11.0.101 + runtime 9.0.23；39 个测试，无外部服务 |
  | dotnet format whitespace/style/analyzers | src/.editorconfig、src/common.props、src/Tenon.sln；.github/workflows/ci.yaml | 已执行（三个命令分别退出 0） | 未核实（CI 已配置；远端非 required） | 仓库根；依赖已 restore/build；使用 --no-restore 与 --verify-no-changes |
  | README / 文档治理 | `.specify/extensions/docs-sync/scripts/readme_structure.py ... --docs-root docs --base "$BASE"`；git diff --check | 已执行 | 已加入 Build CI；远端未核实 | Python 3 标准库；checkout fetch-depth 0 以取得比较基线 |

  不在此复制机械阈值；用实际配置证明启用范围。CI 绿色不等于测试或 analyzer 已执行，
  也不等于分支保护已设为必选。尚缺的工具、门禁和源码基线修复先列为待批准方案。
- 当前不可在本机或 CI 执行的检查、原因和补做条件：
  本机未运行：`.github/workflows/nuget_publish.yml` 的发布、真实 OpenCode `/sd` 会话、Windows 目标桌面示例运行、Redis/MySQL/Consul/RabbitMQ 集成测试、依赖漏洞/密钥扫描与 clean-clone 恢复 smoke。原因分别为需要发布密钥/远端授权、宿主会话、外部服务和/或未配置自动检查；补做条件为提供对应凭据、环境或经批准新增工作流。

本机通过和远端 CI 通过必须分别报告；平台缺失、工具缺失、`skip`、权限不足或零测试
不得写成通过。检查范围和证据要求变化时同步更新本文件和实际采用的配置。

<!-- sd-section: gate-coverage -->
## 5. 门禁覆盖与采纳状态

| 规则与权威来源 | 影响路径 | 原生检查或语义拥有者 | 义务 | 实际状态与证据 |
| --- | --- | --- | --- | --- |
| 编译、类型与选定 analyzer error（src/Tenon.sln、src/.editorconfig、src/common.props） | src/**/*.cs、samples/**/*.cs、test/**/*.cs | dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json | required | executed: 2026-12-27 本地 SDK 11.0.101 构建退出 0，0 error、294 warning；CI 配置存在但本轮未观察远端结果 |
| 格式与空白（src/.editorconfig、quality-config.yml dotnet profile） | src/**/*.cs、samples/**/*.cs、test/**/*.cs | dotnet format whitespace src/Tenon.sln --verify-no-changes --no-restore | required | executed: 2026-12-27 本机退出 0 |
| 代码样式（src/.editorconfig、quality-config.yml dotnet profile） | src/**/*.cs、samples/**/*.cs、test/**/*.cs | dotnet format style src/Tenon.sln --verify-no-changes --no-restore | required | executed: 2026-12-27 本机退出 0 |
| 选定 CA analyzer error（src/.editorconfig） | C# 源码 | dotnet format analyzers src/Tenon.sln --verify-no-changes --no-restore --severity error | required | executed: 2026-12-27 本机退出 0 |
| 单元测试（ci.yaml、quality-config.yml） | test/**、src/** | dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json | required | executed: 2026-12-27 本机 39 通过、0 失败、0 跳过；CI 配置未观测远端 |
| 文档规则与 README 结构（docs-sync-config.yml） | README.md、README.en.md、docs/** | readme_structure.py --docs-root docs --base "$BASE"；git diff --check | required | executed: 2026-12-27 本机执行通过，结构、链接与 docs 登记符合要求；已加入 Build CI，尚未推送，远端未核实 |
| 治理模板与宿主 Git 策略（delivery-config.yml、constitution） | AGENTS.md、docs/**、.specify/**、.opencode/commands/** | governance_template.py check --require-managed；delivery_git_policy.py check | required | executed: 2026-12-27 本机模板检查与 Git 策略检查通过；治理模板检查已加入 Build CI，远端未核实 |
| Quality Profile 选择（quality-config.yml） | src/**、samples/**、test/** 的受治理源码路径 | quality_profile.py validate；plan --file src/Tenon.Caching.InMemory/MemoryCacheProvider.cs | required | executed: 2026-12-27 返回 valid 与 ready；未执行全链路 quality_profile check |
| 解决方案与遗留项目成员 | src/Tenon.sln、src/**/*.csproj | 人工与架构 Review；无自动成员检查 | proposed | not-configured: 2 处遗留已在 Quality excluded_paths 中明确排除，不视为通过；仍待单独治理 |
| 架构依赖与公开类型边界 | src/Abstractions、src/Tenon.Repository、src/Tenon.Repository.EfCore* | Standards Review；无独立依赖检查脚本 | advisory | not-configured: 语义审查承担，尚无自动架构 checker |
| 公共 API 与 NuGet 包兼容 | 各打包项目 | EnablePackageValidation；无 API 快照基线 | advisory | configured: 属性已启用但未记录独立验证证据 |
| 依赖漏洞与密钥扫描 | 仓库与 NuGet 依赖 | 未配置扫描器 | proposed | not-configured: CI 未配置依赖或密钥扫描 |
| 干净 checkout、安装/恢复与 Harness 负向测试 | .specify/**、.opencode/commands/** | 未配置自动化 smoke | proposed | not-configured: 本轮未执行干净克隆或安装生命周期测试 |
| 真实外部服务集成测试 | Redis、MySQL、Consul、RabbitMQ 相关实现与示例 | 未建立受跟踪测试项目 | proposed | not-configured: 当前测试策略已记录缺口 |
| SD PR 模板（.github/pull_request_template.md） | Pull Request 模板 | 与 `.specify/extensions/delivery/templates/pull-request.md` 逐字节一致 | required | configured: sha256 一致；未观察 GitHub 页面渲染 |

义务从 `required / advisory / not-applicable / proposed` 中选择一个实际值；
执行状态从 `executed / configured / unavailable / not-configured` 中选择一个实际值，
并附来源、执行证据或尚未执行的具体原因。

这是规则与能力索引，不是新配置 Schema、Task 队列或逐 Run 账本。`required` 来自
实际项目策略，`proposed` 仍待批准；配置存在不等于已执行，不适用必须有具体理由。
新工具、规则或门禁不能通过文档同步隐式采纳，也不能把已有必需检查改为 advisory。

按实际风险覆盖：基础格式/lint/类型/构建/测试；治理引用与 manifest/solution 成员；
明确的架构依赖/循环/公开类型边界；公开 API/schema/生成物及包/锁文件兼容；
密钥/依赖/安全分析；干净 checkout、宿主安装/恢复与负向契约测试。
没有可信自动化机制的语义规则由 Review/ADR 等已有拥有者判断，不能虚构脚本或快照。
不适用或未采纳的控制只说明原因与后续方案，不为所有项目安装一套通用工具。
适用的历史问题比较机制见 `docs/development/technical-debt.md` 的当前基线与退出策略。已批准基线
用于识别存量和新增违规，规则义务仍来自已采纳的项目政策。

本地检查与 CI 复用项目原生脚本、manifest 或任务入口。将只检查的命令与修复命令分开。
CI 的触发条件、路径过滤、矩阵与合法 skip 必须覆盖实际义务；存在必选汇总状态时，
核对失败、缺失与不适用如何汇总，以及远端是否真的要求该状态。一个绿色 Job 不能
代替未执行的必需检查。测试发现与有效断言见测试策略，Harness 验证层次见对应文档。
