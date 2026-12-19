# Epic E5 · Java 后端 + Web（阶段 P5）

- 主责 Agent：Backend · Frontend
- 目标：只读查询后端 + 管理配置 + Vue 管理界面。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E5-001 | JPA 实体映射既有 schema | Backend | E0-006 | T-E5-01 | ✅ |
| REQ-E5-002 | REST `GET /api/signals`（读预置数据） | Backend | E5-001 | T-E5-02 | ✅ |
| REQ-E5-003 | Spring Security 管理员登录/鉴权 | Backend | E5-001 | T-E5-03 | ✅ |
| REQ-E5-004 | 配置 CRUD（标的/因子/数据源/飞书） | Backend | E5-001 | T-E5-04 | ✅ |
| REQ-E5-005 | 信号看板页 | Frontend | E5-002 | T-E5-06, T-E5-07 | ✅ |
| REQ-E5-006 | 研报详情页 | Frontend | E5-002 | T-E5-06 | ✅ |
| REQ-E5-007 | OpenAPI 契约校验 | Backend | E0-006 | T-E5-05 | ✅ |

## 页面清单
标的配置 · 因子权重 · 信号看板 · 研报详情 · 任务日志 · 飞书渠道配置

## 出口标准
- [ ] JPA roundtrip；`/api/signals` 返回数据；鉴权生效；看板三态；契约校验绿