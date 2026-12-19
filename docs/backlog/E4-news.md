# Epic E4 · 新闻 LLM（阶段 P4）

- 主责 Agent：Data / Quant
- 目标：中英新闻抓取→LLM 结构化情绪/事件，带规则裁剪，失败可降级。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E4-001 | LLM 结构化输出（summary/sentiment/event_type/impact/confidence） | Data | E1-006 | T-E4-01 | ✅ |
| REQ-E4-002 | 规则裁剪（情绪∈[-1,1]、数值边界） | Quant | E4-001 | T-E4-02 | ✅ |
| REQ-E4-003 | 事件分类枚举 | Data | E4-001 | T-E4-03 | ✅ |
| REQ-E4-004 | LLM 失败降级（跳过不计分，记录 flag） | Data | E4-001 | T-E4-04 | ✅ |
| REQ-E4-005 | 双语去重 + 数值不取自 LLM | Data | E4-001 | T-E4-05 | ✅ |
| REQ-E4-006 | 事件分类体系（Fed/中美/地缘/财政/央行/科技/企业） | Data | E4-001 | T-E4-06 | ✅ |
| REQ-E4-007 | 事实验证与可信度分级（官方/媒体/传闻） | Data | E4-001 | T-E4-07 | ✅ |
| REQ-E4-008 | Market Surprise（expected/actual/surprise） | Quant | E4-001 | T-E4-08 | ✅ |
| REQ-E4-009 | 事后跟踪（市场是否已消化事件） | Quant | E4-008 | T-E4-09 | ✅ |
| REQ-E4-010 | 去重防重复加分 | Data | E4-001 | T-E4-10 | ✅ |

## 技术要点
- LLM 统一在 Python 内核（openai 兼容 SDK）；结构化输出用 schema 校验。
- 情绪并入 TrendScore 时可开关/调权。

## 出口标准
- [ ] schema 合法；越界裁剪；失败降级不崩；抽样方向合理