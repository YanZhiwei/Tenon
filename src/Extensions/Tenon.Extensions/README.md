# Tenon.Extensions

Tenon 通用扩展方法集合，覆盖集合、异常、表达式、程序集、进程、反射、字符串和类型判断。

## 功能

- 集合：`ContainIgnoreCase`、`IsNullOrEmpty`
- 异常：`GetExceptionDetail` 输出完整异常细节
- 表达式：`GetMemberName`、`GetMemberInfo` 解析属性成员
- 反射与程序集：`GetSubInterfaces`、`IsNotAbstractClass`、`HasAttribute`、`IsReturnTask`、`IsTaskWithResult`、`IsTask`
- 字符串与进程：`CompareIgnoreCase`、`Escape`/`UnEscape`、`Unique`、`IsEmpty`、`WaitForExitAsync`

## 安装

```bash
dotnet add package Tenon.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Extensions.Collection;
using Tenon.Extensions.Expression;
using Tenon.Extensions.System;

var same = "Tenon".CompareIgnoreCase("TENON");
var contains = new[] { "Cache", "Lock" }.ContainIgnoreCase("cache");
var name = ((Expression<Func<User, object>>)(x => x.Name!)).GetMemberName();
var interfaces = typeof(MyService).Assembly.GetSubInterfaces(typeof(IAppService));
var id = string.Concat("order-", StringExtension.Unique());
```

## 使用说明

这些方法都是无状态的纯辅助函数，不注册服务也不访问外部存储。命名空间按职责拆分在 `Tenon.Extensions.Collection`、`Tenon.Extensions.Exception`、`Tenon.Extensions.Expression`、`Tenon.Extensions.System`；`GetExceptionDetail` 会把异常链展开为字符串，日志输出前仍应按安全规则脱敏。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 不包含配置、依赖注入或业务规则；不应作为万能字符串/反射工具滥用
- `Process.WaitForExitAsync` 是旧目标框架兼容辅助方法，新项目可优先使用 .NET 自带 API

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
