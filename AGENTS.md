# AGENTS.md

本文件是 AI agent 在本仓库的工作约定（opencode 会自动读取）。

## 工作流（重要）
- **每完成一个 task，立即提交并推送**：
  1. `git add` 仅本任务相关文件
  2. 提交信息用 Conventional Commits，并在相关时标注 `[REQ-E<n>-<m>]`
  3. `git push origin main`
- 提交前必须通过本地 hooks（`.githooks`：冲突/密钥/ruff/sqlfluff/提交信息）；**不要用 `--no-verify`**。
- 一次提交只含一个任务的内容，不夹带无关改动。
- 未完成任务不要标记为完成；严格按 `docs/phase-gate.md` 验收。

## 约定
- 提交信息：`<type>(<scope>): <subject> [REQ-E<n>-<m>]`
- 目录所有权与分层见 `docs/structure.md`、`docs/code-management.md`、`CONTRIBUTING.md`。
- 技术分层：Python 在 `python-core/`，Java 在 `java-backend/`，前端在 `frontend/`，SQL 只在 `schema/`，API 契约在 `openapi/`，开发期 agent 配置在 `.opencode/agent/`。
- 生成产物/本地数据进 `generated/`、`data/`（gitignored），**绝不入库**。
- 密钥只走环境变量；`.env` 不入库，只提交 `.env.example`。

## 关键文档
- 需求：`docs/requirements.md`
- 实现计划：`docs/implementation-plan.md`
- 测试：`docs/test-plan.md`
- 结构：`docs/structure.md`
- 代码治理：`docs/code-management.md`
- 进度 / 里程碑 / 阶段门：`docs/progress.md`、`docs/milestones.md`、`docs/phase-gate.md`

## 当前状态
- P0 完成（E0-001…007 全部 ✅）：compose 起 TimescaleDB `healthy`、Flyway V001 幂等、Python/Java `/health` 200、契约冻结、`.env.example`。
- 环境：Python 3.12.10；Docker Desktop 4.102.0（WSL2）。本机 Docker Hub 不可达时，用镜像 `docker.m.daocloud.io` 拉取后 `docker tag` 回原名。
- 下一步：P1 数据层（E1）接入真实 DB/数据源；E1 离线逻辑已就绪，待集成验证。