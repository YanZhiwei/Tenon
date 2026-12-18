# Tenon 测试策略

本文件拥有 Tenon 的测试分层、发现与选择、夹具隔离和回归验收策略。工程原则与测试
替身约束见 `.specify/memory/constitution.md`；C# 测试写法见
`docs/development/csharp-conventions.md`；runner、机械阈值、质量命令与 CI 覆盖由
`docs/development/quality-gates.md` 拥有。本文件不复制第二套原则或命令清单。

## 1. 当前测试边界

| 层级 | 实际目录与 runner 配置 | 验证契约 | 未覆盖或限制 |
| --- | --- | --- | --- |
| 单元 | `test/Tenon.Caching.InMemoryTests`、`test/Tenon.Caching.Interceptor.CastleTests`、`test/Tenon.Infra.ConsulTests`，均为 `net9.0` xUnit 2.9.2 项目（`Microsoft.NET.Test.Sdk` 17.11.1、`xunit.runner.visualstudio` 2.8.2），纳入 `src/Tenon.sln` | 内存缓存注册与行为；Castle 接口代理 Cache Aside、失效与异常；Consul 扩展方法、Options 绑定与 null 校验 | 当前仅覆盖这三个项目；不依赖真实 Redis、MySQL 或 Consul 服务；未纳入解决方案的本地测试构建目录不是受跟踪基线 |
| 集成 | 尚未建立受跟踪测试工程 | 真实持久化、协议、外部服务或进程边界 | Redis/MySQL/Consul/RabbitMQ 等外部服务集成测试缺失；`samples/` 的示例依赖不能替代项目集成测试 |
| 端到端 / 安装 smoke | 尚未建立 | 主要用户流程、NuGet 安装/升级或宿主入口行为 | 当前没有独立 CLI、桌面或可隔离驱动的产品用户入口；NuGet 发布为手动工作流，未作为本机验证执行 |

只列实际存在或已批准的测试；计划能力与已实现测试分开。当前受跟踪的 3 个测试项目
共 39 个测试（6 + 28 + 5），本机命令与最新实测结果记录在
`docs/development/quality-gates.md`。不存在的目录不创建空页，未覆盖边界不写成通过。

## 2. 选择与验收

- 变更前识别受影响的可观察行为、边界和失败方式；缺陷回归测试必须能够区分修复前后
  结果，不能只断言新增防御分支存在或依赖内部实现细节。
- 当前测试选择是解决方案级 runner：`dotnet test src/Tenon.sln --nologo -v minimal
  -p:RestoreSources=https://api.nuget.org/v3/index.json`。项目尚未配置按改动文件缩小
  测试集合的脚本；`quality_profile.py plan` 对 `src/**`、`samples/**`、`test/**`
  的变更选择 dotnet Profile，并要求执行其中的 build、格式、样式、analyzer 与 test
  检查。`docs/**`、`*.md`、`.github/**`、`.specify/**`、`.opencode/**` 属于排除
  范围，不伪称为产品测试通过。
- Feature 的需求与测试映射遵守 Spec、Plan、Tasks、Analyze 和 Delivery 的
  `requirement_test_gate`（`mode: required`，前缀 `FR/NFR/AC/SC/US`，
  `allow_not_applicable: true`）；本文件不建立第二套任务队列。重要需求、适用错误
  路径与边界必须有实际断言，只有进程未崩溃或退出码为零不构成业务契约证明。
- 必需检查和实际执行入口以 `docs/development/quality-gates.md` 为准；报告真实测试
  数、失败与跳过原因。文档-only 或无关范围可以说明理由后不运行产品测试；不得以空
  选择、全部跳过或零测试冒充通过。
- 公共 API、包兼容、schema、生成物、安装或恢复行为按项目已有工具和外部引用核对：
  当前 `src/common.props` 启用 `EnablePackageValidation`，但没有单独的 API 基线快照、
  安装 smoke 或外部服务集成测试；需要新增自动化覆盖时按变更流程单独批准，不把建议
  写成已存在的能力。

## 3. 夹具与外部环境

- `Tenon.Caching.InMemoryTests` 使用默认 `MemoryCache` 的测试共享
  `MemoryCache.Default`，因此通过 `test/Tenon.Caching.InMemoryTests/TestAssemblyInfo.cs`
  显式关闭该程序集并行执行；其他测试新增共享状态时同样必须说明并控制隔离方式。
- `Tenon.Caching.Interceptor.CastleTests` 使用 `ServiceCollection` 与
  `BuildServiceProvider` 组装真实依赖注入，结合内存缓存、真实 Castle 接口代理与
  真实日志工厂；Moq 仅用于外部或测试替身边界，不替换被测内部协作者。
- `Tenon.Infra.ConsulTests` 只使用内存配置与依赖注入验证扩展方法、Options 绑定和
  null 校验；测试不连接真实 Consul，也不访问外部网络。
- 默认测试不得使用生产数据、个人凭据、真实连接串或执行远端写入。新增真实服务集成
  测试前必须声明隔离的环境、授权、超时、清理和失败记录方式；当前 CI 不启动外部
  服务，不能把本地样例或环境可达当作集成测试通过。
- 当前未配置测试重试或 flaky 隔离策略；失败必须保留原始失败、测试数量和原因，重试
  成功不得抹去原始失败。

## 4. 维护与证明

修改 runner、测试依赖、夹具、并行策略或测试选择后，同步核对
`.specify/extensions/quality/quality-config.yml`、`.github/workflows/dotnet.yml`
与本文件，并运行适用于本次改动的正例与相关反例；若故意制造规则违规，检查必须能够
实际阻断。

验证结果进入项目原生 Evidence 或交付记录，写明真实输入、环境、命令、工作目录、退出
码、执行数量和未覆盖范围；本文件不保存每次 Run 的流水账。缺失必需证据时保持
`blocked` 或 `unverified`，不得用覆盖率数字、文件数量或静态文件存在替代测试有效性
证明。
