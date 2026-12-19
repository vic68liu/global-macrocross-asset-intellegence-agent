# Global Macro Cross-Asset Intelligence Agent

面向 **A股 + 国内 ETF** 的**宏观驱动中长期趋势研判系统**。输出「看多 / 中性 / 看空 + 置信度 + 关键驱动 + 失效条件」，通过**飞书**提醒；**人工决策，不自动下单**。

> 当前阶段：**仅生成规划与治理脚手架，尚未生成具体实现代码**（Python/Java/Vue 代码为后续 P0–P7 阶段产出）。

## 架构一句话

```
Python 量化内核 (FastAPI) → PostgreSQL ← Java 后端管理/展示 (Spring Boot) → 飞书 / Vue 管理界面
         └────────── Java(Quartz) 调度，调 Python REST；共享库 + REST ──────────┘
```

- **数值决策** = 确定性量化（因子/regime/回测），LLM 不参与打分。
- **LLM 仅用于**：新闻情绪/事件分类（带规则裁剪）、研报生成与信号解释。

## 技术栈

| 层 | 技术 |
|---|---|
| 量化内核 | Python 3.12 · FastAPI · pandas · akshare · vectorbt |
| 共享存储 | PostgreSQL（Docker Compose）· Flyway |
| 后端/展示 | Java 21 · Spring Boot · Maven Wrapper · Quartz · Spring Security |
| 前端 | Vue 3 + Vite + Element Plus |
| 通信 | 共享库（Python 写 / Java 读）+ Java 调 Python REST |
| LLM | openai 兼容 SDK（仅在 Python 内核） |
| 告警 | 飞书自定义机器人 Webhook（签名） |

## 目录结构

多语言 monorepo，按语言/角色分层（详见 `docs/structure.md`）：

```
.opencode/agent/   开发期 agent 配置
docs/              规划/治理/需求/测试
python-core/       Python 量化内核（数据/因子/回测/新闻/研报/API）
java-backend/      Java Spring Boot 后端（管理/展示/调度/告警）
frontend/          Vue 3 管理界面
schema/            SQL：DDL + Flyway 迁移 + seed（独立，不属于 Java）
openapi/           API 契约
generated/         生成产物（研报/导出）— gitignored
data/              本地数据缓存/快照 — gitignored
```

> Agent **配置**(`.opencode`) · Agent **运行时逻辑**(`python-core/app/agents`) · **生成产物**(`generated/`) 三者分离；SQL 独立在 `schema/`，不塞进 Java。

## 文档地图

| 文件 | 用途 |
|---|---|
| `docs/index.md` | **文档导航入口**（按角色阅读） |
| `docs/requirements.md` | 目标、范围、关键决策、需求总览（单一事实源） |
| `docs/implementation-plan.md` | 分阶段实现计划 P0–P7 |
| `docs/test-plan.md` | 测试策略与测试案例目录（T-E*） |
| `docs/progress.md` | 进度看板（管理者视角） |
| `docs/milestones.md` | 里程碑与并行排期、阶段门 |
| `docs/traceability.md` | 需求 ↔ AC ↔ 测试 ↔ PR 可追溯矩阵 |
| `docs/phase-gate.md` | P0–P7 阶段验收清单 |
| `docs/templates.md` | Epic / Story / ADR / 周报模板 |
| `docs/backlog/E0–E7.md` | 各 Epic 的 Story 拆分 |
| `docs/adr/` | 架构决策记录 |
| `.opencode/agent/` | 8 个开发期 agent 定义 |

## 开发期 Agent 团队（8 个）

`Orchestrator` · `PM` · `Architect` · `Data` · `Quant` · `Backend` · `Frontend` · `QA/DevOps`

**协作原则**：PM 定 AC → Architect 冻结 schema/OpenAPI → 各 agent 按目录并行 → QA 验收 → Architect 审契约 → Orchestrator 合并。每个 agent 只写自己目录。

## 环境前提

- 安装 **Docker Desktop**（compose 起 PostgreSQL/服务）
- 安装 **Python 3.12**（本机 3.14 过新，量化库兼容性差）
- Node 24 / npm 11（前端，已具备）
- Maven 使用 Wrapper（本机未装 mvn）
- 密钥（后续提供，全部走环境变量）：`OPENAI_BASE_URL/API_KEY/MODEL`、`FRED_API_KEY`、`FEISHU_WEBHOOK(/SECRET)`、可选 `TUSHARE_TOKEN`

## 快速开始（本地）

```bash
# 1) 数据库（国内拉不到 Docker Hub 时先按 docker-compose.yml 注释用镜像 retag）
cp .env.example .env
docker compose up -d && docker compose ps          # macro-postgres 应为 healthy

# 2) Schema（Flyway 指向顶层 schema/）
cd java-backend && ./mvnw -B flyway:migrate && cd ..

# 3) Python 内核（3.12）
cd python-core
py -3.12 -m venv .venv
./.venv/Scripts/python -m pip install -e ".[dev]"
./.venv/Scripts/python -m uvicorn app.main:app --port 8000   # GET /health -> 200

# 4) Java 后端
cd java-backend && ./mvnw spring-boot:run                     # GET :8080/health

# 5) 前端
cd frontend && npm install && npm run dev
```

**测试**（CI 四道闸同款）：

```bash
cd python-core && ./.venv/Scripts/python -m pytest --cov=app --cov-fail-under=70
cd java-backend && ./mvnw -B test
cd frontend && npm test
npx @redocly/cli lint openapi/openapi.yaml
```

> 无 Docker 时，Python 的 Postgres 集成/E2E 测试会自动跳过；单元测试仍可全绿。

## 免责声明

本系统输出「看多/中性/看空 + 置信度 + 驱动 + 失效条件」，仅供研究参考，**不构成任何投资建议**，不自动下单。数据可能延迟或有误，市场有风险，决策请自行独立判断。

## 状态

P0–P7 主体已实现并按阶段门验收；数据库/集成/E2E 测试依赖 Docker，可在无 Docker 环境自动跳过。详见 `docs/progress.md` 与 `docs/phase-gate.md`。