"""
run_comparison.py - 对比综合入口
读取 Path A + Path B 输出, 用 LLM synthesis 生成对比决策卡
"""
import argparse
import sys
from pathlib import Path
from datetime import datetime

OUTPUT_DIR = Path(__file__).parent.parent / "output"


def generate_comparison(ticker: str, theme: str, overwrite: bool = False) -> Path:
    """
    生成对比决策卡

    需要 Path A 和 Path B 决策卡已存在。

    Args:
        overwrite: 是否覆盖已有文件。默认 False — 如果对比决策卡已存在,
                  拒绝覆盖, 避免误删人工已写完的分析。需要重新生成时显式 --force。
    """
    path_a = OUTPUT_DIR / f"{ticker}_path_a.md"
    path_b = OUTPUT_DIR / f"{ticker}_path_b.md"
    output_path = OUTPUT_DIR / f"{ticker}_comparison.md"

    if not path_a.exists() or not path_b.exists():
        raise FileNotFoundError(f"需要先跑 Path A ({path_a}) 和 Path B ({path_b})")

    # 防误覆盖: 已存在 + 包含完整分析标记 (非骨架) + 未指定 --force → 拒绝
    is_skeleton = "## 待填充: 综合判定" in output_path.read_text(encoding="utf-8") if output_path.exists() else True
    if output_path.exists() and not is_skeleton and not overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        raise FileExistsError(
            f"对比决策卡已存在且包含完整内容 ({existing_lines} 行): {output_path}\n"
            f"如需重新生成骨架, 请加 --force (会覆盖完整内容, 不可恢复)"
        )

    # --force 已指定但有真实内容: 打印醒目警告
    if output_path.exists() and not is_skeleton and overwrite:
        existing_lines = len(output_path.read_text(encoding="utf-8").splitlines())
        print("=" * 70)
        print(f"⚠️  警告: --force 模式将覆盖已有完整决策卡")
        print(f"   路径: {output_path}")
        print(f"   现有行数: {existing_lines} (将被覆盖, 不可恢复)")
        print(f"   建议: 备份后再覆盖, 或先 cp {output_path} {output_path}.bak")
        print("=" * 70)

    timestamp = datetime.now().strftime("%Y-%m-%d")
    path_a_content = path_a.read_text(encoding="utf-8")
    path_b_content = path_b.read_text(encoding="utf-8")

    skeleton = f"""# {ticker} - {theme} - 对比决策卡

> 生成时间: {timestamp}
> 输入: path_a.md + path_b.md
> 综合: prompts/comparison_synthesis.md 中的对比逻辑

---

## Path A (方法论派) 摘要

{path_a_content[:500]}...

## Path B (因子派) 摘要

{path_b_content[:500]}...

## 待填充: 综合判定

按 prompts/comparison_synthesis.md 中的综合分析框架:

### 1. 一致性矩阵

```
场景                    路径 A   路径 B   综合判定
─────────────────────────────────────────
强一致 (双买)           ?       ?       ?
看长不看短              ?       ?       ?
看短不看长              ?       ?       ?
都看空但理由不同        ?       ?       ?
```

### 2. 关键差异点 (重点)

### 3. 两路都没看到的风险

### 4. 综合判定

- 路径一致性: ?
- 建议操作: ?
- 入场点: ?
- 仓位: ?
- 加仓条件: ?
- 减仓条件: ?

### 5. 跟踪点 (双路监控)

- [ ] Path A 关键事件: ?
- [ ] Path B 关键指标: ?

### 6. 综合留痕

- 最强支持: ?
- 最强风险: ?
- 综合置信度: ?

---

参考运行命令:
```bash
python lib/run_comparison.py {ticker} --theme "{theme}"
```
"""
    output_path.write_text(skeleton, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ticker", help="股票代码")
    parser.add_argument("--theme", required=True, help="主题")
    parser.add_argument("--force", action="store_true", help="覆盖已有对比决策卡 (会删掉已有分析)")
    args = parser.parse_args()

    out = generate_comparison(args.ticker, args.theme, overwrite=args.force)
    print(f"对比决策卡骨架已生成: {out}")
