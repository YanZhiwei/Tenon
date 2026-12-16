# Tenon 仓库地图

本文件记录 Tenon 当前真实结构和阅读路径；产品定位、最短启动方式在 `README.md` /
`README.en.md`，架构设计与取舍在 `docs/architecture.md`，跨功能原则在
`.specify/memory/constitution.md`，决策背景在 `docs/decisions/`，文档规则在
`docs/README.md`。

## 1. 当前结构与职责

`src/Tenon.sln` 当前包含 **71 个项目**：56 个源码项目、12 个示例项目、3 个测试项目。
56 个源码项目按角色分组：`Abstractions` 9、`Extensions` 12、`Infrastructures` 11、
`Helpers` 1、`Models` 1、能力实现与 `Tenon.AspNetCore*` 22。

| 路径 | 数量/职责 | 边界或不负责 | 主要入口 |
| --- | --- | --- | --- |
| `src/Abstractions/` | 9 个契约包：通用基础 `Tenon.Abstractions` 及缓存、分布式锁、布隆过滤器、事件总线、分布式 ID、序列化、映射、消息追踪 `*.Abstractions` | 除基础包 `Tenon.Abstractions` 引用内部辅助包 `Tenon.Extensions` 外，只依赖 `Microsoft.Extensions.*`；不引用具体实现或第三方客户端 | `ICacheProvider`、`IDistributedLocker`、`IBloomFilter`、`IDGenerator`、`IEventBusPublisher`、`IRepository` 等公开契约 |
| `src/Infrastructures/` | 11 个项目：Redis、StackExchangeProvider、Consul（含 gRPC/Refit 客户端）、RabbitMq、Polly、Serilog、Swagger、Windows Win32/Form | 封装外部客户端并向上暴露稳定抽象（如 `IRedisProvider`）；不承载业务规则 | `AddXxx()` 注册扩展与 provider 实现 |
| `src/Tenon.*`（22 个根目录项目） | 缓存（Redis/RedisStackExchange/InMemory）、缓存拦截 Castle、分布式锁、布隆过滤器、事件总线 CAP、Snowflake、仓储 `Tenon.Repository` 与 EF Core MySQL/SQLite/多租户、序列化 Json、映射 AutoMapper/Mapster、消息追踪、`Tenon.AspNetCore` 与 `Tenon.AspNetCore.Abstractions` | 能力实现引用契约与基础设施；`Tenon.Repository` 零第三方依赖；`Tenon.AspNetCore.Abstractions` 只放 Web 契约 | 公开 `AddXxx()`、`UseXxx()`、Options 与配置节绑定；`EfRepository`、`TenonDbContext` 与拦截器 |
| `src/Extensions/` | 12 个宿主扩展：AspNetCore Identity/Google/OpenApi、EF Core、FluentValidation（两包）、Hangfire、MediatR EventBus、Serilog、StackExchange.Redis、Windows、通用 `Tenon.Extensions` | 只做 DI、中间件、过滤器、Options 等宿主适配 | 各扩展包 `AddXxx()`/`UseXxx()` |
| `src/Helpers/`、`src/Models/` | `Tenon.Helper`、`Tenon.Models` 各 1 个项目 | 通用工具与共享模型，不承载领域逻辑 | 包内公开辅助类型 |
| `samples/` | 12 个示例项目：Consul、ConsulRefit、FileUpload、FluentValidation、Hangfire、MediatREventBus、MultiTenant、OpenApi、RabbitMqDirectExchange、Snowflake、Windows(HookSample/Win32Sample) | 属于边缘项目，不发布到 NuGet；部分依赖外部服务或 Windows；`WebApiJwtBearerSample`、`WebApiSample` 仅剩本机构建缓存目录，未纳入解决方案 | 各示例 `Program.cs`、`appsettings.json` |
| `test/` | 3 个 xUnit 测试项目：`Tenon.Caching.InMemoryTests`、`Tenon.Caching.Interceptor.CastleTests`、`Tenon.Infra.ConsulTests`（共 39 个测试） | 当前受跟踪测试不依赖真实外部服务；Redis/MySQL/Consul 集成测试未完整纳入当前仓库 | `dotnet test src/Tenon.sln` |
| `docs/` | 架构、仓库地图、质量门、语言约定与 ADR 规则 | 不是生成投影，不重复 README 使用手册 | `docs/README.md` |
| `openspec/` | 现行行为规格（5 个规格目录）与 3 个历史变更归档 | 不是 Feature 本地运行态；被忽略的 `specs/` 不进入共享引用 | `openspec/specs/`、`openspec/changes/archive/` |
| `.github/workflows/` | `dotnet.yml`：`dev` push/PR 在 ubuntu-latest 执行 restore、build、test 与 whitespace/style/analyzers 校验；`nuget_publish.yml`：手动在 windows-latest pack 并发布 | 不启动外部服务集成测试；NuGet 发布需 secret 与人工触发 | GitHub Actions |

局部模块职责以其拥有文档和项目 manifest 为准，不在本表复制完整模块手册。

## 2. 依赖方向、数据与外部边界

- **依赖方向**：边缘（`samples/`、`test/`）→ 宿主扩展 `Extensions/` → 能力实现
  `Tenon.*` → 契约层 `Abstractions/`；能力实现与基础设施通过契约交互，基础设施向上
  暴露稳定抽象。目录按角色收敛但公开命名空间保持稳定（如 `Tenon.Repository.EfCore`），
  迁移期新旧路径可能并存。
- **公共契约拥有者**：`Abstractions` 包、`Tenon.Repository`（`IEntity`、
  `IRepository<TEntity, TKey>`、审计与租户契约）、`Tenon.AspNetCore.Abstractions`、
  各能力 `Options` 类型；`Tenon.Repository.EfCore` 提供 `EfRepository`、
  `TenonDbContext` 与拦截器。
- **持久化、缓存与数据所有权**：EF Core 仓储与 MySQL / SQLite 提供程序负责持久化；
  Redis 用于缓存、分布式锁、布隆过滤器与 Snowflake WorkerId 协调；内存实现用于开发
  与单元测试。多租户查询过滤由 `TenantDbContext` 统一应用，`TenantId` 由
  `TenantInterceptor` 写入。
- **外部适配边界**：Redis（StackExchange.Redis / ServiceStack.Redis 两套）、MySQL、
  SQLite、Consul、RabbitMQ、DotNetCore.CAP、Polly、Hangfire、Serilog、FluentValidation、
  AutoMapper/Mapster、MediatR、OpenAPI(Scalar)、Windows Win32/Forms 均以独立基础设施
  或扩展包适配；核心契约不绑定具体厂商。
- **并发与资源生命周期**：租户 Resolver 为 Scoped，`ChangeTenant` /
  `DisableTenantFilter` 只修改当前作用域状态，并发使用不安全；审计、软删除与乐观锁
  由 EF Core 拦截器在 `SaveChanges` 阶段处理；Snowflake WorkerId 通过 Redis `SET NX`
  抢占并续期；缓存拦截使用 Castle 接口代理与 Cache Aside。

## 3. 角色化阅读路径

| 角色或任务 | 先读 | 再看 | 验证与核对 |
| --- | --- | --- | --- |
| 新贡献者或 Agent | `README.md`、`AGENTS.md`、Constitution | 本文件、`docs/architecture.md`、`docs/README.md` | 实际质量入口与仓库状态 |
| 架构或边界变更 | 本文件、`docs/architecture.md`、相关 ADR | 受影响模块及消费者 | 架构审查、兼容性与迁移证据 |
| 日常实现与缺陷修复 | `docs/development/csharp-conventions.md`、`docs/development/quality-gates.md` | 相关模块和 `test/` | `dotnet build`、`dotnet test` 与专项检查 |
| 交付与发布 | `docs/development/quality-gates.md`、ADR 索引 | `.github/workflows/`、`openspec/` | 实际运行结果、未覆盖范围与授权 |

## 4. 当前缺口与规划

- **遗留项目文件与解决方案不一致**：`src/` 磁盘上有 58 个 `*.csproj`，其中
  `src/Tenon.AspNetCore.Abstractions/Tenon - Backup.AspNetCore.Abstractions.csproj`
  与 `src/Infrastructures/Tenon.Infra.Castle/Tenon.Infra.Castle.csproj` 未纳入
  `src/Tenon.sln`；前者是备份文件，需要后续确认是否清理或纳入。
- **目录迁移进行中**：源码正从早期平铺结构向 `Abstractions/`、`Extensions/`、
  `Infrastructures/` 分组迁移；部分较新包尚未发布到 NuGet；目录迁移不跟随修改公开
  命名空间。
- **文档与实现漂移**：`README.md` / `README.en.md` 能力表列出
  `Tenon.CentralizedConfiguration.Apollo`，但当前 `src/` 没有对应项目或文件；需要后续
  决定补齐实现或修正文档。
- **测试覆盖缺口**：受跟踪测试只有 `test/` 下 3 个 xUnit 项目（39 个测试）；README
  提及的 Redis / MySQL 等外部服务集成测试未完整纳入当前测试工程（CI 已执行现有
  39 个单元测试）。
- **质量门现状**：已配置 `dotnet format` whitespace/style/analyzers 与 CI 校验；
  `src/.editorconfig` 强制选定 CA 规则为错误，但可空性/XML 注释警告（约 294 个）仍
  只是警告，尚未全量启用全部 analyzer 规则。
- **工具链现状**：CodeGraph 索引仅位于本机未跟踪的 `src/.codegraph/`，仓库根没有
  `.codegraph/`；`openspec/config.yaml` 仍为带示例注释的模板，尚未填写项目上下文。
- **规划范围**：当前没有进行中的 Feature；未来新增能力按 `docs/architecture.md`
  第 8 节检查清单，在 `openspec/` 提交提案并同步 README、架构文档和测试。
