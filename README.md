[![SkillHub](https://img.shields.io/badge/SkillHub-32%2B%20Downloads-orange?style=flat-square)](https://skillhub.cn/skills/user_7e6ec712/cn-parallel-analysis) [![TRACE](https://img.shields.io/badge/TRACE%20Score-4.3%20%2F%205.0-brightgreen?style=flat-square)](https://skillhub.cn/skills/user_7e6ec712/cn-parallel-analysis) — **[👉 在 SkillHub 一键安装本 Skill](https://skillhub.cn/skills/user_7e6ec712/cn-parallel-analysis)**

# cn-parallel-analysis

双路并行股票分析 skill — **方法论派 (serenity) + 因子派 (akshare) → LLM 辩论 → 对比决策卡**。

完全参数化: 不预设任何特定股票, ticker 和 theme 由调用者提供, 输出按 `<ticker>_<theme>_*.md` 命名。

## 一句话定位

> 给定任意 ticker + 主题, 同时跑两条独立 LLM 辩论路径 (质量 / 市场行为), 对比输出**带辩论留痕的决策卡**。

## 文件结构

```
cn-parallel-analysis/
├── SKILL.md                    # Skill 入口 (Claude 自动调用)
├── README.md                   # 本文件 (架构)
├── prompts/                    # 辩论 prompt 模板 ({ticker} {theme} 占位)
│   ├── path_a_serenity_debate.md
│   ├── path_b_factor_debate.md
│   └── comparison_synthesis.md
├── lib/                        # 生成器脚本
│   ├── serenity_loader.py      # 动态解析 14 判据 + 10 红旗
│   ├── run_path_a.py           # Path A 骨架生成
│   ├── run_path_b.py           # Path B 骨架生成
│   ├── run_comparison.py       # 对比决策卡生成
│   └── run_all.py              # ⭐ 一站式编排
└── output/                     # 决策卡输出 (空目录, 运行后生成)
    └── .gitkeep
```

## 关键设计

### 为什么双路并行

- 单路径分析 = 单一视角的盲点
- 方法论派 (基本面质量) + 因子派 (市场行为) = 两套独立证据
- **一致** = 强信号; **不一致** = 重点研究对象 (反方机制)
- **两路冲突** = 暴露方法论盲区 (而非"标的有问题")

### Path A (方法论派)

| 维度 | 内容 |
|---|---|
| **主题** | 这公司**质量**是否值得持有? |
| **工具** | serenity 14 判据 + 10 红旗 (动态加载, 不硬编码) |
| **数据** | akshare 公司资料 + WebSearch 公告/年报/IR |
| **辩论** | pro/con/judge 三方围绕 serenity 判据展开 |
| **关键边界** | R5 红旗 "中国敞口" 是原则性硬否决, 命中即放弃 |

### Path B (因子派)

| 维度 | 内容 |
|---|---|
| **主题** | 市场**行为**是否在支持买入? |
| **工具** | akshare 拉 8 因子 + 资金流 + 估值分位 |
| **辩论** | pro/con/judge 围绕因子得分 + 资金流展开 |
| **关键边界** | 因子框架适用"持续性市场行为", 不适用"事件博弈" (应改用 watchboard) |

### 对比综合

- 信念分档对比 (两路是否一致)
- 核心论据差异 (为什么 A 看长 B 看短)
- "两路都没看到" 的风险 (政策 / 流动性 / 黑天鹅)
- 综合判定 (仓位 / 入场点 / 加减仓条件 / 跟踪点)

## 一致性矩阵 (参考)

| 场景 | 路径 A | 路径 B | 综合判定 |
|---|---|---|---|
| 强一致 (双买) | ★★★ | ★★★ | **强买** (标准仓位) |
| 看长不看短 | ★★★ | ✗ | **轻仓试探** + 等 B 转向 |
| 看短不看长 | ✗ | ★★★ | **短线机会** (不重仓) |
| 弱一致 (双中性) | ★★ | ★ | **观望** (等更明确信号) |
| 都看空但理由不同 | ✗ | ✗ | **放弃 / 切换工具** ⚠️ |
| 都看空但理由相同 | ✗ | ✗ | **放弃** (一致风险) |

> ⚠️ **重要**: "都看空但理由不同" 通常意味着**主题不适配当前双路框架**, 应切换到 `event-watchboard` 等专用工具, 而非简单放弃。

## 调用方式

### 1. 一站式 (推荐)

```bash
python3 lib/run_all.py <TICKER> --theme "<THEME>"
```

示例:
```bash
python3 lib/run_all.py 600000.SH --theme "困境反转"
python3 lib/run_all.py 000001.SZ --theme "周期上行"
python3 lib/run_all.py 00700.HK --theme "AI 催化"
```

### 2. 逐步执行

```bash
python3 lib/run_path_a.py <TICKER> --theme "<THEME>"
python3 lib/run_path_b.py <TICKER> --theme "<THEME>"
# (LLM 填充)
python3 lib/run_comparison.py <TICKER> --theme "<THEME>"
```

### 3. 强制覆盖 (会删除已填充内容, 先备份!)

```bash
python3 lib/run_all.py <TICKER> --theme "<THEME>" --force
```

## 防护机制

| 状态 | 行为 |
|---|---|
| 目标文件不存在 | 正常生成骨架 |
| 目标文件存在 + 是骨架 (有 `[待 Judge 给出]` 标记) | 正常覆盖 |
| 目标文件存在 + 是完整内容 | **拒绝覆盖**, 抛 `FileExistsError` |
| 加 `--force` | 打印警告 + 备份 cp 命令 + 覆盖 |

## 依赖

- [serenity methodology](https://github.com/serenity-research/methodology) — 14 判据 + 10 红旗 源 (通过 `SERENITY_METHODOLOGY_PATH` 环境变量指定路径)
- akshare (Python) — A 股数据主力; 跨市场需 WebSearch 补
- WebSearch / WebFetch — 跨市场数据补充

## 局限

- **不输出精确目标价** — 这是质量判断 + 市场行为确认, 不是估值
- **不替代持仓跟踪** — 持仓后用 `event-watchboard` (本工作流不覆盖)
- **不替代主题建仓** — 多季度布局用 `cn-thesis-playbook`
- **不替代行业筛选** — 顶层 行业资金流过滤 在前一步 skill
- **A 股因子数据最完整**, 港股/美股可参考但因子部分可能需要补数据源 (yfinance, tushare 海外版等)

## 后续增强方向

- [ ] 真实 akshare 数据自动拉取 (替代手工填入因子值)
- [ ] 接入 TradingAgents 多 agent 框架 (替代自辩论 pro/con)
- [ ] 信念分档 + 仓位自动映射 (替代 LLM 手动判断)
- [ ] watchboard 事件打分卡 联动 (Path A/B 弱 + watchboard 强 = 重组/事件型机会)
