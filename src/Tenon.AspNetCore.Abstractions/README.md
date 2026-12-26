# Tenon.AspNetCore.Abstractions

ASP.NET Core API 的统一结果模型与服务基类，为控制器和业务服务提供一致的成功/问题详情表达。

## 功能

- `ApiResult`：无内容结果封装，支持 `Success`、`Error`、`NotFound`、`BadRequest`、`Conflict`
- `ApiResult<T>`：带 `Content` 的泛型结果，支持 `SuccessResult`、`Error<T>`、`Empty<T>`、隐式转换
- `Succeeded`、`ProblemDetails`、`Timestamp` 属性；`ApiServiceBase` 可作为服务基类

## 安装

```bash
dotnet add package Tenon.AspNetCore.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using System.Net;
using Tenon.AspNetCore.Abstractions;

ApiResult result = ApiResult.Success;
ApiResult error = ApiResult.Error(HttpStatusCode.Conflict, "Conflict", "部门名称已存在");
ApiResult<UserDto> ok = ApiResult<UserDto>.SuccessResult(user);
```

## 使用说明

无泛型 `ApiResult` 在 `ProblemDetails` 为空时 `Succeeded` 为 true；泛型 `ApiResult<T>` 还要求 `Content` 非空才算成功，否则返回 `ProblemDetails` 或由 `AbstractController` 转为 ProblemDetails 响应。`ApiServiceBase` 不强制业务实现，仅提供基类位置。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 只定义结果对象，不依赖 ASP.NET Core MVC 包，不自动执行授权或异常处理
- `ApiResult<T>` 对 `Content` 使用 `default!`，成功结果需由调用方保证非空

## 开发与验证

本包由仓库根目录的 `src/Tenon.sln` 统一构建与测试：

```bash
dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json
dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json
```

完整检查入口、CI 覆盖与限制见 [质量门](../../docs/development/quality-gates.md)，测试边界见 [测试策略](../../docs/development/testing-policy.md)。

## 文档与许可

- [文档索引](../../docs/README.md)、[仓库地图](../../docs/architecture/repository-map.md)、[仓库 README](../../README.md)
- 许可证：[MIT](../../LICENSE)
