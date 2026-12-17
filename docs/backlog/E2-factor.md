# Epic E2 · 因子与 Regime（阶段 P2）

- 主责 Agent：Quant
- 目标：把宏观/跨资产/技术因子标准化，判定 regime，产出趋势评分。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E2-001 | 因子标准化（美元/利差/汇率/国内利率/VIX/北向/两融/技术） | Quant | E1-007 | T-E2-01 | ✅ |
| REQ-E2-002 | RegimeDetector（risk-on/off/中性） | Quant | E2-001 | T-E2-02 | ✅ |
| REQ-E2-003 | TrendScore 加权（宏观契合+技术+新闻） | Quant | E2-002 | T-E2-03 | ✅ |
| REQ-E2-004 | 置信度 + 失效条件输出 | Quant | E2-003 | T-E2-04 | ✅ |
| REQ-E2-005 | 缺失因子中性填充与标记 | Quant | E2-001 | T-E2-05 | ✅ |
| REQ-E2-006 | 因子权重可配置（factor_config） | Quant | E2-003 | T-E2-03 | ✅ |
| REQ-E2-007 | 传导规则引擎（加息/降息分类/收益率/美元/商品规则表） | Quant | E2-001 | T-E2-06 | ✅ |
| REQ-E2-008 | 流动性/信用/实际利率因子（Fed BS/TGA/RRP/M2、HY/IG OAS、TIPS） | Quant | E1-008 | T-E2-07 | ✅ |
| REQ-E2-009 | 行业/资金流中间层（板块相对强度、ETF 资金流、市场宽度） | Quant | E2-001 | T-E2-08 | ✅ |
| REQ-E2-010 | 多周期趋势（短/中/长）分别计算 | Quant | E2-003 | T-E2-09 | ✅ |
| REQ-E2-011 | 丰富输出（risk_level/drivers/reverse_risks/to_verify） | Quant | E2-004 | T-E2-10 | ⬜ |

## 出口标准
- [ ] 因子/regime 单测绿；对已知历史可解释；置信度范围与失效条件完整