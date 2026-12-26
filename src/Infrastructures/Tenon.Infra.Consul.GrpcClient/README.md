# Tenon.Infra.Consul.GrpcClient

Consul 服务发现与 gRPC 客户端集成扩展，通过 Consul 解析服务地址并提供 gRPC 负载均衡配置。

## 功能

- `AddConsulRestClient<TGrpcClient>(IConfigurationSection, ILoadBalancer?)`：注册 gRPC 客户端及 Consul 解析器（历史方法名保留 Rest 字样）
- `ConsulGrpcResolver` / `ConsulGrpcResolverFactory`：把 Consul 健康服务地址接入 gRPC 名称解析
- `ConsulGrpcClientOptions` 继承 `ConsulDiscoveryOptions`，支持 `ConsulUrl` 与 `ServiceName`
- 复用 `ILoadBalancer` 选择服务实例，未传入时默认 `RandomLoadBalancer`

## 安装

```bash
dotnet add package Tenon.Infra.Consul.GrpcClient --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Consul.GrpcClient.Extensions;

// OrdersGrpcClient 为 Grpc.Net.ClientFactory 可注册的 gRPC 客户端类型
builder.Services.AddConsulRestClient<OrdersGrpcClient>(
    builder.Configuration.GetSection("ConsulGrpcClient"));
```

```json
{
  "ConsulGrpcClient": {
    "ConsulUrl": "http://127.0.0.1:8500",
    "ServiceName": "OrderService"
  }
}
```

## 使用说明

扩展会注册 `AddGrpcClient<TGrpcClient>`、`ConsulGrpcResolverFactory`、`ConsulDiscoverDelegatingHandler` 与 `ILoadBalancer`，并把配置节同时绑定为 `ConsulGrpcClientOptions` 和 `ConsulDiscoveryOptions`。配置节必须提供有效的 `ConsulUrl` 和 `ServiceName`。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Grpc.Net.Client`、`Grpc.Net.ClientFactory`、`Tenon.Infra.Consul`、`Newtonsoft.Json`。
- 依赖 `Grpc.Net.Client` 2.67.0、`Grpc.Net.ClientFactory` 2.67.0 与 `Tenon.Infra.Consul`
- 当前 `ConfigureChannel` 固定使用 `ChannelCredentials.Insecure`；生产环境需评估 TLS 代理或自行扩展
- 需要可达的 Consul 与健康服务注册；本包不启动 Consul 或业务服务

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
