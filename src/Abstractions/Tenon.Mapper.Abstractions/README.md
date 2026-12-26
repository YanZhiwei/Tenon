# Tenon.Mapper.Abstractions

对象映射抽象接口，使业务代码与 AutoMapper 或 Mapster 等具体映射实现解耦。

## 功能

- `IObjectMapper`：按目标类型映射、源到目标强类型映射，以及映射到已有目标实例
- 业务层可通过依赖注入只依赖该接口

## 安装

```bash
dotnet add package Tenon.Mapper.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Mapper.Abstractions;

public sealed class UserAppService(IObjectMapper mapper)
{
    public UserDto ToDto(User user) => mapper.Map<User, UserDto>(user);

    public UserDto Update(User user, UserDto dto) => mapper.Map(user, dto);
}
```

## 使用说明

泛型 `Map<TSource, TDestination>(TSource source)` 会进行源和目标类型检查；具体配置、命名约定和复杂映射由所选映射实现包决定。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 本包不包含映射引擎，仅提供契约；需引入 `Tenon.Mapper.AutoMapper` 或 `Tenon.Mapper.Mapster`
- 没有内置映射配置或自动注册逻辑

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
