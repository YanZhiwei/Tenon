# Tenon.MessageTracker.EfCore

基于 EF Core 的消息幂等跟踪实现，使用 `EventTracker` 实体记录事件与跟踪器名称。

## 功能

- `DbMessageTracker` 实现 `IMessageTracker`：查询事件是否处理、写入处理记录
- `EventTracker` 实体包含 `EventId`、`TrackerName` 并继承创建/修改审计字段
- 依赖 `IDGenerator` 生成跟踪记录主键，依赖 `EfRepository<EventTracker>` 访问数据库

## 安装

```bash
dotnet add package Tenon.MessageTracker.EfCore --prerelease
```

若包尚未发布到 NuGet，可从本仓库 `src/` 目录执行 `dotnet pack` 生成包，或直接添加项目引用。

## 快速开始

```csharp
using Tenon.MessageTracker.Abstractions;
using Tenon.MessageTracker.EfCore;

// 确保 AppDbContext 包含 EventTracker 实体并已注册 IDGenerator
services.AddScoped<IMessageTracker, DbMessageTracker>();
```

## 使用说明

`HasProcessedAsync` 按 `EventId` 与 `TrackerName` 查询是否存在记录；`MarkAsProcessedAsync` 使用 `IDGenerator.GetNextId()` 生成主键后插入。当前没有自动 DI 扩展，使用方需自行确保 DbContext 模型包含 `EventTracker`、`EfRepository<EventTracker>` 可解析且 `IDGenerator` 已注册；并发处理需额外的唯一索引或事务保障。

## 兼容性与限制

- 目标框架：`net9.0`。
- 依赖：`Tenon.MessageTracker.Abstractions`、`Tenon.Repository.EfCore`、`Tenon.DistributedId.Abstractions`、`Microsoft.Extensions.Configuration.Abstractions`。
- 依赖 `Tenon.MessageTracker.Abstractions`、`Tenon.Repository.EfCore` 与 `Tenon.DistributedId.Abstractions`
- 未提供唯一索引配置或并发插入冲突处理；多实例并发消费时请在数据库中为 `(EventId, TrackerName)` 建立唯一约束
- 不持久化事件载荷或完整处理状态，仅记录是否已处理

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
