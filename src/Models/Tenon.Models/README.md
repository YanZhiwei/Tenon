# Tenon.Models

Web API 分页响应与 keyed 服务描述模型的轻量共享包。

## 功能

- `PagedListDto<T>`、`PagedResultDto<T>`：支持从 `SearchPagedDto` 或显式页码构造分页结果，提供总数、总页数、行数等属性
- `KeyedServiceDescriptor`：保存服务键的简单模型
- 保留 `Tenon.Models.IMessageTracker` 历史接口（新项目应优先使用 `Tenon.MessageTracker.Abstractions`）

## 安装

```bash
dotnet add package Tenon.Models --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.AspNetCore.DTOs.Request;
using Tenon.Models.Dtos;

var paged = new PagedResultDto<UserDto>(pageIndex: 1, pageSize: 20, data: users, count: total);
var rows = paged.RowsCount;
```

## 使用说明

`PagedListDto<T>` 与 `PagedResultDto<T>` 当前具有相同的分页字段与构造重载（`Data`、`RowsCount`、`PageIndex`、`PageSize`、`TotalCount`、`PageCount`），作为兼容的两个名称保留，可按 API 风格择一使用。`PageCount` 使用当前页数据行数计算，不是基于服务端总数；`Data` 赋值为 null 时回退为空数组。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Abstractions`、`Tenon.AspNetCore`。
- 分页构造需要 `SearchPagedDto` 基类
- `Tenon.Models.IMessageTracker` 是旧接口定义，与 `Tenon.MessageTracker.Abstractions.IMessageTracker` 不兼容，新代码不要混用
- 本包不提供分页查询执行器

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
