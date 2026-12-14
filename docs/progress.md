# 进度看板（管理者视角）

> 由 Orchestrator 维护；数据来自 `docs/backlog/` 状态字段与 `job_runs`、CI 报告。
> 更新节奏：每日看 CI 与任务失败率；每周评审；每阶段门验收。

## 1. 总览（当前快照）

| Epic | 阶段 | Done / 总 Story | 状态 | 主责 |
|---|---|---|---|---|
| E0 脚手架与基建 | P0 | 5 / 7 | 🟠 阻塞 | Architect/DevOps/PM |
| E1 数据层 | P1 | 0 / 10 | ⬜ 未开始 | Data |
| E2 因子与 Regime | P2 | 0 / 11 | ⬜ 未开始 | Quant |
| E3 信号与回测 | P3 | 0 / 7 | ⬜ 未开始 | Quant |
| E4 新闻 LLM | P4 | 0 / 10 | ⬜ 未开始 | Data/Quant |
| E5 Java 后端 + Web | P5 | 0 / 7 | ⬜ 未开始 | Backend/Frontend |
| E6 调度 + 飞书 + 研报 | P6 | 0 / 6 | ⬜ 未开始 | Backend |
| E7 测试/部署/验收 | P7 | 0 / 7 | ⬜ 未开始 | QA/DevOps |

状态图例：⬜ 未开始 · 🟡 进行中 · 🟠 阻塞 · ✅ 完成

## 2. 关键指标

| 指标 | 目标 | 当前 |
|---|---|---|
| Story 完成率 | 阶段内按计划 | — |
| 测试通过率 | 100% | — |
| 覆盖率（整体/关键） | ≥70% / ≥90% | — |
| `job_runs` 失败率 | < 5% | — |
| 契约(ADR)变更次数 | 越少越好 | — |
| 密钥泄露 | 0 | — |

## 3. 进行中 / 阻塞

| Story | Owner | 状态 | 阻塞原因 / 依赖 |
|---|---|---|---|
| REQ-E0-002 | QA/DevOps | 🟠 阻塞 | 待安装 Docker Desktop 后 `docker compose up` 验证 healthy |
| REQ-E0-003 | Architect | ⬜ 待开始 | 依赖 REQ-E0-002（Flyway 落库） |

## 4. 本周/本阶段风险（红旗）

- [ ] 长期 `InProgress` 不动的 Story
- [ ] 覆盖率下降 / 集成测试被跳过
- [ ] 契约频繁变更
- [ ] `job_runs` 失败率高、数据缺口/重复入库
- [ ] 回测收益"异常完美"（过拟合信号）
- [ ] 密钥进入仓库或日志

## 5. 管理者六件套检查入口

1. Backlog 状态：`docs/backlog/*.md`（grep 状态字段）
2. 可追溯矩阵：`docs/traceability.md`
3. CI/测试报告：`pytest --cov`、`./mvnw test`、覆盖率报告
4. 任务成败：`select status, count(*) from job_runs group by status;`
5. 实跑 demo：`docker compose up` → 触发任务 → 看板
6. 阶段门清单：`docs/phase-gate.md`

## 6. 周报模板

见 `docs/templates.md` 的「周报模板」。