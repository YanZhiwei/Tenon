# Tenon.Infra.Redis.StackExchangeProvider

基于 StackExchange.Redis 的 Redis 提供程序实现，统一实现字符串、哈希、列表、集合、有序集合、键、Lua 和 Bloom Filter 操作。

## 功能

- `AddRedisStackExchangeProvider(redisSection)`：注册连接、`IRedisProvider` 与可选序列化器
- 泛型与 keyed 注册重载：`AddRedisStackExchangeProvider<TSerializer>`、`AddKeyedRedisStackExchangeProvider`
- `RedisConnection`：按 `RedisOptions.ConnectionString` 管理 `IDatabase` 与 `IServer`
- `StackExchangeProvider`：聚合所有 `IRedis*Provider` 接口并提供 RedisBloom 命令

## 安装

```bash
dotnet add package Tenon.Infra.Redis.StackExchangeProvider --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.Infra.Redis.StackExchangeProvider.Extensions;

services.AddRedisStackExchangeProvider(configuration.GetSection("Redis"));

// 多实例时可使用 keyed 提供程序
services.AddKeyedRedisStackExchangeProvider("cache", configuration.GetSection("Redis"));
```

```json
{
  "Redis": {
    "ConnectionString": "localhost:6379,defaultDatabase=0,abortConnect=false"
  }
}
```

## 使用说明

`RedisOptions` 只有 `ConnectionString` 属性，最终由 `ConfigurationOptions.Parse` 风格连接串控制连接行为。注册默认不自动绑定 `ISerializer`；需要对象序列化时可传入实现 `ISerializer` 的序列化器（例如 `Tenon.Serialization.Json.SystemTextJsonSerializer`），或按泛型重载注册。`Bf*` 命令要求 Redis 服务安装 RedisBloom 模块。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`StackExchange.Redis`、`Tenon.Infra.Redis`、`Tenon.Serialization.Abstractions`、`Tenon.StackExchange.Redis.Extensions`、`Tenon.Helper`。
- 依赖 `StackExchange.Redis` 2.8.24、`Tenon.Infra.Redis` 与 `Tenon.Serialization.Abstractions`
- `RedisConnection` 按单例管理连接；应用退出时通过 DI 释放，不提供连接池调优配置
- Bloom Filter 依赖 RedisBloom；部分命令直接透传 Redis 异常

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
