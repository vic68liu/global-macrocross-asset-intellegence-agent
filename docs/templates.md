# 模板集合

## Epic 模板
```markdown
# Epic E<n> · <名称>

- 阶段：P<n>
- 主责 Agent：<name>
- 目标：<一句话>

## Features / Stories
| ID | 标题 | Owner | 依赖 | 状态 |
|---|---|---|---|---|
| REQ-E<n>-001 | | | | ⬜ |

## 出口标准
- [ ] 对应阶段门（docs/phase-gate.md）通过
```

## Story 模板
```markdown
## REQ-E<n>-<m> · <标题>

- Epic：E<n>  |  阶段：P<n>  |  优先级：<Must/Should/Could>
- Owner Agent：<name>
- 依赖：<REQ-...>
- 状态：⬜ Backlog

### 描述
<背景与目标>

### 验收标准（AC）
- AC1：<可测条件> → 测试 T-E<n>-<x>
- AC2：<可测条件> → 测试 T-E<n>-<y>

### 技术要点
<契约/接口/数据字段/注意点>

### DoD
- [ ] AC 全部通过且每个 AC 有自动化测试
- [ ] 与冻结契约一致
- [ ] 无密钥入库/入日志
- [ ] 文档已更新
```

## ADR 模板
```markdown
# ADR-<序号> · <决策标题>

- 状态：Proposed / Accepted / Superseded
- 日期：YYYY-MM-DD
- 决策者：Architect

## 背景
<要解决的问题与约束>

## 决策
<选择的方案>

## 备选方案
- 方案A：…（优缺点）
- 方案B：…（优缺点）

## 影响
<对架构/契约/依赖/风险的影响>
```

## 周报模板
```markdown
# 周报 · <YYYY-Www>

## 本周 Epic 进展
- E<n>：<Done>/<总> …

## 完成 / 进行 / 阻塞
- 完成：…
- 进行：…
- 阻塞：<原因 + 依赖>

## 质量
- 测试通过率：__%
- 覆盖率（整体/关键）：__% / __%
- 契约(ADR)变更：__ 次

## 风险 / 红旗
- …

## 需决策事项
- …

## 下周计划
- …
```