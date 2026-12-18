# 架构设计与取舍

> 本文说明 Tenon 的定位、分层与依赖规则、关键设计决策及其原因，以及它与周边仓库的关系。目标读者是准备替换实现、扩展能力或参与维护的开发者。
>
> 适用版本：`0.0.1-alpha` · .NET 9

## 1. 定位与边界

Tenon 是**后端基础设施零件箱**：把缓存、分布式锁、布隆过滤器、事件总线、分布式 ID、仓储、多租户、认证等反复出现的横切能力，做成「统一抽象 + 可替换实现 + 宿主扩展」。

它刻意**不是**：

- 应用框架或项目模板，不生成解决方案骨架；
- 领域分层规范，DDD / CQRS / 垂直切片由使用方自行决定；
- 对成熟中间件的重新实现——消息可靠性交给 CAP，弹性重试交给 Polly，调度交给 Hangfire。

一项能力是否放进 Tenon，用三条标准判断：

1. 多个项目在反复手写；
2. 存在两种以上合理实现或部署形态；
3. 能用稳定抽象隔离第三方依赖。

## 2. 与周边仓库的关系

Tenon 的命名来自榫卯：**Tenon 是榫头**，负责连接与承载；同作者的 **Mortise 系列是卯眼**，聚焦 UI 自动化。两者共享命名体系和工程约定（`common.props`、`nuget.props`、CI + NuGet 发布工作流、抽象先行的包布局），但代码、NuGet 包与版本完全独立。

| 仓库 | 定位 | 与 Tenon 的关系 |
|------|------|-----------------|
| [YanZhiwei/Tenon](https://github.com/YanZhiwei/Tenon) | .NET 9 后端基础设施库 | 本仓库 |
| [YanZhiwei/Mortise](https://github.com/YanZhiwei/Mortise) | .NET 8 UI 自动化框架（`Mortise.Accessibility.Abstractions` + UIA / Browser 提供程序） | 同作者的姊妹项目；架构理念一致（抽象 + 多实现），无代码或包依赖 |
| [YanZhiwei/Mortise.ChromiumAccessibility](https://github.com/YanZhiwei/Mortise.ChromiumAccessibility) | Chromium 自动化能力 | Mortise 生态中的提供程序，对应 Mortise 仓库内的同名项目 |
| [YanZhiwei/mortise-lib](https://github.com/YanZhiwei/mortise-lib) | Web 元素定位 / 自动化库（TypeScript） | Mortise 生态的浏览器侧组件 |
| [YanZhiwei/UIRecorder](https://github.com/YanZhiwei/UIRecorder) | Windows UI 录制工具（Avalonia + FlaUI UIA3） | Mortise 生态的使用方，基于 `Mortise.Accessibility` 抽象 |

> **同名项目提示**：GitHub 组织 `Tenon-Net` 下的 `TenonAdmin`，以及 NuGet 上的 `tenon`（Liad Ben Moshe）与本仓库仅名称相同。截至 2026-12，检查双方 NuGet 依赖图与源码引用，均未发现与 `Tenon.*` 包的相互依赖。

## 3. 分层与依赖方向

```mermaid
flowchart TB
    subgraph Edge["宿主与边缘"]
        APP["应用 / samples / tests"]
    end
    subgraph Host["宿主扩展 Extensions"]
        EXT["Tenon.AspNetCore.*<br/>Tenon.*.Extensions"]
    end
    subgraph Impl["能力实现"]
        C["Tenon.Caching.*"]
        L["Tenon.DistributedLocker.*"]
        R["Tenon.Repository.EfCore.*"]
        E["Tenon.EventBus.Cap"]
        I["Tenon.DistributedId.Snowflake"]
    end
    subgraph Abs["契约层 Abstractions"]
        A["Tenon.Caching.Abstractions<br/>Tenon.Repository<br/>Tenon.EventBus.Abstractions ..."]
    end
    subgraph Infra["基础设施 Infrastructures"]
        RD["Tenon.Infra.Redis<br/>Tenon.Infra.Redis.StackExchangeProvider"]
        CS["Consul / RabbitMq / Polly / Serilog / Swagger"]
    end

    APP --> EXT
    EXT --> Impl
    Impl --> Abs
    Impl --> Infra
    Infra --> Abs
```

| 层 | 典型项目 | 约束 |
|----|----------|------|
| 契约层 | `Tenon.Caching.Abstractions`、`Tenon.Repository`、`Tenon.EventBus.Abstractions` | 只依赖 `Microsoft.Extensions.*`，不引用任何实现包或第三方客户端 |
| 基础设施 | `Tenon.Infra.Redis`、`Tenon.Infra.Redis.StackExchangeProvider`、`Tenon.Infra.Consul` | 封装外部客户端，向上暴露稳定抽象（如 `IRedisProvider`） |
| 能力实现 | `Tenon.Caching.RedisStackExchange`、`Tenon.DistributedLocker.Redis`、`Tenon.Repository.EfCore` | 引用契约与基础设施，提供 `AddXxx()` 注册 |
| 宿主扩展 | `Tenon.AspNetCore.*`、`Tenon.Hangfire.Extensions`、`Tenon.FluentValidation.*` | 只做 DI、中间件、过滤器、Options 等宿主适配 |
| 边缘 | `samples/`、`test/` | 可以自由引用任意层，不属于发布产物 |

**目录按角色收敛，命名空间保持稳定。** 源码正在从早期的平铺结构（`src/Tenon.*`）向 `Abstractions/`、`Extensions/`、`Infrastructures/` 分组迁移；仓储实现内部也按 `Repositories/`、`Interfaces/`、`Interceptors/`、`Auditing/` 等职责分目录。迁移时特意**不跟随目录修改命名空间**（例如公开类型仍是 `Tenon.Repository.EfCore`），避免为了目录整齐让下游改 `using`。代价是迁移期新旧路径会短期并存。

## 4. 关键设计决策

### 4.1 抽象先行，多实现可替换

每项能力先定义契约，再提供实现：`ICacheProvider`（Redis / 内存）、`IDistributedLocker`（Redis）、`IBloomFilter`（RedisBloom）、`IDGenerator`（Snowflake）、`IEventBusPublisher`（CAP）与 MediatR 扩展中的 `IEventBus`（进程内）。

- **原因**：业务只依赖契约；单元测试可换内存实现，无需真实 Redis；切换存储不动业务代码。
- **代价**：抽象只能覆盖共性能力，厂商特性需要扩展包或专用接口；契约设计需谨慎，改动成本高。

### 4.2 一项能力一个包

抽象包与实现包分开，例如 `Tenon.Caching.Abstractions` 与 `Tenon.Caching.RedisStackExchange`；NuGet 包名与项目名一一对应。

- **原因**：依赖最小化、按需引用、独立版本；避免为了一个功能拖入整套依赖。
- **代价**：包数量多，需要中央版本管理（`src/version.props`）保持版本一致。

### 4.3 `AddXxx()` + Options + 配置节

注册统一为 `services.AddXxx(configuration.GetSection("..."))`，沿用 ASP.NET Core / EF Core 的习惯；Options 负责绑定与校验。Caching / BloomFilter / DistributedId 使用 **OptionsExtension** 模式：提供程序通过 `UseXxx()` 扩展方法把自身登记到 Options，新增实现时不必修改抽象包。需要多实例时使用 keyed 注册（`AddKeyedRedisStackExchangeProvider` 等）。

- **原因**：与宿主生态一致，学习成本低；配置驱动，便于按环境切换；Options 易于测试。
- **代价**：注册样板较多；keyed 服务的解析与生命周期理解成本更高。

### 4.4 仓储：契约与 EF Core 实现分离

`Tenon.Repository` 只定义 `IEntity`、`IRepository<TEntity, TKey>`、审计与租户契约，**零第三方依赖**；EF Core 相关类型（`EfRepository`、`TenonDbContext`、拦截器）放在 `Tenon.Repository.EfCore`，MySQL / SQLite / 多租户各自独立成包。`EfRepository` 拆成主文件 + `Query` + `Commands` 三个 `partial` 文件。

- **原因**：业务契约不绑定 ORM；单文件复杂度可控；目录职责清晰。
- **代价**：泛型仓储无法表达所有查询，保留 `IEfRepository` 与 `DbContext` 作为逃生口；部分公开类型仍保留扁平命名空间。

### 4.5 审计、软删除与并发：拦截器统一处理

`TimestampAuditableFieldsInterceptor`、`FullAuditableFieldsInterceptor`、`DeletionAuditableFieldsInterceptor`、`ConcurrencyCheckInterceptor` 在 `SaveChanges` 阶段统一填充审计字段、处理软删除与乐观锁。审计接口按语义命名：`ICreationModificationAuditable`、`IAuditableEntity`、`IDeletionAuditable`。

- **原因**：横切逻辑集中，实体零样板；命名与字段语义一一对应（`CreatedAt` / `UpdatedAt` / `IsDeleted`）。
- **代价**：行为隐式，只有通过 `AddEfCore*` / `AddTenantEfCore` 注册后才会生效；排查问题需要理解拦截器。

### 4.6 多租户：全局查询过滤 + Resolver，默认拒绝

实体继承 `EfTenantEntity`，业务实现 `IEfTenantResolver`；`TenantDbContext` 在 `OnModelCreating` 中应用全局查询过滤器。三个关键细节：

1. 过滤器闭包捕获的是 **resolver 引用**，在查询时动态读取 `TenantId`，而不是在建模时捕获租户值。EF Core 会缓存模型（如 `AddDbContextPool`），捕获值会导致所有请求串用同一租户。
2. 软删除过滤与租户过滤**合并到同一个 `HasQueryFilter`**。同一实体只能有一个查询过滤器，后注册会覆盖先注册。
3. `TenantId` 的写入由 `TenantInterceptor` 统一负责，仓储不再重复赋值。

`ChangeTenant` / `DisableTenantFilter` 是跨租户操作的逃生口；它们修改的是 **Scoped resolver 的状态**，同一作用域内并发使用并不安全。

- **原因**：默认防止跨租户数据泄漏，业务查询零样板。
- **代价**：过滤不可见，原生 SQL 会绕过；临时切换租户需要显式且谨慎。

### 4.7 事件总线：可靠投递交给 CAP，进程内交给 MediatR

`Tenon.EventBus.Abstractions` 定义发布契约；`Tenon.EventBus.Cap` 适配 DotNetCore.CAP（本地消息表 / Outbox）；`Tenon.MediatR.Extensions.EventBus` 负责进程内事件。

- **原因**：不重复实现消息可靠性；业务契约保持中立，可替换传输与存储。
- **代价**：与 CAP 版本绑定；幂等、顺序、重试策略仍由业务负责。

### 4.8 分布式 ID：Snowflake + Redis 协调 WorkerId

`SnowflakeIdGenerator` 生成 ID，`WorkerNode` 通过 Redis 的 `SET NX` 抢占并续期 WorkerId。

- **原因**：免去手工配置 WorkerId，多实例部署不会冲突。
- **代价**：启动阶段依赖 Redis；时钟回拨等边界需要按实现策略关注。

### 4.9 缓存拦截：Castle 接口代理 + Cache Aside

`AddCachedProxyServices<TInterface, TImplementation>()` 或 `AddProxiesFromAssembly()` 生成接口代理；`[CachingAbl]` 命中缓存直接返回、未命中执行并回填，`[CachingEvict]` 在写操作前后失效缓存。

- **原因**：业务代码零侵入；可与任意 `ICacheProvider` 组合。
- **代价**：基于接口代理，静态方法或非接口成员不适用；缓存键依赖约定与 `ICacheKeyGenerator`。

### 4.10 第三方适配放在扩展包

Serilog、Hangfire、FluentValidation、Polly、Apollo、OpenAPI（Scalar）、Windows 等都以独立扩展包接入，核心包不绑定具体厂商。

- **原因**：核心保持最小，第三方升级的影响面可控。
- **代价**：扩展包可能滞后上游大版本，需要单独验证。

## 5. 一次装配的路径

```text
配置文件
  → services.AddXxx(configuration.GetSection("..."))
  → Options 绑定 / 校验
  → OptionsExtension 选择具体提供程序
  → 向 DI 注册契约（可选 keyed 注册）
  → 业务构造函数注入契约
```

注册顺序通常不敏感；多租户唯一的硬性要求是 `IEfTenantResolver` 已注册为 `Scoped`——`AddTenantEfCore` 在创建 DbContext 时才解析它，注册先后不影响解析。其余能力按需叠加即可。

## 6. 工程约定

- **目标框架**：`net9.0`；启用 `Nullable`、`ImplicitUsings`。
- **包元数据**：`src/common.props`、`src/nuget.props`、`src/version.props` 统一管理；Release 下生成 `snupkg` 并启用 SourceLink。
- **CI**：向 `dev` 推送或提交 PR 时执行 restore + build + test + 格式/样式/analyzer 校验（`.github/workflows/dotnet.yml`）；NuGet 发布为手动触发。质量入口与已知限制见 [质量门](development/quality-gates.md)。
- **测试**：当前受跟踪测试为 `test/` 下 3 个 xUnit 项目；测试分层、选择与隔离见
  [测试策略](development/testing-policy.md)，仓库现状与缺口见
  [仓库地图](architecture/repository-map.md#6-当前缺口)。
- **宿主与验证**：OpenCode 命令入口、共享文件、安装恢复与验证能力见
  [Harness 使用契约](development/harness.md)。
- **质量门**：CI 执行 restore、build、test 与格式/样式/analyzer 校验；具体命令、工具配置与限制见
  [质量门](development/quality-gates.md)。
- **变更流程**：较大改动先在 `openspec/` 下写提案与规格，再实现；规格同时作为行为说明。

## 7. 非目标与已知取舍

- 不提供应用模板、代码生成器或领域分层约束；
- 不封装所有第三方库，只覆盖高频且需要统一抽象的能力；
- 不保证跨版本二进制兼容：当前为 `0.0.1-alpha`，接口可能调整，破坏性变更会在提交与发布说明中标注；
- 多租户默认过滤优先于灵活性，跨租户操作必须显式打开逃生口。

## 8. 新增一项能力的检查清单

1. 在 `openspec/` 提交提案，说明场景、抽象边界与非目标；
2. 新增 `Abstractions` 项目（不引用实现与厂商客户端）；
3. 新增实现包，提供 `AddXxx()`、Options 与配置节绑定；
4. 如需多实例，补充 keyed 注册；
5. 增加 `samples/` 示例与单元 / 集成测试；
6. 更新 README 能力表与本文相关章节；
7. 标注破坏性变更，更新 `version.props` 并在提交信息中说明。

## 9. 延伸阅读

- [README](../README.md) / [README.en.md](../README.en.md) — 能力清单、快速开始与用法示例
- [文档规则](README.md) — 文档布局、入口、维护与验证规则
- [仓库地图](architecture/repository-map.md) — 当前模块职责、边界、阅读路径与已知缺口
- [质量门](development/quality-gates.md) — 本地构建/测试命令、质量规则拥有者与限制
- [测试策略](development/testing-policy.md) — 测试分层、发现/选择、夹具隔离与回归策略
- [Harness 使用契约](development/harness.md) — OpenCode 入口、共享文件、安装恢复与验证能力
- [C# 与 .NET 约定](development/csharp-conventions.md) — 类型、注册模式、并发、数据与测试约定
- [架构决策](decisions/README.md) — ADR 索引、状态与记录规则（当前暂无 ADR）
- [OpenSpec 规格](../openspec/specs/) — 仓储契约、多租户过滤、局部更新等行为规格
- [变更归档](../openspec/changes/archive/) — 历次重构的提案、设计与取舍记录
