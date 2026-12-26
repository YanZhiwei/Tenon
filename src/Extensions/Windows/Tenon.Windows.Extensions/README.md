# Tenon.Windows.Extensions

在 `System.Diagnostics.Process` 上查找进程拥有的原生窗口句柄的 Windows 便捷扩展。

## 功能

- `FindCoreWindows(this Process)`：返回进程的所有 CoreWindow 句柄
- `FindFirstCoreWindows(this Process)`：返回第一个窗口句柄
- 复用 `Tenon.Infra.Windows.Win32.Process` 的窗口查找实现

## 安装

```bash
dotnet add package Tenon.Windows.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Windows.Extensions;

using var process = System.Diagnostics.Process.GetCurrentProcess();
var windows = process.FindCoreWindows();
var first = process.FindFirstCoreWindows();
```

## 使用说明

扩展方法把 `System.Diagnostics.Process.Id` 传给 Win32 窗口枚举实现，不启动或管理进程生命周期。调用方应确保进程仍在运行，并在 Windows 目标上运行。

## 兼容性与限制

- 目标框架：`net9.0-windows`。
- 依赖：`Tenon.Infra.Windows.Win32`。
- 仅支持 `net9.0-windows` 目标，需要 Windows 平台
- 返回的是原生窗口句柄，句柄可能随后续窗口变化失效；调用方需自行校验生命周期

## 开发与验证

本包由仓库根目录的 `src/Tenon.sln` 统一构建与测试：

```bash
dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json
dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json
```

完整检查入口、CI 覆盖与限制见 [质量门](../../../../docs/development/quality-gates.md)，测试边界见 [测试策略](../../../../docs/development/testing-policy.md)。

## 文档与许可

- [文档索引](../../../../docs/README.md)、[仓库地图](../../../../docs/architecture/repository-map.md)、[仓库 README](../../../../README.md)
- 许可证：[MIT](../../../../LICENSE)
