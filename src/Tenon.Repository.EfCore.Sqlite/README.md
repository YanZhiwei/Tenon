# Tenon.Repository.EfCore.Sqlite

EF Core SQLite 适配包，提供 SQLite DbContext 注册、配置模型和 SQLite UnitOfWork。

## 功能

- `AddEfCoreSqlite<TDbContext>(sqliteSection, sqliteOptionsAction?, interceptors?)`
- `SqliteOptions.ConnectionString` 配置连接字符串
- `SqliteUnitOfWork` 实现 `IUnitOfWork`，并注册基础 `EfRepository<EfEntity>` 映射

## 安装

```bash
dotnet add package Tenon.Repository.EfCore.Sqlite --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Repository.EfCore.Sqlite.Extensions;

services.AddEfCoreSqlite<AppDbContext>(
    configuration.GetSection("Sqlite"),
    sqliteOptions => sqliteOptions.CommandTimeout(30));
```

```json
{
  "Sqlite": {
    "ConnectionString": "Data Source=tenon.db"
  }
}
```

## 使用说明

与 `AddEfCore` 的按程序集自动扫描仓储不同，`AddEfCoreSqlite` 当前注册 SQLite `IUnitOfWork`、传入/已注册的审计拦截器以及 `IEfRepository<EfEntity,long>` 基础映射；业务实体仓储可按需显式注册。`SqliteOptions` 的连接字符串缺省为空，应显式提供。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.EntityFrameworkCore.Sqlite`、`Microsoft.EntityFrameworkCore.Design`、`Tenon.Repository.EfCore`、`Microsoft.Extensions.*`。
- 依赖 `Microsoft.EntityFrameworkCore.Sqlite` 9.0.0 与 `Microsoft.EntityFrameworkCore.Design` 9.0.0
- 不会自动为所有实体注册 `IRepository<T,long>`；若需要与 `AddEfCore` 相同的全量仓储扫描，请使用 `AddEfCore` 并自行配置 `UseSqlite`
- 不管理数据库文件迁移或备份；SQLite 多实例/并发写入能力有限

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
