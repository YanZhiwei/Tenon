# Tenon 架构决策

这里保存长期有效的架构决策记录（ADR）。本文件拥有 ADR 目录的编号、状态、索引、
批准与替代规则；文档整体规则由 `docs/README.md` 拥有。

## 当前索引

当前没有 ADR。既有架构设计与取舍记录在 `docs/architecture.md`；需要固化为长期决定
时，按下列规则新增记录并登记索引。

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
  相关架构和开发文档，不留悬空引用。
- `docs/decisions/` 是 Decision 扩展的 ADR 根；若更改目录，同时更新本索引、Delivery、
  Decision 和适用的 Quality/Docs Sync 配置，不保留两套路径契约。
- 状态值、大小写和识别格式以 `.specify/extensions/decision/decision-config.yml` 的
  `accepted_statuses`（`accepted`）和 `proposed_statuses`（`proposed`）为准，正文使用
  一致的小写格式。
- 交付与审批流程见 `docs/development/quality-gates.md` 与已安装 Delivery 契约；本文件
  不复制任务队列、运行状态或单次交付流水账。
