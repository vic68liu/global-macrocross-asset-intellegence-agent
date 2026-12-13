# 仓库结构与代码分层

> 回答两个问题：**（1）agent 代码与生成代码要不要分开？（2）Python / 前端 / Java / SQL 要不要分目录？**
> 结论：**都要分开**。多语言 monorepo，按「语言/角色」分层；agent 配置、运行时 agent 逻辑、生成产物三者分离；SQL 独立成 `schema/`。

## 1. 顶层结构

```
.
├── .opencode/agent/     # 开发期 agent 配置（与业务代码分离）
├── docs/                # 规划/治理/需求/测试（非代码）
├── python-core/         # Python 量化内核（数据/因子/回测/新闻/研报/API）
├── java-backend/        # Java Spring Boot 后端（管理/展示/调度/告警）
├── frontend/            # Vue 3 管理界面
├── schema/              # SQL：DDL + Flyway 迁移 + seed（独立，不属于 Java）
├── openapi/             # API 契约（语言中立）
├── generated/           # 生成产物（研报/导出/临时产物）—— gitignored
├── data/                # 本地数据缓存/快照 —— gitignored
├── docker-compose.yml
├── .env.example  .gitignore  README.md  CONTRIBUTING.md
```

## 2. 为什么这样分

| 关注点 | 做法 | 理由 |
|---|---|---|
| 多语言 | 每种语言一个顶层目录 | 各自独立构建/测试/部署，边界清晰 |
| SQL | 顶层 `schema/` | 数据库是 **Python 写 / Java 读的共享契约**，不应埋在某一语言里 |
| Agent 配置 | `.opencode/agent/` | 与业务代码生命周期不同（配置 vs 源码） |
| Agent 运行时逻辑 | `python-core/app/agents/` | 它是 Python 应用的一部分，但作为**独立子包**便于与普通业务代码区隔 |
| 生成产物 | `generated/`、`data/`（gitignored） | 产物可重生成，**绝不入库**，避免污染源码与提交历史 |

## 3. 各目录职责

| 目录 | 内容 | Owner(agent) |
|---|---|---|
| `.opencode/agent/` | 8 个开发期 agent 定义（frontmatter + 角色 prompt） | Orchestrator（治理） |
| `docs/` | requirements/backlog/adr/traceability/test-plan/phase-gate 等 | 见 code-management |
| `python-core/app/ingest` | 数据抓取（akshare/东财/新浪/FRED/RSS） | Data |
| `python-core/app/store` | SQLAlchemy 持久化、幂等 upsert | Data |
| `python-core/app/news` | 新闻抓取、去重、事件结构化 | Data |
| `python-core/app/agents` | **运行时 AI 逻辑**：新闻情报/研报生成/LLM 编排 | Data |
| `python-core/app/factors` | 因子计算（含流动性/信用/实际利率） | Quant |
| `python-core/app/regime` | regime 判定 + 多周期趋势评分 | Quant |
| `python-core/app/backtest` | walk-forward 回测、绩效 | Quant |
| `python-core/app/report` | 研报组装（消费 agents 输出） | Quant |
| `python-core/app/api` | FastAPI 接口 | Quant |
| `java-backend/src/main/java` | Spring Boot：JPA/REST/Security/Quartz/Feishu | Backend |
| `java-backend/src/main/resources` | 配置（**不含 SQL 迁移**） | Backend |
| `frontend/src` | Vue 3 + Element Plus 页面 | Frontend |
| `schema/migration` | Flyway 版本化 SQL（`V001__init.sql` …） | Architect |
| `schema/seed` | 参考/种子数据 | Architect |
| `schema/schema.sql` | 当前全量 schema 参考（人类可读） | Architect |
| `openapi/` | OpenAPI 契约（接口定义） | Architect |

## 4. SQL 与 Flyway 约定

- 唯一 SQL 源在 `schema/`，**不在** `java-backend`。
- Java Flyway 指向该目录：
  - 本地：`spring.flyway.locations=filesystem:../schema/migration`
  - Docker：把 `schema/` 挂载/复制到镜像可访问路径后同理配置。
- 迁移**只增不改**；已应用版本禁止编辑/删除。
- `schema/schema.sql` 仅作参考，以迁移链为准。

## 5. Agent 代码 vs 生成代码（重要区分）

| 类别 | 位置 | 是否入 git | 说明 |
|---|---|---|---|
| Agent **配置** | `.opencode/agent/` | ✅ | 开发期 agent 角色/权限 |
| Agent **运行时逻辑** | `python-core/app/agents/` | ✅ | 新闻情报、研报、LLM 编排（真实源码） |
| **生成产物**（研报 md、信号导出、快照） | `generated/` | ❌ gitignored | 可重生成，不入库 |
| 本地数据缓存 | `data/` | ❌ gitignored | 抓取缓存/临时文件 |
| 开发期"AI 生成的应用源码" | 各语言正常源码目录 | ✅ | 就是普通源码，纳入 git 与 CONTRIBUTING 治理；**不另开树**，避免重复 |

> 一句话：**配置、逻辑、产物**三者分开放；**AI 生成的源码**不是单独目录，而是按语言就位并受治理。

## 6. 依赖与锁文件

- Python：`python-core/pyproject.toml` + `uv.lock`
- Java：`java-backend/pom.xml` + `mvnw`/`.mvn/`
- 前端：`frontend/package.json` + `package-lock.json`
- 锁文件一律入库；构建产物（`target/`、`node_modules/`、`dist/`、`.venv/`）不入库（见 `.gitignore`）。

## 7. 反模式（不要做）

- ❌ 把 SQL 迁移塞进 `java-backend/src/main/resources`（违反"SQL 独立"）。
- ❌ 把研报/导出/快照提交进源码目录。
- ❌ 把 Python/前端/Java 混在同一目录或互相引用文件。
- ❌ 为"AI 生成的代码"另建一套平行源码树（导致两份真相）。
- ❌ 跨语言直接读写对方源码目录；只能通过**共享库 + REST + 契约**交互。

## 8. 构建与部署边界

- 每个服务可独立构建：`python-core`（uv/pytest）、`java-backend`（mvnw）、`frontend`（npm）。
- 前端 `npm run build` 的 `dist/` 由 Java 托管或由反向代理提供；`dist/` 不入库。
- `docker-compose.yml` 统一编排：`postgres(timescaledb)` + `python-core` + `java-backend`（+ 可选前端静态托管）。

## 9. 何时创建子目录

当前只固定顶层与规范；具体子目录在对应里程碑由各 agent 创建（P0 建骨架，P1+ 填充）。本文件是所有目录的**权威定义**。

## 10. 相关

- 代码治理：`docs/code-management.md`、`CONTRIBUTING.md`
- 需求：`docs/requirements.md`
- 决策：`docs/adr/0001-stack.md`、`docs/adr/0002-data-model-timescale.md`