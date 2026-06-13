"""
serenity_loader.py
从 serenity/methodology.md 动态加载 14 条好卡点判据 + 10 项红旗
不硬编码, 方法论更新时自动同步

路径配置:
    - 优先读取环境变量 SERENITY_METHODOLOGY_PATH
    - 未设置时使用默认路径 ~/.claude/skills/serenity/methodology.md
"""
import os
import re
from pathlib import Path

SERENITY_METHODOLOGY = Path(
    os.environ.get(
        "SERENITY_METHODOLOGY_PATH",
        str(Path.home() / ".claude/skills/serenity/methodology.md"),
    )
)


def load_criteria_and_flags() -> dict:
    """
    解析 methodology.md, 提取:
    - 14 条好卡点判据 (从 §2.4 表)
    - 10 项红旗 (从 §2.5 表)
    返回 dict: {"criteria_14": [...], "red_flags_10": [...]}
    """
    if not SERENITY_METHODOLOGY.exists():
        raise FileNotFoundError(f"serenity methodology not found: {SERENITY_METHODOLOGY}")

    content = SERENITY_METHODOLOGY.read_text(encoding="utf-8")

    # 提取 §2.4 14 条好卡点判据 (表格行)
    criteria = []
    in_criteria_section = False
    for line in content.split("\n"):
        if "### 2.4" in line or "好卡点判据" in line:
            in_criteria_section = True
            continue
        if in_criteria_section and line.startswith("### 2.5"):
            in_criteria_section = False
            break
        if in_criteria_section and line.strip().startswith("| ") and not line.strip().startswith("|---|") and not line.strip().startswith("| #"):
            parts = [p.strip() for p in line.split("|") if p.strip()]
            if len(parts) >= 3 and parts[0].isdigit():
                criteria.append({
                    "id": f"C{parts[0]}",
                    "name": parts[1],
                    "description": parts[2] if len(parts) > 2 else "",
                })

    # 提取 §2.5 10 项红旗 (表格行)
    # 红旗表结构: | 红旗 | 例子 | id | 强度 |
    # 与判据表不同, 红旗表第 1 列是名称 (文字, 非数字), 第 3 列才是 id, 第 4 列是强度
    # 因此用"强度列含关键字"做语义判断, 鲁棒性更强
    flags = []
    in_flags_section = False
    for line in content.split("\n"):
        if "### 2.5" in line or "红旗排除" in line:
            in_flags_section = True
            continue
        if in_flags_section and line.startswith("### 2.6"):
            in_flags_section = False
            break
        if in_flags_section and line.strip().startswith("| ") and not line.strip().startswith("|---|") and not line.strip().startswith("| 红旗"):
            parts = [p.strip() for p in line.split("|") if p.strip()]
            # 4 列结构 + 强度列含关键字 = 红旗数据行
            if len(parts) >= 4 and any(kw in parts[3] for kw in ["硬否决", "高", "中", "降级", "原则性"]):
                flags.append({
                    "id": f"R{len(flags) + 1}",  # 用顺序编号, 避免 id 列为空时缺失
                    "name": parts[0],
                    "example": parts[1] if len(parts) > 1 else "",
                    "tweet_id": parts[2] if len(parts) > 2 else "",
                    "strength": parts[3] if len(parts) > 3 else "中",
                })

    return {
        "criteria_14": criteria[:14],  # 截断到 14 条
        "red_flags_10": flags[:10],   # 截断到 10 条
    }


def format_for_prompt(data: dict) -> str:
    """格式化为可直接注入 LLM prompt 的 markdown 文本"""
    lines = ["## 14 条好卡点判据 (serenity §2.4)"]
    for c in data["criteria_14"]:
        lines.append(f"- **{c['id']}** {c['name']}: {c['description']}")
    lines.append("")
    lines.append("## 10 项红旗 (serenity §2.5)")
    for f in data["red_flags_10"]:
        lines.append(f"- **{f['id']}** [{f['strength']}] {f['name']}")
    return "\n".join(lines)


if __name__ == "__main__":
    # 自测
    data = load_criteria_and_flags()
    print(f"加载了 {len(data['criteria_14'])} 条判据, {len(data['red_flags_10'])} 条红旗")
    print(format_for_prompt(data))
