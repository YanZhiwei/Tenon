# Tenon.Infra.RabbitMq

RabbitMQ 连接与生产消费适配基础设施，提供连接管理、交换机/队列声明和生产者/消费者基类。

## 功能

- `AddRabbitMq(IConfigurationSection)`：绑定 `RabbitMqOptions` 并注册单例 `RabbitMqConnection`
- `RabbitMqBroker`：声明 `RabbitMqExchange` 与多个 `RabbitMqQueue`
- `RabbitMqProducer` / `RabbitMqConsumer` 抽象基类，分别封装发布和消费循环
- 模型：`RabbitMqExchange`、`RabbitMqQueue`、`RabbitMqMessage`、`RabbitMqChannel`、`ExchangeType`

## 安装

```bash
dotnet add package Tenon.Infra.RabbitMq --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.RabbitMq;
using Tenon.Infra.RabbitMq.Extensions;
using Tenon.Infra.RabbitMq.Models;

services.AddRabbitMq(configuration.GetSection("RabbitMq"))
    .AddSingleton<RabbitMqProducer, MyProducer>()
    .AddSingleton<RabbitMqConsumer, MyConsumer>();
```

```json
{
  "RabbitMq": {
    "HostName": "localhost",
    "Port": 5672,
    "UserName": "guest",
    "Password": "guest",
    "VirtualHost": "/",
    "AutoReConnect": true,
    "Name": "orders"
  }
}
```

## 使用说明

`RabbitMqConnection` 管理连接与自动重连；`RabbitMqProducer` 子类实现 `GetRabbitMqBroker()` 并调用 `PublishBasicMessage`；`RabbitMqConsumer` 子类实现 `GetRabbitMqQueue()` 与 `BasicConsumerReceived(...)`，由基类处理消费循环、手动/自动确认与拒绝。`AddRabbitMq` 只注册连接，生产者与消费者需要按示例显式注册。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`RabbitMQ.Client`、`Microsoft.Extensions.*`。
- 依赖 `RabbitMQ.Client` 6.8.1 与 Microsoft.Extensions 配置/依赖注入/日志抽象包
- 需要可达的 RabbitMQ 服务；连接失败会抛出异常或由 `TryConnect` 返回失败
- 不提供 CAP 式 Outbox、死信队列自动治理或消息幂等；消费者需自行实现重试和幂等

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
