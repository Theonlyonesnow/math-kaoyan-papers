from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"

DISPLAYLIMITS_RE = re.compile(r"\\displaylimits(?![a-zA-Z])")
OIINT_RE = re.compile(r"\\oiint(?![a-zA-Z])")
EXTRA_OCR_RE = re.compile(
    r"\\mathcal\{A\}\s*\\bar\{A\}|\\lim\s*_\s*\{\.\.\}|(?<![a-zA-Z\\])[xn]\s*\\infty|(?<![a-zA-Z\\])x\s*0\^|f\s*\(\s*x\s*\)\s*-\s*\\infty"
)


def main() -> None:
    files = sorted(
        p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md"
    )
    fixed_files = 0
    total_dl = 0
    total_oiint = 0

    for p in files:
        raw = p.read_text(encoding="utf-8")
        new, n1 = DISPLAYLIMITS_RE.subn(r"\\limits", raw)
        new, n2 = OIINT_RE.subn(r"\\iint", new)
        if n1 or n2:
            p.write_text(new, encoding="utf-8")
            fixed_files += 1
            total_dl += n1
            total_oiint += n2
            print(
                f"已修复: {p.relative_to(ROOT).as_posix()} "
                f"(\\displaylimits={n1}, \\oiint={n2})"
            )

    print(f"\n宏替换完成：共修改 {fixed_files} 份文件（\\displaylimits={total_dl}, \\oiint={total_oiint}）")

    # 检查大连理工大学数学分析是否混入高等代数
    dlut = PAPERS_DIR / "2026" / "数学分析" / "大连理工大学.md"
    if dlut.exists():
        print("\n=== 检查 大连理工大学.md（数学分析）疑似串台位置 ===")
        for i, ln in enumerate(dlut.read_text(encoding="utf-8").splitlines(), 1):
            if "高等代数" in ln or ln.startswith("## "):
                print(f"  L{i}: {ln[:80]}")

    # 扫描丢 \to / 乱码公式
    print("\n=== 扫描疑似丢 \\to / 乱码公式 ===")
    hits = 0
    for p in files:
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if EXTRA_OCR_RE.search(ln):
                hits += 1
                print(f"  {p.relative_to(ROOT).as_posix()}:{i} -> {ln.strip()[:90]}")
    print(f"共命中 {hits} 处疑似丢 \\to / 乱码行。")


if __name__ == "__main__":
    main()