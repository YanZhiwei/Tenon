# Tenon.AspNetCore.Identity.Extensions

ASP.NET Core Identity 与 JWT 场景的常用扩展：从 ClaimsPrincipal 读取用户 ID，以及提取 IdentityResult 错误信息。

## 功能

- `ClaimsPrincipal.GetUserId()`：读取 JWT `sub` 声明并尝试转换为 `long?`
- `IdentityResult.GetErrorMessage()`：返回首个 Identity 错误描述；成功或无错误时返回空字符串

## 安装

```bash
dotnet add package Tenon.AspNetCore.Identity.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.AspNetCore.Identity.Extensions;

var userId = User.GetUserId(); // long?，sub 不存在或非数字时为 null
var error = identityResult.GetErrorMessage();
```

## 使用说明

`GetUserId` 使用 `JwtRegisteredClaimNames.Sub` 读取 `sub` 声明；如果下游 JWT 使用其他用户标识声明，需要先在令牌中写入 `sub` 或自行扩展解析逻辑。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.Extensions.Identity.Core`、`Microsoft.AspNetCore.Authentication.JwtBearer`。
- 只有声明读取与错误文本提取辅助方法，不包含用户管理或令牌签发
- `GetErrorMessage` 仅返回第一条错误，适合表单/API 的简洁提示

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
