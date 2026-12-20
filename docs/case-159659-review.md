# 案例复核：159659 因子 → 结果（审计与修正）

来源：`docs/status.md` / `docs/status.html`（2026-12-19）。本文记录独立审计发现，
以及对应的代码修正与修正后的结果。原案例仍作为 PoC 保留，不追溯修改历史结论。

## 发现与修正

### 1) 宏观维度重复计权（已修正）

原案例把 `macro` 定义为 `(rates + usd) / 2`，但在求和时又同时计入 `rates` 与 `usd`
的贡献，等于把利率/美元的影响放大了约 3 倍。需求中的七个维度是
宏观/流动性/利率/美元/信用/新闻/技术（`docs/requirements.md`），宏观是独立维度，
不应由利率和美元合成。

修正：新增 `app/factors/signals.py`，`macro` 只来自真实宏观输入
（PMI/LPR/Shibor/DR007）；利率、美元各自为独立维度；缺失维度保留为 `None` 并由
`to_verify()` 报告。原案例缺少宏观数据，因此 `macro` 应为“待验证”，而不是
`(rates+usd)/2`。

修正后（剔除合成的 macro，保留 technical/rates/usd/credit）：

| 周期 | 分数 | 结论 |
| --- | --- | --- |
| short | 62.6 | bullish |
| medium | 51.1 | neutral |
| long | 49.0 | neutral |

对照原值：60.45 / 47.76 / 44.35。修正主要抬升了 short，并改变了 medium 的边界
位置（仍为中性但更接近中轴）。

### 2) QDII 的美元符号（已修正）

原模型把强美元一律视为风险压制。对人民币计价的 QDII，USDCNY 上行（人民币贬值）
会抬高人民币计价收益，两者方向相反。

修正：`usd_risk_signal()` 只表达风险方向；新增 `qdii_fx_translation()` 单独表达
汇率折算收益，二者不得合并进同一个评分。QDII 归因报告应分别列示“风险信号”和
“汇率折算”。

### 3) 技术因子是单日收益 z（已修正）

原案例 `technical = +0.714` 来自 1 日收益 z-score，却给了 short 周期最大权重 3.0，
噪声大且易均值回归。

修正：`technical_signal()` 改为多日、按波动率调整的动量
（`lookback=20` 的收益 / 波动率，`tanh` 压缩到 `[-1, 1]`）。

### 4) 置信度公式（非缺陷，已澄清）

公式为 `0.5·magnitude + 0.3·agreement + 0.2·coverage`。当结论为 `neutral` 时
`agreement` 按定义为 0（代码 `app/regime/decision.py` 的 `_agreement`），所以
medium/long 行省略的正是这个 0 项，并不是公式不一致。复核确认代码与文档一致。

## 验证

- `python-core/tests/test_signals.py` 固定了上述修正后的 159659 数值与标签。
- 全量 `pytest` 通过；新增文件通过 `ruff check`。

## 仍未解决（需要真实数据）

- 原案例缺少宏观（PMI/LPR/Shibor/DR007）、流动性（净流动性/北向/两融）、新闻数据。
- 缺少 159659 的 OHLCV 历史与独立回测产物，因此生产结论仍不可审计。
- 在补齐上述数据并完成 walk-forward 验证前，该案例只能作为交互展示，不构成交易建议。