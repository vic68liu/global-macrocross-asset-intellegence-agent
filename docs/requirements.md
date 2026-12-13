# 需求总览（单一事实源）

> 本文件是需求的唯一信源。所有 Story 应可从本文档派生，并登记到 `docs/backlog/`。
> 需求状态流转：`Backlog → Ready(AC齐) → InProgress → Review → Done`。

## 1. 目标（Vision）

构建一个面向 **A股 + 国内 ETF** 的**宏观驱动中长期趋势研判系统**：综合货币、利率、国债、美元、汇率、国际政治/时事新闻等因子，输出「看多/中性/看空 + 置信度 + 关键驱动 + 失效条件」，通过飞书提醒，供**人工决策**（不自动下单）。

## 2. 范围

**做**
- 数据抓取入库：A股/ETF 行情、宏观（美元/美债/汇率/国内利率/曲线/北向/两融）、中英新闻
- 因子计算、Regime 判定、趋势评分
- 回测（walk-forward、含成本/T+1/涨跌停/复权）
- 新闻 LLM 情绪/事件（结构化 + 规则裁剪）
- 研报生成、飞书提醒
- Java Web 管理后台（配置/看板/研报/任务日志）

**不做（本期）**
- 自动下单 / 实盘交易
- LLM 参与数值打分
- 多市场（后续扩展）

## 3. 关键决策（已锁定）

| 维度 | 决定 |
|---|---|
| 市场/周期 | A股 + 国内 ETF · 中长期配置（日/周更新，月度再平衡） |
| 用法 | 研判 + 飞书提醒（人工交易） |
| 架构 | Python 量化内核 + Java 后端管理/展示 + Vue 管理界面 |
| Python | 3.12 · FastAPI · pandas · akshare · vectorbt |
| Java | Java 21 · Spring Boot · Maven Wrapper |
| 前端 | Vue 3 + Vite + Element Plus |
| 存储 | PostgreSQL（Docker Compose）· Flyway |
| 通信 | 共享库（Python 写 / Java 读）+ Java 调 Python REST |
| 调度 | Java Quartz 触发 Python 任务 |
| LLM | 仅在 Python 内核（openai 兼容 SDK） |
| 新闻 | 中英双语 RSS · LLM 结构化 + 规则裁剪 |
| 告警 | 飞书 Webhook（签名） |
| 需求管理 | 仓库内 Markdown（backlog + ADR + 可追溯矩阵） |
| 开发治理 | 8 个专职 agent · 契约冻结后并行 |

## 4. 数据与因子（摘要）

| 维度 | 数据 | 研判含义 |
|---|---|---|
| 流动性 | Fed 资产负债表、TGA、RRP、准备金、M2 | 全球/境内资金环境 |
| 利率/国债 | Fed 利率、美债 2Y/10Y/30Y、10Y-2Y 曲线、DR007/Shibor/LPR、10Y 国债 | 资金成本、经济预期、估值压力 |
| 实际利率 | 10Y TIPS 实际收益率 | 无现金流/远期盈利资产（黄金、成长股）估值压力 |
| 信用市场 | HY OAS、IG OAS、违约风险 | 金融压力与风险偏好（risk-off 预警） |
| 美元/汇率 | DXY、USDCNY、USDJPY、EURUSD | 美元强弱、跨境资金、企业汇兑 |
| 风险偏好 | VIX、北向资金、两融、成交量、市场宽度 | 避险 vs 风险偏好 |
| 商品 | 黄金、原油、天然气、铜 | 通胀、需求、避险 |
| 行业/资金流 | 板块相对强度、ETF 资金流、市场宽度 | 资金流向与轮动 |
| 新闻/地缘 | 中英 RSS（结构化事件） | 事件冲击(short) vs 趋势(trend)，含预期差 |
| 技术 | 均线/动量/波动 | 顺风确认，避免逆势 |

**信号逻辑**：`Regime(risk-on/off/中性)` → `TrendScore（多维度加权，权重可配置）` → 结论 + 置信度 + 驱动 + 反向风险 + 待验证 + 失效条件。

### 4.1 传导规则层（规则引擎）
不能只看指标涨跌，要建模**传导路径**。示例规则：
- 美联储加息 → 资金成本↑、折现率↑ → 成长股估值承压
- 降息：区分**预防性**（利好估值修复）与**衰退式**（盈利下滑+信用风险，股票仍可能跌）
- 美债收益率↑ → 长期融资成本↑ → 长久期资产承压；实际利率↑ → 黄金/远期盈利资产承压
- 美元↑ → 新兴市场资金面承压、美元计价大宗变贵；但若因美国经济强，则未必利空美股
- 人民币贬值 → 出口链利好、进口成本/汇兑风险↑、北向压力
- 原油↑（供给冲击）→ 能源利好、航空/运输/化工成本↑；黄金+股票同涨需结合流动性解读

以**可配置规则表/规则引擎**实现，输出「影响方向 + 传导链路 + 强度」。

### 4.2 Market Surprise（预期差）
新闻影响取决于预期差而非标题：`市场意外 = 实际事件 − 市场预期`。同一「加息」在「已预期」与「意外」下影响完全不同。事件结构化需携带 `expected` 与 `actual` 并计算 `surprise`；新闻分数受**证据质量、可信度、预期差**约束，**重复新闻不重复加分**。

### 4.3 数据模型：双时间戳（防前视）
宏观/新闻数据必须同时保留：
- `as_of_date`：数据所属日期（指标对应期间）
- `release_time`：实际公布时间

回测与信号计算只能使用 `release_time ≤ 决策时点` 的数据，杜绝未来函数。

### 4.4 输出 schema（多周期 + 展示维度）
每只 ETF 输出（不止一个分数）：
- `score`(0–100) · `label`(偏多/中性/偏空) · `horizon`(短1–5d / 中1–4w / 长1–6m，分别计算)
- `risk_level` · `confidence`(0–1)
- `positive_drivers[]` · `reverse_risks[]` · `to_verify[]` · `invalidation`
- 新闻相关：`event_type` · `expected` · `actual` · `surprise` · `credibility`

短/中/长周期可给出不同结论，必须保留差异，不压缩成单一「买入」。评分由多维度加权（宏观/流动性/利率/美元/信用风险/新闻/技术），PoC 用 100 分制，后续用回测优化权重。

## 5. Epic 索引

| Epic | 名称 | 阶段 | 主责 Agent |
|---|---|---|---|
| E0 | 脚手架与基建 | P0 | Architect / DevOps / PM |
| E1 | 数据层 | P1 | Data |
| E2 | 因子与 Regime | P2 | Quant |
| E3 | 信号与回测 | P3 | Quant |
| E4 | 新闻 LLM | P4 | Data / Quant |
| E5 | Java 后端 + Web | P5 | Backend / Frontend |
| E6 | 调度 + 飞书 + 研报 | P6 | Backend |
| E7 | 测试 / 部署 / 验收 | P7 | QA/DevOps |

详细拆分见 `docs/backlog/E0–E7.md`。

## 6. 完成定义（DoD）

一个 Story 只有在满足以下条件时才算 `Done`：
1. 所有验收标准（AC）通过，且每个 AC 至少有一个**自动化测试**（对应 `docs/test-plan.md` 的 T-E*）。
2. 与冻结契约（DB schema / OpenAPI）一致。
3. 无密钥/敏感信息入库或入日志。
4. 文档（README / ADR / traceability）已更新。

## 7. 变更管理

- 范围或契约变更 → 新增/更新 `docs/adr/` 记录，经 Architect 评估、Orchestrator 批准。
- 禁止绕过契约私自改动；实现与契约冲突时，先改 ADR/契约，再改实现。

## 8. 关联文档

- 实现计划：`docs/implementation-plan.md`
- 测试计划：`docs/test-plan.md`
- 里程碑：`docs/milestones.md`
- 进度看板：`docs/progress.md`
- 可追溯矩阵：`docs/traceability.md`
- 阶段门：`docs/phase-gate.md`