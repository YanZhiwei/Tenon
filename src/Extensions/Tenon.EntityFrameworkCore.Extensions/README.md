# Tenon.EntityFrameworkCore.Extensions

Entity Framework Core 常用扩展：事务执行、分页查询、条件过滤和分页结果模型。

## 功能

- `ExecuteInTransactionAsync`：基于 `CreateExecutionStrategy` 在事务中执行操作，并支持按结果决定提交或回滚
- `ToPagedListAsync`：统计总数后按页码返回 `PagedList<T>`
- `WhereIf`：按条件链式追加谓词
- `PagedList<T>`：数据、当前页、每页数量、总数、总页数及前后页判断

## 安装

```bash
dotnet add package Tenon.EntityFrameworkCore.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Microsoft.EntityFrameworkCore;
using Tenon.EntityFrameworkCore.Extensions;

var result = await dbContext.ExecuteInTransactionAsync(async () =>
{
    dbContext.Users.Add(new User { Name = "Alice" });
    await dbContext.SaveChangesAsync();
    return true;
}, success => success);

var page = await dbContext.Users
    .WhereIf(keyword is not null, x => x.Name!.Contains(keyword!))
    .OrderBy(x => x.Id)
    .ToPagedListAsync(pageIndex: 1, pageSize: 20);
```

## 使用说明

事务包装会把未处理异常回滚并包装为 `Exception("Transaction failed.", ex)` 抛出；分页使用 `pageIndex` 从 1 开始、通过 `Skip((pageIndex - 1) * pageSize)` 查询，空结果返回全零的 `PagedList<T>`。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.EntityFrameworkCore`。
- 提供扩展方法而非仓储或事务管理器；事务边界由调用方控制
- 分页查询依赖 EF Core 的 `CountAsync` 与分页查询，不能用于内存集合
- 当前没有独立单元测试覆盖该包，需由使用方按实际 DbContext 验证

## 开发与验证

本包由仓库根目录的 `src/Tenon.sln` 统一构建与测试：

```bash
dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json
dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json
```

完整检查入口、CI 覆盖与限制见 [质量门](../../../docs/development/quality-gates.md)，测试边界见 [测试策略](../../../docs/development/testing-policy.md)。

## 文档与许可

- [文档索引](../../../docs/README.md)、[仓库地图](../../../docs/architecture/repository-map.md)、[仓库 README](../../../README.md)
- 许可证：[MIT](../../../LICENSE)
