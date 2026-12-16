# Tenon 仓库地图

本文件是长期架构地图，记录当前真实结构和阅读路径；产品目标与最短启动方式在入口
`README.md` / `README.en.md`，架构设计与取舍在 `docs/architecture.md`，跨功能原则
在 `.specify/memory/constitution.md`，决策背景在 `docs/decisions/`，文档整体规则在
`docs/README.md`。

## 1. 当前结构与职责

| 路径 | 职责 | 边界或不负责 | 主要入口 |
| --- | --- | --- | --- |
| `src/Abstractions/` | 契约层：缓存、分布式锁、布隆过滤器、事件总线、分布式 ID、序列化、映射、消息追踪等 `*.Abstractions` 项目 | 只依赖 `Microsoft.Extensions.*`，不引用实现包或第三方客户端 | 各抽象包公开类型与 `ICacheProvider`、`IDistributedLocker`、`IBloomFilter`、`IDGenerator` 等接口 |
| `src/Infrastructures/` | 基础设施封装：`Tenon.Infra.Redis`、`Tenon.Infra.Redis.StackExchangeProvider`、Consul（含 gRPC/Refit 客户端）、RabbitMq、Polly、Serilog、Swagger 与 Windows 底层项目 | 向上暴露稳定抽象（如 `IRedisProvider`），不承载业务规则 | `AddXxx()` 注册扩展与内部 provider 实现 |
| `src/Tenon.*` | 能力实现与基础契约：缓存实现、缓存拦截器、分布式锁、布隆过滤器、事件总线、Snowflake、仓储 `Tenon.Repository` 与 EF Core MySQL/SQLite/多租户实现、序列化、映射、`Tenon.AspNetCore` 及 `Tenon.Models`/`Helpers` | 能力实现引用契约与基础设施；`Tenon.Repository` 保持零第三方依赖；不提供应用框架 | 公开 `AddXxx()`、`UseXxx()`、Options 与配置节绑定 |
| `src/Extensions/` | 宿主扩展：AspNetCore Identity/Google/OpenApi、EntityFrameworkCore、FluentValidation、Hangfire、MediatR EventBus、Serilog、StackExchange.Redis、Windows 扩展 | 只做 DI、中间件、过滤器、Options 等宿主适配 | 各扩展包的 `AddXxx()` / `UseXxx()` 入口 |
| `src/Helpers/`、`src/Models/` | 通用工具与共享模型：`Tenon.Helper`、`Tenon.Models` | 不承载业务领域逻辑 | 包内公开辅助类型 |
| `samples/` | 可运行示例：Consul、ConsulRefit、FileUpload、FluentValidation、Hangfire、MediatREventBus、MultiTenant、OpenApi、RabbitMq、Snowflake、WebApiJwtBearer、WebApi、Windows（HookSample/Win32Sample） | 属于边缘项目，不发布到 NuGet；部分示例依赖外部服务或 Windows | 各示例 `Program.cs` 与 `appsettings.json` |
| `test/` | 纳入 `src/Tenon.sln` 的 xUnit 测试项目：`Tenon.Caching.InMemoryTests`、`Tenon.Caching.Interceptor.CastleTests`、`Tenon.Infra.ConsulTests` | 当前受跟踪测试不依赖真实外部服务；Redis/MySQL 等集成测试未完整纳入当前 `test/` | `dotnet test src/Tenon.sln` |
| `docs/` | 架构、仓库地图、质量门、语言约定与 ADR 规则 | 不是生成投影，不重复入口 README 的使用手册 | `docs/README.md` |
| `openspec/` | 现行行为规格与历史变更归档（`specs/`、`changes/archive/`） | 不是 Feature 本地运行态；被忽略的 `specs/` 不进入共享引用 | `openspec/specs/`、`openspec/changes/archive/` |
| `.github/workflows/` | CI 与手动 NuGet 发布：`dotnet.yml` 在 `dev` push/PR 上 restore + build；`nuget_publish.yml` 手动构建、打包并发布 | 不运行测试或静态检查（已知缺口） | GitHub Actions |

局部模块的职责以其拥有文档和项目 manifest 为准，不在本表复制完整模块手册。

## 2. 依赖方向、数据与外部边界

- 模块和层级的依赖方向：边缘（`samples/`、`test/`）→ 宿主扩展 `Extensions/` →
  能力实现 `Tenon.*` → 契约层 `Abstractions/`；能力实现与基础设施通过契约交互，
  基础设施向上暴露稳定抽象。目录按角色收敛，但公开命名空间保持稳定（如
  `Tenon.Repository.EfCore`），迁移期新旧路径短期并存。
- 公共契约拥有者：`Abstractions` 包、`Tenon.Repository`（`IEntity`、
  `IRepository<TEntity, TKey>`、审计与租户契约）以及各能力的 `Options` 类型；
  `Tenon.Repository.EfCore` 提供 `EfRepository`、`TenonDbContext` 与拦截器。
- 持久化、缓存与数据所有权：EF Core 仓储与 MySQL / SQLite 提供程序负责持久化；
  Redis 用于缓存、分布式锁、布隆过滤器与 Snowflake WorkerId 协调；内存实现仅用于
  开发与单元测试。多租户默认查询过滤由 `TenantDbContext` 统一应用，`TenantId` 由
  `TenantInterceptor` 写入。
- 外部服务、模型或第三方系统适配边界：Consul、RabbitMq、CAP、Polly、Hangfire、
  Serilog、FluentValidation、AutoMapper/Mapster、Apollo 与 Windows Win32/Forms 均以
  独立基础设施或扩展包适配，核心契约不绑定具体厂商。
- 后台任务、并发和资源生命周期拥有者：租户解析器为 Scoped，`ChangeTenant` /
  `DisableTenantFilter` 只修改当前作用域状态，并发使用不安全；审计、软删除与乐观锁
  由 EF Core 拦截器在 `SaveChanges` 阶段处理；Snowflake WorkerId 由 Redis `SET NX`
  抢占并续期；缓存拦截使用 Castle 接口代理与 Cache Aside。

## 3. 角色化阅读路径

| 角色或任务 | 先读 | 再看 | 验证与核对 |
| --- | --- | --- | --- |
| 新贡献者或 Agent | `README.md`、`AGENTS.md`、Constitution | 本文件、`docs/architecture.md`、`docs/README.md` | 实际质量入口与仓库状态 |
| 架构或边界变更 | 本文件、`docs/architecture.md`、相关 ADR | 受影响模块及消费者 | 架构审查、兼容性与迁移证据 |
| 日常实现与缺陷修复 | `docs/development/csharp-conventions.md`、`docs/development/quality-gates.md` | 相关模块和 `test/` | `dotnet build`、`dotnet test` 与专项检查 |
| 交付与发布 | `docs/development/quality-gates.md`、ADR 索引 | `.github/workflows/`、`openspec/` | 实际运行结果、未覆盖范围与授权 |

## 4. 当前缺口与规划

- 目录迁移仍在进行：`docs/architecture.md` 记录源码正从早期平铺结构向
  `Abstractions/`、`Extensions/`、`Infrastructures/` 分组迁移，部分新包尚未发布到
  NuGet；迁移不跟随目录修改命名空间。
- 当前受跟踪的测试项目只有 `test/` 下 3 个 xUnit 项目（共 39 个测试），README 提及的
  Redis / MySQL 等外部服务集成测试未完整纳入当前仓库的测试工程，属于待补缺口。
- 格式/lint/analyzer 强制门禁未配置；CI 只执行 restore + build，未执行 `dotnet test`。
- CodeGraph 索引目前位于 `src/.codegraph/`（本机未跟踪状态），仓库根没有 `.codegraph/`；
  源码检索按 `AGENTS.md` 的降级规则处理。
- 规划能力与新增包：当前无已记录的规划范围；未来新增能力按 `docs/architecture.md`
  第 8 节检查清单，在 `openspec/` 提交提案并同步 README、架构文档和测试。
