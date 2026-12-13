# 贡献指南（CONTRIBUTING）

适用于人类与 AI agent 共同开发。详细的代码治理模型见 `docs/code-management.md`。

## 分支策略（trunk-based）
- `main` 受保护，禁止直推与强推、禁止改写历史。
- 每个 Story 一个短生命周期分支：`feat/REQ-E3-001-walk-forward-backtest`。
  类型前缀：`feat/` `fix/` `refactor/` `test/` `docs/` `chore/` `ci/`。
- 多 agent 并行时使用 **git worktree** 隔离各自工作区，避免互相污染。

## 提交规范（Conventional Commits + REQ）
```
<type>(<scope>): <subject> [REQ-E<epic>-<num>]

可选正文：说明动机、影响、契约变更。

AI-Generated: <agent-name>
Co-Authored-By: ...
```
示例：
```
feat(E3): add walk-forward backtest with costs [REQ-E3-001]

AI-Generated: quant
```
- 一次提交只做一件事；不夹带无关改动。
- 不提交构建产物、依赖目录、密钥、数据文件（见 `.gitignore`）。

## 目录所有权（谁写哪里）
| 目录 | Owner(agent) |
|---|---|
| `docs/requirements.md` `docs/backlog/` `docs/progress.md` | Orchestrator |
| `docs/backlog/` 拆分、`docs/traceability.md`、`docs/templates.md` | PM |
| `docs/adr/` `schema/`(SQL) `openapi/` | Architect |
| `python-core/app/{ingest,store,news,agents}` | Data |
| `python-core/app/{factors,regime,backtest,api}` | Quant |
| `java-backend/` | Backend |
| `frontend/` | Frontend |
| `tests/` `docker-compose.yml` `.env.example` `.github/` `scripts/` | QA/DevOps |

跨域改动：先在 PR 说明，或经 Architect/Orchestrator 协调。

## PR 流程与门禁
1. 从 `main` 切分支 → 开发 → 本地跑 lint/测试。
2. 开 PR（用模板），关联 REQ 与 T-E* 测试。
3. CI 四道闸必须全绿：`lint → 单元 → 集成(compose) → 契约`。
4. Review：对应 owner + 契约变更需 Architect + 测试需 QA。
5. Squash merge 到 `main`；回填 `docs/traceability.md` 的 PR 列。

## 提交质量门禁（本地 + 远端）
- **本地启用一次**：`bash scripts/install-hooks.sh`（设置 `core.hooksPath=.githooks`）
  - `pre-commit`：冲突标记 / 密钥扫描 / `ruff`(Python) / `sqlfluff`(SQL)；缺工具自动跳过
  - `commit-msg`：校验 Conventional Commits
- **远端 CI**：`.github/workflows/ci.yml` 自动跑 lint + 单元/集成 + OpenAPI lint；失败阻断合并。
- 不建议 `git commit --no-verify` 跳过；确需跳过须在 PR 说明理由。

## 契约与迁移
- `schema/` 与 `openapi/` 由 Architect 冻结；破坏性变更先写 ADR。
- Flyway 迁移**只增不改**；已应用版本禁止编辑或删除。

## 可复现
- 锁定并提交依赖锁文件：`pom.xml`+`mvnw`、`uv.lock`、`package-lock.json`。
- 构建/数据产物不入库（`target/`、`node_modules/`、`data/`、`generated/`）。

## 安全
- 密钥只走环境变量；`.env` 不入库，只提交 `.env.example`。
- 提交前自查无密钥/令牌进入代码或日志。

## 不做
- 不直接 push `main`、不 force-push、不改写已推送历史、不跳过 hooks。
- 不把 AI 生成的整段无关代码塞进同一 PR。