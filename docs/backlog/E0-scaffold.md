# Epic E0 · 脚手架与基建（阶段 P0）

- 主责 Agent：Architect · QA/DevOps · PM
- 目标：打通 Python/Java/PostgreSQL 三端骨架与健康检查，冻结 schema 与 OpenAPI。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E0-001 | 建立目录骨架 | Architect | — | T-E0-01 | ⬜ |
| REQ-E0-002 | docker compose 起 PostgreSQL | QA/DevOps | — | T-E0-01 | ⬜ |
| REQ-E0-003 | PostgreSQL schema + Flyway 迁移 | Architect | E0-002 | T-E0-03 | ⬜ |
| REQ-E0-004 | Python 3.12 + FastAPI `/health` 骨架 | Data | — | T-E0-02 | ⬜ |
| REQ-E0-005 | Java Spring Boot `/health` 骨架（Maven Wrapper） | Backend | — | T-E0-02 | ✅ |
| REQ-E0-006 | 冻结契约：DB schema + OpenAPI（阶段一最小接口） | Architect | E0-003 | T-E0-04 | ⬜ |
| REQ-E0-007 | `.env.example` + `.gitignore`（密钥不入库） | QA/DevOps | — | T-E7-05 | ✅ |

## 出口标准
- [ ] 三端健康检查 200、compose healthy、Flyway 幂等
- [ ] schema/OpenAPI 冻结，解锁后续并行