# Tenon Constitution

> Sync Impact Report
> - Version change: 未初始化 → 1.0.0
> - Modified principles: 初次建立五项核心原则（Readability First、Cohesive Object-Oriented Design、DRY with Clear Ownership、Testable Contracts and Precise Types、Simplicity, Incremental Delivery, and Evidence）
> - Added sections: Architecture and Engineering Constraints; Development Workflow and Quality Gates; Governance
> - Removed sections: 无
> - Templates/commands requiring update: `AGENTS.md`、`docs/README.md`、`docs/decisions/README.md`、`docs/development/quality-gates.md`（本次已同步）
> - Follow-up TODOs: 格式/lint/analyzer 与 CI 测试步骤尚未配置；由后续变更处理

## Core Principles

### I. Readability First

代码必须优先服务于理解和维护。公共接口、业务规则、状态迁移和副作用必须通过清晰
命名、合理的函数长度、明确的控制流和必要的类型表达出来。注释解释原因、约束和不
变量，不重复代码已经表达的内容。无法在局部可靠理解的隐式约定必须转为命名、类型、
测试或文档中的显式契约。

产品结果、API、日志和文档必须清楚区分观察事实、计算结果、外部返回和用户选择。
不得通过压缩代码、隐藏数据转换或模糊状态降低行为可解释性。

理由：可读性降低实现、评审和排障成本，使行为能够被用户和维护者核对。

### II. Cohesive Object-Oriented Design

面向对象用于表达有状态对象、不变量、生命周期、策略替换或稳定扩展点。对象、模块与
服务必须拥有清晰职责，并维护自己的有效状态。优先使用组合、依赖注入和小型协议，
避免无需求的继承层次或把简单数据转换强行包装为类。无状态、独立且易验证的逻辑可以
使用函数或小模块。

项目的模块、层和服务各自保持职责边界（契约层 `Abstractions`、基础设施
`Infrastructures`、能力实现与宿主扩展 `Extensions`、边缘 `samples/` 与 `test/`）。
业务规则不得隐藏在入口、持久化模型或适配器中；外部资源必须有明确的创建、使用和
清理拥有者。

理由：内聚边界使业务、框架适配和资源生命周期可以独立理解与演进。

### III. DRY with Clear Ownership

必须消除重复的业务知识、协议、授权规则和需要随需求同步修改的实现，同一规则应有
一个权威来源。抽象必须具备明确语义、稳定边界、合理拥有者和可验证契约。至少出现
两处稳定且真实的复用需要后，才考虑提升为共享能力；仅因文本相似，不得创建万能工具
模块、常量集合或基类。

契约层、基础设施、能力实现、宿主扩展各自拥有其职责范围内的规则和契约。长期公共
契约、生成产物和客户端不得各自维护一套冲突定义；模型或外部系统的输出不能成为
授权、数据真值或业务规则的权威来源。

理由：DRY 减少知识重复，并保留可以解释的职责与依赖方向。

### IV. Testable Contracts and Precise Types

行为、公共 API、数据结构或模块边界变更必须先识别当前不变量与可观察输出，再说明
目标行为。公共接口、跨层协议和非平凡内部逻辑必须提供准确的参数与返回类型；按语言
语义使用记录类型、接口、枚举或经过校验的 DTO，避免无理由的 `object`、裸容器和
类型忽略。

外部 SDK、JSON、环境变量、导入文件、网络、模型输出和用户输入必须在边界解析、校验
并收窄。API DTO、领域对象、持久化模型和供应商类型必须分离，不能把外部框架类型
泄漏为公共产品契约；`Abstractions` 不得引用实现包或第三方客户端。

新增或修改的内部函数、内部类构造器、内部方法和内部协议实现必须显式接收所需状态
与参数；默认值仅用于公共 SDK 等外部接口，由该边界完成解析、校验和契约文档。内部
状态通过构造器、参数或返回值传递，不使用隐式全局状态。存量内部默认参数保留现状
且不得扩大使用范围，随受影响切片迁移。

新增或修改行为必须验证成功路径，以及与变更相关的边界、错误、授权、取消、超时和
资源清理。测试验证可观察结果，不能只追求覆盖率。

新增或修改的单元测试不得替换内部协作者。外部 SDK、网络、文件、数据库、进程和模型
边界使用真实实现、临时资源或符合真实协议的最小替身；临时路径、环境变量和时钟注入
属于隔离手段。集成测试覆盖持久化、协议和进程边界；端到端测试覆盖应用 README 的
主要用户流程、安装后入口和可观察输出。新增或修改的测试必须满足上述边界规则；
存量测试替身不得扩大使用范围，随受影响切片迁移。

理由：明确的类型、显式依赖和边界测试共同支撑安全重构、数据一致性和跨客户端演进。

### V. Simplicity, Incremental Delivery, and Evidence

必须遵循 KISS 和 YAGNI，只实现当前需求的最小正确方案。新模块或重构开始前先说明
职责、依赖、数据流和验证边界。每步完成一个可验证目标或交付切片，保留实际命令、
工作目录、退出码、结果和未覆盖内容。

遇到陌生能力时，先核对官方材料和合适的开源参考，记录版本、许可证、模块边界、
错误处理、测试策略与取舍。不能把设计参考、工具存在、安装完成或静态阅读当作实际
运行通过。计划、已实现、本机验证和远端 CI 必须明确区分。

为纯推测的低概率竞态或安全场景增加复杂机制前，必须说明触发条件、概率依据、影响及
实现、测试和维护成本，并取得明确同意。既定授权、租户隔离、数据一致性、幂等、租约
与恢复契约不属于可省略的推测性防护。

理由：小步变更与真实证据控制范围，避免过度设计和未经验证的完成声明。

## Architecture and Engineering Constraints

- Tenon 是面向 .NET 9 的模块化后端基础设施库，目标为「统一抽象 + 可替换实现 + 宿主
  扩展」，不是应用框架或领域分层模板，不重新实现 CAP、Polly、Hangfire 等成熟
  中间件。已核实的模块、层、依赖方向、公共契约拥有者、运行时和数据基线见
  `docs/architecture.md` 与 `docs/architecture/repository-map.md`；版本及命令以实际
  manifest 和项目文件为准，规划能力不能被表述为已经实现或验证。
- 认证与业务授权分离；多租户默认全局查询过滤与软删除组合并，`TenantId` 写入由
  `TenantInterceptor` 统一负责；`ChangeTenant` / `DisableTenantFilter` 仅修改 Scoped
  resolver 状态，同作用域并发不安全。不可信输入在边界校验，最小数据出站，凭据和
  敏感信息不得进入源码、日志、文档或证据；副作用的拥有者必须明确。
- 目标框架为 `net9.0`（Windows 包为 `net9.0-windows`），启用 `Nullable` 与
  `ImplicitUsings`；缓存、锁、布隆过滤器、事件总线、仓储、多租户、序列化、映射、
  Consul、RabbitMQ、CAP、Polly、Hangfire、Serilog、FluentValidation、Apollo、
  Windows 等能力通过独立包或扩展接入。不得随意引入新服务、队列、数据库、框架或
  编排边界；确需引入时说明需求、替代方案、迁移和验证依据。
- 文档布局与维护规则由 `docs/README.md` 拥有，长期架构决策由
  `docs/decisions/README.md` 拥有；共享文档不得依赖被忽略的本地 Specs、Feature 指针
  或运行缓存，文档状态必须与实际实现一致；入口 README 保持中英文对齐并互相链接。

## Development Workflow and Quality Gates

每项工作选择与风险匹配的路线：

- **Lightweight**：文档、规则或行为保持不变的窄改动；不为形式创建空 Feature。
- **Bugfix**：有界且可复现的缺陷；先取得失败证据，再修复、回归并评审。
- **Feature**：新增行为、跨模块变更、公共 API、持久化、安全、架构或长期依赖决策；
  必须经过 Spec、Plan、Tasks 与相应设计确认、质量和标准审查。

开始修改前必须记录当前分支、工作区与基准 HEAD，明确受影响模块和契约、现有不变量、
目标路径、验证方式及范围外内容。Feature 的 `tasks.md` 是唯一执行队列，每项任务
必须有唯一 ID、依赖、目标路径和验收条件。并行执行前先解决路径重叠、共享契约与未决
设计，并遵守当前会话和适用规则对 Agent 协作的授权要求。

每个切片根据实际风险选择证据：

- 文档结构、链接、中英文一致性、实际变更范围和 `git diff --check`；
- 代码构建与编译类型检查、相关单元与 API 测试；
- 依赖、打包与配置绑定的构建和输出检查；
- 持久化隔离环境中的事务、约束、迁移、幂等、重试和恢复验证；
- 数据语义、授权隔离、外部数据出站、工具权限和外部资源的专项验证。

测试分层按 IV 执行：单元测试覆盖纯逻辑与局部不变量，集成测试覆盖持久化、协议和
进程边界，端到端测试覆盖应用 README 的主要用户流程、安装后入口和可观察输出。
测试替身迁移期间，新增或修改的测试仍须先满足新的边界规则。

质量门只能依据实际配置并执行的命令判定。工具、源码或环境尚不存在，或权限不足时，
必须标为未执行、待配置或 blocked，不能以空脚本、零测试或命令文本充当通过。
项目实际质量入口、能力和限制由 `docs/development/quality-gates.md` 拥有；已安装
Spec Kit 组件或工作流存在不代表业务验证通过。

机械检查和标准审查分别记录。标准审查检查可读性、DRY、拥有者、目录与依赖方向、
类型、公共契约、权限、数据边界及无关改动。Feature 和风险较高的 Bugfix 必须安排
独立审查，并遵守已有授权与工具可用性。

交付证据绑定实际工作目录、基准和 HEAD、变更范围、命令、退出码、结果和时间。
HEAD 或范围变化后重新确认相关证据；区分本机与远端结果。长期需求、决策和证据必须
可以从共享材料查到，工具运行缓存不能代替交付记录。
提交、推送、PR、发布、外部写入和不可逆操作必须在用户明确授权范围内执行。

## Governance

### Rule owners and exceptions

本 Constitution 是 Tenon 的项目级治理原则，约束 Spec、Plan、Tasks、实现、评审与
交付证据。`AGENTS.md`、README、`docs/README.md`、`docs/decisions/README.md`、
目录规则和工具配置可以补充执行细节，但不得削弱本宪章的 MUST 规则。上级平台或组织
规则与用户当前明确要求优先。

规则冲突时使用项目声明的优先级，记录冲突、影响和所选的最小可验证改动。任何违反
MUST 的实现都必须在交付前修复，或取得用户明确批准的例外，记录原因、影响、临时
措施和失效条件。
批准一个例外不自动修改宪章，也不授予其他外部操作权限。

### SDD and Evidence ownership

按项目 artifact policy 管理 Feature 的 Spec、Plan 和 Tasks；当前为 `ephemeral`，
`specs/` 保留本地并忽略。长期需求和契约进入正式文档，决定与理由进入 ADR，共享验收
与实际结果进入原生最终 Evidence 或项目约定的持久记录。
共享文档、CI 和交接不得依赖本地 `specs/` 或 Feature 指针；显式 Feature 检查仍
验证本地任务与当前证据。

本项目的证据与审查记录系统是 Spec Kit Delivery 原生协议：由 Delivery 协调者、
Quality、Standards、Reviewer、Ralph、Simplify、Evidence 与 Handoff 分别拥有其阶段
授权、材料性发现、独立审查、实际验证和进度记录；不复制第二份任务队列或与原生
Delivery 状态冲突。交接必须可追溯至真实来源、现有授权和输入身份，保留反证、缺口
与恢复路径。本机 Feature 指针、runtime 与缓存保持忽略。实际治理命令及能力边界由
`docs/development/quality-gates.md` 拥有，不把机械通过当作语义或产品验证。

修订本宪章必须：

1. 说明原因、影响、迁移成本和对交付行为的改变。
2. 更新顶部 Sync Impact Report。原则删除或重新定义递增 MAJOR，新增原则或实质扩展
   递增 MINOR，纯文字澄清递增 PATCH。
3. 同步核对 `AGENTS.md`、README、`docs/README.md`、`docs/decisions/README.md`，
   以及已存在的 Spec Kit 模板、hook、工具配置和测试。未配置的工具只能记录为后续
   工作，不能隐式扩大本次范围。
4. 明确已验证、未执行和 blocked 的检查；已存在的规范与实现差距必须记录，并在相应
   实现切片的交付前处理，不能追认未经验证的既有能力。

**Version**: 1.0.0 | **Ratified**: 2026-12-16 | **Last Amended**: 2026-12-16
