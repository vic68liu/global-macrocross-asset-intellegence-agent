# 文档导航（Docs Index）

> 项目：Global Macro Cross-Asset Intelligence Agent — A股/ETF 宏观趋势研判系统。
> 本页是文档与治理入口，建议从这里开始阅读。

## 按角色阅读

| 你是 | 先读 |
|---|---|
| **管理者** | `progress.md` → `milestones.md` → `phase-gate.md` → `test-plan.md` |
| **架构/技术负责人** | `requirements.md` → `adr/0001-stack.md` → `implementation-plan.md` → `traceability.md` |
| **实现 Agent** | 对应 `backlog/E<n>-*.md` → `docs/test-plan.md`（该 Story 的 T-E*）→ `schema/`、`openapi/`（契约） |
| **QA** | `test-plan.md` → `phase-gate.md` → `traceability.md` |

## 文档清单

### 规划与需求
- `requirements.md` — 目标、范围、关键决策、Epic 索引、DoD、变更管理（**单一事实源**）
- `implementation-plan.md` — P0–P7 分阶段实现计划
- `structure.md` — 仓库结构与代码分层（Python/前端/Java/SQL/agent/产物分离）
- `milestones.md` — 里程碑、并行排期、依赖图、阶段门

### 质量与验证
- `test-plan.md` — 测试策略、金字塔、全部测试案例（T-E*）、CI 闸门
- `phase-gate.md` — P0–P7 阶段验收清单（无证据不算完成）
- `traceability.md` — 需求 ↔ AC ↔ 测试 ↔ PR 矩阵

### 进度管理
- `progress.md` — 进度看板、关键指标、红旗、管理者六件套
- （周期汇报）`templates.md` → 周报模板

### 代码治理（生成后代码如何管理）
- `code-management.md` — 分支/所有权/提交/门禁/契约迁移/可复现/安全/追溯总纲
- 根目录 `CONTRIBUTING.md` — 日常贡献细则
- 根目录 `.github/CODEOWNERS` `pull_request_template.md` — 所有权与 PR 模板
- 根目录 `.gitignore` — 密钥与产物不入库

### 需求拆分
- `backlog/E0-scaffold.md` … `backlog/E7-qa-devops.md` — 各 Epic 的 Story
- `adr/0001-stack.md` — 架构决策记录（Python 内核 + Java 管理端）
- `adr/0002-data-model-timescale.md` — 双时间戳 + TimescaleDB（防前视、时序存储）

### 模板
- `templates.md` — Epic / Story / ADR / 周报模板

### 开发期 Agent（`.opencode/agent/`）
- `orchestrator.md`（primary，主控）
- `pm.md` · `architect.md` · `data.md` · `quant.md` · `backend.md` · `frontend.md` · `qa-devops.md`

## 里程碑速览

| 里程碑 | 阶段 | 出口 |
|---|---|---|
| M0 | P0 | compose 起库 + 三端健康 + 契约冻结 |
| M1 | P1–P3 | 数据→因子→信号→回测（最小研判闭环） |
| M2 | P4 | 新闻情绪并入评分 |
| M3 | P5–P6 | Web 后台 + 调度 + 飞书 + 研报 |
| M4 | P7 | E2E 验收、可部署；后续多市场/组合 |

## 如何使用 Agent 团队

1. 以 **Orchestrator** 为主控：读 backlog → 派发 subagent → 交 QA 验收 → 合并。
2. **契约优先**：Architect 先冻结 `schema/` + `openapi/`，再并行 Data/Backend/Frontend。
3. 每个 Story 的 AC 必须有对应 T-E* 测试；阶段结束对照 `phase-gate.md` 打勾。
4. 详细规则见各 `.opencode/agent/*.md` 的正文。

## 当前状态

规划与治理脚手架已完成；**尚未生成实现代码**。下一步：进入 **P0**（见 `implementation-plan.md`）。