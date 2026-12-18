# Tenon Agent 工作入口

本文件只定义 Agent 的操作流程与授权边界；工程原则、架构事实、质量命令和语言约定
由各自文档单一拥有，不在本文件重复定义：

| 需要了解 | 权威文档 |
| --- | --- |
| 工程原则、治理与修订 | `.specify/memory/constitution.md` |
| 架构定位、分层与设计取舍 | `docs/architecture.md` |
| 当前仓库地图、模块职责、边界与缺口 | `docs/architecture/repository-map.md` |
| 文档布局、README 规则与索引 | `docs/README.md` |
| 实际质量命令、工具配置、CI 与限制 | `docs/development/quality-gates.md` |
| 测试分层、发现/选择、夹具隔离与回归策略 | `docs/development/testing-policy.md` |
| 编码宿主入口、共享文件、安装恢复与验证能力 | `docs/development/harness.md` |
| C# 语义约定与 Tenon 编码模式 | `docs/development/csharp-conventions.md` |
| 长期架构决策（ADR）规则与索引 | `docs/decisions/README.md` |

## 1. 规则优先级与授权

规则冲突时按以下优先级处理：系统或平台规则 → 用户当前明确要求 → Constitution →
本项目规则文档与配置 → 代码既有约定。记录冲突与影响，选择可验证的最小改动；
Constitution MUST 的例外按其中 Governance 条款取得明确批准。

以下操作只在用户明确授权范围内执行，已有授权不重复请求：外部写入、提交、推送、
创建或合并 PR、发布、删除、不可逆迁移。安装工具、CI 通过或文档模板存在不扩大
授权。密钥、令牌、连接串、真实用户数据和敏感信息不得进入源码、测试夹具、日志、
文档或交付证据。

## 2. 开始修改前

1. 记录 `git status --short --branch` 与 `git rev-parse HEAD`，保留已有改动。
2. 明确受影响模块、公共契约、配置、文档和验证方式；行为变化前固定可观察结果。
3. 按改动对象先读其拥有文档：代码读 `docs/development/csharp-conventions.md`；文档读
   `docs/README.md`；新能力先看 `docs/architecture.md` 第 8 节；架构/依赖事实看
   `docs/architecture/repository-map.md`；长期决策按 `docs/decisions/README.md`。
4. 事实以实现和 manifest 为准（`src/*.props`、`src/Tenon.sln`、`*.csproj`、实际
   测试输出），不把文档、模板或计划当作已实现。不创建空目录、假命令或占位配置来
   表现完成。
5. 源码检索使用文本/IDE 工具；仓库根当前没有 `.codegraph/`，不自行初始化索引。

## 3. 选择交付路线

| 路线 | 适用 | 必需检查 |
| --- | --- | --- |
| Lightweight | 文档、规则或行为保持的窄改动 | 实际 diff、文档规则与针对性检查 |
| Bugfix | 有界且可复现的缺陷 | 先取得失败证据，再做修复、回归与评审 |
| Feature | 新行为、跨模块、公共 API、持久化、安全或架构变化 | Spec、Plan、Tasks、对应确认与独立审查 |

范围不明时先调查再选路线；文档变更若实质改变架构、安全或公共契约，按 Feature
评估。OpenCode 入口为 `/sd`（完整 `/speckit.delivery.route`），已安装组件与配置在
`.specify/extensions/delivery/`。

Feature 的 `tasks.md` 是唯一执行队列，不手改或重排队列；`specs/` 与运行态按
`ephemeral` 策略本地保留并忽略。证据与审查由已安装 Delivery 原生协议（Quality、
Standards、Reviewer、Ralph、Simplify、Evidence、Handoff）拥有，不建立第二套队列。
证据绑定当前 HEAD、范围、命令、工作目录、退出码和结果；HEAD 或范围变化后重新确认。
计划、已实现、本机验证、远端 CI、未执行和 blocked 必须明确区分。

## 4. 实施与文档约束

- 遵循 `docs/development/csharp-conventions.md` 与 `.editorconfig`；修改公共 API、
  配置、依赖、命令或架构边界时同步更新其拥有文档，长期决定写 ADR。
- 新能力按 `docs/architecture.md` 第 8 节执行；依赖取舍、兼容性与迁移须核对现有
  消费者与示例。
- 文档改动遵守 `docs/README.md`，不重复定义其他文档已拥有的规则；`README.md` 与
  `README.en.md` 保持双语对齐并互链。

## 5. 验证与交付

- 从仓库根执行 `docs/development/quality-gates.md` 中适用于本次改动的命令入口。
- 机械检查与语义审查分别记录；未执行、工具缺失或 blocked 的结果不得写成通过。
- Feature 和较高风险 Bugfix 安排独立审查；需要额外 Agent 时遵守当前会话授权。
- 交付时说明变更路径、结果、设计取舍、兼容/迁移影响、实际命令与退出码、未覆盖内容
  和剩余阻塞；最后核对 `git diff --check` 与 `git status --short --branch`。
