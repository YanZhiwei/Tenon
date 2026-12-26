# Tenon.Infra.Serilog

Serilog 与 Tenon 日志配置/日志事件补充字段的基础设施包。

## 功能

- 公开 `SerilogOptions`：`IsClearProviders` 与 `Application` 配置字段
- 内部提供线程 ID 和 ASP.NET Core 环境名的 `ILogEventEnricher` 实现
- 依赖 `Serilog` 4.2.0 作为日志核心

## 安装

```bash
dotnet add package Tenon.Infra.Serilog --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Serilog;
using Tenon.Infra.Serilog.Configurations;

var options = configuration.GetSection("Serilog").Get<SerilogOptions>();
// 使用标准 Serilog 组合；AspNetCore 宿主集成可使用 Tenon.Serilog.AspNetCore.Extensions
```

## 使用说明

本包当前没有公开的 `IServiceCollection`/`IHostBuilder` 扩展方法，`ThreadIdEnricher` 与 `AspNetCoreEnvironmentEnricher` 为 internal，不能被外部直接实例化。若需在宿主中配置控制台和滚动文件日志，请使用配套的 `Tenon.Serilog.AspNetCore.Extensions`（提供 `ConfigureSerilogLogging`）或在应用自己的 Serilog 管道中注册 Sink 和 Enricher。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Serilog`。
- 仅公开配置模型；不要把 internal enricher 当作可调用 API
- 不包含日志输出目标、级别过滤或集中式日志采集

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
