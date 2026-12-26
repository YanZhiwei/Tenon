# Tenon.EventBus.Cap

DotNetCore.CAP 的可靠事件总线发布适配器，把 `EventBusDescriptor` 事件转换为 CAP 消息发布。

## 功能

- `CapEventBusPublisher` 实现 `IEventBusPublisher`
- 异步发布 `ICapPublisher.PublishAsync(typeof(T).Name, descriptor, string.Empty, cancellationToken)`
- 同步发布 `ICapPublisher.Publish(...)`

## 安装

```bash
dotnet add package Tenon.EventBus.Cap --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using DotNetCore.CAP;
using Tenon.EventBus.Abstractions;
using Tenon.EventBus.Cap;

services.AddCap(options =>
{
    // 配置 CAP 的存储、消息传输和订阅
});
services.AddSingleton<IEventBusPublisher, CapEventBusPublisher>();
```

## 使用说明

本包只提供适配器，不自动注册 CAP 或业务订阅处理器。事件类型名称 `typeof(T).Name` 作为 CAP 主题名，发布内容为事件描述对象；消息可靠性和 Outbox 由 CAP 及其所选存储/传输负责，消费者仍需按 `eventId` 或业务键实现幂等。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`DotNetCore.CAP`、`Tenon.EventBus.Abstractions`、`Microsoft.Extensions.Configuration.Abstractions`。
- 依赖 `DotNetCore.CAP` 8.3.2 与 `Tenon.EventBus.Abstractions`
- CAP 的数据库/消息传输配置、迁移和订阅注册由使用方负责；本包没有 DI 扩展
- 消息类型改名会改变主题名，需同步 CAP 订阅方或使用稳定的路由策略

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
