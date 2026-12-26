# Tenon.StackExchange.Redis.Extensions

StackExchange.Redis 的 RedisBloom 命令扩展，支持同步与异步的 Bloom Filter 预留、添加和查询。

## 功能

- `BfReserve` / `BfReserveAsync`：创建 Bloom Filter（错误率、初始容量）
- `BfAdd`、`BfMAdd`、`BfExists`、`BfMExists` 及 async 版本：添加或检查单个/批量元素
- `BfInfo` / `BfInfoAsync`：读取过滤器元信息

## 安装

```bash
dotnet add package Tenon.StackExchange.Redis.Extensions --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using StackExchange.Redis;
using Tenon.StackExchange.Redis.Extensions;

// db 为 StackExchange.Redis 的 IDatabase
await db.BfReserveAsync("users:bloom", errorRate: 0.01, capacity: 100_000);
await db.BfAddAsync("users:bloom", "user:1001");
var mightExist = await db.BfExistsAsync("users:bloom", "user:1001");
```

## 使用说明

这些方法是 `IDatabase` 的扩展方法，不负责连接或依赖注入；调用方需自行提供 `IDatabase`。Redis 服务端必须加载 RedisBloom 模块，否则命令会返回模块缺失错误。同步和异步方法均直接映射 RedisBloom 命令。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`StackExchange.Redis`。
- 依赖 `StackExchange.Redis` 2.8.24；仅支持已安装 RedisBloom 的 Redis 实例
- Bloom Filter 存在误判率，适合“一定不存在/可能存在”的预过滤，不替代精确查询
- 不包含过滤器持久化策略或容量重建逻辑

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
