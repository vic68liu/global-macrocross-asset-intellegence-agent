# 项目状态（一页版）

> 生成日期：2026-12-19 · 仓库：global-macrocross-asset-intellegence-agent · 分支：`main`
> 代码 HEAD 与 `origin/main` 同步。

## 1. Epic 进度

| Epic | 阶段 | 完成 | 状态 | 关键产出 |
|---|---|---|---|---|
| E0 脚手架与基建 | P0 | 7/7 | ✅ | compose+TimescaleDB、Flyway、Python/Java `/health`、冻结 schema+OpenAPI、`.env.example` |
| E1 数据层 | P1 | 9/10 | 🟡 | 行情(东财/新浪/akshare)+回退+缓存、FRED 宏观、国内宏观归一、RSS 去重、双时间戳/防前视、质量校验 |
| E2 因子与 Regime | P2 | 11/11 | ✅ | 标准化、Regime、趋势加权、置信度/失效、缺失填充、权重配置、传导规则、流动性/信用/实际利率、资金流、多周期、富输出 |
| E3 信号与回测 | P3 | 7/7 | ✅ | walk-forward、成本/滑点/印花税、T+1/涨跌停/停牌、复权、绩效、防未来函数、可复现+报告 |
| E4 新闻 LLM | P4 | 10/10 | ✅ | 结构化 schema、越界裁剪、事件枚举、失败降级、预期差、去重防重复加分 |
| E5 后端与 Web | P5 | 7/7 | ✅ | JPA 实体、`/api/signals`、Security、配置 CRUD、OpenAPI 契约、Vue 看板/研报三态 |
| E6 调度/飞书/研报 | P6 | 6/6 | ✅ | Quartz→Python、`job_runs`、飞书签名/重试、阈值告警、研报入库 |
| E7 测试/部署/验收 | P7 | 7/7 | ✅ | 单元/集成/E2E、CI 四道闸、覆盖率、README 一键、安全 |

**合计：64/65 Story ✅**（仅 E1-010「一手官方宏观源」为渐进项；国内宏观真实抓取待 akshare 实跑）。

## 2. 测试与质量

| 套件 | 结果 |
|---|---|
| Python (`pytest`) | **143 passed**，覆盖率 **95%**（含 Postgres 集成 + E2E） |
| Java (`./mvnw test`) | **15 passed** |
| Frontend (`npm test`) | **6 passed** |
| Lint | ruff 全绿 |

## 3. 阶段门（`docs/phase-gate.md`）

| 阶段 | 结论 |
|---|---|
| P0 | ✅ 全部通过 |
| P1 | 🟡 行情/幂等/回退/新闻/防前视/抽样 已验；国内宏观真实抓取待补 |
| P2 / P3 / P4 | ✅ 全部通过 |
| P5 | ✅ 全部通过 |
| P6 | ✅ 除「真实飞书测试消息」外通过（签名/重试已验） |
| P7 | 🟡 实现完成；待「全新机器 README 实跑」「CI 首次远端运行」 |

## 4. 基础设施与数据

- **环境**：Python 3.12.10 + venv；Docker Desktop 4.102.0（WSL2）；PostgreSQL 16 + TimescaleDB（容器 `healthy`）。
- **数据库**：Flyway `V001` 已应用且幂等；9 张业务表 + `flyway_schema_history`；`prices`/`macro_series` 为 hypertable。
- **真实数据**：`510300`/`159915` 行情（Sina 回退，14 行）；FRED `DXY/US10Y/US2Y/USDCNY/VIX`（2024-01，约 106 行）。
- **网络**：Docker Hub 不可达时用 `docker.m.daocloud.io` 镜像 retag；FRED key 走 `fred-key`/`FRED_API_KEY`。

## 5. CI 四道闸

`lint → 单元 → 集成(Postgres service + 应用 schema) → 契约(OpenAPI)`，见 `.github/workflows/ci.yml`。

## 6. 剩余事项（均需外部/人工）

1. 全新机器按 `README` 快速开始实跑（T-E7-04）。
2. 配置真实飞书 Webhook 并收到测试消息（P6 门）。
3. 首次推送后的 GitHub Actions 远端全绿确认。
4. E1-010：逐步接入 Fed/Treasury/BLS/BEA/ECB/BIS/PBOC/统计局一手源。