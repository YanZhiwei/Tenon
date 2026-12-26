<!--
初始化基线：由 speckit.delivery.init 根据已核实测试目录、runner、项目配置和 CI
实例化到 docs/development/testing-policy.md。已有等价文档保留原路径；删除本注释及
不适用行，替换所有占位符。尚无测试时如实记录现状和待批准方案，不编造测试或命令。
-->

<!-- sd-governance: testing-policy@1 -->
# [PROJECT_NAME] 测试策略

本文件拥有项目测试分层、发现与选择、夹具隔离和回归验收策略。工程原则及测试替身
约束引用 `.specify/memory/constitution.md`；语言细则引用实际语言约定；runner、
机械阈值与可执行检查由原生配置拥有，命令索引与 CI 覆盖见
`docs/development/quality-gates.md`。这里不复制第二套原则或质量命令。

<!-- sd-section: test-boundaries -->
## 1. 当前测试边界

| 层级 | 实际目录与 runner 配置 | 验证契约 | 未覆盖或不适用 |
| --- | --- | --- | --- |
| 单元 | `[VERIFIED_UNIT_TEST_PATHS_AND_CONFIG]` | [纯逻辑、状态、不变量或局部公开接口] | [当前缺口与原因] |
| 集成 | `[VERIFIED_INTEGRATION_TEST_PATHS_AND_CONFIG]` | [持久化、协议、进程或真实适配边界] | [服务与环境限制] |
| 端到端 / 安装 smoke | `[VERIFIED_E2E_OR_SMOKE_PATHS_AND_CONFIG]` | [主要用户流程、安装入口或升级行为] | [支持平台及未执行范围] |

只列实际存在或经批准计划的测试，计划与已实现分开。尚无代码或测试时记录
“未建立测试基线”、适用范围与下一步拥有者；不存在的目录不创建空页。
发现测试的规则必须从 runner 配置和实际收集结果核对，不能仅从文件名推断。

<!-- sd-section: selection-and-acceptance -->
## 2. 选择与验收

- 变更前识别受影响的可观察行为、边界和失败方式；缺陷回归用能够区分修复前后结果
  的测试，不能仅验证新增 guard 存在或实现细节。
- 受影响测试选择依据：[VERIFIED_TEST_SELECTION_AND_DEPENDENCIES]。选择无法可靠缩小
  时使用保守的相关测试范围；不得以空选择、全跳过或成功退出码代替执行证据。
- Feature 的需求与测试映射遵守现有 Spec/Plan/Review 契约，不在此另建任务队列。
  重要需求、适用错误路径与边界应有实际断言；只检查程序没有崩溃不证明业务契约。
- 必需检查及实际入口见质量文档。测试执行数、失败/跳过原因与原始报告必须可核实；
  文档-only 或其他不适用范围需要明确理由，不强迫运行无关产品测试。
- 架构、公共 API/schema、安装与恢复测试按项目实际能力启用：
  [VERIFIED_SPECIALIZED_TESTS_OR_RECORDED_GAPS]。声明规则不等于有自动化覆盖。

<!-- sd-section: fixtures-and-environment -->
## 3. 夹具与外部环境

- 夹具、时钟、临时目录、环境变量及数据库状态的隔离方式：
  [VERIFIED_FIXTURE_AND_STATE_ISOLATION]。测试结束后由真实拥有者清理资源。
- 外部网络、服务、凭据与数据策略：[VERIFIED_EXTERNAL_TEST_BOUNDARIES]。
  默认测试不能隐式使用生产数据、个人凭据或执行远端写入；真实服务测试必须有明确
  环境、授权、超时与清理方式。内部协作者和替身边界按宪法，不在此重新定义。
- 非确定性、重试与 flaky 测试处理：[VERIFIED_FLAKY_TEST_POLICY_OR_GAP]。
  重试成功不抹掉原始失败；隔离、临时豁免及退出条件按项目已有批准规则记录。

<!-- sd-section: maintenance-and-evidence -->
## 4. 维护与证明

修改 runner、依赖、夹具或测试选择后，核对质量配置、CI 与受影响契约。验证至少包含
有意义的正例和与本次风险对应的反例；若故意制造相关违规，检查应能实际阻断。
不以覆盖率数字、文件数量或静态存在作为测试有效性的证明。

验证结果进入项目原生证据拥有者，记录真实输入、环境、命令、退出码、执行数量和
未覆盖范围；本文件不保存每次 Run 的流水账。缺失必需证据保持 blocked/unverified。
