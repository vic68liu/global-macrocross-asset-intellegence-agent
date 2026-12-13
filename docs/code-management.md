# 代码管理（生成后代码的治理）

> 目标：8 个开发 agent 并行产出代码时，做到**不冲突、可追溯、可回滚、可复现、可审计**。
> 本文是代码治理总纲；日常操作细则见根目录 `CONTRIBUTING.md`。

## 1. 总体原则
- **单一主线**：`main` 永远可构建、受保护；一切改动经 PR。
- **目录所有权**：每个 agent 只写自己目录（见下），跨域改动经 Architect/Orchestrator。
- **契约先行**：`schema/` + `openapi/` 冻结后才并行；契约变更走 ADR。
- **可追溯**：每个 PR 关联 REQ，回填 `docs/traceability.md`。
- **可复现**：锁文件入库、产物不入库、参数固定可重跑。

## 2. 分支与并行
- trunk-based + 短生命周期特性分支：`feat|fix|refactor|test|docs|chore|ci/REQ-E<n>-<m>-<slug>`。
- 多 agent 并行：各自 **git worktree**（如 `.worktrees/data`、`.worktrees/backend`）隔离，避免共享工作区串改。
- 合并前先 `rebase main`，冲突由对应 owner 解决；Orchestrator 负责最终合并。

## 3. 目录所有权（CODEOWNERS 逻辑）
| 目录 | Owner | 校验重点 |
|---|---|---|
| `docs/requirements.md` `docs/progress.md` `docs/backlog/` | Orchestrator | 排序与门禁 |
| `docs/backlog/`(拆分) `docs/traceability.md` | PM | AC 可测、映射完整 |
| `docs/adr/` `schema/`(SQL DDL/迁移/seed) `openapi/` | Architect | 契约一致、ADR 留痕、迁移只增不改 |
| `python-core/app/{ingest,store,news,agents}` | Data | 幂等、无未来函数、回退 |
| `python-core/app/{factors,regime,backtest,api}` | Quant | 确定性、可复现 |
| `java-backend/` | Backend | 契约一致、鉴权、无密钥 |
| `frontend/` | Frontend | 三态、契约 |
| `tests/` `docker-compose.yml` `.github/` `scripts/` | QA/DevOps | 门禁、覆盖率、安全 |

> `generated/`、`data/` 为生成产物/本地缓存（gitignored），任何 agent 都**不得提交**；SQL 统一在 `schema/`，不在 `java-backend`。

## 4. 提交与 PR
- **Conventional Commits** + `[REQ-...]` + `AI-Generated: <agent>` 标注。
- 小 PR（尽量 < 400 行）；一 PR 一 Story；不夹带无关改动。
- PR 模板必填：REQ、T-E* 测试、契约影响、AC 对照、DoD 自检。
- 合并方式：**squash**；合并后回填 traceability 的 PR 列、更新 CHANGELOG。

## 5. 门禁与评审
- **本地提交门禁**：`bash scripts/install-hooks.sh`（`core.hooksPath=.githooks`）
  - `pre-commit`：冲突标记 / 密钥扫描 / `ruff`(Python) / `sqlfluff`(SQL)
  - `commit-msg`：Conventional Commits 校验
- **CI 四道闸**：`lint → 单元 → 集成(compose) → 契约`，全绿方可合并。
- 评审组合：目录 owner +（契约变更）Architect +（测试变更）QA。
- 覆盖率门槛：整体 ≥70%，关键（因子/回测/飞书签名）≥90%。

## 6. 契约与数据库迁移
- `schema/`、`openapi/` 由 Architect 认领；变更需 ADR。
- Flyway 迁移**只增不改**；已应用版本严禁编辑/删除。
- 破坏性 schema 变更需提供迁移与回滚方案。

## 7. 依赖与可复现
- 提交锁文件：`pom.xml`+`mvnw`(Maven Wrapper)、`uv.lock`(或 poetry.lock)、`package-lock.json`。
- 构建/依赖/数据产物不入库：`target/`、`node_modules/`、`.venv/`、`data/`、`generated/`。
- 回测与计算需**固定参数 + 固定数据快照**，保证同参同结果（T-E3-06）。

## 8. 密钥与安全
- 密钥只走环境变量；`.env` 不入库（仅 `.env.example`）。
- 启用 secret scanning；PR 自检无令牌进入代码/日志。
- 依赖升级走 PR + 测试，不无审升级。

## 9. 追溯与发布
- `docs/traceability.md`：REQ ↔ AC ↔ 测试 ↔ PR（合并后回填）。
- `CHANGELOG.md`：按阶段/版本记录可见变更。
- 版本：按里程碑打 tag（`v0.1.0`=M1，`v0.2.0`=M2 …），tag 对应可运行状态。

## 10. Agent 协作红线
- agent **不**直接 push `main`、不 force-push、不改写历史、不跳过 hooks。
- agent 只改自己所有权目录；冲突/越界 → 回报 Orchestrator。
- AI 生成代码须在 PR 标注 agent 名，供追溯。

## 11. 管理者如何抽查"代码是否被管好"
- `git log --oneline -20`：提交是否规范、是否带 REQ。
- `git branch -r`：是否有长期不合并的野分支。
- PR 列表：是否都关联 REQ、CI 是否绿、是否经 review。
- `docs/traceability.md`：随机抽 REQ 是否都有 PR 与测试。
- CI 报告：覆盖率与前次对比是否下降。