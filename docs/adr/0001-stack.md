# ADR-0001 · 技术栈与架构（Python 内核 + Java 管理端）

- 状态：Accepted
- 日期：2026-12-13
- 决策者：Architect

## 背景

需要构建 A股 + 国内 ETF 的宏观驱动中长期趋势研判系统。核心工作量在数据抓取、因子计算与回测，这些 Python 生态（pandas/akshare/vectorbt）成熟；而管理层（配置、审计、权限、Web 展示）更适合 Spring Boot。系统需长期可维护、可追溯、可测试。

## 决策

采用**混合架构**：
- **Python 3.12 + FastAPI**：数据抓取、清洗、因子、regime、回测、新闻 LLM、研报生成。
- **PostgreSQL**：共享存储（Python 写、Java 读）。
- **Java 21 + Spring Boot + Vue 3**：管理后台、配置、Web 展示、Quartz 调度、飞书告警。
- **通信**：批量结果走共享库；按需计算由 Java 调 Python REST。
- **LLM 统一在 Python 内核**（openai 兼容 SDK），Java 不直接调 LLM。

## 备选方案

- **纯 Java**：生态弱（回测/指标库不足），开发慢。否决。
- **纯 Python**：量化效率高，但管理后台/权限/审计需另搭，长期工程化不足。部分采纳（作为内核）。
- **Java 直接调 LLM 做新闻/研报**：与新闻管线分离、双语言各配一套，复杂。否决。

## 影响

- 优点：各用所长、职责清晰、测试边界明确。
- 代价：两语言 + 跨语言通信与部署（Docker Compose）、契约需先冻结（DB schema + OpenAPI）。
- 约束：**LLM 不参与数值打分**，只做新闻情绪与研报解释；数值决策确定性可复现。
- 前置：Docker Desktop、Python 3.12；Maven 用 Wrapper。

## 相关

- 需求：`docs/requirements.md`
- 实现计划：`docs/implementation-plan.md`