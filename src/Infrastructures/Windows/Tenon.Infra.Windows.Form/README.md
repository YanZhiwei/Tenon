# Tenon.Infra.Windows.Form

WinForms 常用控件与窗体辅助方法集合，覆盖 UI 线程调度、布局、消息框、文件对话框、表格和树形控件等场景。

## 功能

- 窗体与应用：单实例、退出拦截、全屏、工作集调整、执行目录读取
- 常用控件扩展：TextBox 水印/数字输入、ComboBox/CheckedListBox 数据源、MessageBox、OpenFileDialog/OpenFolderDialog
- 数据展示：DataGridView 动态绑定、表头复选框、序号列、列宽自适应；TreeView 目录加载、高亮、序列化和右键菜单
- UI 辅助：`UIHelper.UIThread`、`ColorConsole`、`TooltipHelper`、`TabControlHelper`、`LanguageHelper` 等

## 安装

```bash
dotnet add package Tenon.Infra.Windows.Form --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Windows.Form.Common;

textBox.OnlyInputNumber();
textBox.SetWatermark("请输入数量");
form.ToFullScreen();
treeView.LoadDirectory(@"C:\example");
```

## 使用说明

所有方法位于 `Tenon.Infra.Windows.Form.Common` 命名空间，按 WinForms 控件类型提供静态扩展方法；本包不注册 DI 服务、不创建应用入口。`UIThread` 等线程切换辅助方法要求控件已创建，跨线程访问前仍需遵守 WinForms 线程模型。

## 兼容性与限制

- 目标框架：`net9.0-windows`。
- 依赖：`Tenon.Helper`、`Tenon.Infra.Windows.Win32`。
- 目标为 `net9.0-windows`，仅支持 Windows 桌面与 WinForms
- 部分控件场景依赖 UI 线程和当前消息循环；控制台类辅助方法不适用于服务端
- 工具方法覆盖 WinForms 常用操作，但不替代业务表单校验与可访问性设计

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
