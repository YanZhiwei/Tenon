<!--
请使用项目记录的工件语言填写标题和正文。保存前删除本说明，并替换全部占位符。
ADR 必须在脱离 specs/、.specify/bugs/、Task ID、Review 轮次和对话历史后仍能独立阅读。
Spec 记录需求与验收，Plan 记录本次设计，Tasks 记录临时执行步骤；ADR 只保留
长期有效的架构边界、职责、依赖方向、不变量、取舍、风险和验证方式。
只有会约束未来改动的新增、变更或替代决定才值得单独记录，例如模块职责、公共契约、
持久格式、安全策略、数据一致性或长期依赖。沿用适用的 Accepted 决策和已有 Proposed 记录，
把仅影响当前实现的细节留在 Plan。
请引用可长期访问的代码、契约、测试或其他 ADR。字段名保持原样，供生命周期检查使用。
不适用的影响、迁移或关系也要写明原因。保存前删除本说明。
-->

<!-- sd-adr-template: 3 -->
# ADR-[NUMBER]：[TITLE]

**Status**: Proposed
**Decision date**: [DECISION_DATE_OR_PENDING]
**Decision authority**: [AUTHORITY_AND_DURABLE_APPROVAL_OR_PENDING]

## 背景与约束

说明当前系统如何工作、为什么需要做这个长期决定，以及决定的范围。写清决策驱动因素、
必须遵守的约束和证明问题真实存在的证据。可以引用 Spec、Plan 或 Issue 作为来源，
但最终 ADR 不能依赖这些临时文件才能理解。

[PROBLEM_CURRENT_STATE_DECISION_DRIVERS_AND_BINDING_CONSTRAINTS]

## 备选方案

列出真实考虑过的主要方案，包括继续保持现状的方案。对每个方案说明可行性、成本、
风险和决定性取舍；没有实际考虑过的方案不要为了凑数量而补写。如果使用了成熟的
开源项目或外部设计参考，写明项目、版本或 Revision、阅读过的实现路径，以及采纳、
调整或放弃的原因。

[OPTIONS_AND_TRADE_OFFS]

## 决定与理由

先明确写出选择的方案，再说明它如何满足决定驱动因素。说明这条决定长期约束的代码
边界：

- 哪个模块、服务、接口或层拥有这项职责；
- 哪些调用关系和依赖方向允许，哪些方向禁止；
- 哪些数据、授权、错误、兼容性或生命周期不变量必须保持；
- 哪些实现细节可以在不重新决策的情况下替换。

写清适用范围和责任人，不要把无关实现细节塞进 ADR。

[CHOICE_RATIONALE_SCOPE_AND_OWNERSHIP]

### 代码设计边界与依赖

[CODE_BOUNDARY_OWNERSHIP_DEPENDENCY_DIRECTION_AND_INVARIANTS]

## 后果与演进

分别写出选择带来的收益、成本和项目主动接受的风险。只有确实相关时才说明兼容性、
迁移、回滚、性能或运维影响。每个重要风险都要连接到具体触发条件、可观察影响和
缓解责任，不要写泛泛的风险清单。

[IMPACT_RISKS_LONG_TERM_COST_COMPATIBILITY_MIGRATION_AND_RECOVERY]

### 维护风险与失败模式

| 触发条件或变化的假设 | 失败或设计漂移风险 | 缓解措施 / 负责人 | 何时重新评估 |
| --- | --- | --- | --- |
| [具体触发条件] | [可观察影响] | [防护、测试、负责人或恢复动作] | [重新比较方案的条件] |

## 可执行约束与验证

对每条绑定约束写清受影响的代码或契约表面、实际测试/检查或 Review 条件，以及负责人。
至少在适用时包含一项代码边界或依赖方向检查，以及一项关键用户行为或失败行为检查。
链接稳定来源；区分计划中的检查和已经观察到的结果，不要把一次性日志复制进 ADR。

[EFFECTIVE_CONSTRAINTS_AFFECTED_PATHS_CHECKS_AND_REVIEW_OWNER]

### 设计漂移检测

说明未来维护者如何发现实现已经偏离这条决定：可以是回归测试、契约/集成测试、
静态架构检查、Review 条件或明确的人工检查。链接稳定的代码路径、测试路径或命令，
不要只链接一次性日志和临时工作区。

[DRIFT_DETECTION_AND_MAINTENANCE_ENTRYPOINT]

## 关系与重新评估

关联仍然生效的依赖 ADR，以及被替代的 ADR ID。链接维护者在修改该边界前应该阅读的
稳定代码、接口、测试或架构地图入口。写明哪些依赖、负载、安全、兼容性或产品假设变化
会触发重新评估。已接受的 ADR 不得静默改写历史。

[DEPENDS_ON_SUPERSEDES_OR_NONE_AND_REVIEW_TRIGGERS]
