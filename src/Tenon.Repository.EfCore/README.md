# Tenon.Repository.EfCore

Tenon 的 EF Core 仓储、审计、软删除、并发检查和工作单元实现基础包，提供实体基类与自动仓储注册。

## 功能

- `AddEfCore<TDbContext>(dbSection, optionsAction, interceptors?)`：注册 DbContext、拦截器、工作单元和自动扫描的仓储
- `TenonDbContext`：通过 `EntityAssembly` 应用实体配置并注册软删除查询过滤器
- `EfEntity`、`EfCreationModificationAuditEntity`、`EfFullAuditableEntity`、`IConcurrency`
- `EfRepository<TEntity>`、`IEfRepository<TEntity,TKey>`、`UnitOfWork`、`PagedResult<TEntity>`
- 审计、软删除、乐观锁与时间戳拦截器

## 安装

```bash
dotnet add package Tenon.Repository.EfCore --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Microsoft.EntityFrameworkCore;
using Tenon.Repository.EfCore.Extensions;

services.AddEfCore<AppDbContext>(
    configuration.GetSection("DbOptions"),
    options => options.UseSqlite(configuration["DbOptions:ConnectionString"]));

public sealed class AppDbContext(DbContextOptions<AppDbContext> options) : TenonDbContext(options)
{
    protected override Assembly EntityAssembly => typeof(AppDbContext).Assembly;
}
```

## 使用说明

`AddEfCore` 会把 DbContext 所在程序集中的 `EfEntity` 派生实体注册为 `IRepository<T,long>`、`IEfRepository<T,long>` 与 `EfRepository<T>`；存在 `ICurrentUser<long>` 时还会启用完整审计与删除审计拦截器。`TenonDbContext` 要求实现 `EntityAssembly`，默认在 `OnModelCreating` 中应用该程序集的实体配置与软删除过滤。`EfRepository` 的查询/命令方法按职责拆分在 partial 文件中，`IEfRepository` 与 `DbContext` 可用于复杂查询。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.EntityFrameworkCore`、`Microsoft.EntityFrameworkCore.Relational`、`Tenon.Repository`、`Tenon.Extensions`、`Microsoft.Extensions.*`。
- 依赖 `Microsoft.EntityFrameworkCore` 9.0.0、`Microsoft.EntityFrameworkCore.Relational` 9.0.0、`Tenon.Repository` 与 `Tenon.Extensions`
- 需要业务 DbContext 继承 `TenonDbContext` 并实现 `EntityAssembly`；连接字符串配置节需绑定 `DbOptions.ConnectionString`
- 默认仓储主键类型为 `long`；业务若要使用其他主键类型，需自行扩展仓储映射
- 当前未建立数据库集成测试，真实数据库/迁移行为需在业务项目中验证

## 开发与验证

本包由仓库根目录的 `src/Tenon.sln` 统一构建与测试：

```bash
dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json
dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json
```

完整检查入口、CI 覆盖与限制见 [质量门](../../docs/development/quality-gates.md)，测试边界见 [测试策略](../../docs/development/testing-policy.md)。

## 文档与许可

- [文档索引](../../docs/README.md)、[仓库地图](../../docs/architecture/repository-map.md)、[仓库 README](../../README.md)
- 许可证：[MIT](../../LICENSE)
