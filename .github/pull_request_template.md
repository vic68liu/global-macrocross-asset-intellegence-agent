## 变更说明
<!-- 一句话说明本 PR 做了什么 -->

关联需求（REQ）：REQ-E<epic>-<num>
对应测试（T-E*）：T-E<epic>-<num>

## 影响的契约
- [ ] 无
- [ ] DB schema（`schema/`）
- [ ] OpenAPI（`openapi/`）
> 若有契约变更：已更新 ADR（`docs/adr/`）并获 Architect 认可。

## 验收标准（AC）对照
- [ ] AC1：… （测试：T-E…）
- [ ] AC2：… （测试：T-E…）

## 验证方式
- [ ] 单元测试通过
- [ ] 集成测试通过（compose/Testcontainers）
- [ ] 契约校验通过
- [ ] 手动/截图/日志（如有）

## Done 定义（DoD）
- [ ] 每个 AC 有自动化测试且通过
- [ ] 与冻结契约一致
- [ ] 无密钥入库/入日志
- [ ] `docs/traceability.md` 已回填 REQ↔测试↔PR
- [ ] 文档已更新（README/ADR/CHANGELOG）

## AI 生成声明
- 生成方式：opencode agent
- Agent：<orchestrator|pm|architect|data|quant|backend|frontend|qa-devops>
- 人工复核：<已复核 / 待复核>

## 自检清单
- [ ] 只改动本 agent 所有权目录（跨域改动已说明）
- [ ] PR 规模合理（尽量 < 400 行）
- [ ] 遵循 Conventional Commits