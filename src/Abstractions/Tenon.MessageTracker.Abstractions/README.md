# Tenon.MessageTracker.Abstractions

消息幂等跟踪契约，用于记录事件是否已处理及防止重复消费。

## 功能

- `IMessageTracker`：提供跟踪器名称、查询是否已处理、标记已处理三个成员
- `HasProcessedAsync` 与 `MarkAsProcessedAsync` 接受 `eventId`、`trackerName` 和 `CancellationToken`

## 安装

```bash
dotnet add package Tenon.MessageTracker.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.MessageTracker.Abstractions;

public sealed class OrderEventHandler(IMessageTracker tracker)
{
    public async Task HandleAsync(long eventId, CancellationToken token = default)
    {
        const string name = "order-handler";
        if (await tracker.HasProcessedAsync(eventId, name, token))
            return;

        // 处理事件
        await tracker.MarkAsProcessedAsync(eventId, name, token);
    }
}
```

## 使用说明

调用方负责确定稳定的事件标识和跟踪器名称；`trackerName` 用于隔离不同处理器对同一事件的幂等记录。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 本包不提供持久化实现；可使用 `Tenon.MessageTracker.EfCore`
- 并发重复投递下的唯一约束与事务策略由具体实现处理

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
