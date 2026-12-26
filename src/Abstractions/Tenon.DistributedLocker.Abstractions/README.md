# Tenon.DistributedLocker.Abstractions

分布式锁的抽象契约、选项和提供程序扩展点；业务代码只依赖 `IDistributedLocker`，具体锁实现由提供程序包注册。

## 功能

- `IDistributedLocker`：同步与异步的 `LockTake`、`LockRelease` 契约
- `DistributedLockerOptions`：锁键前缀、keyed 注册键和 `IDistributedLockerOptionsExtension` 扩展列表
- `AddDistributedLocker(Action<DistributedLockerOptions>)`：统一注册入口
- `IDistributedLockerOptionsExtension`：让实现包通过 `UseXxx()` 扩展锁定选项

## 安装

```bash
dotnet add package Tenon.DistributedLocker.Abstractions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.DistributedLocker.Abstractions;
using Tenon.DistributedLocker.Abstractions.Extensions;
using Tenon.DistributedLocker.RedisStackExchange.Configurations;

// 需同时引用实现包 Tenon.DistributedLocker.RedisStackExchange
services.AddDistributedLocker(options =>
{
    options.KeyPrefix = "lock:order:";
    options.UseRedisStackExchange(configuration.GetSection("Redis"));
});

const string key = "order:123";
if (await locker.LockTakeAsync(key, timeoutSeconds: 10))
{
    try
    {
        // 执行业务
    }
    finally
    {
        await locker.LockReleaseAsync(key);
    }
}
```

## 使用说明

`LockTake`/`LockTakeAsync` 的 `timeoutSeconds` 表示锁租约时长，`autoDelay` 允许实现包选择自动续期；`LockRelease`/`LockReleaseAsync` 释放当前锁。`AddDistributedLocker` 要求先通过实现包的扩展方法选出提供程序；设置 `KeyedServiceKey` 时以 keyed 方式注册并需使用对应 key 解析。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Microsoft.Extensions.*`。
- 不包含任何 Redis 或其他存储实现；必须搭配具体实现包使用
- 锁超时、续期和释放幂等性由具体实现决定，调用方仍需在 `finally` 中释放锁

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
