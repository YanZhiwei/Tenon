# Tenon.Serialization.Abstractions

序列化抽象接口，统一字符串与字节数组的对象序列化/反序列化契约。

## 功能

- `ISerializer`：`SerializeObject`、`Serialize<T>`、`Deserialize<T>`、`DeserializeObject<T>`
- 可由 JSON 或其他序列化实现包替换

## 安装

```bash
dotnet add package Tenon.Serialization.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Serialization.Abstractions;

public sealed class PayloadService(ISerializer serializer)
{
    public byte[] ToBytes(Payload payload) => serializer.Serialize(payload);

    public Payload? FromBytes(byte[] data) => serializer.Deserialize<Payload>(data);
}
```

## 使用说明

`SerializeObject`/`DeserializeObject<T>` 操作字符串，`Serialize<T>`/`Deserialize<T>` 操作字节数组；具体格式和异常类型由实现包决定。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 本包不包含实现，需要引入如 `Tenon.Serialization.Json`
- 不同实现的默认选项和空值行为可能不同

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
