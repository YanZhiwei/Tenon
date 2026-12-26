# Tenon.Repository.EfCore.MultiTenant

EF Core 多租户仓储与查询过滤实现，支持租户实体、租户解析器、自动过滤和临时跨租户操作。

## 功能

- `EfTenantEntity`、`EfTenantFullAuditableEntity`：带 `TenantId` 的实体基类
- `TenantDbContext`：自动应用租户查询过滤器，并把软删除条件合并到同一过滤器
- `IEfTenantResolver`：业务实现当前用户与租户 ID 解析
- `TenantInterceptor`：在保存时统一写入 `TenantId`；仓储提供按租户/当前租户查询方法
- `EfTenantRepository<TEntity>`：`ChangeTenant`、`DisableTenantFilter` 返回可释放状态对象

## 安装

```bash
dotnet add package Tenon.Repository.EfCore.MultiTenant --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Repository;
using Tenon.Repository.EfCore.Extensions;
using Tenon.Repository.EfCore.MultiTenant;

builder.Services.AddScoped<IEfTenantResolver, HttpContextTenantResolver>();
builder.Services.AddTenantEfCore<AppDbContext>(
    builder.Configuration.GetSection("DbOptions"),
    options => options.UseSqlite(builder.Configuration["DbOptions:ConnectionString"]));
```

## 使用说明

`AddTenantEfCore` 扫描 DbContext 程序集中的实体：普通实体注册 `EfRepository<T>`，实现 `ITenant<long>` 的实体注册 `EfTenantRepository<T>` 及 `ITenantRepository<T, long, long>`。`TenantDbContext` 必须传入已注册的 `IEfTenantResolver`；过滤器闭包捕获 resolver 引用并动态读取 `TenantId`，`TenantInterceptor` 负责写入租户字段。`ChangeTenant`/`DisableTenantFilter` 修改 Scoped resolver 状态，同一作用域内不要并发共享。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Repository.EfCore`、`Tenon.Repository.MultiTenant`、`Microsoft.EntityFrameworkCore`、`Microsoft.Extensions.*`。
- 依赖 `Tenon.Repository.EfCore`、`Tenon.Repository.MultiTenant` 与 `Microsoft.EntityFrameworkCore` 9.0.0
- 业务必须实现并注册 Scoped `IEfTenantResolver`，否则 `TenantDbContext` 构造会失败
- `ChangeTenant`/`DisableTenantFilter` 仅用于当前作用域，不能用于全局单例或并行请求；跨租户操作需业务授权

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
