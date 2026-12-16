<!--
初始化模板：由 speckit.delivery.init 按已核实项目事实实例化到 ADR 索引
（默认 docs/decisions/README.md）。写入前删除本注释，替换全部 [占位符]；没有 ADR
时明确写“当前没有 ADR”，不要保留示例链接或编号。
-->

# [PROJECT_NAME] 架构决策

这里保存长期有效的架构决策记录（ADR）。本文件拥有 ADR 目录的编号、状态、索引、
批准与替代规则；文档整体规则由 `docs/README.md` 拥有。

## 当前索引

<!-- 初始化：每条 ADR 列出标题链接、编号、状态、日期以及批准人或依据；没有 ADR 时写“当前没有 ADR”。 -->

- `[NNNN-<slug>.md]` — [ADR 标题]：状态 [Proposed | Accepted | Superseded | Deprecated]，日期 [YYYY-MM-DD]，批准人或依据 [OWNER_OR_AUTHORITY]。

## 记录规则

- 使用稳定编号和描述性文件名（例如 `0001-<slug>.md`）；不重用编号，不改写已接受
  决定的历史。
- 每条 ADR 独立记录背景与约束、候选方案与取舍、决定与理由、影响或迁移、验证方式、
  状态及关联决定。最终记录不得依赖被忽略的 `specs/`、本机 Feature 指针、任务 ID、
  Review 轮次或会话记录。
- 新提案状态为 `Proposed`。只有获得授权维护者的明确批准，并记录批准人、日期和
  证据后，才改为 `Accepted`；合并 PR、CI 通过或实现完成本身不构成架构采纳。
- 替代已有决定时创建新 ADR 并记录 `Supersedes`/`Superseded by` 关系，同时更新
  旧记录的状态和本索引；保留旧记录及历史链接，不重用编号。
- 新增、接受、替代、废弃或重命名 ADR 时，在同一改动中更新索引、状态、链接以及
  相关架构和开发文档，不留下悬空引用。
- `docs/decisions/` 是 Decision 扩展的默认 ADR 根。项目采用其他目录时，同时更新
  本索引、Delivery、Decision 和适用的 Quality/Docs Sync 配置，不保留两套路径契约。
- 状态值、大小写和识别格式以项目 `decision-config.yml` 的 `accepted_statuses` 和
  `proposed_statuses` 为准，并在记录正文使用一致格式。
- 具体交付与审批流程见 `docs/development/` 中的 Spec Kit Delivery 或质量门说明；
  本文件不复制任务队列、运行状态或单次交付流水账。
