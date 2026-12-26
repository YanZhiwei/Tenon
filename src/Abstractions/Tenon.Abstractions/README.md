# Tenon.Abstractions

Tenon 的基础应用服务契约与程序集扫描注册工具，提供应用服务标记、服务描述符和 DTO 标记接口。

## 功能

- `IAppService`：应用服务接口的统一标记，供 `RegisterAppServices` 扫描注册
- `IServiceDescriptor`、`IWebApiServiceDescriptor`：服务标识、版本、描述与 CORS 策略描述契约
- `IDto`：DTO 标记接口
- `RegisterAppServices(this IServiceCollection, Assembly)`：扫描实现 IAppService 派生接口的非抽象类并注册为 Scoped

## 安装

```bash
dotnet add package Tenon.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Abstractions;
using Tenon.Abstractions.Extensions;

public interface IOrderService : IAppService { }

public sealed class OrderService : IOrderService { }

builder.Services.RegisterAppServices(typeof(OrderService).Assembly);
var orderService = app.Services.GetRequiredService<IOrderService>();
```

## 使用说明

`RegisterAppServices` 只遍历非抽象类，并为每个实现类型注册其继承自 `IAppService` 的接口（不包含 `IAppService` 本身）；服务在依赖注入容器中按接口解析，生命周期为 Scoped。`IWebApiServiceDescriptor` 的实现类型由 Web 服务方提供，可配合 Consul 注册或服务元数据使用。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.Extensions.*`、`Tenon.Extensions`。
- 只负责契约与接口扫描，不包含具体实现、参数校验或业务规则
- 扫描依赖程序集中的公开接口继承关系；无匹配接口的类不会被注册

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
