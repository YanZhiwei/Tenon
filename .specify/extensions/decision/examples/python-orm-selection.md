<!-- 示例文件：只用于说明填写方式，不是可直接采纳的项目事实。请替换所有版本、路径、契约和验证结果。 -->
<!-- sd-adr-template: 2 -->
# ADR-EXAMPLE：Python 应用的 ORM 与持久化边界选型

**Status**: Proposed
**Decision date**: [DECISION_DATE_OR_PENDING]
**Decision authority**: [AUTHORITY_AND_DURABLE_APPROVAL_OR_PENDING]

## 背景与约束

示例项目是一个 Python 服务，需要持久化用户、订单和审计记录，并支持事务、
关系查询、分页、迁移和测试隔离。当前代码直接在业务服务中拼接 SQL，查询结果
使用裸字典传递，导致字段映射、事务边界和数据库异常处理分散在多个入口。

这次决定不是单纯选择一个 Python 包，而是确定长期的持久化边界：业务层是否依赖
ORM 类型、Repository 负责什么、事务由谁拥有、Schema 迁移如何管理，以及如何避免
ORM 查询细节扩散到 HTTP/API 或任务处理层。

决定驱动因素：

- 类型和领域规则不能依赖某个 Web 框架或数据库驱动的具体对象；
- 事务边界必须显式，并能覆盖 HTTP 请求、后台任务和批处理；
- 迁移必须可审查、可回滚或明确说明不可逆部分；
- 常见关系查询要有成熟的 eager loading、分页和连接池能力；
- 测试可以使用临时数据库或隔离事务，不依赖共享开发数据库；
- 团队能够从官方文档和实际 SQL 计划中定位性能问题。

## 备选方案

### 1. 继续直接使用数据库驱动和手写 SQL

优点是 SQL 透明、运行时开销低、复杂查询容易直接表达。缺点是模型映射、参数绑定、
事务管理、分页约定和重复查询辅助逻辑需要项目自己维护。它适合少量 SQL 或报告型
查询，但不适合作为本项目所有业务持久化的默认边界。

### 2. 使用 SQLAlchemy 2.x 作为持久化基础，并以 Repository 隔离 ORM

SQLAlchemy 提供成熟的连接池、事务、关系映射、显式查询和 SQL 表达能力；Repository
可以把 Session、ORM model 和查询构造隔离在基础设施层。代价是需要明确 Session
生命周期、避免 lazy loading 泄漏，并建立迁移和 SQL 性能检查规范。

外部参考：使用经过项目验证的 SQLAlchemy 2.x 文档版本和固定源代码 Revision；重点
参考 Session 生命周期、2.x 查询 API、relationship loading、连接池和事务文档。
只采用这些稳定机制，不把外部项目的目录结构、配置默认值或测试工具直接复制进项目。

### 3. 使用 SQLModel 作为业务模型和数据库模型的统一类型层

它可以减少 Pydantic 与 ORM 模型之间的重复声明，但也会把 API 序列化模型、数据库
映射和业务领域模型更紧密地绑定在一起。若未来需要多种读模型、复杂查询或独立的
领域模型，这种绑定会增加迁移成本。

### 4. 使用 Django ORM

Django ORM 的模型、迁移和管理能力成熟，但需要接受 Django 应用生命周期、配置和
模型约定。若项目不是 Django 应用，引入完整框架只为 ORM 会扩大依赖和运行时边界。

决定性取舍是：选择 SQLAlchemy 2.x 的成熟关系和事务能力，同时通过 Repository、
显式 Session 和迁移工具保留业务层与 ORM 的边界，而不是用一个统一模型消除所有类型。

## 决定与理由

项目选择 **SQLAlchemy 2.x 作为持久化基础，使用 Alembic 管理 Schema 迁移，并通过
Repository/Unit of Work 边界隔离 ORM**。业务服务只依赖领域对象、Repository 接口
和事务协作接口；SQLAlchemy Session、Declarative Model、查询表达式和数据库异常转换
只存在于 persistence adapter 层。

Repository 不是任意查询的包装器。它拥有聚合边界内的持久化操作、查询规格和映射；
业务层拥有业务不变量和事务用例；Unit of Work 或等价应用服务边界拥有一次业务操作
的提交/回滚；迁移文件拥有数据库 Schema 的演进事实。

### 代码设计边界与依赖

```text
API / worker entry
        ↓
application service / Unit of Work
        ↓
Repository protocol + domain objects
        ↓
SQLAlchemy adapter / ORM models / query expressions
        ↓
SQLAlchemy Engine / database driver / database
```

- API schema 不直接暴露 SQLAlchemy ORM 实例。
- 业务服务不得创建 Session 或拼接数据库连接字符串；它通过注入的 Unit of Work 使用 Repository。
- Repository 实现可以使用 SQLAlchemy，但 Repository 接口不得泄漏 `Session`、`Select`、
  ORM model 或 driver-specific exception。
- 事务默认由应用服务或 Unit of Work 拥有；Repository 不自行提交，也不吞掉异常。
- Alembic migration 只描述持久化 Schema 的演进，不在运行时隐式创建或修改生产表。
- 读模型或报告查询可以直接使用专用查询 adapter，但必须保持独立的输出契约和性能验证。

## 后果与演进

正面后果：

- 业务代码可以在不更换 ORM 的情况下保持领域接口稳定；
- Session 和事务生命周期可在 HTTP、后台任务和批处理入口分别验证；
- 迁移是可审查的版本化文件，而不是启动时的隐式副作用；
- 常见关系查询复用成熟能力，同时保留查看实际 SQL 和执行计划的入口；
- 测试可以使用隔离数据库和 Repository 契约，而不是共享环境状态。

主动接受的成本和风险：

- Repository 层会增加一些映射代码；
- lazy loading 可能在事务结束后触发异常，或造成隐蔽的 N+1 查询；
- ORM 查询和数据库索引不匹配时，类型正确并不代表性能正确；
- 迁移可能包含不可逆的数据转换，需要单独的备份、回滚或前向修复方案；
- 团队需要同时理解领域边界、ORM 行为和实际 SQL。

### 维护风险与失败模式

| 触发条件或变化的假设 | 失败或设计漂移风险 | 缓解措施 / 负责人 | 何时重新评估 |
| --- | --- | --- | --- |
| API 返回 ORM model 或把 Session 传入业务层 | 持久化细节扩散，未来替换成本升高 | Repository contract、类型检查和 Review；应用层负责人 | 业务需要跨存储或多读模型 |
| Repository 内部自动 commit | 一个用例的多步写入无法原子回滚 | Unit of Work 测试和事务边界 Review；应用层负责人 | 采用明确的事件/事务协调模型 |
| 关系属性默认 lazy loading | 请求结束后访问失败或出现 N+1 | 关键查询的 loading 策略、SQL 计数/计划测试；Persistence 负责人 | 数据量或访问模式发生重大变化 |
| Migration 直接删除或重解释数据 | 发布后无法恢复历史数据 | Migration Review、备份/回滚演练和前向修复脚本；运维负责人 | 数据保留或合规要求改变 |
| ORM 默认值与数据库约束不一致 | 本地测试通过但生产写入失败 | Schema/Model parity 检查；Persistence 负责人 | 更换数据库或 ORM 版本 |

## 可执行约束与验证

| 约束 | 受影响表面 | 检查和负责人 | 状态 |
| --- | --- | --- | --- |
| 业务层不依赖 SQLAlchemy 类型 | application service、domain、Repository protocol | 类型检查和禁止导入检查；代码治理负责人 | 计划/观察：替换为真实结果 |
| 一次用例的提交/回滚由 Unit of Work 拥有 | HTTP、worker、batch entry | 提交/异常回滚集成测试；应用层负责人 | 计划/观察：替换为真实结果 |
| Schema 变化必须经过版本化 migration | ORM model、migration、数据库 | migration upgrade/downgrade 或前向修复测试；Persistence 负责人 | 计划/观察：替换为真实结果 |
| 关键关系查询使用明确 loading 策略 | Repository query adapter | N+1 回归、SQL 计数和执行计划检查；Persistence 负责人 | 计划/观察：替换为真实结果 |

### 设计漂移检测

维护者修改 Repository 边界、Session 生命周期、ORM model、迁移工具或数据库访问入口
时，先运行持久化契约测试和受影响的集成测试，并在 Review 中检查业务层是否引入了
SQLAlchemy 类型。关键查询必须保留 SQL 计数或执行计划验证；不能只以单元测试通过
证明性能和事务边界仍然符合本 ADR。

稳定维护入口示例：

- `src/<project>/application/`：业务服务和 Unit of Work 使用方；
- `src/<project>/persistence/`：Repository、ORM model、Session 和 adapter；
- `migrations/`：Alembic migration；
- `tests/integration/persistence/`：事务、迁移和查询契约测试。

## 关系与重新评估

- **Depends on**：项目数据库选型、安全凭据管理和迁移发布策略（替换为真实 ADR 或文档路径）。
- **Related code**：替换为项目真实的 application service、Repository、ORM model、migration 和测试路径。
- **Supersedes**：none in this example。

当项目需要跨数据库写入、分布式事务、事件溯源、显著不同的查询模型，或 SQLAlchemy
无法满足已确认的性能/兼容性约束时，重新比较 ORM、手写 SQL 和其他持久化方案。
