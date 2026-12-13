# Epic E7 · 测试 / 部署 / 验收（阶段 P7）

- 主责 Agent：QA/DevOps
- 目标：补齐自动化测试、E2E、CI 门禁、部署与文档，完成验收。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E7-001 | 单元测试（关键模块） | QA/DevOps | 各模块 | 全部 T-E* | ⬜ |
| REQ-E7-002 | 集成测试（Testcontainers/compose） | QA/DevOps | E0-002 | T-E7-01 | ⬜ |
| REQ-E7-003 | E2E（抓取→信号→界面→飞书 mock） | QA/DevOps | E6-001 | T-E7-01, T-E7-02, T-E7-03 | ⬜ |
| REQ-E7-004 | CI 四道闸（lint/单测/集成/契约） | QA/DevOps | E7-001 | — | ⬜ |
| REQ-E7-005 | 覆盖率达标（整体≥70%/关键≥90%） | QA/DevOps | E7-001 | — | ⬜ |
| REQ-E7-006 | README 一键跑通（新机器） | QA/DevOps | 全部 | T-E7-04 | ⬜ |
| REQ-E7-007 | 安全：无密钥入库/入日志 | QA/DevOps | 全部 | T-E7-05 | ⬜ |

## 出口标准
- [ ] E2E 全绿；新机器按 README 跑通；无密钥泄露；覆盖率达标；CI 全绿