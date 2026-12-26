# Tenon.Serilog.AspNetCore.Extensions

ASP.NET Core 宿主 Serilog 配置扩展，按配置节设置控制台与滚动文件日志。

## 功能

- `ConfigureSerilogLogging(this IHostBuilder, IConfiguration)`：绑定 `Serilog` 配置节并启用 Serilog
- `SerilogOptions`：日志根目录、控制台模板、文件路径、滚动周期、保留文件数
- 内置 `ReadFrom.Configuration`、`ReadFrom.Services` 与 `Enrich.FromLogContext`

## 安装

```bash
dotnet add package Tenon.Serilog.AspNetCore.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Serilog.AspNetCore.Extensions.Extensions;

var builder = WebApplication.CreateBuilder(args);
builder.Host.ConfigureSerilogLogging(builder.Configuration);
```

```json
{
  "Serilog": {
    "LogFolder": "tenon",
    "Console": {
      "OutputTemplate": "[{Timestamp:HH:mm:ss} {Level:u3}] {Message:lj}{NewLine}{Exception}"
    },
    "File": {
      "Path": "logs/.log",
      "RollingInterval": "Day",
      "RetainedFileCountLimit": 7
    }
  }
}
```

## 使用说明

`LogFolder` 默认是 `tenon`，扩展会把它放在 `Environment.SpecialFolder.LocalApplicationData` 下；`File.Path` 默认 `logs/.log`，按天滚动并默认保留 7 个文件。控制台和文件的 `OutputTemplate` 均有默认值；日志级别、额外 Sink 仍由 Serilog 配置文件或 `ReadFrom.Configuration` 负责。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Serilog.AspNetCore`、`Microsoft.Extensions.Configuration.Abstractions`。
- 依赖 `Serilog.AspNetCore` 9.0.0 与配置抽象包
- 默认写入本机 LocalApplicationData 目录；容器或受限环境需显式配置路径并确认目录可写
- 未设置 `IsClearProviders` 等 `Tenon.Infra.Serilog.SerilogOptions` 的自动处理，需在宿主配置中明确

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
