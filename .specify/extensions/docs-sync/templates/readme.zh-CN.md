# <project-or-package-name>

<一句话说明项目或包提供什么，以及服务于谁。>

<已采用双语策略时，使用真实 README 文件名添加双向语言导航。>

<!-- 统一中文模板。按 readme-contract.md 及项目/包 Profile 适配；从真实事实替换
全部占位符，删除模板注释，保留已有等价章节，并链接实际文档。 -->

## 目录

- [项目介绍](#项目介绍)
- [背景与问题](#背景与问题)
- [快速开始](#快速开始)
- [使用指南](#使用指南)
- [兼容性与限制](#兼容性与限制)
- [开发指南](#开发指南)
- [参与贡献](#参与贡献)
- [文档地图](#文档地图)
- [发布与版本](#发布与版本)
- [许可证](#许可证)

## 项目介绍

<用两三句话说明项目/包是什么、面向哪些读者、采用什么核心方法。保留有用解释，
不能只放一句“详见文档”或堆叠技术名词。>

### 可选：整体架构图

以下仅是模板骨架，不是项目已实现架构。用核实过的节点和关系替换全部占位符，
补充有来源的图注；没有必要时删除此块。

```mermaid
flowchart LR
    consumer["CONSUMER_PLACEHOLDER"] -->|PUBLIC_ENTRY_PLACEHOLDER| owner["OWNER_PLACEHOLDER"]
    owner -->|VERIFIED_DEPENDENCY_PLACEHOLDER| boundary["BOUNDARY_PLACEHOLDER"]
```

## 背景与问题

<说明当前使用场景和具体问题，以及此方案为何适合。不要编造创立故事、指标、
用户数量或优于其他方案的结论。>

| 使用者的问题 | 提供的能力与方法 | 边界或非目标 |
| --- | --- | --- |
| <已核实的问题> | <已实现能力和解决方式> | <明确限制或其他模块负责的内容> |

## 快速开始

前提：<真实运行时、平台或服务要求；详细环境准备链接到其拥有文档。>

### 安装或准备

```text
<verified-install-or-setup-command>
```

### 最小可用示例

```text
<verified-minimal-usage>
```

预期结果：<可以观察的实际行为，不编造已运行的输出。>

### 可选：最短使用流程图

以下仅是模板骨架。展示实际输入、入口和可观察结果，不替代上面的可用示例；
不能带来更多信息时删除此块。

```mermaid
flowchart LR
    input["INPUT_PLACEHOLDER"] --> entry["ENTRY_PLACEHOLDER"]
    entry --> result["OBSERVABLE_RESULT_PLACEHOLDER"]
```

## 使用指南

### 常见场景

| 场景 | 入口或示例 | 深入阅读 |
| --- | --- | --- |
| <真实使用或应用集成任务> | <实际 API/CLI/UI 入口> | <已有指南或示例> |

### 可选：真实界面截图

<仅插入真实运行且已脱敏的截图，包含描述性替代文本、图注和核实过的相对资源路径。
没有界面或实际截图时删除，不用生成的示意画面冒充运行结果，也不编造图片链接。>

### 公共接口与配置

| API、命令或配置键 | 用途 | 默认值或前提 |
| --- | --- | --- |
| <保持字面的公共标识符> | <已核实行为> | <真实默认值或不适用> |

<必要时保留一个简短的补充示例，完整接口目录链接出去。
应用开发者的集成路径放在这里，贡献者构建流程放在开发指南。>

## 兼容性与限制

| 项目 | 当前契约 |
| --- | --- |
| 稳定性与版本来源 | <stable/preview/skeleton 状态及实际版本来源> |
| 支持运行时与平台 | <已核实支持范围> |
| 依赖或服务 | <实际必需和可选前提> |

<说明重要错误、约束、不支持的行为和迁移入口。
规划能力与未执行检查不能被写成已支持或已验证。>

## 开发指南

### 目录与责任边界

| 路径或模块 | 负责什么 | 不负责什么 |
| --- | --- | --- |
| <实际源码/测试/包路径> | <已核实职责> | <依赖方向或契约边界> |

### 可选：开发者交互图

以下仅是模板骨架。参与者和消息必须来自真实调用证据，并补充所回答的问题和来源；
不需要时删除，不编造适配器或调用顺序。

```mermaid
sequenceDiagram
    participant caller as CALLER_PLACEHOLDER
    participant owner as OWNER_PLACEHOLDER
    participant adapter as ADAPTER_PLACEHOLDER
    caller->>owner: REQUEST_PLACEHOLDER
    owner->>adapter: VERIFIED_CALL_PLACEHOLDER
    adapter-->>owner: RESULT_PLACEHOLDER
    owner-->>caller: RESPONSE_PLACEHOLDER
```

### 本地开发与验证

工作目录：<实际仓库、workspace 或包目录。>

```text
<verified-developer-setup-command>
<verified-build-command-if-applicable>
<verified-test-command-if-applicable>
<verified-non-fixing-quality-command-if-applicable>
```

<说明真实开发工具、有效验证范围与环境限制；引用架构、测试、质量拥有文档，不复制
规则。删除不适用的命令，不编造独立包的构建、测试或发布流程。>

## 参与贡献

<说明实际维护归属、Issue/变更/评审入口，并链接已有贡献和安全策略。
不能假定团队、CLA、PR 流程或漏洞报告地址。>

## 文档地图

| 文档 | 回答哪个读者问题 |
| --- | --- |
| <已有使用指南> | <怎样使用已支持能力> |
| <已有架构或包地图> | <职责和依赖在哪里> |
| <已有质量/测试/Harness 指南> | <怎样安全开发和验证> |

<!-- 使用真实链接，保持文档职责并登记新页面；删除不存在的条目，不依赖被忽略的
Feature/Run 文件。 -->

## 发布与版本

<当前版本管理、发布契约，以及 CHANGELOG、兼容或迁移文档入口。
详细发布步骤链接出去，不在此追加版本流水账。>

## 许可证

<真实许可证名称及适用的许可证来源链接。>
