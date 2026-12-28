from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers" / "2026"
Q_PATH = ROOT / "data" / "questions.json"

# 匹配 LaTeX 行内公式 \( ... \)（避开 \\(）
INLINE_PAREN_RE = re.compile(r"(?<!\\)\\\((.+?)(?<!\\)\\\)")
# 匹配 LaTeX 块公式 \[ ... \]（避开换行间距 \\[6pt]）
DISPLAY_BRACKET_RE = re.compile(r"(?<!\\)\\\[(.*?)(?<!\\)\\\]", re.DOTALL)
# 排查有没有直接写成普通括号 (\dim ...) 的情况
SUSPICIOUS_LITERAL_RE = re.compile(
    r"(?<!\\)\(\\(?:dim|sigma|alpha|beta|gamma|delta|varepsilon|mathbb|lbrace|in|ne|neq|perp|oplus|frac|lim|int|sum|ker|det|phi|varphi|lambda|mu|xi|theta)\b"
)
# 跳过 ```math 代码块
FENCE_RE = re.compile(r"(```math\s*\n.*?```)", re.DOTALL)


def convert_text(text: str) -> tuple[str, int, int]:
    """只转换代码块外的 \\(...\\) 和 \\[...\\]"""
    parts = FENCE_RE.split(text)
    total_paren = 0
    total_bracket = 0

    for i in range(0, len(parts), 2):
        seg = parts[i]

        def repl_bracket(m: re.Match) -> str:
            nonlocal total_bracket
            expr = m.group(1).strip()
            if not expr or re.fullmatch(r"-?\d+(?:\.\d+)?(?:pt|em|ex|mm|cm)", expr):
                return m.group(0)
            total_bracket += 1
            if "\\\\" in expr:
                return f"\n\n```math\n{expr}\n```\n\n"
            return f"\n\n$$\n{expr}\n$$\n\n"

        seg = DISPLAY_BRACKET_RE.sub(repl_bracket, seg)

        def repl_paren(m: re.Match) -> str:
            nonlocal total_paren
            expr = m.group(1).strip()
            if not expr:
                return m.group(0)
            total_paren += 1
            return f"${expr}$"

        seg = INLINE_PAREN_RE.sub(repl_paren, seg)
        # 压缩顺手产生的多余空行（最多保留 1 个空行）
        if total_bracket:
            seg = re.sub(r"\n{3,}", "\n\n", seg)
        parts[i] = seg

    return "".join(parts), total_paren, total_bracket


def main() -> None:
    files = sorted(p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md")
    fixed_files = 0
    sum_p = 0
    sum_b = 0
    literal_hits = []

    for p in files:
        raw = p.read_text(encoding="utf-8")
        new, np, nb = convert_text(raw)
        if np or nb:
            p.write_text(new, encoding="utf-8")
            fixed_files += 1
            sum_p += np
            sum_b += nb
            print(f"已修复: {p.relative_to(ROOT).as_posix()}  (\\(...\\)={np}, \\[...\\]={nb})")

        # 检查是否还残存普通括号 (\dim...)
        for idx, ln in enumerate(new.splitlines(), 1):
            if SUSPICIOUS_LITERAL_RE.search(ln):
                literal_hits.append(f"{p.relative_to(ROOT).as_posix()}:{idx} -> {ln.strip()[:80]}")

    print(f"\npapers 修复汇总：{fixed_files} 份文件，\\(...\\)={sum_p} 处，\\[...\\]={sum_b} 处")

    # 同步修复 data/questions.json（免得又要重跑分类）
    if Q_PATH.exists():
        qs = json.loads(Q_PATH.read_text(encoding="utf-8"))
        q_fixed = 0
        for q in qs:
            new_stem, np, nb = convert_text(q.get("stem", ""))
            if np or nb:
                q["stem"] = new_stem
                q_fixed += 1
        if q_fixed:
            Q_PATH.write_text(json.dumps(qs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"data/questions.json 同步修复：{q_fixed} 道题")

    if literal_hits:
        print(f"\n发现 {len(literal_hits)} 处疑似直接写成了普通括号 (\\cmd...)，需查看：")
        for h in literal_hits[:20]:
            print(" ", h)
    else:
        print("\n未发现任何疑似 (\\cmd...) 普通括号残留。")


if __name__ == "__main__":
    main()