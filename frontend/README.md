# frontend — Vue 3 管理界面

Vue 3 + Vite + Element Plus。管理后台：标的配置、因子权重、信号看板、研报详情、任务日志、飞书配置。

目录职责与分层规则见 [`docs/structure.md`](../docs/structure.md)。

- 源码在 `src/`（实现阶段创建）；`dist/` 构建产物不入库。
- 消费后端 `/api/*`，以 `openapi/` 契约为准。