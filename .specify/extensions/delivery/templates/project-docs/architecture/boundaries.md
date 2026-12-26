<!--
以已批准的项目架构和可核实的实现为依据。按实际范围填充规则表；未批准的边界标为提案，
待核实的现状标明缺口。没有独立边界文档的需要时，保留并引用现有权威来源。
-->

<!-- sd-governance: architecture-boundaries@1 -->
# [PROJECT_NAME] 架构边界与约束

本文件列出当前生效的项目架构约束。组件位置和入口见 [REPOSITORY_MAP_REFERENCE]，
架构决策与取舍见 [ADR_INDEX_REFERENCE]。每项规则有一个权威来源。

<!-- sd-section: ownership-and-dependencies -->
## 1. 模块职责、接口与依赖

- 从实际入口和调用链核对变更归属、公开接口与依赖方向，再决定新增内容的位置。
- 新建服务、适配器或共享组件前，先核对已有入口能否扩展。跨模块访问遵循模块的公开
  契约，避免从内部实现取用状态或复制业务规则。
- 跨功能边界发生实质变化时，用现有 Decision 流程判断是否需要 ADR。

[PROJECT_MODULE_BOUNDARIES_AND_DEPENDENCY_RULES]

<!-- sd-section: data-and-effects -->
## 2. 数据、外部系统与故障边界

- 数据、授权、事务和可重试副作用各有明确拥有者。核对调用者权限、失败后的状态、
  重试条件及资源释放。适用的外部协议和客户端兼容义务引用项目契约。
- 约束变更时，识别受影响消费者、持久数据、滚动部署期间的新旧版本共存，以及迁移
  或恢复证据。明确项目实际支持的恢复路径。

[PROJECT_DATA_AND_FAILURE_BOUNDARIES]

<!-- sd-section: binding-rules -->
## 3. 约束与验证

| 稳定规则标识 | 生效约束与适用路径 | 权威来源或批准依据 | 检查机制或审查人 |
| --- | --- | --- | --- |
| [BOUNDARY_RULE_ID] | [BOUNDARY_RULE_AND_SCOPE] | [BOUNDARY_RULE_SOURCE] | [BOUNDARY_RULE_VERIFICATION] |

Feature 的 Plan 引用受影响规则、设计响应和验证拥有者。可执行检查复用项目原生入口；
只能语义判断的规则由 Standards Review 审查。计划中的检查与现有保护分别记录。

<!-- sd-section: evolution-and-exceptions -->
## 4. 演进与例外

保留已接受 ADR 的历史与链接。替换架构决策时通过现有 Decision 流程记录承接关系，
同步受影响的约束、调用者、契约和检查。既有例外须可追溯到批准依据、影响范围、
复查条件和退出计划。适用的历史基线或问题记录见 [PROJECT_EXCEPTION_REFERENCE_OR_REASON]。
