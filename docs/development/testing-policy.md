<!-- sd-governance: testing-policy@1 -->
# Tenon 测试策略

本文件拥有项目测试分层、发现与选择、夹具隔离和回归验收策略。工程原则及测试替身
约束引用 `.specify/memory/constitution.md`；语言细则引用实际语言约定；runner、
机械阈值与可执行检查由原生配置拥有，命令索引与 CI 覆盖见
`docs/development/quality-gates.md`。这里不复制第二套原则或质量命令。

<!-- sd-section: test-boundaries -->
## 1. 当前测试边界

| 层级 | 实际目录与 runner 配置 | 验证契约 | 未覆盖或不适用 |
| --- | --- | --- | --- |
| 单元 | `test/Tenon.Caching.InMemoryTests、test/Tenon.Caching.Interceptor.CastleTests、test/Tenon.Infra.ConsulTests；均目标 net9.0，xUnit 2.9.2、Microsoft.NET.Test.Sdk 17.11.1、xunit.runner.visualstudio 2.8.2` | 内存缓存 DI 注册与 Set/Get/Remove/RemoveAll；Castle 接口代理 Cache Aside、异常与失效失败队列；Consul 扩展方法、Options 绑定与 null 校验 | 仅覆盖 3 个测试项目共 39 个测试；未覆盖 Redis/MySQL/Consul 真实实现、其他能力包或 Web/Windows 示例 |
| 集成 | `尚未建立受跟踪的集成测试项目；当前 test/ 下三个项目均不需要真实外部服务` | 尚未建立自动化覆盖 | Redis、MySQL、Consul、RabbitMQ 等真实服务边界缺少受跟踪测试；CI 不启动外部服务 |
| 端到端 / 安装 smoke | `尚未建立端到端或安装 smoke 测试` | 未建立；NuGet 发布为手动工作流，当前包验证仅依赖 dotnet build/test 与人工检查 | CI 在 ubuntu-latest 验证 net9.0 解决方案；Windows 目标项目未在 CI 中实跑，samples 未纳入自动验收 |

只列实际存在或经批准计划的测试，计划与已实现分开。尚无代码或测试时记录
“未建立测试基线”、适用范围与下一步拥有者；不存在的目录不创建空页。
发现测试的规则必须从 runner 配置和实际收集结果核对，不能仅从文件名推断。

<!-- sd-section: selection-and-acceptance -->
## 2. 选择与验收

- 变更前识别受影响的可观察行为、边界和失败方式；缺陷回归用能够区分修复前后结果
  的测试，不能仅验证新增 guard 存在或实现细节。
- 受影响测试选择依据：当前未配置按变更文件缩小测试集合的脚本；全量入口为 `dotnet test src/Tenon.sln --nologo -v minimal -p:RestoreSources=https://api.nuget.org/v3/index.json`。Quality 的 dotnet Profile 选择 `src/**`、`samples/**`、`test/**` 变更并登记 build、format、style、analyzers、test；项目归属与依赖见各 csproj 的 ProjectReference。选择无法可靠缩小
  时使用保守的相关测试范围；不得以空选择、全跳过或成功退出码代替执行证据。
- Feature 的需求与测试映射遵守现有 Spec/Plan/Review 契约，不在此另建任务队列。
  重要需求、适用错误路径与边界应有实际断言；只检查程序没有崩溃不证明业务契约。
- 必需检查及实际入口见质量文档。测试执行数、失败/跳过原因与原始报告必须可核实；
  文档-only 或其他不适用范围需要明确理由，不强迫运行无关产品测试。
- 架构、公共 API/schema、安装与恢复测试按项目实际能力启用：
  无公共 API 兼容性快照、集成测试、安装 smoke 或架构依赖自动检查；`src/common.props` 启用 EnablePackageValidation，但没有独立 API 基线快照。新增自动化覆盖须按变更流程单独批准。声明规则不等于有自动化覆盖。

<!-- sd-section: fixtures-and-environment -->
## 3. 夹具与外部环境

- 夹具、时钟、临时目录、环境变量及数据库状态的隔离方式：
  `Tenon.Caching.InMemoryTests` 共享 `MemoryCache.Default`，通过 `test/Tenon.Caching.InMemoryTests/TestAssemblyInfo.cs` 关闭程序集并行；Castle 测试用 `ServiceCollection`/`BuildServiceProvider` 组装真实依赖注入、内存缓存、Castle 代理和日志工厂，Moq 只用于外部/替身边界；Consul 测试只用内存配置与 DI，不访问网络。测试结束后由真实拥有者清理资源。
- 外部网络、服务、凭据与数据策略：默认测试不得使用生产数据、个人凭据、真实连接串或远端写入；当前 CI 不启动 Redis/MySQL/Consul 等服务。新增真实服务测试前须说明隔离环境、授权、超时、清理与失败记录，不能把示例可启动当作集成测试通过。
  默认测试不能隐式使用生产数据、个人凭据或执行远端写入；真实服务测试必须有明确
  环境、授权、超时与清理方式。内部协作者和替身边界按宪法，不在此重新定义。
- 非确定性、重试与 flaky 测试处理：当前未配置重试或 flaky 隔离策略；失败必须保留原始失败、测试数量和原因，重试成功不得抹去原始失败。
  重试成功不抹掉原始失败；隔离、临时豁免及退出条件按项目已有批准规则记录。

<!-- sd-section: maintenance-and-evidence -->
## 4. 维护与证明

修改 runner、依赖、夹具或测试选择后，核对质量配置、CI 与受影响契约。验证至少包含
有意义的正例和与本次风险对应的反例；若故意制造相关违规，检查应能实际阻断。
不以覆盖率数字、文件数量或静态存在作为测试有效性的证明。

验证结果进入项目原生证据拥有者，记录真实输入、环境、命令、退出码、执行数量和
未覆盖范围；本文件不保存每次 Run 的流水账。缺失必需证据保持 blocked/unverified。
