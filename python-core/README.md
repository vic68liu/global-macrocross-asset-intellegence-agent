# python-core — Python 量化内核

数据抓取、因子、regime、回测、新闻 LLM、研报、FastAPI 接口。Python 3.12。

目录职责与分层规则见 [`docs/structure.md`](../docs/structure.md)。

规划中的子包（实现阶段创建）：
- `app/ingest` `app/store` `app/news` `app/agents`（Data）
- `app/factors` `app/regime` `app/backtest` `app/report` `app/api`（Quant）
- `tests/`

依赖：`pyproject.toml` + `uv.lock`（实现阶段生成）。