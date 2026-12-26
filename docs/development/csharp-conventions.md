<!-- sd-governance: csharp-conventions@1 -->
# C# 与 .NET 约定

本文件拥有 C# 代码的语义规范；格式化、分析器、可空性、构建和测试的机械配置由
`src/.editorconfig`、`src/common.props`、`src/nuget.props`、`src/version.props`、`src/Tenon.sln` 与 `docs/development/quality-gates.md` 拥有。目标框架、
SDK 和依赖版本以项目文件与锁文件为准。

<!-- sd-section: types-and-boundaries -->
## 类型、可空性与边界

- 启用并认真处理可空引用类型；不通过无理由的 `!` 或抑制警告掩盖可能为空的值。
  公共接口和跨层契约明确可空性、单位和约束。
- 使用记录、枚举、强类型 ID 或小型接口表达稳定语义；避免原始类型泛滥、隐式全局
  状态和无拥有者的静态服务集合。类保持单一职责，优先组合与构造器注入。
- 外部 JSON、配置、请求、文件和第三方返回值在边界验证并转换为领域类型。API DTO、
  领域模型、EF/ORM 实体和供应商类型分离，不把基础设施类型泄漏到公共契约。

<!-- sd-section: async-and-resources -->
## 异步、资源与并发

- 异步链路保持 `async`/`await` 贯通，不在请求、服务或 UI 路径同步阻塞
  `.Result`、`.Wait()` 或 `GetAwaiter().GetResult()`；无可靠边界时不得混用同步和异步。
- 接受并传递 `CancellationToken`，超时、取消和重试有明确策略；不得静默吞掉取消异常。
  后台任务有界、可观察并负责清理。
- 实现 `IDisposable`/`IAsyncDisposable` 的资源明确拥有者，优先使用 `using`/
  `await using`；异常使用 `catch` 时保留原异常和原因，不吞掉后继续正常路径。
- 共享可变状态必须同步并证明线程安全；避免在 ASP.NET、后台 Worker 或并行任务中引入
  无界并发和无界队列。

<!-- sd-section: data-and-external-services -->
## 数据、授权与外部服务

- 认证与业务授权分离；资源查询、写入、导出和后台任务验证调用主体、资源及角色权限，
  客户端提交的 ID 不构成授权依据。
- 持久化边界、事务和查询职责清晰；迁移改变 schema 时提供可验证的兼容与回滚说明。
- 日志和错误不包含凭据、令牌、个人敏感信息或完整请求体；外部服务调用具有超时、
  失败处理和最小数据范围。

<!-- sd-section: tests-and-checks -->
## 测试与检查

- 单元测试覆盖领域与纯逻辑，集成测试覆盖数据库、HTTP、消息和文件边界，端到端测试
  覆盖 README 的主要流程。外部边界使用真实临时资源或协议一致的最小替身，不用 mock
  替代内部协作者。
- 格式、分析器、构建、测试及其他检查的实际命令从 `docs/development/quality-gates.md`
  与项目配置读取；警告抑制必须局部、有理由并可审计。
- 项目启用 `Nullable`、`ImplicitUsings`、`EnableNETAnalyzers`、`EnforceCodeStyleInBuild` 与 `EnablePackageValidation`；采用 file-scoped namespace 和 `_camelCase` 私有字段。
- 公共契约放在 `Abstractions` 包，只依赖 `Microsoft.Extensions.*`；`Tenon.Abstractions` 例外引用内部辅助包 `Tenon.Extensions`，`Tenon.Repository` 保持零第三方依赖。第三方客户端只出现在实现、基础设施或宿主扩展包。
- 目录迁移不修改公开命名空间；`Tenon.Repository.EfCore` 等公开命名空间保持稳定。
- 注册统一采用 `AddXxx()` + `IOptions` + 配置节；提供程序选择用 OptionsExtension / `UseXxx()`，多实例使用 keyed 注册；扩展方法放在对应包的 `Extensions/` 目录。
- `EfRepository` 按职责拆分为 `EfRepository.cs`、`EfRepository.Query.cs`、`EfRepository.Commands.cs`；新增查询或写入能力放入对应 partial，`IEfRepository`/`DbContext` 是复杂查询逃生口。
- 审计、软删除与并发由 SaveChanges 拦截器统一处理；同一实体的租户与软删除过滤必须合并到同一个 `HasQueryFilter`，过滤器捕获 Scoped `IEfTenantResolver` 引用而不是建模时的租户值，`TenantId` 由 `TenantInterceptor` 写入。
- `ChangeTenant` / `DisableTenantFilter` 通过 `using`/`Dispose` 恢复 Scoped resolver 状态，不得跨作用域或用于共享单例、并行任务。
- 异步链路保持 `async`/`await` 贯通，公开异步方法接受并转发 `CancellationToken`；参数校验优先 `ArgumentNullException.ThrowIfNull`；资源优先 `using`/`await using`，仅释放自身拥有的资源。
- 缓存拦截基于 Castle 接口代理的 Cache Aside，缓存键规则通过 `ICacheKeyGenerator` 扩展；外部客户端超时与错误处理留在各自适配层。
- 测试写法见 [测试策略](testing-policy.md)：优先真实 DI、内存缓存、Castle 代理与日志工厂，Moq 仅用于外部或测试替身边界；共享 `MemoryCache.Default` 的测试必须显式说明并关闭并行。
- 新增能力按抽象、实现、宿主扩展分项目，补 `samples/` 与测试并同步双语 README 和架构文档；大型公共 API 变更先经过 ADR 流程。
