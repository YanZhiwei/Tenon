# Tenon.Infra.Polly

Polly 弹性策略辅助包，为 `HttpClient` 提供默认或自定义的重试、超时和熔断管道。

## 功能

- `AddHttpPolicyHandlers(this IHttpClientBuilder, IEnumerable<IAsyncPolicy<HttpResponseMessage>>?)`：为 HTTP 客户端附加策略
- `PolicyHelper`：提供默认重试、超时和熔断策略工厂
- 默认重试：超时或 5xx 响应后等待 3 秒、5 秒
- 默认超时：10 秒；默认熔断：10 次异常后打开 3 分钟

## 安装

```bash
dotnet add package Tenon.Infra.Polly --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Polly.Extensions;

services.AddHttpClient("orders")
    .AddHttpPolicyHandlers();
```

## 使用说明

不传 `policies` 时按 Retry、Timeout、CircuitBreaker 的顺序添加默认策略；传入自定义 `IAsyncPolicy<HttpResponseMessage>` 集合时只使用传入策略。`PolicyHelper` 的策略可单独复用或组合。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Polly`、`Microsoft.Extensions.Http`、`Microsoft.Extensions.Http.Polly`、`Microsoft.Extensions.*`。
- 依赖 `Polly` 8.5.2、`Microsoft.Extensions.Http` 9.0.0 与 `Microsoft.Extensions.Http.Polly` 9.0.0
- 默认策略为固定参数，没有配置节绑定；强一致或非幂等请求需自行评估重试副作用
- 不包含日志、回退（Fallback）或业务补偿，需按调用场景定制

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
