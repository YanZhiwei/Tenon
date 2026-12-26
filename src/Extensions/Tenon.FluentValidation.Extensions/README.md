# Tenon.FluentValidation.Extensions

FluentValidation 规则扩展，提供统一的必填校验和文件名合法性校验。

## 功能

- `Required()`：组合 `NotNull` + `NotEmpty`，统一消息模板 `{PropertyName} is required`
- `FileName()`：非空、长度 1–255、禁止 `\ / : * ? " < > |` 的文件名校验

## 安装

```bash
dotnet add package Tenon.FluentValidation.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using FluentValidation;
using Tenon.FluentValidation.Extensions;

public sealed class UploadRequestValidator : AbstractValidator<UploadRequest>
{
    public UploadRequestValidator()
    {
        RuleFor(x => x.Name).Required();
        RuleFor(x => x.FileName).FileName();
    }
}
```

## 使用说明

`Required<T, TProperty>()` 可用于任意属性类型，`FileName<T>()` 只适用于 `string` 属性。规则消息保留 FluentValidation 的 `{PropertyName}` 占位符，便于本地化替换。依赖注入与 ASP.NET Core 请求校验集成请使用配套的 `Tenon.FluentValidation.AspNetCore.Extensions`。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`FluentValidation`、`FluentValidation.DependencyInjectionExtensions`、`Microsoft.Extensions.*`。
- 依赖 `FluentValidation` 11.11.0 与 `FluentValidation.DependencyInjectionExtensions` 11.11.0
- 仅扩展两条规则，不内置语言资源或自动注册验证器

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
