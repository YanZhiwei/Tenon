# Tenon.DistributedLocker.RedisStackExchange

Redis 分布式锁的 StackExchange 一站式注册包，自动注册 Redis 提供程序和分布式锁选项扩展。

## 功能

- `AddRedisStackExchangeDistributedLocker(redisSection, setupAction?)`：注册 `IRedisProvider` 与 `IDistributedLocker`
- `AddKeyedRedisStackExchangeDistributedLocker(serviceKey, redisSection, setupAction?)`：keyed 注册
- 扩展 `DistributedLockerOptions.UseRedisStackExchange(redisSection)` 与选项扩展
- 配置节要求非空 `Redis:ConnectionString`

## 安装

```bash
dotnet add package Tenon.DistributedLocker.RedisStackExchange --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.DistributedLocker.RedisStackExchange.Extensions;

services.AddRedisStackExchangeDistributedLocker(
    configuration.GetSection("Redis"),
    options => options.KeyPrefix = "lock:");

// 或通过统一选项入口：
services.AddDistributedLocker(options =>
    options.UseRedisStackExchange(configuration.GetSection("Redis")));
```

## 使用说明

直接调用 `AddRedisStackExchangeDistributedLocker` 会注册 StackExchange Redis 提供程序并绑定 `DistributedLockerOptions`；`UseRedisStackExchange` 适用于 `AddDistributedLocker(Action<DistributedLockerOptions>)` 的选项扩展流程。`IRedisProvider` 由同一注册方法提供，无需重复调用 `AddRedisStackExchangeProvider`。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.Infra.Redis.StackExchangeProvider`、`Tenon.DistributedLocker.Redis`、`Microsoft.Extensions.*`。
- 依赖 `Tenon.Infra.Redis.StackExchangeProvider` 与 `Tenon.DistributedLocker.Redis`，需要 Redis 服务
- 配置中的 `ConnectionString` 为空时会抛出参数异常
- 与所有分布式锁一样，租约超时后的业务幂等必须由调用方保证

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
