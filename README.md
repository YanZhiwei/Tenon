<p align="center">
  <img src="src/logo.png" width="120" alt="Tenon" />
</p>

<h1 align="center">Tenon</h1>

<p align="center">像榫卯一样，按需拼装 .NET 后端基础设施。</p>

<p align="center">
  <a href="https://github.com/YanZhiwei/Tenon/actions/workflows/ci.yaml"><img src="https://github.com/YanZhiwei/Tenon/actions/workflows/ci.yaml/badge.svg?branch=dev" alt="Build" /></a>
  <a href="https://www.nuget.org/packages/Tenon.Abstractions"><img src="https://img.shields.io/nuget/vpre/Tenon.Abstractions.svg" alt="NuGet" /></a>
  <img src="https://img.shields.io/badge/.NET-9.0-512BD4" alt=".NET 9" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License" /></a>
</p>

<p align="center"><a href="README.en.md">English</a> | 简体中文</p>

---

## 目录

- [设计原则](#设计原则)
- [能力与包](#能力与包)
- [快速开始](#快速开始)
- [使用示例](#使用示例)
- [项目结构](#项目结构)
- [示例项目](#示例项目)
- [兼容性与限制](#兼容性与限制)
- [文档地图](#文档地图)
- [构建与发布](#构建与发布)
- [参与贡献](#参与贡献)
- [许可证](#许可证)

Tenon 是一套面向 **.NET 9** 的模块化基础设施库。它把缓存、分布式锁、布隆过滤器、事件总线、分布式 ID、仓储、多租户、认证等常见后端能力，收敛为**统一抽象 + 多种实现 + 少量扩展**：业务代码只依赖抽象，底层用 Redis 还是内存，由配置决定。

## 设计原则

- **只做基础设施，不接管业务**：不提供完整的应用框架或分层模板，只沉淀重复出现的横切能力。
- **面向接口编程**：每项能力先有 `Abstractions`，再有实现包；同一套业务代码可以在 Redis、内存等实现之间切换。
- **与宿主一致的接入方式**：沿用 `AddXxx()` + `IOptions` + 配置节，和 ASP.NET Core、EF Core 的注册习惯保持一致。
- **按需引用**：一项能力一个包，不必为了一个功能引入整套依赖。

## 能力与包

| 能力 | 抽象 / 基础包 | 实现 / 扩展包 |
|------|------|-------------|
| 分布式缓存 | `Tenon.Caching.Abstractions` | `Tenon.Caching.RedisStackExchange`、`Tenon.Caching.Redis`、`Tenon.Caching.InMemory` |
| 缓存拦截（AOP） | `Tenon.Caching.Abstractions` | `Tenon.Caching.Interceptor.Castle` |
| 分布式锁 | `Tenon.DistributedLocker.Abstractions` | `Tenon.DistributedLocker.RedisStackExchange`、`Tenon.DistributedLocker.Redis` |
| 布隆过滤器 | `Tenon.BloomFilter.Abstractions` | `Tenon.BloomFilter.RedisStackExchange`、`Tenon.BloomFilter.Redis` |
| 事件总线 | `Tenon.EventBus.Abstractions` | `Tenon.EventBus.Cap`、`Tenon.MediatR.Extensions.EventBus` |
| 分布式 ID | `Tenon.DistributedId.Abstractions` | `Tenon.DistributedId.Snowflake` |
| 数据访问 | `Tenon.Repository` | `Tenon.Repository.EfCore`、`Tenon.Repository.EfCore.MySql`、`Tenon.Repository.EfCore.Sqlite` |
| 多租户 | `Tenon.Repository.MultiTenant` | `Tenon.Repository.EfCore.MultiTenant` |
| 序列化 | `Tenon.Serialization.Abstractions` | `Tenon.Serialization.Json` |
| 对象映射 | `Tenon.Mapper.Abstractions` | `Tenon.Mapper.AutoMapper`、`Tenon.Mapper.Mapster` |
| 服务发现 | `Tenon.Infra.Consul` | `Tenon.Infra.Consul.GrpcClient`、`Tenon.Infra.Consul.RefitClient` |
| 消息队列 | — | `Tenon.Infra.RabbitMq` |
| 消息追踪 | `Tenon.MessageTracker.Abstractions` | `Tenon.MessageTracker.EfCore` |
| Web 与认证 | `Tenon.AspNetCore.Abstractions` | `Tenon.AspNetCore`、`Tenon.AspNetCore.Identity.Extensions`、`Tenon.AspNetCore.Authentication.Google.Extensions`、`Tenon.AspNetCore.OpenApi.Extensions` |
| 参数校验 | — | `Tenon.FluentValidation.Extensions`、`Tenon.FluentValidation.AspNetCore.Extensions` |
| 日志 | — | `Tenon.Infra.Serilog`、`Tenon.Serilog.AspNetCore.Extensions` |
| 弹性与重试 | — | `Tenon.Infra.Polly` |
| 后台任务 | — | `Tenon.Hangfire.Extensions` |
| Windows 桌面 | — | `Tenon.Infra.Windows.Win32`、`Tenon.Infra.Windows.Form`、`Tenon.Windows.Extensions` |

> 包名与 `src/` 下的项目一一对应；个别较新的包尚未发布到 NuGet，可从源码自行打包。各抽象包一般不单独使用，需搭配一个实现包。

## 快速开始

**环境**：[.NET 9 SDK](https://dotnet.microsoft.com/download/dotnet/9.0)

```bash
git clone https://github.com/YanZhiwei/Tenon.git
cd Tenon/src
dotnet restore
dotnet build
dotnet test
```

运行示例：

```bash
dotnet run --project samples/OpenApiSample
```

> `test/` 下的 3 个 xUnit 项目共 39 个测试，当前无需 Redis、MySQL、Consul 等外部服务；部分 `samples/` 示例（如 Redis、MySQL、Consul、RabbitMQ、Hangfire 与 Windows）依赖相应外部服务或桌面平台，运行前请先按示例配置准备环境。

## 使用示例

### 分布式缓存

```csharp
// Redis（内置 System.Text.Json 序列化）
services.AddRedisStackExchangeCache(configuration.GetSection("Redis"));

// 也可以只注册抽象层，再按环境选择存储
// services.AddCaching(options => options.UseRedisStackExchange(configuration.GetSection("Redis")));
// services.AddInMemoryCache();   // 开发与单元测试
```

```csharp
var cached = await _cacheProvider.GetAsync<UserDto>("user:1");
if (cached.HasValue)
{
    return cached.Value;
}

await _cacheProvider.SetAsync("user:1", user, TimeSpan.FromMinutes(10));
```

### 缓存拦截（AOP）

接口继承 `ICacheableService` 后可按程序集批量注册；方法上标注 `[CachingAbl]`，Castle 代理会先查缓存，未命中再执行原方法并回写。实现类无需改动。

```csharp
services.AddCachedProxyServices<IUserService, UserService>();
// 也可按约定扫描：services.AddProxiesFromAssembly(typeof(UserService).Assembly);

public interface IUserService : ICacheableService
{
    [CachingAbl(ExpirationInSec = 60)]
    Task<UserDto> GetByIdAsync(long id);
}
```

写操作可用 `[CachingEvict]` 在方法执行前后失效指定缓存。

### 分布式锁

```csharp
services.AddRedisStackExchangeDistributedLocker(configuration.GetSection("Redis"));
```

```csharp
const string key = "lock:order:123";
if (await _distributedLocker.LockTakeAsync(key, timeoutSeconds: 10))
{
    try
    {
        // 执行业务
    }
    finally
    {
        await _distributedLocker.LockReleaseAsync(key);
    }
}
```

### 布隆过滤器

基于 RedisBloom 模块，适合「一定不存在 / 可能存在」的判断，例如缓存穿透防护。

```csharp
services.AddBloomFilter(options =>
{
    options.Name = "user-filter";
    options.Capacity = 100_000;
    options.ErrorRate = 0.01;
    options.UseRedisStackExchange(configuration.GetSection("Redis"));
});
```

```csharp
await _bloomFilter.AddAsync("userId:1001");

// false：一定不存在；true：可能存在（存在误判率）
var mightExist = await _bloomFilter.ExistsAsync("userId:1001");
```

### 数据访问（EF Core + Repository）

```csharp
services.AddEfCoreMySql<AppDbContext>(configuration.GetSection("MySql"));
```

```csharp
public class Blog : EfFullAuditableEntity, IConcurrency
{
    public string Url { get; set; } = default!;
    public int Rating { get; set; }
    public byte[] RowVersion { get; set; } = default!;
}

// 注入 IRepository<Blog, long>
var list = await _blogRepository.GetListAsync(b => b.Rating > 0);
var blog = await _blogRepository.GetAsync(1);
await _blogRepository.InsertAsync(new Blog { Url = "https://example.com", Rating = 5 });
```

实体基类提供审计字段与软删除标记，`IConcurrency` 提供乐观锁；注册扩展（`AddEfCore*` / `AddTenantEfCore`）会挂载审计、软删除与并发检查拦截器。

### 多租户

实体继承 `EfTenantEntity`，实现 `IEfTenantResolver`，DbContext 继承 `TenantDbContext`（自动应用租户查询过滤器），使用 `AddTenantEfCore<TDbContext>()` 注册：

```csharp
services.AddTenantEfCore<AppDbContext>(
    configuration.GetSection("DbOptions"),
    options => options.UseSqlite(configuration["DbOptions:ConnectionString"]));
```

仓储侧提供 `ITenantRepository<,,>` 的租户查询方法（如 `GetListForCurrentTenantAsync()`）；`EfTenantRepository` 还提供 `CurrentTenantId`、`ChangeTenant(tenantId)` 与 `DisableTenantFilter()` 等切换能力。完整示例见 [MultiTenantSample](samples/MultiTenantSample)。

### 分布式 ID（Snowflake）

```csharp
services.AddDistributedId(options =>
{
    options.UseSnowflake(configuration.GetSection("DistributedId"));
    options.UseWorkerNode<StackExchangeProvider>(configuration.GetSection("DistributedId:WorkerNode"));
});
```

```csharp
var id = _idGenerator.GetNextId();
```

WorkerId 通过 Redis 自动分配，避免多实例冲突。更多用法见 [SnowflakeSample](samples/SnowflakeSample)。

### 事件总线

发布端注入 `IEventBusPublisher`，消息类型继承 `EventBusDescriptor`；订阅与存储由 [DotNetCore.CAP](https://github.com/dotnetcore/CAP) 负责。

```csharp
await _eventBusPublisher.PublishAsync(new OrderCreatedDescriptor
{
    Id = id,
    EventSource = "Order"
});
```

### Web API 与认证

继承 `AbstractController` 统一 ProblemDetails 返回；使用 `[AuthorizeScope]` 做 Scope 授权，用户上下文在 JWT `OnTokenValidated` 中填充。

```csharp
[Route("api/[controller]")]
[ApiController]
[AuthorizeScope([], AuthenticationSchemes = JwtBearerDefaults.AuthenticationScheme)]
public class UserController : AbstractController
{
    [HttpGet("page")]
    public async Task<ActionResult<PagedResultDto<UserDto>>> GetPagedAsync([FromQuery] UserSearchPagedDto search)
        => await _userService.GetPagedAsync(search);
}
```

## 项目结构

```
Tenon/
├── src/
│   ├── Abstractions/       # 各能力抽象：缓存、锁、布隆过滤器、事件总线、分布式 ID、映射…
│   ├── Extensions/         # ASP.NET Core / EF Core / FluentValidation / Serilog / Hangfire 等扩展
│   ├── Infrastructures/    # Consul、Redis、RabbitMQ、Polly、Serilog、Swagger 等基础设施
│   ├── Helpers/ & Models/  # 通用工具与共享模型
│   └── Tenon.*/            # 各能力的实现包：Repository、Caching、BloomFilter、EventBus…
├── samples/                # 可运行的示例项目
├── test/                   # xUnit 单元测试（3 个项目）
└── .github/workflows/      # CI 构建与 NuGet 发布
```

## 示例项目

| 示例 | 说明 |
|------|------|
| [ConsulSample](samples/ConsulSample) | Consul 服务发现 |
| [ConsulRefitSample](samples/ConsulRefitSample) | Consul + Refit 客户端 |
| [SnowflakeSample](samples/SnowflakeSample) | 分布式 ID（Snowflake） |
| [OpenApiSample](samples/OpenApiSample) | OpenAPI / Scalar |
| [HangfireSample](samples/HangfireSample) | 后台任务（Hangfire） |
| [MultiTenantSample](samples/MultiTenantSample) | 多租户数据访问 |
| [FluentValidationSample](samples/FluentValidationSample) | FluentValidation 与本地化 |
| [FileUploadSample](samples/FileUploadSample) | 文件上传与校验 |
| [RabbitMqDirectExchangeSample](samples/RabbitMq/RabbitMqDirectExchangeSample) | RabbitMQ 直连交换机 |
| [MediatREventBusSample](samples/MediatREventBusSample) | MediatR + 事件总线 |
| [Windows](samples/Windows/) | HookSample、Win32Sample |

## 兼容性与限制

- 运行时：库的目标框架为 `net9.0`，Windows 集成项目目标为 `net9.0-windows`；消费方需支持 .NET 9。
- 稳定性：当前为预发布 `0.0.1-alpha`，API 与契约可能调整；版本和发布规则见[构建与发布](#构建与发布)。
- 外部依赖：部分能力依赖 Redis、MySQL、SQLite、Consul、RabbitMQ 或 Windows 桌面环境，使用前按对应包与示例配置准备服务。
- 验证覆盖：当前 39 个自动化测试仅覆盖内存缓存、Castle 缓存拦截和 Consul 扩展配置；真实外部服务集成测试与端到端验收尚未建立，详见[测试策略](docs/development/testing-policy.md)。
- 不提供独立 CLI 或完整应用框架；按需引用单个包。

## 文档地图

- [文档规则与索引](docs/README.md)
- [架构边界与约束](docs/architecture/boundaries.md)、[仓库地图](docs/architecture/repository-map.md)
- [架构决策（ADR）](docs/decisions/README.md)
- [代码设计与维护规范](docs/development/code-governance.md)、[C# 与 .NET 约定](docs/development/csharp-conventions.md)
- [质量门](docs/development/quality-gates.md)、[测试策略](docs/development/testing-policy.md)、[技术债与质量基线](docs/development/technical-debt.md)
- [OpenCode Harness 契约](docs/development/harness.md)

## 构建与发布

- **CI**：向 `dev` 分支推送或提交 PR 时，由 [Build](.github/workflows/ci.yaml) 工作流在 .NET 9 上执行 `restore`、`build`、`test`、格式/代码样式/analyzer 校验，以及 README 结构、文档索引与治理模板检查。
- **NuGet**：手动触发 [Publish](.github/workflows/nuget_publish.yml) 工作流，以 Release 配置打包并发布（自动排除 samples 与 tests）。
- **版本**：由 `src/version.props` 统一管理，当前为 `0.0.1-alpha`，API 可能调整；包元数据见 `src/nuget.props`。

## 参与贡献

1. Fork 本仓库并从 `dev` 分支创建特性分支；
2. 提交前确保 `dotnet build` 通过，并为改动补充或更新测试；
3. 向 `dev` 分支提交 Pull Request，说明变更动机与影响范围。

较大的改动建议先开 Issue 讨论。

## 许可证

[MIT](LICENSE) © YanZhiwei
