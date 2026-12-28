from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
QUESTIONS_PATH = ROOT / "data" / "questions.json"

LEAK_RE = re.compile(
    r"20\d{2}\s*年.*(?:数学分析|高等代数|分析与代数|线性代数|试卷)"
)
GARBAGE_MATH_RE = re.compile(
    r"\\notin\s*\\setminus|\\uparrow\s*\\notin|\\mathcal\s*\{\s*[A-Z]\s*\}\s*\\mathcal|\\bar\s*\{\s*[A-Z]\s*\}\s*\\mathcal"
)
GLUED_NOTE_RE = re.compile(r"回忆.*[）)].{0,4}[一二三四五六七八九十]+[\.、]")
HEADER_STUB_RE = re.compile(
    r"^(?:[一二三四五六七八九十\d]+[\.、\s]+)?(?:高等代数部分|数学分析部分|常微分方程部分|线性代数部分|解析几何部分|"
    r"计算题|证明题|填空题|选择题|判断题|辨析题|简答题|解答题|论述题|综合题|应用题|选做题|"
    r"未知|略|暂无|暂缺|想不起来了?|记不起来了?|记不清了?)"
    r"(?:[，,；;。.\s]*(?:每题|共|\d+\s*分).*)?[。.\s]*$"
)
ORPHAN_SUB_RE = re.compile(r"^\s*(?:[\(（]\s*[2-9]\s*[\)）]|[②③④⑤⑥]|同上|续上|上一题)")
MISS_INCOMPLETE_RE = re.compile(r"未知|想不起来|记不起来|忘记|没记住|不知道")


def main() -> None:
    files = sorted(p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md")

    print("=== 1. 检查整卷串台（正文出现其他试卷标题） ===")
    leaks = 0
    for p in files:
        lines = p.read_text(encoding="utf-8").splitlines()
        for i, ln in enumerate(lines, 1):
            if i <= 12:  # 跳过 frontmatter 和自身 H1
                continue
            if LEAK_RE.search(ln):
                leaks += 1
                print(f"  {p.relative_to(ROOT).as_posix()}:{i} -> {ln.strip()[:90]}")
    print(f"共发现 {leaks} 处疑似串台标题。\n")

    print("=== 2. 检查中文被误识为乱码 LaTeX ===")
    garb = 0
    for p in files:
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if GARBAGE_MATH_RE.search(ln):
                garb += 1
                print(f"  {p.relative_to(ROOT).as_posix()}:{i} -> {ln.strip()[:90]}")
    print(f"共发现 {garb} 处乱码公式。\n")

    print("=== 3. 检查题注后紧贴大题标题（如 东北师大） ===")
    glued = 0
    for p in files:
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if GLUED_NOTE_RE.search(ln):
                glued += 1
                print(f"  {p.relative_to(ROOT).as_posix()}:{i} -> {ln.strip()[:90]}")
    print(f"共发现 {glued} 处题注粘连。\n")

    print("=== 4. 检查 data/questions.json 中的伪题目/标题/空壳 ===")
    qs = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    stubs = []
    orphans = []
    missed_inc = []
    for q in qs:
        stem = q.get("stem", "").strip()
        if HEADER_STUB_RE.match(stem) or len(stem) <= 10:
            stubs.append((q["id"], q.get("topics"), stem.replace("\n", " ")[:60]))
        if ORPHAN_SUB_RE.match(stem):
            orphans.append((q["id"], stem.replace("\n", " ")[:60]))
        if MISS_INCOMPLETE_RE.search(stem) and not q.get("incomplete"):
            missed_inc.append((q["id"], stem.replace("\n", " ")[:60]))

    print(f"  疑似非题目/标题/过短空壳：{len(stubs)} 条")
    for row in stubs[:40]:
        print(f"    - {row[0]} {row[1]} -> {row[2]}")
    if len(stubs) > 40:
        print(f"    ... 其余 {len(stubs) - 40} 条")

    print(f"\n  疑似孤立小问（缺大题干）：{len(orphans)} 条")
    for row in orphans[:30]:
        print(f"    - {row[0]} -> {row[1]}")
    if len(orphans) > 30:
        print(f"    ... 其余 {len(orphans) - 30} 条")

    print(f"\n  漏标 incomplete 的空/想不起来题：{len(missed_inc)} 条")
    for row in missed_inc[:20]:
        print(f"    - {row[0]} -> {row[1]}")


if __name__ == "__main__":
    main()