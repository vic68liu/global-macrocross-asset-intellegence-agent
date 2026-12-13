# ADR-0002 · 数据模型双时间戳与 TimescaleDB

- 状态：Accepted
- 日期：2026-12-13
- 决策者：Architect
- 来源：对 `chatgpt-advice.txt` 的评审采纳（双时间戳、时序存储）

## 背景

宏观与行情数据存在两类时间：
- **as_of_date**：数据所属的期间/日期（例如 CPI 对应的月份）；
- **release_time**：数据实际对外公布的时刻。

若只用 as_of_date，回测会把「当时尚未公布」的数据喂给模型，产生**前视偏差（look-ahead bias）**。同时，行情/宏观是典型**时序数据**，查询多为「某序列按时间范围/滚动窗口」，需要时序友好的存储。

## 决策

1. **双时间戳**：宏观、行情、新闻等表统一保留 `as_of_date` 与 `release_time` 两列。
   - 回测与信号计算仅使用 `release_time ≤ 决策时点` 的记录。
   - 新闻同理：用发布/事件发生时间，而非抓取入库时间。
2. **启用 TimescaleDB**：在 PostgreSQL 上启用 `timescaledb` 扩展，对 `prices`、`macro_series` 等大表建立 hypertable（按时间分区），提升时序查询与聚合效率。
3. **数据质量字段**：来源 `source`、版本/修订标记、质量状态（缺口/异常）随记录保存，供下游过滤。
4. **Flyway 管理**：`CREATE EXTENSION IF NOT EXISTS timescaledb;` 与 hypertable 创建纳入版本化迁移（`schema/migration/`），只增不改。

## 备选方案

- **仅 as_of_date**：实现简单，但回测有前视偏差风险。否决。
- **普通 PostgreSQL 表 + 时间索引**：可行但时序聚合不如 hypertable；数据量增长后性能下降。作为降级方案保留。
- **独立时序库（InfluxDB 等）**：引入第二套存储与运维成本，跨语言共享不便。暂不采用。

## 影响

- schema 与所有数据写入链路需携带双时间戳；回测模块强制 `release_time` 过滤（对应测试 T-E1-07 / T-E1-08）。
- `docker-compose` 的 PostgreSQL 镜像需支持 TimescaleDB（如 `timescale/timescaledb`）。
- 迁移与本地开发需执行 extension 创建；生产同理。
- 与 ADR-0001 一致：Python 写入、Java 只读，共享同一时序库。

## 相关

- 需求：`docs/requirements.md` §4.1–4.4
- 实现计划：`docs/implementation-plan.md` P0/P1
- 测试：`docs/test-plan.md` T-E1-07、T-E1-08、T-E1-09