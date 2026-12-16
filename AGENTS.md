# Tenon 项目协作与工程规则

本文件是 Agent 在 Tenon 仓库的工作入口。`.specify/memory/constitution.md`
定义所有贡献者和交付路线共同遵守的工程原则；`docs/README.md` 拥有文档布局、入口和
维护规则；`docs/decisions/README.md` 拥有长期架构决策（ADR）规则。
Agent 按本文件确认范围、查找约束、选择验证并交付结果；Spec Kit 的 Spec、Plan、
Tasks 和 Analyze 遵守宪法和适用的项目规则。

## 0. 当前阶段与治理分层

当前已实现：面向 .NET 9 的模块化后端基础设施库，包含 `src/` 下 55 个项目（抽象、
基础设施、能力实现、宿主扩展、Helpers、Models 与 AspNetCore 相关项目），以及
`samples/` 示例项目和 `test/` 下纳入解决方案的单元测试项目。规划中：无已记录的
规划能力；`openspec/` 保存现行行为规格与历史变更归档。

任务状态以实际文件、manifest 和执行结果为准，不能由设计文档推断。
Spec Kit 与 Delivery 的安装、入口、配置和验证记录：`.specify/extensions/delivery/`、
`.opencode/commands/sd.md` 与 `docs/development/quality-gates.md`；入口为 `/sd`。
版本和可用命令以实际安装记录、manifest 和配置为准。
质量入口、前提和已知限制：`docs/development/quality-gates.md`。文档规则：
`docs/README.md`。长期决定：`docs/decisions/README.md`。

**先确认范围和授权。** 规则冲突时，按以下优先级处理：系统或平台规则 → 用户当前
明确要求 → 本项目 Constitution → 适用项目规则与 `AGENTS.md` →
`docs/architecture.md` 与 `docs/README.md` → 入口 README 和代码既有约定。
记录冲突和影响，选择可验证的最小改动。宪法 MUST 的例外按
`.specify/memory/constitution.md` 的 Governance 条款取得明确批准并记录。

涉及外部服务、凭据、发布或不可逆操作时，先确认所需权限、出站数据、配额或成本和
失败后的状态。外部写入、提交、推送、创建或合并 PR、发布、删除和不可逆迁移必须在
用户明确授权范围内执行；已有授权不重复请求。
安装工具、生成交接材料、CI 通过或文档模板存在不会扩大授权。密钥、令牌、私有连接
信息、真实用户数据和敏感数据不得进入源码、测试夹具、普通日志、文档或交付证据。

### 0.1 选择交付路线

| 路线 | 起步动作 | 交付时核对 |
| --- | --- | --- |
| Lightweight | 文档、规则或行为保持的窄改动，先锁定路径和可观察结果。 | 实际差异、文档一致性和针对性检查。 |
| Bugfix | 对有界缺陷先复现，取得能区分修复前后的失败证据。 | 失败证据、修复结果、回归和未覆盖环境。 |
| Feature | 新增行为、跨模块变更、公共 API、持久化、安全、架构或长期依赖决策，先完成 Spec、Plan、Tasks 和相应确认。 | 需求、任务、独立审查、长期决策和真实验证证据。 |

范围不明时先调查，有证据再调整路线。文档变更若实质改变架构、安全或产品契约，按
Feature 评估。治理文件的首次建立和纯文档校准通常按 Lightweight；后续规则调整与
产品实现按实际风险选择路线。
使用实际安装宿主提供的 SD 入口（OpenCode 为 `/sd`）和 Doctor 命令；不要把组件安装
当作项目治理或产品实现就绪。

### 0.2 规划、执行与证据

- Feature 的 `spec.md` 记录用户场景和验收，`plan.md` 记录设计及验证，`tasks.md`
  是唯一执行队列。每项任务写明 ID、依赖、目标路径和可验证的完成条件。使用工具实际
  选定的 Feature 目录；初始化本身不创建业务 Feature。
- 只推进依赖已满足的任务。路径重叠、共享契约、迁移和未决设计必须先解决；并行
  Agent 工作仅在用户或适用规则明确要求时使用。Slice、Ralph、Quality、Standards、
  Review 和 Handoff 使用项目实际安装的原生协议；实际执行前核实范围、前置条件与
  已有授权。
- 持续有效的需求、架构和运维约束留在可共享文档中。长期设计决定写入
  `docs/decisions/`，说明背景、取舍、状态和验证；首次使用时建立索引。Feature 的
  `specs/` 工件遵循项目 artifact policy（当前为 `ephemeral`，本地保留并忽略）；
  共享文档、ADR 和最终 Evidence 不得依赖被忽略的本地 Specs 或 Feature 指针。
  缓存、备份和本机指针不得当作共享证据。
- 证据绑定实际基准、当前变更、命令、工作目录、退出码和结果；范围或 HEAD 变化后
  重新确认。本项目的证据与审查系统是 Spec Kit Delivery 原生协议，按
  `.specify/extensions/delivery/` 与 `docs/development/quality-gates.md` 执行，
  不复制第二份任务队列或与原生 Delivery 状态冲突。
- 未完成、未执行和 blocked 的工作必须如实标记；只读调查、工具安装或静态审阅不能
  写成运行验证通过。计划、已实现、本机验证和远端 CI 必须明确区分。

## 1. 确认项目与架构归属

先阅读 `README.md` 和 `README.en.md`，区分现有实现与规划目录。实现前核对实际
manifest、公开导出、调用入口和依赖方向；新增目录或改变依赖时同步修订设计与实现的
差异。

- 产品范围和边界：Tenon 是前端无涉的后端基础设施零件箱，只提供统一抽象、可替换
  实现与宿主扩展；不提供应用框架、DDD/CQRS 分层模板，不重新实现 CAP、Polly、
  Hangfire 等成熟中间件。详见 `docs/architecture.md`。
- 架构与依赖方向：`docs/architecture.md` 与 `docs/architecture/repository-map.md`。
  契约层 `Abstractions` 只依赖 `Microsoft.Extensions.*`，不引用实现包或第三方客户端；
  能力实现与基础设施依赖契约；宿主扩展只做 DI、中间件、过滤器、Options 等适配。
  不要把框架内部类型泄漏为公共契约；目录迁移不得随意改变公开命名空间。
- 数据、持久化和外部依赖：Redis（缓存、分布式锁、布隆过滤器、Snowflake WorkerId
  协调）、MySQL / SQLite（EF Core 仓储）、Consul、RabbitMQ、CAP、Polly、Hangfire、
  Serilog、FluentValidation、AutoMapper/Mapster、Apollo、Windows Win32/Forms 等均
  通过抽象或独立扩展包接入。引入新服务、队列、数据库或编排框架必须有真实需求和
  设计依据。
- 项目事实来源：`src/common.props`、`src/nuget.props`、`src/version.props`、
  `src/.editorconfig`、各项目 `*.csproj` 与 `src/Tenon.sln` 是工具版本、依赖和命令的
  事实来源；文档中的版本或命令必须与之核对。当前目标框架为 `net9.0`（Windows 包为
  `net9.0-windows`），当前版本为 `0.0.1-alpha`。

## 2. 修改前锁定基准

1. 记录 `git status --short --branch` 和 `git rev-parse HEAD`，识别并保留已有改动。
2. 明确受影响的模块、接口、数据、事件、配置、权限、文档和外部依赖；列出计划修改的
   路径及验证方式。
3. 行为或契约变化前固定返回值、异常、授权、状态迁移、序列化、事件顺序或可观察
   结果。基线跑不通时记录具体阻塞和替代证据。
4. 文档以实际文件、链接和声明的一致性为准；不要创建空目录、假命令或占位质量配置来
   表现初始化完成。

### 源码检索

仓库根存在 `.codegraph/` 时，理解或定位源码先使用项目约定的 CodeGraph 入口，再按需
文本检索或读取源码。当前 CodeGraph 索引位于 `src/.codegraph/` 且为本机未跟踪状态；
没有根目录 `.codegraph/` 时直接检索源码，不自行初始化索引。索引只提供源码和关系
证据，不能替代测试、类型检查、构建或安全验证。

## 3. 设计与实施

- 重构或新模块开始前写清职责、输入输出、关键类型、依赖、异常、副作用、资源生命周期
  和验证边界。有状态对象和稳定扩展点优先使用组合、依赖注入与小型协议；独立的无状态
  逻辑可使用函数或模块，不为形式建立类层次。
- 优先复用已有实现。抽取共享能力前列出真实消费者、语义与拥有者；不要仅因文本相似
  创建万能 `utils`、`helpers` 或基类。公共 API、导入路径、事件或数据格式变化必须
  说明兼容性和迁移，并核对消费者。
- 引入陌生能力或新依赖前核对官方材料与合适的开源参考，记录版本、许可证、边界、
  错误处理、测试和取舍。不把设计参考、工具存在或已安装组件当作项目已经实现或验证
  的能力。
- 每步完成一个可验证目标。保留必要的异常原因链、取消、超时、清理、上下文传播和
  并发保护。对纯推测的低概率场景增加额外锁、重试或隔离前，说明依据、影响和维护成本
  并取得明确同意；既定契约或可复现缺陷按正常流程处理。
- 项目运行时与并发约束：注册统一使用 `AddXxx()` + `IOptions` + 配置节；多实例使用
  keyed 注册；`Tenon.Repository.EfCore` 审计、软删除和乐观锁由拦截器在
  `SaveChanges` 阶段统一处理；多租户查询过滤器闭包捕获 resolver 引用而非租户值，
  `ChangeTenant` / `DisableTenantFilter` 只修改 Scoped resolver 状态，同一作用域内
  并发使用不安全；分布式锁与外部资源明确超时、释放与清理责任。

## 4. 代码、数据与文档审查

### 4.1 代码与类型

修改代码前先阅读适用的语言和框架规范：`docs/development/csharp-conventions.md`。
机械规则以 `src/common.props`（`Nullable`、`ImplicitUsings`）、`src/.editorconfig`、
各项目 `*.csproj` 和 `docs/development/quality-gates.md` 中的实际质量命令为准，
不能只写在 Markdown。

公共接口、跨层协议和非平凡内部逻辑使用准确类型；外部 JSON、环境变量、导入内容、
网络和用户输入在边界解析、校验并收窄。避免无理由的 `!`、警告抑制、裸容器或类型
忽略。新增或修改的内部函数、构造器、方法和协议实现显式接收所需状态与参数；默认值
只用于外部边界。内部状态通过参数、构造器或返回值传递，不使用隐式全局状态。

测试按单元、集成和端到端分层验证契约和可观察结果。新增或修改的单元测试不替换内部
协作者；外部边界使用真实实现、临时资源或符合真实协议的最小替身。测试验证成功路径
以及相关的边界、错误、授权、取消、超时和资源清理；零测试不算通过。

项目的格式化、lint、类型和测试范围必须排除安装器拥有的目录（例如 `.specify/extensions/`、
`.opencode/`、`.agents/`）与构建缓存，除非任务本身在验证安装资源；这些目录中的
脚本不是项目产品源码。`docs/**`、`openspec/**`、`*.md`、`.github/**` 等非源码路径在
Quality Profile 中标为 excluded，不能当作代码质量通过证据。

### 4.2 数据、授权与外部服务

- 认证和业务授权分离。资源查询、写入、导出、订阅和工具调用都必须验证主体、
  租户或资源及成员权限；客户端提交的资源 ID 和租户信息不构成授权依据。
- 外部 SDK、JSON、环境变量、导入内容、网络返回和模型输出均按不可信输入处理，
  写入业务状态前必须校验。模型只获得完成任务所需的最少数据；业务工具不得任意访问
  SQL、Shell、文件系统或跨租户数据。
- 凭据、私有连接信息、真实用户数据、生产数据和敏感信息不得进入源码、测试夹具、
  普通日志、文档或交付证据。开发测试优先使用合成或脱敏数据和确定性替身；真实服务
  和数据仅在明确授权范围内使用。示例 `appsettings*.json` 仅使用演示配置。
- 外部资源必须有明确拥有者、权限边界及错误、超时、取消、重试、恢复和清理契约。
  异常不得静默吞掉，转换异常必须保留原因与可脱敏的必要上下文。
- 多租户默认全局查询过滤优先于灵活性，跨租户操作必须显式打开逃生口并记录原因；
  其他项目特定数据与安全规则随受影响切片补充，不把规划能力写成既有实现。

### 4.3 文档与长期决策

- 文档布局、入口和维护规则由 `docs/README.md` 拥有；ADR 的编号、状态、批准、索引
  和替代规则由 `docs/decisions/README.md` 拥有。本节只保留入口，不重复定义两处
  规则。
- 注释只说明设计动因、约束、兼容性和不变量，不复述实现；公共模块、协议及复杂边界
  保留最小 XML 文档或契约说明；长期设计理由写入拥有该决策的文档或 ADR。
- 先写使用者需要的用途、状态、最短可用示例和限制，再提供维护者需要的边界、目录、
  开发、测试和发布信息。未实现能力写成计划，未执行检查写成未执行，避免空模板、
  失效链接和无依据的验证结论。
- 变更 API、事件、配置、依赖、权限、迁移或命令时同步相关文档与契约。工具生成文件
  按真实来源再生成，避免手工维护重复权威来源。
- 入口 README 采用双语配对：`README.md`（简体中文）与 `README.en.md`（English）
  的状态、示例、配置、命令、限制和导航必须对齐并互相链接；`docs/architecture.md`
  与 `docs/` 下维护文档使用中文。

## 5. 验证与交付

从仓库根运行 `dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json`
和 `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json`；
单项入口包括 `git diff --check` 与文档结构守卫
`python .specify/extensions/docs-sync/scripts/readme_structure.py README.md README.en.md --docs-root docs`。
命令、前提、平台限制和未覆盖范围见 `docs/development/quality-gates.md`。工具或配置
不存在时明确记录为未执行、待配置或 blocked，不能以空脚本、零测试或命令文本冒充
通过。

| 改动 | 应选择的证据 |
| --- | --- |
| 文档与规则 | 实际 diff、文档结构和本地链接、中英文 README 一致性、`git diff --check`；新文件也检查内容和尾部空白。 |
| 代码与 API | `dotnet build` 与 `dotnet test`；验证返回值、错误、权限和兼容性；涉及打包时核对构建或打包输出。 |
| 依赖与配置 | 已配置的构建、测试和配置绑定验证；涉及第三方升级时说明兼容性与影响范围。 |
| 持久化与迁移 | 在隔离环境验证约束、事务、迁移、幂等、重试和恢复中本次涉及的部分；外部服务不可用时如实标注未执行。 |
| 数据、安全与外部服务 | 针对授权、数据出站、敏感信息、失败路径和清理提供专项证据，注明真实服务未覆盖范围。 |

机械检查和标准审查分别记录；标准审查核对职责、依赖方向、DRY、类型、公共契约、
权限、数据和文档。Feature 和风险较高的 Bugfix 应有独立审查；需要额外 Agent 时先
遵循本会话和适用规则的授权。

交付时说明变更路径、结果、设计取舍、兼容或迁移影响、检查命令与工作目录、退出码、
未覆盖内容和剩余阻塞。最后运行 `git diff --check` 和 `git status --short --branch`
核对实际范围。提交、推送、PR 与发布按已有明确授权执行。
