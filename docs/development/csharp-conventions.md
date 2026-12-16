# C# 与 .NET 约定

本文件拥有 Tenon C# 代码的语义约定与项目内编码模式；格式、样式、分析器、构建和
测试命令由 `docs/development/quality-gates.md` 拥有，机械规则以 `src/.editorconfig`
和 `src/common.props` 为准，不在此重复定义。

## 类型、可空性与公共契约

- 项目启用 `Nullable` 与 `ImplicitUsings`；部分较早项目显式设置 `LangVersion=latest`。
  认真处理可空引用类型，不用无理由的 `!` 或警告抑制掩盖可能为空的值；公共接口明确
  可空性、单位和约束。
- 公共契约放在 `Abstractions` 包，只依赖 `Microsoft.Extensions.*`（`Tenon.Abstractions`
  例外引用内部辅助包 `Tenon.Extensions`），不引用实现包或第三方客户端。
  `Tenon.Repository` 保持零依赖，EF Core 类型只放在 `Tenon.Repository.EfCore*`。
- API DTO、领域模型、EF 实体和第三方类型分离；例如 Windows/OpenAPI/Consul 等类型
  不得出现在 `Abstractions` 或 `Tenon.Repository` 的公共签名中。外部 JSON、配置、
  请求与第三方返回值在边界解析、校验并收窄。
- 目录按角色迁移时不修改公开命名空间（例如 `Tenon.Repository.EfCore` 保持稳定）；
  新增类型放进当前职责目录，不从旧路径复制兼容类型。

## 注册与扩展模式

- 统一使用 `AddXxx()` + `IOptions` + 配置节：如
  `services.AddInMemoryCache()`、`services.AddRedisStackExchangeCache(configuration.GetSection("Redis"))`；
  配置绑定与校验放在 Options 类型中，不在注册代码里散落读字符串。
- 提供程序选择使用 OptionsExtension 模式：如
  `CachingOptionsInMemoryExtensions.UseInMemoryStorage()` 通过 `CachingOptionsExtension`
  登记到 `CachingOptions`；新增提供程序只需新增 `UseXxx()`，不改抽象包。
- 多实例使用 keyed 注册（如 `AddKeyedRedisStackExchangeProvider`）；需要解析特定实例
  的调用方显式使用 key，不依赖全局单例状态。
- 扩展方法放在对应包的 `Extensions/` 目录，命名与现有
  `ServiceCollectionExtension(s)` 一致；公开 Options、接口与配置节名称是长期契约，
  变更时说明兼容性并同步 `samples/`、`test/` 与 README 示例。

## 仓储、EF Core 与多租户

- `Tenon.Repository` 只定义 `IEntity`、`IRepository<TEntity, TKey>`、审计与租户契约；
  不要向其中加入 EF Core、ASP.NET 或第三方类型。
- `EfRepository` 按职责拆分为 `EfRepository.cs`、`EfRepository.Query.cs`、
  `EfRepository.Commands.cs` 三个 partial 文件；新增查询/写入能力放在对应 partial，
  `IEfRepository` / `DbContext` 是复杂查询的逃生口。
- 审计、软删除与乐观锁通过拦截器在 `SaveChanges` 阶段处理（
  `TimestampAuditableFieldsInterceptor`、`FullAuditableFieldsInterceptor`、
  `DeletionAuditableFieldsInterceptor`、`ConcurrencyCheckInterceptor`）；业务实体和
  仓储不重复写审计字段。
- 多租户实体的软删除与租户过滤必须合并到同一个 `HasQueryFilter`（同一实体只能有
  一个查询过滤器）；过滤器闭包捕获 Scoped `IEfTenantResolver` 引用，不能缓存建模时
  的租户值；`TenantId` 只由 `TenantInterceptor` 写入。
- `ChangeTenant` / `DisableTenantFilter` 通过 `using`/`Dispose` 恢复状态，只作用于当前
  作用域；不要在并行任务或共享单例中跨作用域使用它们。具体边界见
  `docs/architecture/repository-map.md` 第 4 节。

## 异步、资源、并发与异常

- 异步链路保持 `async`/`await` 贯通，不在请求或服务路径阻塞 `.Result` / `.Wait()` /
  `GetAwaiter().GetResult()`；基础设施边界可使用 `ConfigureAwait(false)`（如
  `ConsulDiscoverDelegatingHandler`）。
- 公开异步方法使用 `CancellationToken token = default` 并在调用链中转发，例如仓储
  `IRepository.CountAsync` / `GetAllAsync` 与 `EfTenantRepository` 的租户方法；不静默
  吞掉取消异常，也没有明确理由时不省略 `CancellationToken.None` 的显式意图。
- 参数校验优先使用 `ArgumentNullException.ThrowIfNull` 或明确的
  `ArgumentNullException(nameof(param))`；异常保留原始原因与可脱敏上下文，不 `catch`
  后继续正常路径。`Tenon.Helper.Checker` 的链式校验仅用于其现有辅助场景，不替代
  公共边界的显式 `ThrowIfNull`。
- 实现 `IDisposable`/`IAsyncDisposable` 的类型明确资源拥有者，优先 `using`/`await using`；
  `MemoryCacheProvider` 只释放自己创建的缓存（`_ownedCache`），外部注入的
  `IMemoryCache` 由 DI 容器管理；`RabbitMqConsumer` 负责释放其 channel。
- 共享可变状态必须同步并证明线程安全，避免无界并发和队列。多租户 Resolver 为
  Scoped 状态；分布式锁设置超时并在 `finally` 中释放。

## 缓存拦截与外部客户端

- 缓存拦截器基于 Castle 接口代理实现 Cache Aside：接口继承 `ICacheableService`，
  方法使用 `[CachingAbl]` / `[CachingEvict]`；新增缓存键规则通过
  `ICacheKeyGenerator` 扩展，不在业务方法内手写键拼接。
- Redis、Consul、RabbitMQ、Polly、Hangfire、Serilog、FluentValidation、AutoMapper/
  Mapster、MediatR、OpenAPI、Windows 等外部客户端只出现在对应 Implementations/
  Infrastructures/Extensions 包；配置通过 Options 绑定，错误处理与超时策略放在
  适配层，不泄漏到业务契约。

## 数据、授权与敏感信息

- 认证与业务授权分离；查询、写入、导出和后台任务验证调用主体、资源及角色权限，
  客户端提交的 ID 和租户信息不构成授权依据。
- 日志和错误不包含凭据、令牌、个人敏感信息或完整请求体；`samples/` 的
  `appsettings*.json` 只保留演示配置，不添加真实连接串或密钥。

## 测试

- 当前受跟踪测试位于 `test/` 下 3 个 xUnit 项目：`Tenon.Caching.InMemoryTests`、
  `Tenon.Caching.Interceptor.CastleTests`、`Tenon.Infra.ConsulTests`，共 39 个测试；
  不依赖真实 Redis/MySQL/Consul 服务。
- 测试倾向真实组合：通过 `ServiceCollection` + `BuildServiceProvider` 组装 DI，
  使用内存缓存、真实 Castle 代理和真实 `ILogger` 工厂；Mock（Moq）仅用于外部/测试
  替身边界，不替换被测内部协作者。需要固定共享状态时按
  `test/Tenon.Caching.InMemoryTests/TestAssemblyInfo.cs` 显式关闭并行并说明原因。
- 新增测试覆盖成功路径以及相关的边界、错误、取消、超时和清理；零测试不算通过。
  当前缺少 Redis/MySQL 等外部服务集成测试，新增涉及这些边界的实现时优先补充可
  隔离运行的回归测试或如实记录未覆盖范围。
- 新增能力按 `docs/architecture.md` 第 8 节：在 `openspec/` 提交提案、新增抽象与实现、
  补 `samples/` 与测试、更新双语文档；大型公共 API 变更同步 ADR。
