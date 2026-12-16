# Tenon 仓库地图

本文件拥有 Tenon 当前项目/文件地图、公共契约与外部边界、运行时边界和已知缺口。
产品定位与设计取舍见 `docs/architecture.md`，跨功能原则见
`.specify/memory/constitution.md`，文档规则见 `docs/README.md`，质量入口见
`docs/development/quality-gates.md`。

## 1. 解决方案与项目分组

`src/Tenon.sln` 共 **71 个项目**：56 个源码项目、12 个示例项目、3 个测试项目。

### 1.1 源码项目（56）

| 分组 | 数量 | 项目 |
| --- | --- | --- |
| `src/Abstractions/` | 9 | `Tenon.Abstractions`、`Tenon.BloomFilter.Abstractions`、`Tenon.Caching.Abstractions`、`Tenon.DistributedId.Abstractions`、`Tenon.DistributedLocker.Abstractions`、`Tenon.EventBus.Abstractions`、`Tenon.Mapper.Abstractions`、`Tenon.MessageTracker.Abstractions`、`Tenon.Serialization.Abstractions` |
| `src/Infrastructures/` | 11 | `Tenon.Infra.Redis`、`Tenon.Infra.Redis.StackExchangeProvider`、`Tenon.Infra.Consul`、`Tenon.Infra.Consul.GrpcClient`、`Tenon.Infra.Consul.RefitClient`、`Tenon.Infra.Polly`、`Tenon.Infra.RabbitMq`、`Tenon.Infra.Serilog`、`Tenon.Infra.Swagger`、`Tenon.Infra.Windows.Win32`、`Tenon.Infra.Windows.Form` |
| `src/Extensions/` | 12 | `Tenon.Extensions`、`Tenon.AspNetCore.Identity.Extensions`、`Tenon.AspNetCore.Authentication.Google.Extensions`、`Tenon.AspNetCore.OpenApi.Extensions`、`Tenon.EntityFrameworkCore.Extensions`、`Tenon.FluentValidation.Extensions`、`Tenon.FluentValidation.AspNetCore.Extensions`、`Tenon.Hangfire.Extensions`、`Tenon.MediatR.Extensions.EventBus`、`Tenon.Serilog.AspNetCore.Extensions`、`Tenon.StackExchange.Redis.Extensions`、`Tenon.Windows.Extensions` |
| `src/Helpers/`、`src/Models/` | 2 | `Tenon.Helper`、`Tenon.Models` |
| `src/Tenon.*/` 根目录 | 22 | `Tenon.AspNetCore`、`Tenon.AspNetCore.Abstractions`、`Tenon.Caching.Redis`、`Tenon.Caching.RedisStackExchange`、`Tenon.Caching.InMemory`、`Tenon.Caching.Interceptor.Castle`、`Tenon.DistributedLocker.Redis`、`Tenon.DistributedLocker.RedisStackExchange`、`Tenon.BloomFilter.Redis`、`Tenon.BloomFilter.RedisStackExchange`、`Tenon.EventBus.Cap`、`Tenon.DistributedId.Snowflake`、`Tenon.Repository`、`Tenon.Repository.EfCore`、`Tenon.Repository.EfCore.MySql`、`Tenon.Repository.EfCore.Sqlite`、`Tenon.Repository.MultiTenant`、`Tenon.Repository.EfCore.MultiTenant`、`Tenon.Serialization.Json`、`Tenon.Mapper.AutoMapper`、`Tenon.Mapper.Mapster`、`Tenon.MessageTracker.EfCore` |

- 目标框架：53 个源码项目为 `net9.0`，3 个 Windows 项目（`Tenon.Infra.Windows.Win32`、
  `Tenon.Infra.Windows.Form`、`Tenon.Windows.Extensions`）为 `net9.0-windows`。
- 公共构建配置：`src/common.props`（`Nullable`、`ImplicitUsings`、分析器）、
  `src/nuget.props`（打包元数据与 SourceLink）、`src/version.props`（当前
  `0.0.1-alpha`）、`src/.editorconfig`（格式/样式/analyzer 规则）、`src/Tenon.sln`。
- **未纳入解决方案的遗留文件**（`src/` 磁盘共 58 个 `*.csproj`）：
  `src/Tenon.AspNetCore.Abstractions/Tenon - Backup.AspNetCore.Abstractions.csproj`
  （备份文件）和 `src/Infrastructures/Tenon.Infra.Castle/Tenon.Infra.Castle.csproj`。

### 1.2 示例与测试

- `samples/`（12 个项目，不发布到 NuGet）：`ConsulSample`、`ConsulRefitSample`、
  `FileUploadSample`、`FluentValidationSample`、`HangfireSample`、
  `MediatREventBusSample`、`MultiTenantSample`、`OpenApiSample`、
  `RabbitMq/RabbitMqDirectExchangeSample`、`SnowflakeSample`、
  `Windows/HookSample`、`Windows/Win32Sample`。部分依赖 Redis、MySQL、Consul、
  RabbitMQ 或 Windows。`samples/WebApiJwtBearerSample` 与 `samples/WebApiSample`
  只剩本机构建缓存目录，无项目文件且未纳入解决方案。
- `test/`（3 个 xUnit 项目，共 39 个测试）：`Tenon.Caching.InMemoryTests`（6）、
  `Tenon.Caching.Interceptor.CastleTests`（28）、`Tenon.Infra.ConsulTests`（5）。
  三者不依赖真实外部服务；Redis / MySQL 等外部服务集成测试尚未纳入当前受跟踪测试
  工程。

### 1.3 文档与规格

`docs/` 的文档所有权见 `docs/README.md`；`openspec/specs/` 当前包含
`auditable-interface-organization`、`dynamic-tenant-filter`、`partial-update-detached`、
`repository-contracts`、`repository-efcore-module-layout` 五个行为规格，
`openspec/changes/archive/` 保存 3 个历史变更归档；`openspec/config.yaml` 仍是带示例
注释的模板。

## 2. 依赖方向与公共契约

设计理由见 `docs/architecture.md` 第 3、4 节；当前边界事实如下：

- 依赖方向：边缘（`samples/`、`test/`）→ 宿主扩展 `Extensions/` → 能力实现
  `Tenon.*` → 契约层 `Abstractions/`；基础设施 `Infrastructures/` 只依赖契约并封装
  第三方客户端。
- 契约层依赖：9 个 `Abstractions` 项目只依赖 `Microsoft.Extensions.*`；唯一例外是
  `Tenon.Abstractions` 引用内部辅助包 `Tenon.Extensions`（`src/Extensions/Tenon.Extensions`）。
- `Tenon.Repository` 项目文件无任何 `PackageReference`/`ProjectReference`，保持零
  第三方依赖；EF Core 类型隔离在 `Tenon.Repository.EfCore` 及 MySQL/SQLite/多租户包。
- 公共契约拥有者：`Abstractions` 包的接口与 Options、`Tenon.Repository`（`IEntity`、
  `IRepository<TEntity, TKey>`、审计/租户契约）、`Tenon.AspNetCore.Abstractions` Web
  契约、各能力 `Options` 类型；目录迁移不修改公开命名空间（如
  `Tenon.Repository.EfCore`）。

## 3. 能力、实现与外部边界

| 能力 | 实现/扩展包 | 外部依赖或基础设施 |
| --- | --- | --- |
| 分布式缓存 | `Tenon.Caching.Redis`、`Tenon.Caching.RedisStackExchange`、`Tenon.Caching.InMemory`；拦截器 `Tenon.Caching.Interceptor.Castle` | Redis（ServiceStack.Redis / StackExchange.Redis）、Microsoft `IMemoryCache` |
| 分布式锁 / 布隆过滤器 | `Tenon.DistributedLocker.Redis`、`Tenon.DistributedLocker.RedisStackExchange`、`Tenon.BloomFilter.Redis`、`Tenon.BloomFilter.RedisStackExchange` | Redis；布隆过滤器依赖 RedisBloom |
| 分布式 ID | `Tenon.DistributedId.Snowflake` | Redis 协调 WorkerId |
| 事件总线 | `Tenon.EventBus.Cap`、`Tenon.MediatR.Extensions.EventBus` | DotNetCore.CAP、MediatR |
| 仓储与多租户 | `Tenon.Repository`、`Tenon.Repository.EfCore`、`Tenon.Repository.EfCore.MySql`、`Tenon.Repository.EfCore.Sqlite`、`Tenon.Repository.MultiTenant`、`Tenon.Repository.EfCore.MultiTenant` | EF Core、MySQL、SQLite |
| 序列化 / 映射 | `Tenon.Serialization.Json`、`Tenon.Mapper.AutoMapper`、`Tenon.Mapper.Mapster` | System.Text.Json、AutoMapper、Mapster |
| 消息追踪 | `Tenon.MessageTracker.EfCore` | EF Core |
| 服务发现 / 消息队列 / 弹性 | `Tenon.Infra.Consul*`、`Tenon.Infra.RabbitMq`、`Tenon.Infra.Polly` | Consul、RabbitMQ、Polly |
| Web、认证、校验、日志、任务、Windows | `Tenon.AspNetCore*`、`Tenon.AspNetCore.Identity/Google.Extensions`、`Tenon.FluentValidation*`、`Tenon.Infra.Serilog`、`Tenon.Serilog.AspNetCore.Extensions`、`Tenon.Hangfire.Extensions`、`Tenon.Infra.Swagger`、`Tenon.Infra.Redis.StackExchangeProvider`/`Tenon.StackExchange.Redis.Extensions`、Windows 项目 | ASP.NET Core、Identity、FluentValidation、Serilog、Hangfire、Scalar/OpenAPI、StackExchange.Redis、Win32/WinForms |

`README.md` / `README.en.md` 能力表当前还列出 `Tenon.CentralizedConfiguration.Apollo`，
但仓库中不存在对应项目或文件，属于已记录的漂移。

## 4. 运行时边界

- 多租户：`TenantDbContext` 将软删除与租户过滤合并到同一个 `HasQueryFilter`；过滤器
  闭包捕获 Scoped `IEfTenantResolver` 引用而不是建模时的租户值；`TenantInterceptor`
  统一写入 `TenantId`，仓储不重复赋值。`EfTenantRepository.ChangeTenant` /
  `DisableTenantFilter` 返回 `IDisposable`（`DisposeAction`），只修改 Scoped resolver
  状态，同一作用域并发使用不安全。
- 仓储：`EfRepository` 拆分在 `Repositories/EfRepository.cs`、`EfRepository.Query.cs`、
  `EfRepository.Commands.cs`；`IEfRepository` 与 `DbContext` 作为复杂查询逃生口。
- 审计与并发：`TimestampAuditableFieldsInterceptor`、`FullAuditableFieldsInterceptor`、
  `DeletionAuditableFieldsInterceptor`、`ConcurrencyCheckInterceptor` 在
  `SaveChanges`/`SavingChangesAsync` 阶段统一处理。
- 缓存：Castle 接口代理实现 Cache Aside，`[CachingAbl]` 命中缓存直接返回、未命中
  执行并回填，`[CachingEvict]` 在写操作前后失效；`CachingEvictFailedQueue` 处理失效
  失败重试。
- 外部客户端拥有者：`Tenon.Infra.Redis` / `.StackExchangeProvider` 封装 Redis；
  `ServiceDiscoveryProvider` 封装 Consul `Health.Service` 并委托 `ILoadBalancer`；
  `RabbitMqConnection` / `RabbitMqConsumer` 管理连接与 channel 生命周期；
  Snowflake `WorkerNode` 通过 Redis `SET NX` 抢占 WorkerId。

## 5. 角色化阅读路径

| 场景 | 先读 | 再看 | 验证 |
| --- | --- | --- | --- |
| 新贡献者/Agent | `AGENTS.md`、`docs/README.md` | 本文件、`docs/architecture.md` | 质量门与仓库状态 |
| 架构或边界变更 | `docs/architecture.md`、本文件 | 受影响模块、ADR | 兼容性与迁移证据 |
| 日常实现/缺陷修复 | `docs/development/csharp-conventions.md` | 相关模块与 `test/` | `docs/development/quality-gates.md` |
| 交付与发布 | `docs/development/quality-gates.md` | 工作流、`openspec/` | 实际运行结果与授权 |

## 6. 当前缺口

- 遗留项目文件：2 个未纳入 `src/Tenon.sln` 的 csproj（备份文件与 `Tenon.Infra.Castle`）。
- 文档与实现漂移：README 双语能力表列出 `Tenon.CentralizedConfiguration.Apollo`，仓库
  无对应项目；两个 WebApi 示例目录仅剩构建缓存。
- 测试：只有 3 个 xUnit 项目共 39 个测试；缺少 Redis/MySQL/Consul 等外部服务集成测试；
  CI 不启动外部服务。
- 质量门：可空性/XML 注释警告（约 294 个）未作为错误；`.editorconfig` 只强制选定
  CA analyzer 规则，未全量启用推荐规则。
- 工具与规格：CodeGraph 索引仅在本机未跟踪的 `src/.codegraph/`，仓库根无
  `.codegraph/`；`openspec/config.yaml` 尚未填写项目上下文。
- 当前没有进行中的 Feature 或已记录的规划能力；新增能力按 `docs/architecture.md`
  第 8 节清单执行。
