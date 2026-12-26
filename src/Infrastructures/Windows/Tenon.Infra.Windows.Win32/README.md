# Tenon.Infra.Windows.Win32

Windows Win32 窗口、进程、显示器和全局输入钩子的薄封装，基于 CsWin32 生成的 P/Invoke 与数据模型。

## 功能

- `Window`：窗口查找、显示、位置设置、窗口样式读取/修改、矩形和扩展边框查询
- `Process`：DPI 感知设置与 CoreWindow 句柄查找
- `DisplayMonitor` / `DisplayDevice`：主显示器与显示器列表查询
- `KeyboardHook`、`MouseHook`：全局键盘/鼠标钩子安装与卸载
- `HwndExtensions`、`IntPtrExtension`、`Rect`、`SetWindowPosFlags` 等辅助类型

## 安装

```bash
dotnet add package Tenon.Infra.Windows.Win32 --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Windows.Win32;

var displays = DisplayMonitor.GetDisplayDevices();
var windows = Process.FindCoreWindows(processId);
if (windows.Any())
{
    var rectangle = Window.GetRectangle(windows.First());
}
```

## 使用说明

包内 P/Invoke 由 `Microsoft.Windows.CsWin32` 与 Win32 Metadata 生成，窗口句柄使用 `Tenon.Infra.Windows.Win32` 的模型类型。调用方必须运行在 Windows 桌面环境，并确保句柄有效；`KeyboardHook`/`MouseHook` 属于进程级全局副作用，使用后应调用 `Uninstall` 且谨慎处理权限。

## 兼容性与限制

- 目标框架：`net9.0-windows`。
- 依赖：`AutoMapper`、`Microsoft.Windows.CsWin32`、`Microsoft.Windows.SDK.Win32Metadata`。
- 目标为 `net9.0-windows`，依赖 Windows 桌面 API 与 `AutoMapper` 14.0.0
- 不提供托管窗口框架或业务窗口管理器；`Process` 类型会与 `System.Diagnostics.Process` 重名，注意命名空间别名
- 未在 CI 中执行 Windows 实机验收，需在目标 Windows 版本验证句柄和 DPI 行为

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
