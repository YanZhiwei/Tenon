# Tenon.Helper

Tenon 提供的通用工具库，集中格式化转换、类型检查、文件路径、进程、随机数、反射和链式校验等纯辅助能力。

## 功能

- `Checker`：链式参数校验，覆盖非空、数字、邮箱、IP、身份证、文件路径、目录存在等规则
- `Tenon.Helper.Internal` 下的 `ConvertHelper`、`CheckHelper`、`EnumHelper`、`FileHelper`、`PathHelper`、`ProcessHelper`、`RandomHelper`、`ReflectHelper`、`RegexHelper`、`StopwatchHelper`、`CompressHelper` 等
- `RegexDefaults`：常用日期、车牌、金额等正则表达式常量

## 安装

```bash
dotnet add package Tenon.Helper --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Helper;
using Tenon.Helper.Internal;

var validation = Checker.Begin()
    .NotNullOrEmpty("demo", nameof(args))
    .IsEmail("user@example.com", "email");

var number = "42".ToIntOrDefault();
var samePath = PathHelper.IsSame(@"C:\data", @"c:\DATA");
var duration = StopwatchHelper.Execute(() => _ = number + 1);
```

## 使用说明

多数扩展方法位于 `Tenon.Helper.Internal` 命名空间，使用前需显式 `using Tenon.Helper.Internal`；`Checker` 的链式校验返回带 `IsValid` 与消息字段的 `Validation` 对象。`ProcessHelper` 可运行本地命令，属于操作系统副作用边界，调用时必须限定可信输入和权限范围；`RandomHelper` 及文件/压缩工具不应用于密码学随机数或不可信文件解压场景。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Extensions`。
- 依赖 `Tenon.Extensions`、.NET 9 与部分 `System.Data`/`System.Drawing` 类型；不提供依赖注入注册
- 工具函数覆盖广但不构成业务规则或安全边界；文件、进程、网络操作需调用方自行做权限、异常和超时处理
- 当前没有独立测试项目覆盖该包，使用前应在实际目标平台验证相关辅助方法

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
