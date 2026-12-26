# Tenon.EventBus.Abstractions

事件总线发布契约与事件描述模型，用于隔离业务事件与具体消息中间件。

## 功能

- `IEventBusPublisher`：同步与异步发布 `EventBusDescriptor` 派生事件
- `EventBusDescriptor`：事件 ID、时间、来源和目标字段
- `IInProcessEventBus`、`IDistrbutedEventBus`：事件总线能力的标记接口（保留现有名称拼写）

## 安装

```bash
dotnet add package Tenon.EventBus.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.EventBus.Abstractions;
using Tenon.EventBus.Abstractions.Models;

public sealed class OrderCreatedEvent : EventBusDescriptor
{
    public OrderCreatedEvent(long id) : base(id, "Order") { }
}

public sealed class OrderPublisher(IEventBusPublisher publisher)
{
    public Task PublishAsync(OrderCreatedEvent message) => publisher.PublishAsync(message);
}
```

## 使用说明

`EventBusDescriptor` 的 `EventTime` 默认为当前 UTC 时间，`EventSource` 与 `EventTarget` 默认为空字符串。发布端只依赖本包的 `IEventBusPublisher`；可靠消息投递由 `Tenon.EventBus.Cap` 等适配包实现，进程内事件总线由 MediatR 扩展包提供独立契约。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 不提供消息存储、重试、幂等消费或传输实现
- `IInProcessEventBus` 与 `IDistrbutedEventBus` 当前为空标记接口，不构成完整发布 API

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
