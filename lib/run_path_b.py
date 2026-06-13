"""
run_path_b.py - Path B 执行入口
因子派: akshare 拉 8 因子 + 资金流 + LLM 辩论 → 输出决策卡
"""
import argparse
import sys
from pathlib import Path
from datetime import datetime

OUTPUT_DIR = Path(__file__).parent.parent / "output"


def generate_path_b(ticker: str, theme: str, depth: str = "deep", overwrite: bool = False) -> Path:
    """生成 Path B 决策卡"""
    timestamp = datetime.now().strftime("%Y-%m-%d")
    output_path = OUTPUT_DIR / f"{ticker}_path_b.md"

    # 防误覆盖: 已有完整决策卡 → 拒绝
    is_skeleton = "## 信念分档: [待 Judge 给出]" in output_path.read_text(encoding="utf-8") if output_path.exists() else True
    if output_path.exists() and not is_skeleton and not overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        raise FileExistsError(
            f"Path B 决策卡已存在且包含完整内容 ({existing_lines} 行): {output_path}\n"
            f"如需重新生成骨架, 请加 --force (会覆盖完整内容, 不可恢复)"
        )
    if output_path.exists() and not is_skeleton and overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        print("=" * 70)
        print(f"⚠️  警告: --force 模式将覆盖已有完整 Path B 决策卡")
        print(f"   路径: {output_path}")
        print(f"   现有行数: {existing_lines} (将被覆盖, 不可恢复)")
        print(f"   建议: 备份后再覆盖, 或先 cp {output_path} {output_path}.bak")
        print("=" * 70)

    skeleton = f"""# {ticker} - {theme} - Path B 决策卡 (因子派)

> 生成时间: {timestamp}
> 深度: {depth}
> 数据来源: akshare (8 因子 + 资金流 + 估值)

---

## 待填充

使用 prompts/path_b_factor_debate.md 中的 pro/con/judge 三方辩论 prompt,
输入 {ticker} ({theme}) 的因子数据, 跑出市场行为的最终判定。

### 跑法

1. 用 `akshare` 拉 {ticker} 的:
   - 8 因子: momentum_12m, momentum_6m, reversal_1w, reversal_1m, beta, size, amihud_illiq, max_ret_1m
   - 资金流: 北向持股变化, ETF 申赎, 大宗交易, 融资余额
   - 估值: PE_TTM, PB, EV/EBITDA + 5 年分位
2. 按 pro → con → judge 三阶段填充下方的决策卡

### 决策卡骨架

```markdown
## 信念分档: [待 Judge 给出]

## 8 因子得分矩阵
| 因子 | 数值 | 分位 | Pro 判定 | Con 判定 | Judge 最终 |
| 动量12m | ... | ... | ... | ... | ... |
| 动量6m | ... | ... | ... | ... | ... |
| 反转1w | ... | ... | ... | ... | ... |
| 反转1m | ... | ... | ... | ... | ... |
| beta | ... | ... | ... | ... | ... |
| size | ... | ... | ... | ... | ... |
| amihud_illiq | ... | ... | ... | ... | ... |
| max_ret_1m | ... | ... | ... | ... | ... |

## 资金流
| 指标 | 30 日 | 判定 |
| 北向净流入 | ... | ... |
| 北向持股变化 | ... | ... |
| ETF 申赎 | ... | ... |
| 大宗交易折价 | ... | ... |
| 融资余额变化 | ... | ... |

## 估值分位
| 指标 | 当前 | 5 年分位 | 判定 |
| PE_TTM | ... | ... | ... |
| PB | ... | ... | ... |
| EV/EBITDA | ... | ... | ... |

## 综合判定
- 因子综合: x/10
- 资金流综合: x/10
- 估值综合: x/10
- 风险综合: x/10

**Judge 信念分档: ...**
- 最强支持: ...
- 最强风险: ...

## 决策建议
- 入场点: ...
- 仓位: ...
- 跟踪点: ...
```

---

参考运行命令:
```bash
python lib/run_path_b.py {ticker} --theme "{theme}" --depth {depth}
```
"""
    output_path.write_text(skeleton, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ticker", help="股票代码, e.g. 600000.SH / 000001.SZ / 00700.HK")
    parser.add_argument("--theme", required=True, help="主题, e.g. 重组套利 / 困境反转 / 周期上行")
    parser.add_argument("--depth", default="deep", choices=["deep", "batch"])
    parser.add_argument("--force", action="store_true", help="覆盖已有完整决策卡 (会删除真实内容, 先备份)")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = generate_path_b(args.ticker, args.theme, args.depth, overwrite=args.force)
    print(f"Path B 骨架已生成: {out}")
