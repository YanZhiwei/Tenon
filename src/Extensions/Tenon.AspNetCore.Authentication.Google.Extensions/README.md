# Tenon.AspNetCore.Authentication.Google.Extensions

ASP.NET Core Google OAuth 认证配置扩展，支持从配置节绑定 Google 客户端参数并附加 Prompt 参数。

## 功能

- `AddGoogleScope(this AuthenticationBuilder, IConfigurationSection, Action<GoogleOptions>?)` 注册 Google 认证方案
- 从配置节读取 `ClientId`、`ClientSecret`、`Scope`、`AccessType`、`Prompt`，并支持在回调中继续定制
- 自动校验 ClientId/ClientSecret，Scope 存在时添加到认证请求

## 安装

```bash
dotnet add package Tenon.AspNetCore.Authentication.Google.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.AspNetCore.Authentication.Google.Extensions.Extensions;

var builder = WebApplication.CreateBuilder(args);
builder.Services
    .AddAuthentication()
    .AddGoogleScope(builder.Configuration.GetSection("Authentication:Google"));
```

```json
{
  "Authentication": {
    "Google": {
      "ClientId": "your-client-id",
      "ClientSecret": "your-client-secret",
      "Prompt": "consent",
      "Scope": [ "email", "profile" ]
    }
  }
}
```

## 使用说明

`Prompt` 默认值为 `none`，可设为 `consent` 或 `select_account`，其值会附加到 Google 授权重定向地址。配置对象使用继承自 ASP.NET Core `GoogleOptions` 的字段；可在回调中继续设置自定义事件或其他选项。

## 兼容性与限制

- 目标框架：`Microsoft.Extensions.*`。
- 依赖：`M`、`i`、`c`、`r`、`o`、`s`、`o`、`f`、`t`、`.`、`A`、`s`、`p`、`N`、`e`、`t`、`C`、`o`、`r`、`e`、`.`、`A`、`u`、`t`、`h`、`e`、`n`、`t`、`i`、`c`、`a`、`t`、`i`、`o`、`n`、`.`、`G`、`o`、`o`、`g`、`l`、`e`。
- 依赖 `Microsoft.AspNetCore.Authentication.Google` 9.0.0 及 Microsoft.Extensions 配置/依赖注入包
- 需要有效的 Google OAuth 客户端凭据；配置缺失会抛出参数异常
- 本包只做认证客户端配置，不提供令牌存储或业务授权策略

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
