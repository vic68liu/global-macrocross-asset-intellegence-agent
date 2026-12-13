# openapi — API 契约

语言中立的接口契约（OpenAPI）。冻结后 Data/Backend/Frontend 依此并行开发。

目录职责见 [`docs/structure.md`](../docs/structure.md)。

- 由 Architect 冻结与维护；变更需 ADR。
- Backend 实现、Frontend 消费、QA 用 schemathesis 做契约测试（T-E5-05）。

阶段一最小接口（已写入 `openapi.yaml`，OpenAPI 3.0.3）：
`GET /health` · `GET /signals` · `POST /compute/signals` · `POST /backtest` · `GET /jobs/{jobId}`（以冻结版本为准）。