# Tenon.AspNetCore

Tenon 的 ASP.NET Core 宿主扩展包，提供统一 API 结果控制器基类、JWT/Basic/Bearer 认证与授权、文件上传校验、异常处理、CORS、模型绑定和 Web 服务描述等集成能力。

## 功能

- `AbstractController`：把 `ApiResult`/`ApiResult<T>` 映射为 HTTP 结果和 ProblemDetails
- `JwtOptions`、`JwtOptionsExtension`：生成 TokenValidationParameters、访问/刷新/ID Token 与声明解析
- `AddFileUpload` + `FileUploadValidationFilter`：按扩展名、大小、文件名规则校验上传并本地化错误
- `ConfigureJsonOptions`、`ConfigureInvalidModelStateResponse`、`AddCors`：统一 JSON、模型校验和跨域配置
- `AuthorizeScopeAttribute`、`AuthorizePolicy`、Basic/Bearer 认证处理器与授权要求
- `WebServiceDescriptor`：为 Consul 注册等场景生成服务标识和版本描述

## 安装

```bash
dotnet add package Tenon.AspNetCore --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.AspNetCore.Extensions;
using Tenon.AspNetCore.Filters;

builder.Services
    .AddLocalization(options => options.ResourcesPath = "Resources")
    .AddFileUpload(builder.Configuration.GetSection("FileUploadSettings"));

builder.Services.AddControllers()
    .ConfigureJsonOptions()
    .ConfigureInvalidModelStateResponse();

[ApiController]
public sealed class UploadController : AbstractController
{
    [HttpPost]
    [ServiceFilter(typeof(FileUploadValidationFilter))]
    public IActionResult Upload(IFormFile file) => Ok(file.FileName);
}
```

```json
{
  "FileUploadSettings": {
    "MaxRequestBodySize": 104857600,
    "MaxFileSize": 10485760,
    "AllowedExtensions": [ ".jpg", ".png", ".pdf" ],
    "ValidateFileName": true
  }
}
```

## 使用说明

`AddFileUpload` 会绑定 `FileUploadOptions`、校验配置、注册本地化与验证过滤器，并将 `MultipartBodyLengthLimit` 设为 `MaxFileSize`；`ConfigureJwtBearerAuthenticationOptions<TBearerAuthenticationHandler>` 需要传入具体的认证处理器类型和 `BearerSchemeOptions` 配置回调。更多认证、上传和示例路径见仓库 `samples/` 对应项目。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Abstractions`、`Tenon.AspNetCore.Abstractions`、`Tenon.AspNetCore.Identity.Extensions`、`Tenon.Extensions`、`System.IdentityModel.Tokens.Jwt`、`Microsoft.Extensions.*`。
- 依赖 `Tenon.Abstractions`、`Tenon.AspNetCore.Abstractions`、`Tenon.AspNetCore.Identity.Extensions`、`Tenon.Serialization.Abstractions` 与 `System.IdentityModel.Tokens.Jwt` 8.5.0
- `AddFileUpload` 内部会构建服务提供器以生成本地化验证器，注册后应避免重复调用；文件上传校验不替代对象存储安全策略
- 当前没有独立测试项目覆盖该包；认证、上传和 JSON 行为需结合宿主集成测试验证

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
