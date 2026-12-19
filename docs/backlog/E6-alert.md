# Epic E6 · 调度 + 飞书 + 研报（阶段 P6）

- 主责 Agent：Backend
- 目标：Quartz 调度触发 Python 任务，飞书告警，研报生成并入库展示。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E6-001 | Quartz 定时任务 → 调 Python REST | Backend | E3-001, E5-001 | T-E6-01 | ✅ |
| REQ-E6-002 | `job_runs` 记录成败与耗时 | Backend | E6-001 | T-E6-01 | ✅ |
| REQ-E6-003 | 飞书 Webhook 客户端（签名、富文本） | Backend | — | T-E6-02 | ✅ |
| REQ-E6-004 | 阈值告警（regime切换/评分越界/高影响新闻/月度再平衡） | Backend | E6-003, E2-004 | T-E6-03 | ✅ |
| REQ-E6-005 | 研报生成（Python LLM）→ `reports` → 后台展示 | Backend | E5-006, E4-001 | T-E6-05 | ✅ |
| REQ-E6-006 | 触发 Python REST 封装与重试 | Backend | E6-001 | T-E6-01 | ✅ |

## 出口标准
- [ ] Quartz 记录成败；飞书签名正确且收到真实测试消息；失败可重试；研报可查