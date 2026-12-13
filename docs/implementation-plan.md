# 实现计划（P0–P7）

> 本文档描述**如何实现**，不含具体代码。代码由对应 agent 在各阶段产出。
> 原则：先打通最小闭环（P0→P3），再逐步加厚（P4→P7）；**契约冻结后并行**。

## 关键路径与并行

```
P0 基建 ──▶ [契约冻结] ──┬─▶ P1 数据 ──▶ P2 因子 ──▶ P3 回测/信号
                          ├─▶ P5 后端/前端骨架（并行）
                          └─▶ P4 新闻脚手架（并行）
P2 + P5 ──▶ P6 调度/飞书/研报 ──▶ P7 测试/部署/验收
```

- **契约冻结（Architect）**：DB schema + OpenAPI 先行，是解锁并行的开关。
- 每个阶段结束通过 `docs/phase-gate.md` 对应门禁方可进入下一阶段。

---

## P0 · 脚手架与基建
**负责人**：Architect · QA/DevOps · PM
**任务**
- 建目录骨架：`python-core/`、`java-backend/`、`frontend/`、`docs/`、`.opencode/`
- `docker-compose.yml`：`postgres`（后续加 `python-core`、`java-backend`）
- PostgreSQL（启用 **TimescaleDB** 扩展，时序友好）schema + Flyway 迁移（初始表结构）
- Python：`pyproject.toml` + 3.12 虚拟环境（uv/venv）+ FastAPI `/health`
- Java：Spring Initializr（Maven Wrapper）+ `/health`
- `.env.example`、`.gitignore`、`README`
- **冻结契约**：`schema/`（DDL）+ `openapi/`（阶段一最小接口）

**交付物**：三端骨架、空库、健康检查、冻结契约
**依赖**：Docker Desktop 已安装
**门禁**：compose 起库 healthy；Python/Java `/health` 均 200；Flyway 幂等；schema 与定义一致

---

## P1 · 数据层
**负责人**：Data
**任务**
- `ingest/`：akshare 拉 A股指数/ETF 历史；宏观（FRED: DXY/美债/USDCNY/VIX；国内: Shibor/LPR/DR007/国债曲线/北向/两融）；RSS 中英新闻
- `store/`：SQLAlchemy 写入 `prices / macro_series / news`
- 多源回退（akshare→东财→新浪）+ 本地缓存 + 抓取日志
- 统一代码/日期/复权；幂等 upsert
- **双时间戳**：每条记录保留 `as_of_date`（所属日期）与 `release_time`（公布时间）
- **数据质量校验**：交易日历、缺口/异常检测、来源与版本标记
- **扩展一手官方源**（渐进）：Fed / Treasury / BLS / BEA / ECB / BIS / PBOC / 统计局

**交付物**：稳定数据管线
**门禁**：幂等测试绿；无未来函数测试绿；关键宏观序列齐全；抽样入库行数正常

---

## P2 · 因子与 Regime
**负责人**：Quant
**任务**
- `factors/`：标准化美元/利差/汇率/国内利率/VIX/北向/两融/技术动量
- **扩充因子**：流动性（Fed BS/TGA/RRP/准备金/M2）、信用（HY/IG OAS）、实际利率（TIPS）
- **行业/资金流中间层**：板块相对强度、ETF 资金流、市场宽度
- **传导规则引擎**：可配置规则表，输出「影响方向 + 传导链路 + 强度」（如加息→成长股估值承压、降息区分预防性/衰退式）
- `regime/`：`RegimeDetector`(risk-on/off/中性) + `TrendScorer`（多维度加权，含新闻）
- 输出 `signals`（score/label/confidence/drivers/reverse_risks/to_verify/invalidation）
- **多周期**：短(1–5d)/中(1–4w)/长(1–6m) 分别计算，保留差异
- 因子权重可配置（`factor_config`）

**交付物**：每标的日/周度趋势评分
**门禁**：因子/regime 单测绿；对已知历史能解释看多看空；置信度范围与失效条件完整

---

## P3 · 信号与回测
**负责人**：Quant
**任务**
- `backtest/`：vectorbt 事件驱动，walk-forward 样本外，含成本/滑点/印花税/T+1/涨跌停/复权
- 绩效：年化/最大回撤/夏普/胜率 + 归因
- `api/`：`POST /compute/signals`、`POST /backtest`、`GET /signals`

**交付物**：可复现回测报告 + 信号 API
**门禁**：可一键复现；防未来函数测试绿；含成本收益更低；指标与手算一致

---

## P4 · 新闻 LLM
**负责人**：Data / Quant
**任务**
- `news/`：RSS 去重 → LLM 结构化 `{summary, sentiment, event_type, impact, credibility, expected, actual, surprise}`
- **事件分类体系**：Fed 政策 / 中美关系 / 地缘冲突 / 财政 / 央行 / 科技政策 / 企业
- **事实验证与可信度分级**：官方 / 媒体 / 传闻；**Market Surprise**（实际−预期）
- **事后跟踪**：事件后市场价格是否已消化；**去重防重复加分**
- 双层校验：LLM 给分 + 规则裁剪范围；数值不取自 LLM
- 情绪并入 `TrendScore`（可开关/调权）；LLM 失败可降级

**交付物**：结构化新闻表 + 情绪分
**门禁**：输出 schema 合法；越界值被裁剪；失败可降级不崩；抽样人工核对方向合理

---

## P5 · Java 后端 + Web
**负责人**：Backend · Frontend
**任务**
- JPA 实体映射既有 schema；`signal/report` 只读查询
- REST `/api/*`：instruments/factors/signals/reports/jobs/alerts/data-sources
- Spring Security 管理员登录
- Vue 管理页：标的配置 · 因子权重 · 信号看板 · 研报详情 · 任务日志 · 飞书配置（构建后由 Spring 托管）

**交付物**：可用管理后台
**门禁**：JPA roundtrip 绿；`GET /api/signals` 返回预置数据；鉴权生效；看板三态正常；OpenAPI 契约校验绿

---

## P6 · 调度 + 飞书 + 研报
**负责人**：Backend
**任务**
- Quartz 定时 → 调 Python REST（抓取/计算/回测）→ 写 `job_runs`
- 飞书 Webhook 客户端（签名、富文本）；触发：regime 切换、评分越阈值、高影响新闻、月度再平衡
- 研报生成（Python 内核 LLM）→ `reports` → 后台展示

**交付物**：自动化运行 + 告警 + 研报
**门禁**：Quartz 任务记录成败；飞书签名正确且收到真实测试消息；发送失败可重试；研报入库可查

---

## P7 · 测试 / 部署 / 验收
**负责人**：QA/DevOps
**任务**
- Python pytest + ruff；Java JUnit + `./mvnw test`；端到端脚本
- compose 一键起全套；`.env` 管理密钥
- 文档：数据源、因子定义、失效条件、免责声明
- E2E：抓取→计算→信号→界面→飞书(mock)

**交付物**：可部署、可验收的系统
**门禁**：E2E 全绿；全新机器按 README 跑通；密钥不入库/不打日志；覆盖率达标

---

## 阶段完成后的扩展（后续）
- 多标的组合构建与再平衡（M4）
- 扩展至其它市场（美股/港股等）