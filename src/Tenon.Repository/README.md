# Tenon.Repository

仓储与审计的零依赖领域契约包，定义实体、通用仓储、当前用户和审计字段接口。

## 功能

- `IEntity<TKey>` 与 `IRepository<TEntity,TKey>`
- 审计接口：`ICreationModificationAuditable`、`IDeletionAuditable<TKey>`、`IAuditableEntity<TKey>`
- `ICurrentUser<TKey>`：为审计提供当前用户 ID

## 安装

```bash
dotnet add package Tenon.Repository --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Repository;

public sealed class Blog : IEntity<long>, ICreationModificationAuditable
{
    public long Id { get; set; }
    public string Url { get; set; } = string.Empty;
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset? UpdatedAt { get; set; }
}

// 业务服务可依赖 IRepository<Blog, long>，由实际持久化包提供实现
```

## 使用说明

`IRepository<TEntity, in TKey>` 定义异步增删改查、分页之外的列表/计数/存在判断和导航属性查询契约；本包不提供任何 EF Core 或数据库实现。需要持久化实现时使用 `Tenon.Repository.EfCore`；需要多租户契约时使用 `Tenon.Repository.MultiTenant`。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 项目文件没有第三方或项目依赖，是纯粹的契约包
- 接口不包含事务、迁移、连接管理或租户过滤实现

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
