"""
run_path_a.py - Path A 执行入口
方法论派: serenity 14 判据 + 10 红旗 逐条打分 + LLM 辩论 → 输出决策卡
"""
import argparse
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from serenity_loader import load_criteria_and_flags, format_for_prompt

OUTPUT_DIR = Path(__file__).parent.parent / "output"


def generate_path_a(ticker: str, theme: str, depth: str = "deep", overwrite: bool = False) -> Path:
    """
    生成 Path A 决策卡

    Args:
        ticker: 股票代码
        theme: 主题
        depth: deep | batch (deep = 完整 LLM 辩论, batch = 单 LLM 自辩论)
        overwrite: 强制覆盖已有文件 (默认 False, 防误覆盖)
    """
    data = load_criteria_and_flags()
    criteria_text = format_for_prompt(data)

    timestamp = datetime.now().strftime("%Y-%m-%d")
    output_path = OUTPUT_DIR / f"{ticker}_path_a.md"

    # 防误覆盖: 已有完整决策卡 → 拒绝 (用 "## 信念分档" 作为填充标记)
    is_skeleton = "## 信念分档: [待 Judge 给出]" in output_path.read_text(encoding="utf-8") if output_path.exists() else True
    if output_path.exists() and not is_skeleton and not overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        raise FileExistsError(
            f"Path A 决策卡已存在且包含完整内容 ({existing_lines} 行): {output_path}\n"
            f"如需重新生成骨架, 请加 --force (会覆盖完整内容, 不可恢复)"
        )
    if output_path.exists() and not is_skeleton and overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        print("=" * 70)
        print(f"⚠️  警告: --force 模式将覆盖已有完整 Path A 决策卡")
        print(f"   路径: {output_path}")
        print(f"   现有行数: {existing_lines} (将被覆盖, 不可恢复)")
        print(f"   建议: 备份后再覆盖, 或先 cp {output_path} {output_path}.bak")
        print("=" * 70)

    # 读取 prompt 模板
    prompt_template = (Path(__file__).parent.parent / "prompts/path_a_serenity_debate.md").read_text(encoding="utf-8")

    # TODO: 调用 LLM 跑 pro/con/judge 辩论
    # 当前先用模板生成骨架, 由调用者用 Claude 自身或外部 LLM 填充
    skeleton = f"""# {ticker} - {theme} - Path A 决策卡 (方法论派)

> 生成时间: {timestamp}
> 深度: {depth}
> 数据来源: serenity methodology §2.4 (14 判据) + §2.5 (10 红旗)

---

## 待填充

使用 prompts/path_a_serenity_debate.md 中的 pro/con/judge 三方辩论 prompt,
输入 {ticker} ({theme}) 的公开数据, 跑出 14 判据 + 10 红旗的最终判定。

### 14 判据 (从 serenity 动态加载)

{criteria_text}

### 跑法

1. 用 `akshare` 拉 {ticker} 的公司基本资料 (业务/市值/股本/营收/客户/订单)
2. 用 `WebSearch` 找 {ticker} 最近的公告/年报/IR 关键信息
3. 按 pro → con → judge 三阶段填充下方的决策卡

### 决策卡骨架

```markdown
## 信念分档: [待 Judge 给出]

## 14 判据最终判定

| # | 判据 | Pro 初判 | Judge 最终 | 关键证据 |
|---|---|---|---|---|
| C1 | 垄断/双寡头 | ... | ... | ... |
| C2 | 极小市值 vs 大 TAM | ... | ... | ... |
... (C1-C14)

## 10 红旗最终判定

| # | 红旗 | Pro 初判 | Judge 最终 | 关键证据 |
|---|---|---|---|---|
| R1 | ATM 增发稀释 | ... | ... | ... |
... (R1-R10)

## 辩论留痕
- 最强看多论据: ...
- 最强看空论据: ...
- Judge 折中: ...

## 决策建议
- 入场点: ...
- 仓位: ...
- 止损: ...
- 跟踪点: ...
```

---

参考运行命令:
```bash
python lib/run_path_a.py {ticker} --theme "{theme}" --depth {depth}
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
    out = generate_path_a(args.ticker, args.theme, args.depth, overwrite=args.force)
    print(f"Path A 骨架已生成: {out}")
    print(f"接下来用 LLM 填充辩论内容, 详见 prompts/path_a_serenity_debate.md")
