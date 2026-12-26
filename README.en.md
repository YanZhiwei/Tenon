<p align="center">
  <img src="src/logo.png" width="120" alt="Tenon" />
</p>

<h1 align="center">Tenon</h1>

<p align="center">Assemble .NET backend infrastructure on demand, like mortise and tenon joints.</p>

<p align="center">
  <a href="https://github.com/YanZhiwei/Tenon/actions/workflows/ci.yaml"><img src="https://github.com/YanZhiwei/Tenon/actions/workflows/ci.yaml/badge.svg?branch=dev" alt="Build" /></a>
  <a href="https://www.nuget.org/packages/Tenon.Abstractions"><img src="https://img.shields.io/nuget/vpre/Tenon.Abstractions.svg" alt="NuGet" /></a>
  <img src="https://img.shields.io/badge/.NET-9.0-512BD4" alt=".NET 9" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License" /></a>
</p>

<p align="center"><a href="README.md">简体中文</a> | English</p>

---

## Contents

- [Design Principles](#design-principles)
- [Capabilities and Packages](#capabilities-and-packages)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Repository Layout](#repository-layout)
- [Samples](#samples)
- [Compatibility and Limits](#compatibility-and-limits)
- [Documentation Map](#documentation-map)
- [Build and Release](#build-and-release)
- [Contributing](#contributing)
- [License](#license)

Tenon is a modular infrastructure library for **.NET 9**. It distills recurring backend concerns — caching, distributed locking, bloom filters, event bus, distributed IDs, repositories, multi-tenancy, authentication — into **a unified abstraction + multiple implementations + small extension packages**. Your business code depends only on abstractions; whether the underlying store is Redis or in-memory is a configuration decision.

## Design Principles

- **Infrastructure only, no business takeover**: no opinionated application framework or layering template — just the cross-cutting capabilities every service keeps rebuilding.
- **Program to interfaces**: every capability ships an `Abstractions` package plus implementations, so the same code can switch between Redis, in-memory, and others.
- **Host-consistent wiring**: `AddXxx()` + `IOptions` + configuration sections, matching the conventions of ASP.NET Core and EF Core.
- **Reference only what you need**: one package per capability; no need to pull in a whole dependency tree for a single feature.

## Capabilities and Packages

| Capability | Abstraction / base | Implementation / extension |
|------------|--------------------|----------------------------|
| Distributed cache | `Tenon.Caching.Abstractions` | `Tenon.Caching.RedisStackExchange`, `Tenon.Caching.Redis`, `Tenon.Caching.InMemory` |
| Cache interceptor (AOP) | `Tenon.Caching.Abstractions` | `Tenon.Caching.Interceptor.Castle` |
| Distributed lock | `Tenon.DistributedLocker.Abstractions` | `Tenon.DistributedLocker.RedisStackExchange`, `Tenon.DistributedLocker.Redis` |
| Bloom filter | `Tenon.BloomFilter.Abstractions` | `Tenon.BloomFilter.RedisStackExchange`, `Tenon.BloomFilter.Redis` |
| Event bus | `Tenon.EventBus.Abstractions` | `Tenon.EventBus.Cap`, `Tenon.MediatR.Extensions.EventBus` |
| Distributed ID | `Tenon.DistributedId.Abstractions` | `Tenon.DistributedId.Snowflake` |
| Data access | `Tenon.Repository` | `Tenon.Repository.EfCore`, `Tenon.Repository.EfCore.MySql`, `Tenon.Repository.EfCore.Sqlite` |
| Multi-tenancy | `Tenon.Repository.MultiTenant` | `Tenon.Repository.EfCore.MultiTenant` |
| Serialization | `Tenon.Serialization.Abstractions` | `Tenon.Serialization.Json` |
| Object mapping | `Tenon.Mapper.Abstractions` | `Tenon.Mapper.AutoMapper`, `Tenon.Mapper.Mapster` |
| Service discovery | `Tenon.Infra.Consul` | `Tenon.Infra.Consul.GrpcClient`, `Tenon.Infra.Consul.RefitClient` |
| Message queue | — | `Tenon.Infra.RabbitMq` |
| Message tracking | `Tenon.MessageTracker.Abstractions` | `Tenon.MessageTracker.EfCore` |
| Web & authentication | `Tenon.AspNetCore.Abstractions` | `Tenon.AspNetCore`, `Tenon.AspNetCore.Identity.Extensions`, `Tenon.AspNetCore.Authentication.Google.Extensions`, `Tenon.AspNetCore.OpenApi.Extensions` |
| Validation | — | `Tenon.FluentValidation.Extensions`, `Tenon.FluentValidation.AspNetCore.Extensions` |
| Logging | — | `Tenon.Infra.Serilog`, `Tenon.Serilog.AspNetCore.Extensions` |
| Resilience | — | `Tenon.Infra.Polly` |
| Background jobs | — | `Tenon.Hangfire.Extensions` |
| Windows desktop | — | `Tenon.Infra.Windows.Win32`, `Tenon.Infra.Windows.Form`, `Tenon.Windows.Extensions` |

> Package names match the projects under `src/`; a few recent packages are not on NuGet yet and can be packed from source. Abstraction packages are not meant to be used alone — pair them with one implementation.

## Quick Start

**Requirements:** [.NET 9 SDK](https://dotnet.microsoft.com/download/dotnet/9.0)

```bash
git clone https://github.com/YanZhiwei/Tenon.git
cd Tenon/src
dotnet restore
dotnet build
dotnet test
```

Run a sample:

```bash
dotnet run --project samples/OpenApiSample
```

> The three xUnit projects under `test/` contain 39 tests and currently require no external Redis, MySQL, Consul, or other services. Some samples under `samples/` (for example Redis, MySQL, Consul, RabbitMQ, Hangfire, and Windows) depend on external services or desktop platforms; prepare their documented environment before running them.

## Usage

### Distributed cache

```csharp
// Redis (with built-in System.Text.Json serialization)
services.AddRedisStackExchangeCache(configuration.GetSection("Redis"));

// Or register the abstraction and choose a store per environment
// services.AddCaching(options => options.UseRedisStackExchange(configuration.GetSection("Redis")));
// services.AddInMemoryCache();   // development and unit tests
```

```csharp
var cached = await _cacheProvider.GetAsync<UserDto>("user:1");
if (cached.HasValue)
{
    return cached.Value;
}

await _cacheProvider.SetAsync("user:1", user, TimeSpan.FromMinutes(10));
```

### Cache interceptor (AOP)

Interfaces that inherit `ICacheableService` can be registered by assembly scan; annotate methods with `[CachingAbl]` and the Castle proxy checks the cache first, executes the original method on a miss, and writes the result back. The implementation class stays unchanged.

```csharp
services.AddCachedProxyServices<IUserService, UserService>();
// Or scan by convention: services.AddProxiesFromAssembly(typeof(UserService).Assembly);

public interface IUserService : ICacheableService
{
    [CachingAbl(ExpirationInSec = 60)]
    Task<UserDto> GetByIdAsync(long id);
}
```

Use `[CachingEvict]` on write operations to invalidate the affected cache entries.

### Distributed lock

```csharp
services.AddRedisStackExchangeDistributedLocker(configuration.GetSection("Redis"));
```

```csharp
const string key = "lock:order:123";
if (await _distributedLocker.LockTakeAsync(key, timeoutSeconds: 10))
{
    try
    {
        // do work
    }
    finally
    {
        await _distributedLocker.LockReleaseAsync(key);
    }
}
```

### Bloom filter

Built on the RedisBloom module, it answers "definitely absent / possibly present" — useful for cache-penetration protection.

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

// false: definitely absent; true: possibly present (subject to the error rate)
var mightExist = await _bloomFilter.ExistsAsync("userId:1001");
```

### Data access (EF Core + Repository)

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

// Inject IRepository<Blog, long>
var list = await _blogRepository.GetListAsync(b => b.Rating > 0);
var blog = await _blogRepository.GetAsync(1);
await _blogRepository.InsertAsync(new Blog { Url = "https://example.com", Rating = 5 });
```

Entity base classes provide audit fields and soft-delete flags, while `IConcurrency` adds optimistic concurrency; the `AddEfCore*` / `AddTenantEfCore` registration hooks up the auditing, soft-delete, and concurrency interceptors.

### Multi-tenancy

Entities inherit `EfTenantEntity`, you implement `IEfTenantResolver`, and the DbContext inherits `TenantDbContext` (which applies the tenant query filter automatically). Register with `AddTenantEfCore<TDbContext>()`:

```csharp
services.AddTenantEfCore<AppDbContext>(
    configuration.GetSection("DbOptions"),
    options => options.UseSqlite(configuration["DbOptions:ConnectionString"]));
```

Repositories expose the tenant query methods on `ITenantRepository<,,>` (such as `GetListForCurrentTenantAsync()`); `EfTenantRepository` additionally offers `CurrentTenantId`, `ChangeTenant(tenantId)`, and `DisableTenantFilter()`. See [MultiTenantSample](samples/MultiTenantSample) for the full example.

### Distributed ID (Snowflake)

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

Worker IDs are allocated through Redis, avoiding conflicts across instances. See [SnowflakeSample](samples/SnowflakeSample).

### Event bus

Inject `IEventBusPublisher` to publish; message types inherit `EventBusDescriptor`. Subscriptions and storage are handled by [DotNetCore.CAP](https://github.com/dotnetcore/CAP).

```csharp
await _eventBusPublisher.PublishAsync(new OrderCreatedDescriptor
{
    Id = id,
    EventSource = "Order"
});
```

### Web API and authentication

Inherit `AbstractController` for consistent ProblemDetails responses; use `[AuthorizeScope]` for scope-based authorization, with the user context populated in JWT `OnTokenValidated`.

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

## Repository Layout

```
Tenon/
├── src/
│   ├── Abstractions/       # Contracts: caching, locking, bloom filter, event bus, distributed ID, mapping…
│   ├── Extensions/         # ASP.NET Core / EF Core / FluentValidation / Serilog / Hangfire extensions
│   ├── Infrastructures/    # Consul, Redis, RabbitMQ, Polly, Serilog, Swagger
│   ├── Helpers/ & Models/  # Shared helpers and models
│   └── Tenon.*/            # Implementations: Repository, Caching, BloomFilter, EventBus…
├── samples/                # Runnable samples
├── test/                   # xUnit unit tests (3 projects)
└── .github/workflows/      # CI build and NuGet publishing
```

## Samples

| Sample | Description |
|--------|-------------|
| [ConsulSample](samples/ConsulSample) | Consul service discovery |
| [ConsulRefitSample](samples/ConsulRefitSample) | Consul + Refit client |
| [SnowflakeSample](samples/SnowflakeSample) | Distributed ID (Snowflake) |
| [OpenApiSample](samples/OpenApiSample) | OpenAPI / Scalar |
| [HangfireSample](samples/HangfireSample) | Background jobs (Hangfire) |
| [MultiTenantSample](samples/MultiTenantSample) | Multi-tenant data access |
| [FluentValidationSample](samples/FluentValidationSample) | FluentValidation and localization |
| [FileUploadSample](samples/FileUploadSample) | File upload and validation |
| [RabbitMqDirectExchangeSample](samples/RabbitMq/RabbitMqDirectExchangeSample) | RabbitMQ direct exchange |
| [MediatREventBusSample](samples/MediatREventBusSample) | MediatR + event bus |
| [Windows](samples/Windows/) | HookSample, Win32Sample |

## Compatibility and Limits

- Runtime: library target framework is `net9.0`, and Windows integration projects target `net9.0-windows`; consumers must support .NET 9.
- Stability: current prerelease is `0.0.1-alpha`, so APIs and contracts may change. See [Build and Release](#build-and-release) for versioning and publishing.
- External dependencies: some capabilities require Redis, MySQL, SQLite, Consul, RabbitMQ, or a Windows desktop environment; prepare the services described by the package and sample configuration before use.
- Verification coverage: the 39 automated tests currently cover only in-memory caching, Castle cache interception, and Consul extension configuration; real external-service integration tests and end-to-end acceptance are not established. See [testing policy](docs/development/testing-policy.md).
- No standalone CLI or full application framework is provided; reference only the packages you need.

## Documentation Map

- [Documentation rules and index](docs/README.md)
- [Architecture boundaries and constraints](docs/architecture/boundaries.md), [repository map](docs/architecture/repository-map.md)
- [Architecture decisions (ADRs)](docs/decisions/README.md)
- [Code design and maintenance governance](docs/development/code-governance.md), [C# and .NET conventions](docs/development/csharp-conventions.md)
- [Quality gates](docs/development/quality-gates.md), [testing policy](docs/development/testing-policy.md), [technical debt and quality baseline](docs/development/technical-debt.md)
- [OpenCode Harness contract](docs/development/harness.md)

## Build and Release

- **CI**: pushing to or opening a PR against `dev` runs the [Build](.github/workflows/ci.yaml) workflow (`restore`, `build`, `test`, format/style/analyzer checks, plus README structure, documentation index, and governance template checks) on .NET 9.
- **NuGet**: the [Publish](.github/workflows/nuget_publish.yml) workflow is triggered manually; it packs in Release and pushes to NuGet (samples and tests excluded).
- **Versioning**: managed in `src/version.props`; currently `0.0.1-alpha`, so APIs may change. Package metadata lives in `src/nuget.props`.

## Contributing

1. Fork the repository and branch off `dev`.
2. Make sure `dotnet build` passes and add or update tests for your change.
3. Open a pull request against `dev` describing the motivation and impact.

For larger changes, please open an issue first.

## License

[MIT](LICENSE) © YanZhiwei
