---
name: cn-parallel-analysis
description: 双路并行股票分析 skill。给定任意 ticker + 主题, 同时跑两条独立 LLM 辩论路径 —— Path A (方法论派, serenity 14 判据 + 10 红旗) + Path B (因子派, akshare 8 因子 + 资金流 + 估值), 最后输出对比决策卡。触发场景: 双路分析 / 双路并行 / 方法论派 + 因子派 / 多空辩论 / 对比决策卡 / 投研决策 / 标的卡点 + 市场行为双重验证 / A 股深度研究 / 港股美股基本面+技术面联合诊断。
argument-hint: "<ticker> --theme <...> [--depth deep|batch] [--force]"
allowed-tools: Bash(*), Read, Write, Edit, WebSearch, WebFetch
---

# cn-parallel-analysis: 双路并行股票分析

**核心立场**: 单路径分析有结构性盲点, 1 个人做投资必须用**方法论派**和**因子派**两条独立路径同时跑, 对比结果找出一致性 / 差异点, 避免确认偏误。

**完全参数化**: skill 内不预设任何特定股票, ticker 和 theme 由调用者提供, 输出文件按 `{ticker}_{theme}_*.md` 命名。

## 适用场景

- 1 只票 / 主题已经过 行业资金流确认 (前一步)
- 需要做"基本面对不对 + 市场行为对不对"的双向验证
- 想要一份**辩论留痕**的决策卡, 不是简单的"买 / 不买"
- 想识别"两路都没覆盖"的盲区 (政策风险 / 流动性危机 / 黑天鹅)

## 何时调用

满足以下任一条件时调用本 skill:
- 用户给出一个 ticker + 主题, 要求做深度分析
- 用户说"用双路分析 X"、"用方法论派 + 因子派分析 X"、"做一份对比决策卡"
- 用户希望对已有 watchboard 事件打分卡叠加**质量 + 市场行为**两层验证
- 跨市场通用 (A 股 .SH/.SZ / 港股 .HK / 美股 .US, 因子部分对港美股可能不完整, 但方法论派通用)

## 工作流

```
输入: <ticker> --theme "<theme>" --depth <deep|batch>
  ↓
[Step 1] python3 lib/run_all.py <ticker> --theme "<theme>"
  ↓
  ├ Path A (方法论派)                          Path B (因子派)
  │  ├ 读 serenity/methodology.md §2.4+§2.5    │  ├ akshare 拉 8 因子
  │  ├ 抽取 14 判据 + 10 红旗 (动态)            │  ├ akshare 拉资金流
  │  ├ akshare 拉公司基本资料                    │  ├ akshare 拉估值分位
  │  ├ WebSearch 补公告/年报/IR                  │  └ pro/con/judge 辩论 (主题=市场行为)
  │  └ pro/con/judge 辩论 (主题=基本面质量)       │
  │                  ↓                                       ↓
  │            output/<ticker>_path_a.md             output/<ticker>_path_b.md
  │                  ↓                                       ↓
  │                  └──────────────┬────────────────────────┘
  ↓                                 ↓
[Step 2] python3 lib/run_comparison.py <ticker> --theme "<theme>"
                                 ↓
                          对比综合 (LLM synthesis)
                                 ↓
                    output/<ticker>_comparison.md
```

**最简调用 (一站式)**:

```bash
python3 lib/run_all.py <ticker> --theme "<theme>"
```

该命令一次生成三个骨架。LLM 填充完成后, 再单独跑 comparison 也可以 (但骨架已含 comparison 提示)。

## 关键设计

### Path A (方法论派) - 主题=基本面质量

- **工具**: serenity 14 判据 + 10 红旗 (从 `serenity/methodology.md` §2.4+§2.5 **动态加载**, 见 `lib/serenity_loader.py`; 环境变量 `SERENITY_METHODOLOGY_PATH` 自定义路径)
- **数据**:
  - akshare: 公司基本资料, 业务拆分, 财务数据, 客户/订单
  - WebSearch: 公告 / 年报 / IR / 调研纪要
- **辩论 prompt**: `prompts/path_a_serenity_debate.md` (pro/con/judge 三方)
- **辩论主题**: "这公司**质量**是否值得持有?"
- **输出**: `output/<ticker>_path_a.md`

### Path B (因子派) - 主题=市场行为

- **工具**: akshare 拉个股级因子 + 资金流
- **8 因子**: `momentum_12m`, `momentum_6m`, `reversal_1w`, `reversal_1m`, `beta`, `size`, `amihud_illiq`, `max_ret_1m`
- **资金流**: 北向持股变化, ETF 申赎, 大宗交易, 融资余额
- **估值分位**: PE_TTM / PB / EV/EBITDA + 5 年分位
- **辩论 prompt**: `prompts/path_b_factor_debate.md`
- **辩论主题**: "市场**行为**是否在支持买入?"
- **输出**: `output/<ticker>_path_b.md`

### 对比综合

- **输入**: Path A + Path B 两份决策卡
- **逻辑**: `prompts/comparison_synthesis.md` (一致性矩阵 + 综合判定)
- **关键反方机制**: 两路冲突 ≠ 标的差, 而是暴露方法论盲区
- **输出**: `output/<ticker>_comparison.md`

## 文件结构

```
cn-parallel-analysis/
├── SKILL.md                       # 本文件
├── README.md                      # 架构 + 复用说明
├── prompts/
│   ├── path_a_serenity_debate.md  # Path A 辩论 prompt 模板 ({ticker} {theme} 占位)
│   ├── path_b_factor_debate.md    # Path B 辩论 prompt 模板
│   └── comparison_synthesis.md    # 对比综合 prompt 模板
├── lib/
│   ├── serenity_loader.py         # 动态解析 14 判据 + 10 红旗
│   ├── run_path_a.py              # Path A 骨架生成
│   ├── run_path_b.py              # Path B 骨架生成
│   ├── run_comparison.py          # 对比决策卡生成 (含防误覆盖)
│   └── run_all.py                 # ⭐ 一站式编排 (推荐入口)
└── output/                        # 决策卡输出 (按 <ticker>_<theme> 命名)
    └── .gitkeep
```

## 输出规范

每个决策卡包含:

- 信念分档: 🔥 Fire Sale / ★★★ 强买 / ★★ 中等 / ★ 弱 / 放弃
- 14 判据 / 8 因子 命中矩阵
- pro/con 辩论留痕
- 入场点 / 仓位 / 止损 / 跟踪点

信念分档的语义:

| 分档 | 含义 | 仓位指导 |
|---|---|---|
| 🔥 Fire Sale | 极端错杀 + 高质量卡点 | 重仓 (信心高时) |
| ★★★ 强买 | 多判据命中 + 无红旗 | 标准仓位 |
| ★★ 中等 | 部分命中 + 少量红旗 | 轻仓试探 |
| ★ 弱 | 少判据命中 + 多红旗 | 观望 |
| 放弃 | 硬否决红旗命中 或 无任何判据命中 | 不买 |

## 防护机制 (重要!)

所有 4 个生成脚本都有**防误覆盖**逻辑:

- **默认行为**: 已存在完整内容 (非骨架标记) 时抛 `FileExistsError`, 拒绝覆盖
- **--force 模式**: 打印醒目警告 (行数 + 备份 cp 命令), 然后才覆盖
- **骨架标记**:
  - `path_a_skeleton.md`: 用 `## 信念分档: [待 Judge 给出]` 区分
  - `path_b_skeleton.md`: 同上
  - `comparison_skeleton.md`: 用 `## 待填充: 综合判定` 区分

骨架被覆盖安全, 完整内容被覆盖需要显式 `--force`。

## 边界

- **不输出精确 PT** — 因子派是"市场行为确认", 不是估值; 方法论派是"质量判断", 不是目标价
- **不替代持仓跟踪** — 入场后的事件跟踪走 `event-watchboard`
- **不替代主题建仓** — 多季度布局走 `cn-thesis-playbook`
- **不替代行业筛选** — 顶层 行业资金流过滤 在前一步 skill
- **A 股用本 skill, 美股/港股可参考但因子数据可能不完整** — akshare 主要覆盖 A 股, 跨市场需补充数据源

## 调用示例

### 1. 一站式 (推荐)

```bash
python3 lib/run_all.py 600000.SH --theme "困境反转"
```

### 2. 逐步执行

```bash
# Step 1: 生成 Path A 骨架
python3 lib/run_path_a.py 600000.SH --theme "困境反转"

# Step 2: 生成 Path B 骨架
python3 lib/run_path_b.py 600000.SH --theme "困境反转"

# Step 3: LLM 填充 (人工或 Claude 自身)

# Step 4: 生成对比决策卡
python3 lib/run_comparison.py 600000.SH --theme "困境反转"
```

### 3. 跨市场

```bash
# 港股
python3 lib/run_all.py 00700.HK --theme "AI 催化"

# 美股 (方法论派通用, 因子派数据可能不完整)
python3 lib/run_all.py AAPL.US --theme "硬件周期"
```

### 4. 重新生成 (强制覆盖)

```bash
# ⚠️  会删除已填充的决策卡, 先 cp 备份
python3 lib/run_all.py 600000.SH --theme "困境反转" --force
```

## 复用资产

- **判据/红旗**: [serenity methodology](https://github.com/serenity-research/methodology) §2.4 (14 判据) + §2.5 (10 红旗) — 通过 `lib/serenity_loader.py` 动态加载
- **因子计算**: 可结合 akshare 因子计算管线 (momentum / reversal / beta / size / illiquidity 等)
- **数据源**: akshare (Python lib, A 股主力) + WebSearch/WebFetch (跨市场补)
- **LLM 辩论参考结构**: TradingAgents (Tauric Research, arxiv 2412.20138) 的 bull_researcher / bear_researcher / research_manager 节点
