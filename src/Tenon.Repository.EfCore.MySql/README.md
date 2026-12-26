# Tenon.Repository.EfCore.MySql

EF Core MySQL/SQLite 之外的关系数据库适配包之一，提供 MySQL DbContext、注册扩展与 MySQL UnitOfWork。

## 功能

- `AddEfCoreMySql<TDbContext>(mysqlSection, mysqlOptionsAction?, interceptors?)`
- `MySqlDbContext` 基类与 `MySqlUnitOfWork` 工作单元
- 配置节绑定 `DbOptions.ConnectionString`，通过 Pomelo `UseMySql` 与 `ServerVersion.AutoDetect` 配置连接

## 安装

```bash
dotnet add package Tenon.Repository.EfCore.MySql --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Microsoft.EntityFrameworkCore;
using Tenon.Repository.EfCore.MySql.Extensions;

services.AddEfCoreMySql<AppDbContext>(
    configuration.GetSection("MySql"),
    mysqlOptions => mysqlOptions.EnableRetryOnFailure());
```

```json
{
  "MySql": {
    "ConnectionString": "Server=localhost;Database=app;User=root;Password=secret;"
  }
}
```

## 使用说明

`AddEfCoreMySql` 复用 `Tenon.Repository.EfCore.AddEfCore` 的拦截器、仓储扫描、审计与工作单元注册，并通过配置节 `DbOptions` 获取连接字符串。`ServerVersion.AutoDetect` 会在构造选项时探测数据库版本，因此应用启动/解析 DbContext 时需要数据库可达。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Pomelo.EntityFrameworkCore.MySql`、`Microsoft.EntityFrameworkCore.Relational`、`Tenon.Repository.EfCore`、`Tenon.Repository`、`Microsoft.Extensions.*`。
- 依赖 `Pomelo.EntityFrameworkCore.MySql` 9.0.0-preview.1 与 `Microsoft.EntityFrameworkCore.Relational` 9.0.0；当前预览版依赖范围较窄，升级时需验证兼容性
- 必须配置可用的 MySQL 服务；数据库不可达时 `ServerVersion.AutoDetect` 会失败
- 不提供 MySQL 迁移脚本或种子数据；需由业务项目管理迁移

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
