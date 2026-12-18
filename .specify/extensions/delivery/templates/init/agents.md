<!--
初始化模板：由 speckit.delivery.init 在审核提案中实例化。写入目标项目前删除本注释，
将全部 [占位符] 替换为已核实的项目事实；缺失事实写为 UNRESOLVED 或删除不适用内容，
不要把模板中的目录、命令或规则当成项目已存在的事实。
-->

# [PROJECT_NAME] 项目协作与工程规则

本文件是 Agent 在 [PROJECT_NAME] 仓库的工作入口。`.specify/memory/constitution.md`
定义所有贡献者和交付路线共同遵守的工程原则；`docs/README.md` 拥有文档布局、入口和
维护规则；`docs/decisions/README.md` 拥有长期架构决策（ADR）规则。
Agent 按本文件确认范围、查找约束、选择验证并交付结果；Spec Kit 的 Spec、Plan、
Tasks 和 Analyze 遵守宪法和适用的项目规则。

## 0. 当前阶段与治理分层

按以下顺序读取适用规则；路径以项目实际文件为准：

1. `.specify/memory/constitution.md`：跨功能工程原则、MUST 约束与例外治理。
2. `[PROJECT_ARCHITECTURE_DOCS]`：当前实现地图、边界与设计取舍。
3. `[PROJECT_QUALITY_DOC]`：实际质量入口、前提、CI 覆盖与已知限制。
4. `[PROJECT_TESTING_POLICY]` 与 `[PROJECT_HARNESS_DOC]`：测试策略、宿主入口和能力限制。
5. `[LANGUAGE_STYLE_DOCS]`：本项目实际使用语言的语义约定。
6. `docs/README.md` 与 `docs/decisions/README.md`：文档与 ADR 规则。

本文件不重复定义上述规则，不保存项目数量、依赖清单或机械阈值。实现事实从对应
manifest、源码和地图核对；任务状态从实际任务与验证记录核对。
Spec Kit 与 Delivery 的安装、入口及能力限制见 `[SPEC_KIT_AND_DELIVERY_DOCS]`。

**先确认范围和授权。** 规则冲突时，按 [PROJECT_PRECEDENCE_ORDER，例如：系统或平台
规则、用户当前明确要求、Constitution、适用的更深层项目规则、本文件、README 和代码
既有约定] 处理。记录冲突和影响，选择可验证的最小改动。宪法 MUST 的例外按
`.specify/memory/constitution.md` 的 Governance 条款取得明确批准并记录。

涉及模型 Provider、身份服务、对象存储、私有 Registry 或其他外部服务时，先确认所需
权限、出站数据、配额或成本和失败后的状态。
外部写入、提交、推送、创建或合并 PR、发布、删除和不可逆迁移必须在用户明确授权范围
内执行；已有授权不重复请求。
安装工具、生成交接材料、CI 通过或文档模板存在不会扩大授权。数据与凭据约束遵守
Constitution 和适用的安全规则，不在本文件另建一套定义。

### 0.1 选择交付路线

| 路线 | 起步动作 |
| --- | --- |
| Lightweight | 文档、规则或行为保持的窄改动：锁定路径和可观察结果。 |
| Bugfix | 有界缺陷：先复现，再修复和回归。 |
| Feature | 新增行为、跨模块或公共/持久/安全/架构契约变更：先完成 Spec、Plan、Tasks 和相应确认。 |

范围不明时先调查，有证据再调整路线。文档变更若实质改变架构、安全或产品契约，按
Feature 评估。
首次治理建立使用实际安装宿主的 `speckit.delivery.init`，已有治理校准使用
`speckit.delivery.sync`，就绪检查使用只读的 `speckit.delivery.doctor`。这些项目维护
操作不创建业务 Feature 或 Delivery Run；改变产品或长期约束时按实际风险选择路线。
具体阶段、审批与收口执行已安装 SD 协议，不在此复制完整工作流。

### 0.2 规划、执行与证据

- 使用 Core 实际绑定的 Feature 目录，`tasks.md` 是唯一执行队列；按已安装 SD
  协议核对依赖、前置条件、审批与收口，不另建队列。
- 并行 Agent 工作仅在用户或适用规则明确要求时使用；先解决路径重叠和共享契约。
- 工件策略、长期记录与例外按 Constitution 和项目配置执行；文档与 ADR 按各自
  索引维护。证据写入 `[PROJECT_EVIDENCE_OWNER]`，不创建第二份权威记录。
- 按质量文档记录真实执行和未覆盖范围；范围、HEAD 或相关输入变化后刷新受影响证据。

## 1. 确认项目与架构归属

先阅读 `README.md` 和适用的入口 README，再从 `[PROJECT_ARCHITECTURE_DOCS]` 找到
受影响模块的拥有者。实现前核对实际 manifest、公开导出、调用入口和依赖方向。
产品范围、数据与外部依赖由架构文档和 ADR 拥有；本文件只提供检索入口。

## 2. 修改前锁定基准

1. 记录 `git status --short --branch` 和 `git rev-parse HEAD`，识别并保留已有改动。
2. 明确受影响的模块、接口、数据、事件、配置、权限、文档和外部依赖；列出计划修改的
   路径及验证方式。
3. 行为或契约变化前固定返回值、异常、授权、状态迁移、序列化、事件顺序或 UI 可观察
   结果。基线跑不通时记录具体阻塞和替代证据。
4. 文档以实际文件、链接和声明的一致性为准；不要创建空目录、假命令或占位质量配置来
   表现初始化完成。

### 源码检索

仓库根存在 `.codegraph/` 时，理解或定位源码先使用项目约定的 CodeGraph 入口，再按需
文本检索或读取源码。没有该目录时直接检索源码，不自行初始化索引。索引只提供源码和
关系证据，不能替代测试、类型检查、构建或安全验证。

## 3. 设计与实施

按 Constitution 的工程原则、适用架构约束和 `[LANGUAGE_STYLE_DOCS]` 实施。修改前
明确职责、契约、影响路径和验证边界；需要长期取舍时引用或提出 ADR。细则留在其
权威文档，不在本文件重述 DRY、类型、资源生命周期或并发规则。

## 4. 代码、数据与文档审查

### 4.1 代码与类型

阅读 `[LANGUAGE_STYLE_DOCS]`，按 `[PROJECT_QUALITY_DOC]` 选择机械检查和独立标准
审查。类型、测试与替身原则由 Constitution 拥有；阈值与排除范围由原生配置和
Quality Profile 拥有，不能以本文件中的摘要替代。

### 4.2 数据、授权与外部服务

从 Constitution、适用架构文档与 ADR 找到数据、安全、授权及外部服务约束。审查时
说明影响边界与未覆盖环境；发现缺失或冲突时返回拥有者处理，不在入口文件新增另一套
安全规则。

### 4.3 文档与长期决策

文档布局、入口、语言配对与维护规则见 `docs/README.md`；ADR 编号、状态、批准、
索引与替代规则见 `docs/decisions/README.md`。修改拥有该事实的来源，并同步受影响
引用；普通文档维护使用 Docs Sync，治理或 Harness 漂移才使用项目 Sync。

## 5. 验证与交付

从 `[PROJECT_QUALITY_DOC]` 选择与变更匹配的实际入口，在其要求的工作目录执行。
机械检查、标准审查、本机结果与远端 CI 分别记录；未执行和 blocked 不写成通过。
交付前核对共享宿主入口、治理引用与实际差异，避免将命令目录当作本机缓存忽略。

交付时说明变更路径、结果、设计取舍、兼容或迁移影响、检查命令与工作目录、退出码、
未覆盖内容和剩余阻塞。最后运行 `git diff --check` 和 `git status --short --branch`
核对实际范围。提交、推送、PR 与发布按已有明确授权执行。
