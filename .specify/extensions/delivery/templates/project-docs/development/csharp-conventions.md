<!--
初始化模板：C#/.NET 项目初始化时使用。写入目标项目前删除本注释，按项目实际目标框架、
工具和配置调整 [占位符]；不要假设未安装的框架或命令。
-->

<!-- sd-governance: csharp-conventions@1 -->
# C# 与 .NET 约定

本文件拥有 C# 代码的语义规范；格式化、分析器、可空性、构建和测试的机械配置由
`[ACTUAL_DOTNET_TOOL_CONFIGS]` 与 `docs/development/quality-gates.md` 拥有。目标框架、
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
- [PROJECT_SPECIFIC_CSHARP_RULES_OR_NONE]
