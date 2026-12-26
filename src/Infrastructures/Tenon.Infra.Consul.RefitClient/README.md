# Tenon.Infra.Consul.RefitClient

Consul 服务发现与 Refit REST 客户端集成扩展，通过 Consul 动态选择服务实例并配置 HTTP 客户端。

## 功能

- `AddConsulRestClient<TRestClient>(IConfigurationSection, ILoadBalancer?)`：注册 Refit 客户端、Consul 发现处理器与负载均衡器
- `ConsulRestClientOptions` 继承 `ConsulDiscoveryOptions`，配置 `ConsulUrl` 与 `ServiceName`
- 默认使用 `SystemTextJsonContentSerializer` 与 `RandomLoadBalancer`，可传入自定义 `ILoadBalancer`

## 安装

```bash
dotnet add package Tenon.Infra.Consul.RefitClient --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Refit;
using Tenon.Infra.Consul.RefitClient.Extensions;

public interface IWeatherForecastApi
{
    [Get("/WeatherForecast")]
    Task<string> GetAsync();
}

builder.Services.AddConsulRestClient<IWeatherForecastApi>(
    builder.Configuration.GetSection("ConsulRestClient"));
```

## 使用说明

扩展通过 Refit 注册强类型客户端，基地址来自配置节 `ConsulUrl`，请求经由 `ConsulDiscoverDelegatingHandler` 处理器，按 `ILoadBalancer` 选择健康实例；默认随机负载均衡。配置节缺失或无法绑定时会抛出异常。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Refit`、`Refit.HttpClientFactory`、`Tenon.Infra.Consul`、`Tenon.Serialization.Json`。
- 依赖 `Refit` 8.0.0、`Refit.HttpClientFactory` 8.0.0 与 `Tenon.Infra.Consul`
- Consul 服务未注册或不可达时请求会失败；本包不包含重试、熔断或缓存（可结合 `Tenon.Infra.Polly`）
- 仅注册强类型客户端，不生成接口实现或提供默认 Refit 接口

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
