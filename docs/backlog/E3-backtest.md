# Epic E3 · 信号与回测（阶段 P3）

- 主责 Agent：Quant
- 目标：可信、可复现的回测与信号接口，杜绝未来函数与过拟合。

## Stories
| ID | 标题 | Owner | 依赖 | 测试 | 状态 |
|---|---|---|---|---|---|
| REQ-E3-001 | 回测引擎（vectorbt, walk-forward） | Quant | E2-003 | T-E3-05 | ✅ |
| REQ-E3-002 | 成本/滑点/印花税建模 | Quant | E3-001 | T-E3-02 | ✅ |
| REQ-E3-003 | T+1 / 涨跌停 / 停牌规则 | Quant | E3-001 | T-E3-03, T-E3-04 | ⬜ |
| REQ-E3-004 | 复权对齐 | Quant | E1-001 | T-E3-01 | ⬜ |
| REQ-E3-005 | 绩效指标与归因 | Quant | E3-001 | T-E3-07 | ⬜ |
| REQ-E3-006 | 防未来函数校验 | Quant | E3-001 | T-E3-01 | ⬜ |
| REQ-E3-007 | 可复现（固定参数同结果） | Quant | E3-001 | T-E3-06 | ⬜ |

## API（阶段一最小）
- `POST /compute/signals` · `POST /backtest` · `GET /signals`

## 出口标准
- [ ] 可一键复现；防未来函数绿；含成本收益更低；指标与手算一致；回测报告产物