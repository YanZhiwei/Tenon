# Tenon 项目协作与工程规则

本文件是 Agent 在 Tenon 仓库的工作入口。`.specify/memory/constitution.md` 定义所有
贡献者和交付路线共同遵守的工程原则；`docs/README.md` 拥有文档布局、入口和维护规则；
`docs/decisions/README.md` 拥有长期架构决策（ADR）规则；`docs/development/quality-gates.md`
拥有实际质量命令和已知限制。

## 0. 项目现状与治理分层

Tenon 是面向 **.NET 9** 的模块化后端基础设施库。「统一抽象 + 可替换实现 + 宿主扩展」
覆盖缓存、分布式锁、布隆过滤器、事件总线、分布式 ID、仓储、多租户、序列化、映射、
Consul、RabbitMQ、CAP、Polly、Hangfire、Serilog、FluentValidation、OpenAPI、Windows
等能力。`src/Tenon.sln` 当前包含 56 个源码项目、12 个示例项目和 3 个测试项目；
版本为 `0.0.1-alpha`，目标框架为 `net9.0`（3 个 Windows 相关项目为 `net9.0-windows`）。

- 规划与行为规格：`openspec/specs/` 为现行规格，`openspec/changes/archive/` 为历史
  归档；当前没有进行中的 Feature。
- SD 安装与入口：`.specify/extensions/delivery/`、`.opencode/commands/sd.md`；OpenCode
  入口为 `/sd`，完整入口为 `/speckit.delivery.route`。
- 质量入口与限制：`docs/development/quality-gates.md`。
- 长期决定：`docs/decisions/README.md`（当前没有 ADR）。
- 版本与依赖事实以 `src/*.props`、`src/Tenon.sln` 和各项目 `*.csproj` 为准。

**规则优先级**：系统或平台规则 → 用户当前明确要求 → Constitution → 本文件与适用项目
规则 → `docs/architecture.md`、`docs/README.md` 与代码既有约定。冲突时记录影响并选择
可验证的最小改动；Constitution MUST 的例外按其中 Governance 条款取得明确批准。

外部写入、提交、推送、创建/合并 PR、发布、删除和不可逆操作必须在用户明确授权范围内
执行；已有授权不重复请求。安装工具、CI 通过或文档模板存在不扩大会话授权。密钥、令牌、
连接串、真实用户数据和敏感信息不得进入源码、测试夹具、日志、文档或交付证据。

### 0.1 交付路线

| 路线 | 适用与起步动作 | 交付时核对 |
| --- | --- | --- |
| Lightweight | 文档、规则或行为保持的窄改动；先锁定路径和可观察结果。 | 实际 diff、文档一致性和针对性检查。 |
| Bugfix | 有界且可复现的缺陷；先取得能区分修复前后的失败证据。 | 失败证据、修复结果、回归和未覆盖环境。 |
| Feature | 新行为、跨模块、公共 API、持久化、安全或架构变化；先完成 Spec、Plan、Tasks 与相应确认。 | 需求、任务、独立审查、ADR 和真实验证证据。 |

范围不明时先调查再选路线；文档变更若实质改变架构、安全或公共契约，按 Feature 评估。
治理文件的首次建立和纯文档校准按 Lightweight；使用实际安装的 SD 入口和 Doctor，
不要把组件安装当作治理或产品实现就绪。

### 0.2 规划、执行与证据

- Feature 的 `spec.md` 记录场景与验收，`plan.md` 记录设计与验证，`tasks.md` 是唯一
  执行队列；任务写明 ID、依赖、目标路径和可验证完成条件。`slice`、`ralph`、`quality`、
  `standards`、`review`、`handoff` 使用已安装原生协议，不手改队列。
- 项目 artifact policy 为 `ephemeral`：Feature 的 `specs/` 与运行态本地保留并忽略；
  长期需求/契约进入正式文档，决定进入 ADR，共享证据不依赖被忽略的 `specs/` 或本机
  Feature 指针。`tasks.md` 仍是唯一执行队列。
- 证据绑定实际基准、HEAD、变更范围、工作目录、命令、退出码和结果；HEAD/范围变化后
  重新确认。只读调查、工具安装、静态审阅和 `blocked` 检查不得写成通过；计划、已实现、
  本机验证和远端 CI 必须区分。
- 项目不维护第二套任务队列或审查系统；证据与审查由 Delivery 原生 Quality、Standards、
  Reviewer、Ralph、Simplify、Evidence 与 Handoff 拥有。

## 1. 项目边界与架构事实

产品定位与取舍见 `docs/architecture.md`，仓库结构与阅读路径见
`docs/architecture/repository-map.md`。

- **只做基础设施，不接管业务**：不提供应用框架、DDD/CQRS 分层模板，不重新实现 CAP、
  Polly、Hangfire 等成熟中间件；一项能力一个包，抽象包与实现包分离，包名与项目名
  一致，NuGet 元数据由 `src/common.props`、`src/nuget.props`、`src/version.props`
  统一管理。
- **依赖方向**：边缘（`samples/`、`test/`）→ 宿主扩展 `Extensions/` → 能力实现
  `Tenon.*` → 契约层 `Abstractions/`。契约层（除基础包 `Tenon.Abstractions` 引用内部
  辅助包 `Tenon.Extensions` 外）只依赖 `Microsoft.Extensions.*`，不引用具体实现包或
  第三方客户端；`Tenon.Repository` 保持零第三方依赖，EF Core 类型在
  `Tenon.Repository.EfCore`。
- **目录迁移**：源码已按 `Abstractions/`、`Extensions/`、`Infrastructures/`、`Helpers/`、
  `Models/` 分组，迁移期新旧路径可能并存；**目录移动不修改公开命名空间**（如
  `Tenon.Repository.EfCore`），避免下游改 `using`。
- **外部依赖**：Redis（StackExchange.Redis / ServiceStack.Redis 两套实现）、MySQL、
  SQLite、Consul（含 gRPC/Refit）、RabbitMQ、DotNetCore.CAP、Polly、Hangfire、Serilog、
  FluentValidation、AutoMapper/Mapster、MediatR、OpenAPI(Scalar)、Windows Win32/Forms
  均通过独立实现或扩展包接入。引入新服务、队列、数据库或编排框架必须有真实需求和
  设计依据。
- **运行时约束**：注册统一使用 `AddXxx()` + `IOptions` + 配置节；多实例使用 keyed
  注册；缓存/布隆过滤器/分布式 ID 使用 OptionsExtension 选择提供程序；EF Core 审计、
  软删除与乐观锁由拦截器在 `SaveChanges` 阶段处理；多租户查询过滤器闭包捕获 Scoped
  resolver 而非租户值，`ChangeTenant` / `DisableTenantFilter` 只改当前作用域状态，
  同作用域并发不安全；分布式锁与外部资源明确超时、释放和清理责任。

## 2. 修改前锁定基准

1. 记录 `git status --short --branch` 与 `git rev-parse HEAD`，保留已有改动。
2. 明确受影响模块、接口、数据、配置、权限、文档和外部依赖，列出计划路径与验证方式。
3. 行为或契约变化前固定返回值、异常、授权、状态迁移、序列化或事件顺序；基线跑不通
   时记录具体阻塞和替代证据。
4. 文档以实际文件、链接和可执行输出为准；不创建空目录、假命令或占位配置来表现完成。

源码检索：仓库根当前没有 `.codegraph/`（索引仅存在于本机未跟踪的 `src/.codegraph/`），
直接按文本/IDE/`rg` 检索源码，不自行初始化索引。工具索引只提供源码证据，不替代构建、
测试或安全验证。

## 3. 设计与实施

- 重构或新模块前写清职责、输入输出、关键类型、依赖、异常、副作用、资源生命周期和
  验证边界；有状态对象和稳定扩展点优先组合、依赖注入和小型接口，不建无需求继承层次。
- 优先复用已有实现；抽取共享能力前列出真实消费者、语义与拥有者，不因文本相似创建
  万能 `utils`/`helpers`/基类。公共 API、导入路径、事件或配置格式变化必须说明兼容性
  和迁移并核对消费者。
- 新能力按 `docs/architecture.md` 第 8 节：先在 `openspec/` 写提案，新增 `Abstractions`
  与实现包，提供 `AddXxx()`/Options/配置节，补 `samples/` 与测试，更新 README 与架构
  文档；破坏性变更在提交/发布说明标注。
- 引入陌生依赖前核对官方资料和开源参考，记录版本、许可证、边界、错误处理、测试和
  取舍。每步交付可验证目标；对纯推测的低概率场景增加锁、重试或隔离前，说明依据、
  影响和维护成本并取得明确同意。

## 4. 代码、数据与文档

### 4.1 C# 与测试

语义约定见 `docs/development/csharp-conventions.md`；机械配置以 `src/common.props`
（`Nullable`、`ImplicitUsings`、`EnableNETAnalyzers`、`EnforceCodeStyleInBuild`）、
`src/.editorconfig`（格式、样式与选定 analyzer 规则）、各 `*.csproj` 和
`docs/development/quality-gates.md` 为准。公共接口、跨层协议和非平凡内部逻辑使用准确
类型；外部 JSON、配置、请求和第三方返回值在边界解析、校验并收窄，不把基础设施类型
泄漏到公共契约，不通过 `!` 或警告抑制掩盖问题。

- 异步链路 `async`/`await` 贯通并传递 `CancellationToken`；资源明确 `IDisposable`/
  `IAsyncDisposable` 拥有者；异常保留原异常与可脱敏上下文，不静默吞掉。
- 测试按单元/集成/端到端分层，新增或修改测试不替换内部协作者；外部边界使用真实
  实现、临时资源或协议一致的最小替身；零测试不算通过。当前受跟踪测试为 `test/` 下
  3 个 xUnit 项目（39 个测试）；外部服务集成测试仍是缺口。
- 安装器拥有的 `.specify/extensions/`、`.opencode/` 与构建缓存不属于产品源码检查
  范围，除非任务本身验证安装资源。

### 4.2 数据、授权与外部服务

- 认证与业务授权分离；写入、查询、导出和后台任务验证主体、资源/租户权限，客户端
  提交的 ID 不构成授权依据。
- 不可信输入在边界校验；调用外部服务设置超时、失败处理、取消/重试和清理；日志与
  错误不包含凭据、令牌、个人敏感信息或完整请求体。
- 多租户默认过滤优先于灵活性，跨租户操作必须显式使用逃生口并记录原因；示例
  `appsettings*.json` 仅使用演示配置，不包含真实凭据。

### 4.3 文档与长期决策

- 文档布局、入口和维护由 `docs/README.md` 拥有；ADR 编号、状态、批准、索引和替代由
  `docs/decisions/README.md` 拥有。注释说明设计动因、约束和不变量，不复述实现。
- 只描述当前行为；未实现写成计划，未执行写成未执行，blocked/环境限制如实说明，避免
  空模板、失效链接和未验证结论。变更 API、配置、依赖、权限、迁移或命令时同步文档。
- `README.md`（简体中文）与 `README.en.md`（English）是双语配对，状态、示例、配置、
  命令、限制和导航必须对齐并互链；`docs/architecture.md` 与 `docs/` 维护文档用中文。
- 无 Docs Sync 生成器（`enabled: false`）；若引入生成器必须同时配置来源、生成根和
  校验命令，不手工维护两份权威定义。

## 5. 验证与交付

从仓库根执行：

```bash
dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json
dotnet format whitespace src/Tenon.sln --verify-no-changes --no-restore
dotnet format style src/Tenon.sln --verify-no-changes --no-restore
dotnet format analyzers src/Tenon.sln --verify-no-changes --no-restore --severity error
dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json
python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs
git diff --check
```

`RestoreSources` 用于屏蔽与本项目无关的本机 NuGet 源配置；`dotnet format` 使用
`--no-restore`，需先还原/构建（`build` 已自动还原）。CI 在 `ubuntu-latest` 上用
.NET 9 执行 restore、build、test 与三项 `dotnet format` 校验。编译器可空性/XML 注释
警告与外部服务集成测试仍是已知缺口；不能把缺失门禁写成通过。

| 改动 | 应选择的证据 |
| --- | --- |
| 文档与规则 | 实际 diff、README 结构守卫与本地链接、中英文一致性、`git diff --check`、新文件空白/换行检查。 |
| 代码与 API | 适用的 `dotnet build`、`dotnet test`、受影响的配置绑定与打包检查。 |
| 持久化与迁移 | 隔离环境中的事务、约束、迁移、幂等、重试和恢复；外部服务不可用时标注未执行。 |
| 数据与安全 | 授权、租户隔离、敏感信息、失败路径和清理的专项证据与真实服务未覆盖范围。 |

机械检查与标准审查分别记录；Feature 和高风险 Bugfix 安排独立审查。交付说明变更路径、
结果、取舍、兼容/迁移影响、命令与退出码、未覆盖内容和剩余阻塞，最后核对
`git diff --check` 与 `git status --short --branch`。提交、推送、PR 与发布按明确授权执行。
