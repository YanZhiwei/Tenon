# Tenon Constitution

> Sync Impact Report
> - Version: 1.0.0（初始化审阅后按项目事实优化表述，未变更原则集合）
> - Principles: 五项核心原则保持一致：可读性优先、内聚设计、DRY 与清晰所有权、可测试契约与精确类型、简洁增量与证据
> - Added/updated: `AGENTS.md`、`docs/README.md`、`docs/decisions/README.md`、`docs/architecture/repository-map.md`、`docs/development/quality-gates.md`、`docs/development/csharp-conventions.md`
> - Follow-up TODOs: 外部服务集成测试、全量 analyzer 规则、可空性/XML 警告清零

## Core Principles

### I. 可读性优先（Readability First）

代码优先服务于理解和维护。公共接口、业务规则、状态迁移和副作用必须通过清晰命名、
合理函数长度、明确控制流和必要类型表达；注释解释原因、约束和不变量，不复述实现。
无法在局部可靠理解的隐式约定必须转为命名、类型、测试或文档中的显式契约。

API、日志、错误和文档必须区分观察事实、计算结果、外部返回与用户选择；不得通过压缩
代码、隐藏数据转换或模糊状态降低可解释性。

理由：Tenon 作为被多个项目引用的基础设施库，可读性直接决定下游排障和升级成本。

### II. 内聚设计（Cohesive Object-Oriented Design）

对象用于表达有状态对象、不变量、生命周期、策略替换或稳定扩展点。职责清晰、状态
自洽；优先组合、依赖注入和小型协议，不为形式建立继承层次，无状态独立逻辑可用函数或
静态辅助类。

模块边界（`Abstractions`、`Infrastructures`、能力实现、`Extensions`、`samples`、
`test`）各自拥有职责范围内的规则；业务规则不隐藏在入口、持久化模型或适配器中；
外部资源有明确的创建、使用和清理拥有者。目录迁移不得随意改变公开命名空间。

理由：内聚边界使契约、实现、宿主适配和资源生命周期可独立理解与演进。

### III. DRY 与清晰所有权（DRY with Clear Ownership）

同一业务知识、协议或授权规则只保留一个权威来源。抽象必须具备明确语义、稳定边界、
合理拥有者和可验证契约；至少出现两处稳定且真实的复用需要后才提升为共享能力，不因
文本相似创建万能 `utils`、`helpers` 或基类。

一项能力一个包：抽象包与实现包分离，包名与项目名一致；`Abstractions` 不引用具体实现
或第三方客户端，`Tenon.Repository` 保持零第三方依赖。公共契约、配置节和 Options 的
变更由拥有者统一维护，不在下游各维护一套冲突定义。

理由：抽象先行的包布局是 Tenon 的核心结构；清晰所有权避免重复实现和错误引用方向。

### IV. 可测试契约与精确类型（Testable Contracts and Precise Types）

行为、公共 API、数据结构或模块边界变更先识别当前不变量与可观察输出，再说明目标行为。
公共接口、跨层协议和非平凡内部逻辑使用准确参数与返回类型；按 C# 语义使用记录、枚举、
接口或经过校验的 DTO，避免无理由的 `object`、裸容器、`!` 和无理由警告抑制。

外部 JSON、配置、请求、文件、网络和第三方返回值在边界解析、校验并收窄。API DTO、
领域模型、EF/ORM 实体与供应商类型分离，不把基础设施类型泄漏为公共契约。新增或修改
的内部实现显式接收所需状态与参数，默认值只用于公共边界；内部状态通过构造器、参数
或返回值传递，不使用隐式全局状态。

测试验证可观察结果而非只追求覆盖率。新增或修改的单元测试不替换内部协作者；外部
SDK、网络、文件、数据库、进程边界使用真实实现、临时资源或协议一致的最小替身。集成
测试覆盖持久化、协议和进程边界，端到端测试覆盖 README 主要流程与安装后入口；当前
外部服务集成测试与 CI 测试步骤属于未配置缺口，不得声称覆盖。

理由：明确类型、显式依赖和边界测试共同支撑安全重构、多租户数据隔离和跨客户端演进。

### V. 简洁、增量交付与证据（Simplicity, Incremental Delivery, and Evidence）

遵循 KISS 和 YAGNI，只实现当前需求的最小正确方案。新模块或重构前说明职责、依赖、
数据流和验证边界；每步交付可验证目标或切片，保留实际命令、工作目录、退出码、结果和
未覆盖内容。

陌生能力先核对官方材料和开源参考，记录版本、许可证、边界、错误处理、测试和取舍。
设计参考、工具安装、静态阅读或 CI 通过不能替代实际运行证据；计划、已实现、本机验证
和远端 CI 必须明确区分。

为纯推测的低概率竞态或安全场景增加复杂机制前，说明触发条件、影响、实现、测试和
维护成本并取得明确同意；既定的租户隔离、授权、幂等、租约与恢复契约不属于可省略的
推测性防护。

理由：小步变更与真实证据控制范围，避免在基础设施库中过度设计和虚假完成声明。

## Architecture and Engineering Constraints

- **产品边界与结构**：Tenon 是 .NET 9 模块化后端基础设施库，不是应用框架、领域分层
  模板或中间件重实现。`src/Tenon.sln` 当前包含 56 个源码项目（`Abstractions` 9、
  `Extensions` 12、`Infrastructures` 11、`Helpers` 1、`Models` 1、能力实现与
  `Tenon.AspNetCore*` 22）、12 个示例项目和 3 个测试项目；目录职责、边界和阅读路径见
  `docs/architecture/repository-map.md`。
- **数据、安全与并发**：认证与业务授权分离；不可信输入在边界校验，最小数据出站；
  凭据、令牌、真实用户数据与生产数据不得进入源码、夹具、日志、文档或证据。多租户
  查询过滤与软删除合并注册，`TenantId` 由 `TenantInterceptor` 写入；租户 Resolver
  为 Scoped，`ChangeTenant` / `DisableTenantFilter` 同作用域并发不安全；EF Core 审计、
  软删除和乐观锁由拦截器统一处理。
- **依赖与运行时**：目标框架 `net9.0`（Windows 相关 3 个项目为 `net9.0-windows`）；
  启用 `Nullable` 与 `ImplicitUsings`；公共属性、版本与 SourceLink 由 `src/common.props`、
  `src/nuget.props`、`src/version.props` 管理。Redis、MySQL、SQLite、Consul、RabbitMQ、
  CAP、Polly、Hangfire、Serilog、FluentValidation、AutoMapper/Mapster、MediatR、
  OpenAPI、Windows 等外部依赖通过独立实现或扩展包接入；新增外部服务、队列、数据库
  或编排边界必须说明需求、替代方案、迁移和验证依据。
- **文档与决策**：布局与维护规则由 `docs/README.md` 拥有，ADR 规则由
  `docs/decisions/README.md` 拥有；`README.md`/`README.en.md` 双语配对保持对齐与
  互链；共享文档不依赖被忽略的 `specs/`、Feature 指针或运行缓存，状态与实际实现一致。

## Development Workflow and Quality Gates

每项工作按风险选择路线：

- **Lightweight**：文档、规则或行为保持不变的窄改动；不为形式创建空 Feature。
- **Bugfix**：有界且可复现的缺陷；先取得失败证据，再修复、回归并评审。
- **Feature**：新增行为、跨模块变更、公共 API、持久化、安全、架构或长期依赖决策；
  经过 Spec、Plan、Tasks 与相应设计确认、质量和标准审查。

修改前记录分支、工作区与基准 HEAD，明确受影响模块/契约、现有不变量、目标路径、验证
方式和范围外内容。Feature 的 `tasks.md` 是唯一执行队列，每项任务有唯一 ID、依赖、
目标路径和验收条件。切片按实际风险选择证据：文档结构与链接、`git diff --check`；
`dotnet build` 与 `dotnet test`；配置绑定与打包；持久化的隔离环境验证；授权、租户
隔离、外部数据出站和敏感信息的专项验证。

质量门只依据实际配置并执行的命令判定。当前机械入口为
`dotnet build src/Tenon.sln -p:RestoreSources=https://api.nuget.org/v3/index.json`、
`dotnet format whitespace|style|analyzers --verify-no-changes --no-restore` 与
`dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json`
（3 个测试项目、39 个测试）；格式/样式/选定 analyzer 规则与 CI 测试步骤已配置，
`src/.editorconfig` 中选定 CA 规则为错误。外部服务集成测试、全量 analyzer 规则与
可空性/XML 警告清零仍为已记录缺口。工具、源码或环境缺失时必须标为未执行、待配置或
blocked，不能以空脚本、零测试或命令文本代替通过。实际入口与限制由
`docs/development/quality-gates.md` 拥有。

机械检查与标准审查分别记录。标准审查检查可读性、DRY、拥有者、目录与依赖方向、类型、
公共契约、权限、数据边界及无关改动；Feature 和较高风险 Bugfix 安排独立审查并遵守
已有授权与工具可用性。交付证据绑定实际工作目录、基准/HEAD、范围、命令、退出码、结果
和时间；本机与远端结果分开报告。提交、推送、PR、发布、外部写入和不可逆操作必须在
用户明确授权范围内执行。

## Governance

### Rule owners and exceptions

本 Constitution 约束 Tenon 的 Spec、Plan、Tasks、实现、评审与交付证据；`AGENTS.md`、
README、`docs/README.md`、`docs/decisions/README.md`、目录规则与工具配置补充执行细节，
不得削弱本宪章 MUST 规则。上级平台/组织规则与用户当前明确要求优先。

规则冲突时按项目优先级处理并记录影响；任何违反 MUST 的实现必须在交付前修复，或取得
用户明确批准的例外并记录原因、影响、临时措施和失效条件。批准例外不自动修改宪章，
也不授予其他外部操作权限。

### SDD and Evidence ownership

项目 artifact policy 为 `ephemeral`：Feature 的 `specs/` 与运行态本地保留并忽略；
长期需求/契约进入正式文档，决定与理由进入 ADR，共享验收与结果进入原生最终 Evidence
或项目约定的持久记录。共享文档、CI 和交接不依赖本地 `specs/` 或 Feature 指针。

证据与审查记录系统为 Spec Kit Delivery 原生协议：Delivery 协调者、Quality、Standards、
Reviewer、Ralph、Simplify、Evidence 与 Handoff 分别拥有阶段授权、详细审查、实际验证
和进度记录；不复制第二份任务队列或与原生 Delivery 状态冲突。交接可追溯至真实来源、
授权和输入身份，保留反证、缺口与恢复路径；本机 Feature 指针、runtime 与缓存保持忽略。
实际治理命令由 `docs/development/quality-gates.md` 拥有，不把机械通过当作语义或产品
验证。

修订本宪章必须：

1. 说明原因、影响、迁移成本和对交付行为的改变。
2. 更新顶部 Sync Impact Report；原则删除或重新定义递增 MAJOR，新增原则或实质扩展
   递增 MINOR，纯文字澄清递增 PATCH。
3. 同步核对 `AGENTS.md`、README、`docs/README.md`、`docs/decisions/README.md` 以及已存在
   的 Spec Kit 模板、hook、工具配置和测试；未配置工具记录为后续工作，不隐式扩大范围。
4. 明确已验证、未执行和 blocked 的检查；既有规范与实现差距必须记录并在相应切片交付前
   处理，不追认未验证能力。

**Version**: 1.0.0 | **Ratified**: 2026-12-16 | **Last Amended**: 2026-12-16
