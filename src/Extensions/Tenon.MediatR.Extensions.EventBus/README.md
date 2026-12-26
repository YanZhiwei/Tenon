# Tenon.MediatR.Extensions.EventBus

基于 MediatR 的进程内事件总线适配，提供事件基类、发布接口和 Scoped 注册扩展。

## 功能

- `IEvent : INotification` 与 `EventBase`（`OccurredOn` 为 UTC 时间）
- `IEventBus.PublishAsync<TEvent>` 发布进程内事件
- `AddMediatREventBus(Action<MediatRServiceConfiguration>)` 注册 MediatR 与 Scoped `IEventBus`

## 安装

```bash
dotnet add package Tenon.MediatR.Extensions.EventBus --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.MediatR.Extensions.EventBus;
using Tenon.MediatR.Extensions.EventBus.Extensions;

builder.Services.AddMediatREventBus(cfg =>
    cfg.RegisterServicesFromAssembly(typeof(Program).Assembly));

public sealed class OrderCreated : EventBase
{
    public long OrderId { get; init; }
}

public sealed class OrderService(IEventBus eventBus)
{
    public Task CreateAsync(long id) => eventBus.PublishAsync(new OrderCreated { OrderId = id });
}
```

## 使用说明

消费者通过实现 `INotificationHandler<OrderCreated>` 接收事件；`IEventBus` 生命周期为 Scoped，每次发布直接调用 MediatR 通知管道。该包与 `Tenon.EventBus.Abstractions` 的可靠消息发布契约是不同边界：本包面向单进程内事件，不提供持久化或跨进程投递。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`MediatR`。
- 依赖 `MediatR` 12.4.1；版本升级需核对 MediatR 授权与 API 变化
- 不保证进程崩溃后的消息恢复、重试或顺序；跨进程事件请使用消息总线适配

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
