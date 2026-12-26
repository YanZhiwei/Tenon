<!-- sd-governance: architecture-boundaries@1 -->
# Tenon 架构边界与约束

本文件列出当前生效的项目架构约束。组件位置和入口见 [仓库地图](repository-map.md)，
架构决策与取舍见 [ADR 索引](../decisions/README.md)。每项规则有一个权威来源。

<!-- sd-section: ownership-and-dependencies -->
## 1. 模块职责、接口与依赖

- 从实际入口和调用链核对变更归属、公开接口与依赖方向，再决定新增内容的位置。
- 新建服务、适配器或共享组件前，先核对已有入口能否扩展。跨模块访问遵循模块的公开
  契约，避免从内部实现取用状态或复制业务规则。
- 跨功能边界发生实质变化时，用现有 Decision 流程判断是否需要 ADR。

- 契约层 `src/Abstractions/*` 与 `src/Tenon.Repository` 定义稳定接口、Options、审计和租户契约，不得引用实现包、供应商客户端或 EF Core 类型。
- 基础设施层 `src/Infrastructures/*` 封装 Redis、Consul、RabbitMQ、Polly、Serilog、Swagger 与 Windows API，向上暴露契约或稳定适配接口。
- 能力实现 `Tenon.Caching.*`、`Tenon.DistributedLocker.*`、`Tenon.BloomFilter.*`、`Tenon.DistributedId.Snowflake`、`Tenon.Repository.EfCore*`、`Tenon.EventBus.Cap`、`Tenon.Serialization.Json`、`Tenon.Mapper.*` 依赖契约/基础设施并提供 `AddXxx()` 注册。
- 宿主扩展 `src/Extensions/*` 与 `Tenon.AspNetCore` 只负责 DI、中间件、过滤器、Options 和第三方宿主适配，不复制能力实现或业务规则。
- 边缘目录 `samples/`、`test/` 可以引用任意层，不进入 NuGet 发布产物。新增能力按“契约 → 基础设施/实现 → 宿主扩展 → 示例与测试”顺序落位。

<!-- sd-section: data-and-effects -->
## 2. 数据、外部系统与故障边界

- 数据、授权、事务和可重试副作用各有明确拥有者。核对调用者权限、失败后的状态、
  重试条件及资源释放。适用的外部协议和客户端兼容义务引用项目契约。
- 约束变更时，识别受影响消费者、持久数据、滚动部署期间的新旧版本共存，以及迁移
  或恢复证据。明确项目实际支持的恢复路径。

- 多租户默认拒绝跨租户访问：实体继承 `EfTenantEntity`，业务实现 `IEfTenantResolver`；租户与软删除合并在同一查询过滤器，`TenantId` 只由 `TenantInterceptor` 写入。`ChangeTenant`/`DisableTenantFilter` 是显式且仅限当前作用域的逃生口。
- 审计、软删除和 `IConcurrency` 乐观锁由 EF Core 拦截器在 SaveChanges 阶段统一处理；仓储及业务实体不重复写入这些字段。
- 缓存拦截采用 Castle 接口代理的 Cache Aside：`[CachingAbl]` 命中返回/未命中回填，`[CachingEvict]` 失效，失败队列处理失效失败；缓存键规则由 `ICacheKeyGenerator` 扩展。
- 外部客户端（Redis、Consul、RabbitMQ、Hangfire 等）各自管理连接、超时与资源释放；分布式锁在 `finally` 中释放，分页、取消与重试语义遵循各接口契约。
- 真实服务与数据只在明确授权范围内使用；示例配置仅保留演示值，不得写入生产凭据或真实连接信息。

<!-- sd-section: binding-rules -->
## 3. 约束与验证

| 稳定规则标识 | 生效约束与适用路径 | 权威来源或批准依据 | 检查机制或审查人 |
| --- | --- | --- | --- |
| abstraction-before-implementation | 契约包位于 `src/Abstractions/` 与 `src/Tenon.Repository`，不引用具体实现或第三方客户端；适用于全部契约项目 | `src/Abstractions/**/*.csproj`、`src/Tenon.Repository/Tenon.Repository.csproj`、本文件 | Standards Review 核对 csproj 引用；当前无独立架构依赖检查脚本 |
| repository-orm-isolation | `Tenon.Repository` 保持零第三方依赖，EF Core 类型只在 `Tenon.Repository.EfCore*` | `src/Tenon.Repository/Tenon.Repository.csproj`、`src/Tenon.Repository.EfCore*/` | Standards Review；`dotnet build src/Tenon.sln` |
| tenant-filter-ownership | 租户与软删除过滤器合并，`TenantId` 只由 `TenantInterceptor` 写入，`ChangeTenant`/`DisableTenantFilter` 仅限当前作用域 | `src/Tenon.Repository.EfCore.MultiTenant/`、`docs/development/csharp-conventions.md` | Standards Review 与未来集成测试；当前无自动化租户测试 |
| public-namespace-stability | 目录与项目迁移不得破坏公开命名空间或包名映射 | `README.md` 包表、各项目 `RootNamespace`/公开类型 | Standards Review 与包兼容性检查；当前无 API 快照 |
| addxxx-options-extension | 新能力通过 `AddXxx()` + `IOptions` + 配置节接入，提供程序通过 OptionsExtension/`UseXxx()` 选择 | 各实现包 `Extensions/`、Options 与 Abstractions 契约 | `dotnet build`、单元测试与 Standards Review |
| native-quality-gates | 格式、样式、选定 analyzer、构建与测试使用项目原生命令，不另建第二套门禁 | `.github/workflows/ci.yaml`、`src/.editorconfig`、`.specify/extensions/quality/quality-config.yml` | 质量门列出的 build/test/format/style/analyzers |

Feature 的 Plan 引用受影响规则、设计响应和验证拥有者。可执行检查复用项目原生入口；
只能语义判断的规则由 Standards Review 审查。计划中的检查与现有保护分别记录。

<!-- sd-section: evolution-and-exceptions -->
## 4. 演进与例外

保留已接受 ADR 的历史与链接。替换架构决策时通过现有 Decision 流程记录承接关系，
同步受影响的约束、调用者、契约和检查。既有例外须可追溯到批准依据、影响范围、
复查条件和退出计划。适用的历史基线或问题记录见 `docs/development/technical-debt.md` 与仓库地图第 4 节（当前没有已批准的历史架构例外）。
