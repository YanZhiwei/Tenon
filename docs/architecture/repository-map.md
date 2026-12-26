<!-- sd-governance: repository-map@1 -->
# Tenon 仓库地图

本文件是长期架构地图，记录当前真实结构和阅读路径；产品目标与最短启动方式在入口
`README.md`，跨功能原则在 `.specify/memory/constitution.md`，决策背景在
`docs/decisions/`，文档整体规则在 `docs/README.md`。

<!-- sd-section: structure-and-ownership -->
## 1. 当前结构与职责

| 路径 | 职责 | 边界或不负责 | 主要入口 |
| --- | --- | --- | --- |
| `src` | 56 个纳入 `src/Tenon.sln` 的源码与打包项目：9 个 Abstractions 契约、11 个 Infrastructures、12 个 Extensions、Helpers/Models 2 个，以及 22 个根目录能力实现/宿主项目；其中 3 个 Windows 项目目标为 `net9.0-windows` | 不提供应用模板、领域分层或业务框架；`samples/`、`test/` 不属于 NuGet 发布包 | `src/Tenon.sln`；`AddXxx()` + `IOptions` + 配置节注册，`UseXxx()`/OptionsExtension 选择提供程序，各 `Abstractions` 包与 `Tenon.Repository` 定义公共契约 |
| `test` | 3 个 xUnit 项目共 39 个测试：`Tenon.Caching.InMemoryTests` 6 个、`Tenon.Caching.Interceptor.CastleTests` 28 个、`Tenon.Infra.ConsulTests` 5 个；均为无外部服务依赖的单元/契约测试 | Redis、MySQL、Consul 等真实服务集成测试，端到端测试和安装 smoke 尚未建立 | `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json`；完整检查入口见 `docs/development/quality-gates.md` |
| `docs` | `docs/README.md` 拥有文档规则与索引；`docs/architecture/` 拥有边界和仓库地图；`docs/development/` 拥有质量、测试、Harness、代码治理、C# 约定与技术债；`docs/decisions/README.md` 拥有 ADR 规则 | 不复制源码、项目配置和 CI 的可执行定义；文档只说明职责、约束并引用其权威来源 | `README.md`、`README.en.md`、`AGENTS.md`、Delivery/Decision/Quality/Docs Sync 配置；`readme_structure.py` 与本地链接/结构检查 |
| `samples/` | 12 个可运行示例（Consul、ConsulRefit、FileUpload、FluentValidation、Hangfire、MediatREventBus、MultiTenant、OpenApi、RabbitMqDirectExchange、Snowflake、Windows Hook/Win32） | 不发布到 NuGet，部分示例依赖 Redis、MySQL、Consul、RabbitMQ、Hangfire 或 Windows | `dotnet run --project samples/<name>`；各示例代码、已有 README 与配置 |
| `.github/` | 构建/发布 Workflow 与 SD PR 模板 | 不承载业务逻辑或治理规则正文 | `.github/workflows/ci.yaml`、`.github/workflows/nuget_publish.yml`、`.github/pull_request_template.md` |
| `.opencode/`、`.specify/` | OpenCode 命令入口与 Spec Kit Delivery 安装/项目配置 | 安装器拥有的扩展命令不手工改写；`specs/`、`.specify/bugs/`、`.specify/delivery/` 按 ephemeral 忽略 | `/sd`、`.opencode/commands/`、`.specify/bundle-records.json`、`.specify/extensions/delivery/delivery-config.yml` |
局部模块的职责以其拥有文档为准，不在本表复制完整
模块手册。

<!-- sd-section: dependencies-and-boundaries -->
## 2. 依赖方向、数据与外部边界

- 模块和层级的依赖方向：依赖方向为边缘（`samples/`、`test/`）→ 宿主扩展 `src/Extensions/` 与能力实现 → 契约/基础 `src/Abstractions/`、`src/Tenon.Repository`；`src/Infrastructures/` 封装第三方客户端并依赖契约或辅助包。经 csproj 核对：`Tenon.Repository` 没有任何 `PackageReference` 或 `ProjectReference`；9 个 Abstractions 项目只引用 `Microsoft.Extensions.*`，唯一例外是 `Tenon.Abstractions` 引用内部辅助包 `Tenon.Extensions`。EF Core 类型隔离在 `Tenon.Repository.EfCore*`，Redis/Consul 等客户端不进入契约层。
- 公共契约拥有者（API、事件、配置、schema）：`src/Abstractions/*` 的接口、Options 与扩展点；`src/Tenon.Repository` 的 `IEntity`、`IRepository<TEntity, TKey>`、审计与租户契约；`src/Tenon.AspNetCore.Abstractions` 的 Web 契约；各能力实现包公开的 `AddXxx()`、`UseXxx()` 与配置节。公开命名空间不随目录迁移变化。
- 持久化、缓存与数据所有权：`Tenon.Caching.InMemory` 拥有进程内 `IMemoryCache`；Redis 能力通过 `Tenon.Infra.Redis` / `Tenon.Infra.Redis.StackExchangeProvider` 访问外部 Redis；`Tenon.Repository.EfCore` 及 MySql/Sqlite/MultiTenant 包负责 EF Core 持久化与审计、软删除、并发、租户拦截器。`Tenon.Repository` 不绑定具体存储或 ORM。
- 外部服务、模型或第三方系统适配边界：Redis（ServiceStack.Redis 与 StackExchange.Redis 两种适配）、Consul（含 GrpcClient/RefitClient）、RabbitMQ、CAP、Polly、Serilog、Swagger、Hangfire、FluentValidation、AutoMapper/Mapster、MediatR、OpenAPI/Scalar 与 Windows Win32/WinForms 由独立 Infrastructures、Extensions 或实现包封装；配置通过 Options 绑定，契约包不引用供应商类型。外部服务与依赖以各项目文件和示例配置为准。
- 后台任务、并发和资源生命周期拥有者：`EfRepository` 拆分为 `EfRepository.cs`、`EfRepository.Query.cs`、`EfRepository.Commands.cs`，`IEfRepository`/`DbContext` 是复杂查询逃生口；审计、软删除与乐观锁由 SaveChanges 拦截器统一处理。`TenantDbContext` 将租户与软删除合并到同一个 `HasQueryFilter`，过滤器捕获 Scoped `IEfTenantResolver` 引用；`ChangeTenant`/`DisableTenantFilter` 只修复当前 Scoped resolver 状态。`TenantInterceptor` 统一写入 `TenantId`。`MemoryCacheProvider` 只释放自有缓存，`RabbitMqConsumer` 管理并释放 channel，`WorkerNode` 通过 Redis 协调 WorkerId；Consul 服务发现委托 `ILoadBalancer`。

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

- `src/` 磁盘存在 2 个未纳入 `src/Tenon.sln` 的遗留 csproj：`src/Tenon.AspNetCore.Abstractions/Tenon - Backup.AspNetCore.Abstractions.csproj` 与 `src/Infrastructures/Tenon.Infra.Castle/Tenon.Infra.Castle.csproj`，已在 Quality `excluded_paths` 中明确排除，不视为通过且仍需单独治理；`samples/WebApiJwtBearerSample`、`samples/WebApiSample` 仅有本机构建缓存目录、无受跟踪项目文件；受跟踪测试未覆盖真实 Redis/MySQL/Consul 集成边界；构建仍有 294 个编译器警告（多为可空性与 XML 注释）。
- 当前没有已批准的规划目录或新能力路线；后续能力或重构按 `AGENTS.md` 选择原生 Spec Kit 路线，并先核对 `docs/architecture/boundaries.md` 与 `docs/decisions/README.md`。规划需明确标注，不把规划目录写成现有能力。

架构缺口或规划变化时同步更新本节；没有已记录缺口时明确说明。
