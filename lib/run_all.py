"""
run_all.py - 一站式编排: 生成 Path A + Path B + comparison 三个骨架

用法:
    python lib/run_all.py <ticker> --theme "<theme>" [--depth deep|batch] [--force]

设计:
    - 一键生成所有三个决策卡骨架
    - 默认防误覆盖 (已存在完整内容时跳过 + 报错)
    - --force 显式 opt-in 覆盖 (带醒目警告)
    - 输出文件按 ticker 命名, 不与任何特定股票耦合
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from run_path_a import generate_path_a
from run_path_b import generate_path_b
from run_comparison import generate_comparison

OUTPUT_DIR = Path(__file__).parent.parent / "output"


def run_all(ticker: str, theme: str, depth: str = "deep", force: bool = False) -> dict:
    """
    一键生成三个决策卡骨架

    Returns: {
        "path_a": {"status": "ok"|"skipped"|"error", "path": Path|None, "error": str|None},
        "path_b": {...},
        "comparison": {...}
    }
    """
    results = {}

    for key, fn, kwargs in [
        ("path_a", generate_path_a, {"ticker": ticker, "theme": theme, "depth": depth}),
        ("path_b", generate_path_b, {"ticker": ticker, "theme": theme, "depth": depth}),
        ("comparison", generate_comparison, {"ticker": ticker, "theme": theme, "overwrite": force}),
    ]:
        try:
            path = fn(**kwargs)
            results[key] = {"status": "ok", "path": path, "error": None}
        except FileExistsError as e:
            results[key] = {"status": "skipped", "path": None, "error": str(e).split("\n")[0]}
        except Exception as e:
            results[key] = {"status": "error", "path": None, "error": str(e)}

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="一站式生成双路并行分析决策卡 (Path A + Path B + comparison)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python lib/run_all.py 600000.SH --theme "困境反转"
  python lib/run_all.py 000001.SZ --theme "周期上行" --depth batch
  python lib/run_all.py 00700.HK --theme "AI 催化" --force
        """,
    )
    parser.add_argument("ticker", help="股票代码, e.g. 600000.SH / 000001.SZ / 00700.HK / AAPL.US")
    parser.add_argument("--theme", required=True, help="主题, e.g. 重组套利 / 困境反转 / 周期上行 / AI 催化")
    parser.add_argument("--depth", default="deep", choices=["deep", "batch"], help="deep=完整 LLM 三方辩论, batch=单 LLM 自辩论")
    parser.add_argument("--force", action="store_true", help="覆盖已有完整决策卡 (会删除真实内容, 先备份)")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = run_all(args.ticker, args.theme, args.depth, args.force)

    # 报告
    print()
    print("=" * 70)
    print(f"📊 双路并行决策卡生成结果: {args.ticker} (主题: {args.theme})")
    print("=" * 70)
    print()

    status_icons = {"ok": "✅", "skipped": "⏭️ ", "error": "❌"}
    status_labels = {"ok": "已生成", "skipped": "已跳过 (防误覆盖)", "error": "错误"}

    for key, label in [("path_a", "Path A (方法论派)"), ("path_b", "Path B (因子派)"), ("comparison", "对比综合")]:
        r = results[key]
        icon = status_icons.get(r["status"], "?")
        label_status = status_labels.get(r["status"], r["status"])
        if r["path"]:
            print(f"  {icon} {label:<20} {label_status}: {r['path']}")
        else:
            print(f"  {icon} {label:<20} {label_status}")
            if r["error"]:
                print(f"     └─ {r['error']}")

    print()
    print("=" * 70)
    print("📋 下一步: 用 LLM 填充骨架 (Path A → Path B → comparison)")
    print("=" * 70)
    print()
    print("  1️⃣  读 prompts/path_a_serenity_debate.md 跑 Path A pro/con/judge 辩论")
    print("       → 填入 output/{}_path_a.md".format(args.ticker))
    print()
    print("  2️⃣  读 prompts/path_b_factor_debate.md 跑 Path B pro/con/judge 辩论")
    print("       → 填入 output/{}_path_b.md".format(args.ticker))
    print()
    print("  3️⃣  读 prompts/comparison_synthesis.md 跑对比综合")
    print("       → 填入 output/{}_comparison.md".format(args.ticker))
    print()
    print("  💡 提示: 可以直接让 Claude (我) 用对话上下文填充, 不需要外部 LLM")
    print()
