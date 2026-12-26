# Tenon.DistributedLocker.Redis

基于 `IRedisProvider` 和 Lua 脚本的 Redis 分布式锁实现，支持锁获取、释放与自动续期选项。

## 功能

- `RedisDistributedLocker` 实现同步/异步 `IDistributedLocker`
- `RedisDistributedLockerOptions` 继承 `DistributedLockerOptions`，包含 `RedisOptions`
- `AddRedisDistributedLocker(IConfigurationSection?)` 与 `AddKeyedRedisDistributedLocker` 注册重载
- Lua 脚本：`SetLock`、`AutoRenewalLock`、`Unlock`

## 安装

```bash
dotnet add package Tenon.DistributedLocker.Redis --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.DistributedLocker.Abstractions.Extensions;
using Tenon.DistributedLocker.Redis.Extensions;
using Tenon.Infra.Redis.StackExchangeProvider.Extensions;

// 先注册 IRedisProvider 与基础锁选项，再注册 Redis 锁实现
services.AddRedisStackExchangeProvider(configuration.GetSection("Redis"));
services.AddDistributedLocker(options => options.KeyPrefix = "lock:");
services.AddRedisDistributedLocker();

public sealed class OrderLock(IDistributedLocker locker)
{
    public Task<bool> TakeAsync(string key) => locker.LockTakeAsync(key, timeoutSeconds: 30);
}
```

## 使用说明

`AddRedisDistributedLocker` 仅注册 `IDistributedLocker` 并配置选项，不会自动注册 `IRedisProvider` 或基础 `DistributedLockerOptions`；因此需先注册 Redis 提供程序和 `AddDistributedLocker`（或使用 `Tenon.DistributedLocker.RedisStackExchange` 的一站式入口）。`IDistributedLocker` 接口默认超时为 5 秒，`RedisDistributedLocker` 的异步重载默认 30 秒；释放时使用 Lua 比较锁值后删除，调用方仍应保证释放和异常处理。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.DistributedLocker.Abstractions`、`Tenon.Infra.Redis`、`Microsoft.Extensions.*`。
- 需要外部 Redis 服务，且必须同时注册 `IRedisProvider` 与 `DistributedLockerOptions`
- 加锁超时、Autodelay 续期依赖 Redis 脚本执行；网络分区或进程崩溃时以租约到期为最终保障
- 没有独立测试项目覆盖该实现，真实 Redis 环境需单独验证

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
