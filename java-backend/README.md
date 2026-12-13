# java-backend — Java Spring Boot 后端

管理/展示/调度/告警：JPA 读库、REST、Spring Security、Quartz、飞书。Java 21 + Maven Wrapper。

目录职责与分层规则见 [`docs/structure.md`](../docs/structure.md)。

注意：
- **SQL 迁移不在本目录**，统一放在顶层 `schema/`（Flyway 通过 `filesystem:../schema/migration` 读取）。
- 构建产物 `target/` 不入库。

规划：`src/main/java`、`src/main/resources`（实现阶段创建），`pom.xml` + `mvnw`。