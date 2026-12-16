# C# 与 .NET 约定

本文件拥有 Tenon C# 代码的语义规范；格式化、分析器、可空性、构建和测试的机械配置由
`src/common.props`、`src/nuget.props`、`src/version.props`、`src/.editorconfig`、
各项目 `*.csproj` 与 `docs/development/quality-gates.md` 拥有。目标框架、SDK 和依赖
版本以项目文件与 `src/version.props` 为准。

## 类型、可空性与边界

- `src/common.props` 已启用 `Nullable` 与 `ImplicitUsings`；部分项目额外启用
  `LangVersion=latest`。认真处理可空引用类型，不通过无理由的 `!` 或警告抑制掩盖
  可能为空的值；公共接口和跨层契约明确可空性、单位和约束。
- 使用记录、枚举、强类型 ID 或小型接口表达稳定语义；避免原始类型泛滥、隐式全局
  状态和无拥有者的静态服务集合。类保持单一职责，优先组合与构造器注入。
- 外部 JSON、配置、请求、文件和第三方返回值在边界验证并转换为领域类型。API DTO、
  领域模型、EF/ORM 实体和供应商类型分离，不把基础设施类型泄漏到公共契约。
- 契约层 `Abstractions` 不引用具体能力实现或第三方客户端（基础包
  `Tenon.Abstractions` 仅引用内部 `Tenon.Extensions`）；`Tenon.Repository` 保持零
  第三方依赖，EF Core 类型位于 `Tenon.Repository.EfCore`。
- 目录按角色迁移（`Abstractions/`、`Extensions/`、`Infrastructures/` 等）时不修改
  公开命名空间（如 `Tenon.Repository.EfCore`），避免下游改 `using`。

## 注册与扩展模式

- 统一使用 `AddXxx()` + `IOptions` + 配置节：
  `services.AddXxx(configuration.GetSection("..."))`，Options 负责绑定与校验。
- 需要多种提供程序的能力使用 OptionsExtension 模式：提供程序通过 `UseXxx()` 登记到
  Options，新增实现不修改抽象包；需要多实例时使用 keyed 注册（如
  `AddKeyedRedisStackExchangeProvider`）。
- 公开 Options、接口和配置节名称是长期公共契约；变更时说明兼容性与迁移，并核对
  `samples/`、`test/` 与 README 示例。

## 异步、资源与并发

- 异步链路保持 `async`/`await` 贯通，不在请求、服务或 UI 路径同步阻塞 `.Result`、
  `.Wait()` 或 `GetAwaiter().GetResult()`；无可靠边界时不混用同步和异步。
- 接受并传递 `CancellationToken`（如仓储接口 `CountAsync` / `GetAllAsync` 的签名
  契约见 `openspec/specs/repository-contracts/`），超时、取消和重试有明确策略，不静默
  吞掉取消异常。
- 实现 `IDisposable`/`IAsyncDisposable` 的资源明确拥有者，优先 `using`/`await using`；
  `catch` 保留原异常与可脱敏上下文，不吞掉后继续正常路径。
- 共享可变状态必须同步并证明线程安全；避免无界并发和无界队列。多租户 Resolver 为
  Scoped；`ChangeTenant` / `DisableTenantFilter` 只修改当前作用域状态，同一作用域内
  并发使用不安全。
- 分布式锁必须设置合理超时并在 `finally` 中释放；缓存拦截基于 Castle 接口代理与
  Cache Aside，缓存键生成与失效约定变更需同步文档和测试。

## 数据、授权与外部服务

- 认证与业务授权分离；资源查询、写入、导出和后台任务验证调用主体、资源及角色权限，
  客户端提交的 ID 不构成授权依据。
- 持久化边界、事务与查询职责清晰；schema 变更提供可验证的兼容与回滚说明。EF Core
  审计、软删除与乐观锁由拦截器在 `SaveChanges` 阶段处理；`TenonDbContext` 同一实体
  只能有一个 `HasQueryFilter`，软删除与租户过滤必须合并注册；`TenantId` 由
  `TenantInterceptor` 写入，仓储不重复赋值。
- 日志和错误不包含凭据、令牌、个人敏感信息或完整请求体；外部服务调用具备超时、失败
  处理和最小数据范围。

## 测试与检查

- 单元测试覆盖领域与纯逻辑，集成测试覆盖数据库、HTTP、消息和文件边界，端到端测试
  覆盖 README 主要流程。外部边界使用真实临时资源或协议一致的最小替身，不用 mock
  替代内部协作者；测试验证成功路径以及相关边界、错误、授权、取消、超时和清理。
- 当前受跟踪测试为 `test/` 下 3 个 xUnit 项目（`Tenon.Caching.InMemoryTests`、
  `Tenon.Caching.Interceptor.CastleTests`、`Tenon.Infra.ConsulTests`），共 39 个测试；
  外部服务集成测试是已知缺口，新增代码应优先在 `test/` 补充可独立运行的测试。
- 新增能力按 `docs/architecture.md` 第 8 节：在 `openspec/` 提交提案、新增抽象与实现、
  补 `samples/` 与测试、更新 README 能力表与架构文档；破坏性变更在提交/发布说明标注。
- 格式、代码样式、选定 analyzer、构建和测试命令从 `docs/development/quality-gates.md`
  与项目配置读取：`src/.editorconfig` 定义 4 空格缩进/布局、禁止多余 `this.` 等 Style
  规则以及选定的 CA analyzer 错误规则；`src/common.props` 启用 `EnableNETAnalyzers`
  与 `EnforceCodeStyleInBuild`。本地与 CI 通过 `dotnet format whitespace|style|analyzers`
  和 `dotnet build`/`dotnet test` 执行；编译器可空性和 XML 注释警告目前仍只是警告。
