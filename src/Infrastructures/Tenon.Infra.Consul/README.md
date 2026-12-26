# Tenon.Infra.Consul

Consul 服务注册、服务发现和负载均衡基础设施包，支持 ASP.NET Core 服务注册与 HTTP 请求动态发现。

## 功能

- `AddConsul(consulSection)`：绑定 `ConsulOptions`（ConsulUrl、ServiceName、HealthCheckUrl、Tags、KeyPath、CheckIntervalInSecond、DeregisterCriticalServiceAfter、CheckTimeout）
- `AddConsulDiscovery(discoverySection)`：绑定 `ConsulDiscoveryOptions`，注册 `ILoadBalancer`（默认 `RandomLoadBalancer`）、`ConsulDiscoverDelegatingHandler`
- `UseConsulRegistrationCenter(getServiceAddressHandle)`：使用 `IWebApiServiceDescriptor` 注册当前服务
- 提供 Random、RoundRobin、WeightedRoundRobin、IpHash 负载均衡器和 `ServiceDiscoveryProvider`

## 安装

```bash
dotnet add package Tenon.Infra.Consul --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Abstractions;
using Tenon.AspNetCore;
using Tenon.Infra.Consul.Extensions;

var descriptor = WebServiceDescriptor.CreateInstance(typeof(Program).Assembly);
builder.Services.AddConsul(builder.Configuration.GetSection("Consul"));
builder.Services.AddSingleton<IWebApiServiceDescriptor>(descriptor);
builder.Services.AddConsulDiscovery(builder.Configuration.GetSection("ConsulDiscovery"));

var app = builder.Build();
app.UseConsulRegistrationCenter(() => new Uri("http://localhost:5000"));
```

## 使用说明

`UseConsulRegistrationCenter` 依赖容器中已注册的 `IWebApiServiceDescriptor`；`WebServiceDescriptor` 由 `Tenon.AspNetCore` 提供，并根据 `ASPNETCORE_ENVIRONMENT` 生成服务 ID。`AddConsulDiscovery` 默认注册随机负载均衡器，同时可通过 `ILoadBalancer` 自定义实例选择。`ServiceDiscoveryProvider` 提供健康服务列表和单个服务查询。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Consul`、`Newtonsoft.Json`、`Tenon.Abstractions`、`Tenon.Helper`。
- 依赖 `Consul` 1.7.14.7、`Newtonsoft.Json` 13.0.3 与 Microsoft.Extensions.Hosting 抽象包
- 需要可达的 Consul Agent；本包不提供 Consul 服务端或健康检查端点
- 注册逻辑在宿主启动时读取实际服务地址；`ServiceDiscoveryProvider` 的查询结果受 Consul 健康状态影响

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
