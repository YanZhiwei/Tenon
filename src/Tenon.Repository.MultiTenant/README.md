# Tenon.Repository.MultiTenant

多租户仓储抽象契约包，定义租户实体、租户筛选、租户仓储和租户解析器接口，不依赖 ORM。

## 功能

- `ITenant<TKey>`、`ITenantAuditable<TUserKey,TTenantKey>`
- `ITenantFilterable<TTenantKey>`：启用/禁用过滤与临时切换租户
- `ITenantRepository<TEntity,TKey,TTenantKey>`：按租户和当前租户查询的仓储契约
- `ITenantResolver<TUserKey,TTenantKey>`：租户与当前用户解析契约

## 安装

```bash
dotnet add package Tenon.Repository.MultiTenant --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Repository;

public sealed class Product : IEntity<long>, ITenant<long>, ICreationModificationAuditable
{
    public long Id { get; set; }
    public long TenantId { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset? UpdatedAt { get; set; }
}
```

## 使用说明

本包只提供接口，可作为业务领域/仓储边界的公共契约；EF Core 查询过滤、实体基类和仓储实现由 `Tenon.Repository.EfCore.MultiTenant` 提供。业务实体可同时实现 `ITenant<TKey>` 与审计接口，查询隔离和写入由具体实现负责。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Repository`。
- 仅依赖 `Tenon.Repository`，没有 EF Core、数据库或 Web 依赖
- 接口本身不强制租户隔离；必须结合实现包的全局过滤器、拦截器和解析器使用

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
