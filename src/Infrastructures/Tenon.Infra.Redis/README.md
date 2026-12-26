# Tenon.Infra.Redis

Redis 能力抽象与配置契约，定义字符串、哈希、列表、集合、有序集合、键、Lua 和 Bloom Filter 提供程序接口。

## 功能

- `IRedisProvider` 聚合全部 Redis 操作接口
- `IRedisStringProvider`、`IRedisHashProvider`、`IRedisListProvider`、`IRedisSetProvider`、`IRedisSortedSetProvider`、`IRedisKeyProvider`、`IRedisLuaProvider`、`IRedisBfProvider`
- `RedisOptions.ConnectionString` 与 `StringSetWhen`（Always、NotExists、Exists）

## 安装

```bash
dotnet add package Tenon.Infra.Redis --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Redis;
using Tenon.Infra.Redis.Configurations;

public sealed class CacheService(IRedisProvider redis)
{
    public Task<string?> GetAsync(string key) => redis.StringGetAsync(key);
}
```

```json
{
  "Redis": {
    "ConnectionString": "localhost:6379,defaultDatabase=0"
  }
}
```

## 使用说明

本包只定义接口与选项，不含任何 Redis 客户端实现或 DI 注册方法；消费方应引用 `Tenon.Infra.Redis.StackExchangeProvider` 以获得默认实现。`StringSetWhen` 的语义对应 SET 的 NX/XX 行为：只不存在时设置、只存在时设置或始终设置。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：无第三方运行时依赖。
- 不包含 Redis 连接、通信或序列化实现
- 接口覆盖多类 Redis 数据结构，但不是 Redis 全部命令的完整映射；缺少的命令可通过 Lua 或原始客户端扩展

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
