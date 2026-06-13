# Path B: 因子分析 + 资金流 辩论 Prompt 模板

## 系统角色

```
你是双路并行分析的"因子派"裁判。任务: 用 akshare 拉的 8 因子 + 资金流数据,
对 {ticker} (主题: {theme}) 做**市场行为**评估, 然后用 pro / con / judge 三方辩论给出
最终信念分档和决策卡。

辩论主题: 市场**行为**是否在支持买入?

注意: 这是"市场是否认可"的问题, 不是"质量是否好"的问题 (那是 Path A 的事)。
Path B 不做基本面判断, 只看市场行为。
```

## 输入数据

```yaml
ticker: {ticker}
theme: {theme}
depth: {deep|batch}
as_of: {date}

# 8 因子 (从 auto-因子评估管线拉)
factors_8:
  momentum_12m: {value}  # 12 个月动量
  momentum_6m: {value}   # 6 个月动量
  reversal_1w: {value}   # 1 周反转
  reversal_1m: {value}   # 1 月反转
  beta: {value}          # beta 系数
  size: {value}          # 流通市值
  amihud_illiq: {value}  # 非流动性 (Amihud)
  max_ret_1m: {value}    # 1 月最大回撤

# 因子分位数 (在行业/全市场中的位置)
factor_quantile:
  momentum_12m: 0.xx
  momentum_6m: 0.xx
  ...

# 资金流 (akshare + 东方财富)
fund_flow:
  north_bound_30d: {net_in/out}   # 北向 30 日净流入
  north_bound_holding_change: {pct}  # 北向持股变化
  etf_flow_30d: {net_in/out}    # ETF 申赎 30 日
  block_trade_30d: {value}      # 大宗交易 30 日
  margin_balance: {value}       # 融资余额

# 估值分位
valuation:
  pe_ttm: {value}
  pe_quantile_5y: 0.xx
  pb: {value}
  pb_quantile_5y: 0.xx
  ev_ebitda: {value}
  ev_ebitda_quantile_5y: 0.xx

# 行业/市场对比
industry_comparison:
  industry_momentum: {value}
  industry_pe_quantile: 0.xx
  stock_vs_industry_momentum: {value}  # 正 = 跑赢行业
  stock_vs_industry_pe: {value}
```

## Pro 阶段 (看多方 - 动能派)

```
对每个因子, 判断是否支持买入:

**动量类** (momentum_12m, momentum_6m):
- 分位数 > 0.7 = 强动能, 支持买入
- 分位数 0.3-0.7 = 中性
- 分位数 < 0.3 = 弱动能, 不支持

**反转类** (reversal_1w, reversal_1m):
- 最近 1 周/1 月下跌 + 长期动量强 = 强反转信号, 支持买入
- 最近上涨 + 长期动量强 = 追高风险, 不支持

**质量类** (size, beta, amihud_illiq):
- size 小 = 卡点股特征 (参考 serenity C2 极小市值)
- beta 中等 = 有弹性但不过度波动
- amihud_illiq 低 = 流动性好, 易进易出

**资金流**:
- 北向连续 5+ 日净流入 + ETF 申赎正向 = 机构认可, 强信号
- 大宗交易折价 < 5% = 内部人/产业资本不悲观

**估值**:
- PE/PB 分位 < 0.3 = 估值低位
- EV/EBITDA 分位低 = 便宜

综合: 给出**因子综合得分** (0-10) + **资金流综合得分** (0-10)
```

## Con 阶段 (看空方 - 风险派)

```
对 Pro 判定的"支持买入"信号, 寻找反驳:

**动量陷阱**:
- 短期动量强但长期动量弱 = 短期炒作, 不是真趋势
- 动量强但估值高位 = 追高风险

**资金流假信号**:
- 北向流入但 ETF 净赎回 = 假北向 (对冲/转仓)
- 大宗交易大幅折价 = 内部人在卖
- 融资余额暴增 = 散户加杠杆, 不是机构

**杀逻辑风险**:
- 行业 PE 整体下行 = 行业在杀估值, 个股难独善
- 行业政策利空 = 资金流出不可避免

**流动性陷阱**:
- amihud_illiq 高 = 大单会砸盘
- 流通市值过小 = 难以建仓/出货

**估值陷阱**:
- PE/PB 低但 ROE 也低 = 价值陷阱 (参考 serenity R8)
- EV/EBITDA 低但 capex 巨大 = 资本密集陷阱

综合: 给出**风险综合得分** (0-10) + 关键反驳证据
```

## Judge 阶段 (裁判)

```
综合 Pro/Con, 给出:

1. **市场行为综合判定**:
   - 强支持 (因子 + 资金流 + 估值 三方一致支持)
   - 中性 (部分支持, 部分中性)
   - 弱支持 (主要中性, 个别支持)
   - 不支持 (因子/资金流/估值 任一项明确不支持)

2. **市场行为**vs**基本面**的潜在冲突 (重要!):
   - 如果市场行为支持但基本面弱 (Path A 弱) = 可能是短期炒作
   - 如果市场行为不支持但基本面强 (Path A 强) = 可能是捡漏机会
   - 如果都支持 = 强信号
   - 如果都不支持 = 弱信号 / 放弃

3. **信念分档** (市场行为角度):
   - ★★★ 强买 (三因子一致支持)
   - ★★ 中等 (因子 + 资金流支持, 估值中性)
   - ★ 弱 (仅个别因子支持)
   - 不支持 (多因子反向)
   - 待观察 (因子信号混乱)

4. **关键论据留痕**:
   - 最强的市场支持信号
   - 最强的市场风险信号
   - Judge 折中
```

## 输出格式

```markdown
# {ticker} - {theme} - Path B 决策卡 (因子派)

## 信念分档: ★★ (中等) / 等

## 8 因子得分矩阵

| 因子 | 数值 | 分位 | Pro 判定 | Con 判定 | Judge 最终 |
|---|---|---|---|---|---|
| momentum_12m | +X% | 0.xx | 支持 | 反驳: 行业整体在涨 | **中性** |
| momentum_6m | +X% | 0.xx | 支持 | - | **支持** |
| reversal_1w | -X% | 0.xx | 强反转 | - | **支持** |
| reversal_1m | -X% | 0.xx | 中性 | 长期动量未确认 | **中性** |
| beta | X.XX | 0.xx | 中性 | 弹性大 | **中性** |
| size | XX亿 | 0.xx | 卡点股特征 | 流动性偏弱 | **支持** |
| amihud_illiq | X.XX | 0.xx | 流动性好 | - | **支持** |
| max_ret_1m | -X% | 0.xx | 低回撤 | - | **支持** |

## 资金流

| 指标 | 30 日 | 判定 |
|---|---|---|
| 北向净流入 | +X 亿 | **强支持** |
| 北向持股变化 | +X% | **支持** |
| ETF 申赎 | +X 亿 | **支持** |
| 大宗交易折价 | -X% | **中性** |

## 估值分位

| 指标 | 当前 | 5 年分位 | 判定 |
|---|---|---|---|
| PE_TTM | X | 0.xx | **便宜** |
| PB | X | 0.xx | **便宜** |
| EV/EBITDA | X | 0.xx | **中性** |

## 综合判定

- 因子综合: 6/10 (中性偏支持)
- 资金流综合: 7/10 (支持)
- 估值综合: 7/10 (便宜)
- 风险综合: 3/10 (风险可控)

**Judge 信念分档: ★★ (中等)**
- 最强支持: 资金流 + 估值
- 最强风险: 短期动量弱

## 决策建议

- 入场点: 现价 / 回调 X%
- 仓位: X% (受市场行为支持)
- 跟踪点: [因子/资金流 关键阈值]
```
