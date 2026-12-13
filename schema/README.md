# schema — SQL（DDL / Flyway 迁移 / seed）

数据库 schema 的**唯一源**，独立于任何语言目录。Python 写库、Java 读库共享此契约。

目录职责见 [`docs/structure.md`](../docs/structure.md)。

规划：
- `migration/` — Flyway 版本化 SQL（`V001__init.sql` …），**只增不改**
- `seed/` — 参考/种子数据
- `schema.sql` — 当前全量 schema 参考（以迁移链为准）

约定：
- Java Flyway 指向 `filesystem:../schema/migration`（本地）；Docker 挂载后同理。
- 启用 TimescaleDB（见 `docs/adr/0002-data-model-timescale.md`）。
- Owner：Architect。