from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
REPORT_PATH = ROOT / "_parsed" / "lint_report.md"

BAD_MACROS_RE = re.compile(
    r"\\(operatorname|rank|tr|diag|span|sgn|adj|Res|grad|rot|Vol|cov|Var|newcommand|def)(?![a-zA-Z])"
)
CTRL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
HTML_TAG_RE = re.compile(r"</?(?:sub|sup|b|i|u|br|font|span|div|p)\b[^>]*>", re.I)
MATRIX_RE = re.compile(
    r"\\begin\{(pmatrix|bmatrix|vmatrix|Vmatrix|Bmatrix|matrix)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)
MATH_FENCE_RE = re.compile(r"```math\s*\n(.*?)```", re.DOTALL)
DISPLAY_DOLLAR_RE = re.compile(r"\$\$(.*?)\$\$", re.DOTALL)
INLINE_DOLLAR_RE = re.compile(r"(?<!\\)\$(?!\$)([^$\n]+?)(?<!\\)\$(?!\$)")
LEFT_RE = re.compile(r"\\left(?![a-zA-Z])")
RIGHT_RE = re.compile(r"\\right(?![a-zA-Z])")
RAW_DOLLAR_RE = re.compile(r"(?<!\\)\$")
H2_NUM_RE = re.compile(r"^##\s*\d+[\.、]")
INLINE_BIG_Q_RE = re.compile(r"。\s*[一二三四五六七八九十]+[\.、]")
SUSPICIOUS_OCR_RE = re.compile(
    r":=\s*:|\\(?:bar|overline)\s*\{\s*\{?\s*\\Gamma\s*\}?\s*\}|忘\s*\$|等于\s*。|=\s*。|共有\s*类|维数为\s*。|\$\s+o\s*$|(?<=[\u4e00-\u9fff])\s+o\s*$"
)
RECALL_NOTE_RE = re.compile(
    r"忘|记不清|记不太清|不太记得|不记得|没记住|记不得|具体数据|数据不全|具体.{0,4}(?:忘了|不知|不详|记不清)"
    r"|巨麻烦|巨复杂|挺难|回忆不全|题目缺失|暂缺|待补|缺失|残缺|未回忆|不详|暂无"
    r"|大概是|好像是|似乎是|不确定|不太确定|只记得|类似.{0,8}题|考了一?道|一个.{0,10}(?:证明|计算|不等式|极限|积分)"
    r"|（?\s*略\s*）?$|^\s*\d+[\.、]\s*(?:（\d+分）|\(\d+分\))?\s*$"
)


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def snippet(line: str, limit: int = 80) -> str:
    s = line.strip().replace("|", "\\|")
    return s if len(s) <= limit else s[:limit] + "…"


def check_math_block(
    rel: str,
    block: str,
    start_line: int,
    add_issue,
) -> None:
    if len(LEFT_RE.findall(block)) != len(RIGHT_RE.findall(block)):
        add_issue("error", "left_right_unbalanced", rel, start_line, "块公式 \\left / \\right 不配对")

    for m in BAD_MACROS_RE.finditer(block):
        add_issue("warn", "bad_macro", rel, start_line + block.count("\n", 0, m.start()), f"禁用/未定义宏: \\{m.group(1)}")

    for m in MATRIX_RE.finditer(block):
        body = m.group(2)
        if "\\begin{" in body:
            continue  # 跳过嵌套矩阵避免误报
        rows = [r.strip() for r in re.split(r"\\\\", body)]
        rows = [r for r in rows if r]
        if len(rows) >= 2:
            counts = [len(re.findall(r"(?<!\\)&", r)) + 1 for r in rows]
            if len(set(counts)) > 1:
                ln = start_line + block.count("\n", 0, m.start())
                add_issue(
                    "error",
                    "matrix_col_mismatch",
                    rel,
                    ln,
                    f"{m.group(1)} 各行列数不一致: {counts}",
                )


def scan_file(path: Path, add_issue) -> None:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()

    if not raw.startswith("---\n"):
        add_issue("warn", "missing_frontmatter", rel, 1, "缺少 YAML Frontmatter")

    if not any(re.match(r"^#\s+\S+", ln) for ln in lines):
        add_issue("error", "missing_h1", rel, 1, "缺少 # 一级标题")

    if CTRL_CHAR_RE.search(raw):
        for i, ln in enumerate(lines, 1):
            if CTRL_CHAR_RE.search(ln):
                add_issue("error", "control_char", rel, i, f"存在不可见控制字符: {snippet(ln)}")

    if "\ufffd" in raw:
        for i, ln in enumerate(lines, 1):
            if "\ufffd" in ln:
                add_issue("error", "replacement_char", rel, i, f"存在乱码替换符: {snippet(ln)}")

    if raw.count("```math") > raw.count("```") // 2:
        add_issue("error", "unclosed_math_fence", rel, 1, "疑似存在未闭合的 ```math 代码块")

    # 1. 检查 ```math 块
    def _mask_fence(m: re.Match) -> str:
        check_math_block(rel, m.group(1), line_of(raw, m.start()), add_issue)
        return "\n" * m.group(0).count("\n")

    no_fence = MATH_FENCE_RE.sub(_mask_fence, raw)

    # 2. 检查 $$ 块
    def _mask_display(m: re.Match) -> str:
        ln = line_of(no_fence, m.start())
        # 判断是否和正文混在同一行
        ls = no_fence.rfind("\n", 0, m.start()) + 1
        le = no_fence.find("\n", m.end())
        if le == -1:
            le = len(no_fence)
        before = no_fence[ls:m.start()].strip()
        after = no_fence[m.end():le].strip()
        if (before and re.search(r"[\u4e00-\u9fff]", before)) or (
            after and re.search(r"[\u4e00-\u9fff]", after)
        ):
            add_issue("warn", "inline_display_dollar", rel, ln, "存在 $$ 与中文正文混在同一行")
        check_math_block(rel, m.group(1), ln, add_issue)
        return "\n" * m.group(0).count("\n")

    no_display = DISPLAY_DOLLAR_RE.sub(_mask_display, no_fence)

    # 逐行检查（跳过 Frontmatter）
    in_fm = False
    for i, ln in enumerate(no_display.splitlines(), 1):
        if i == 1 and ln.strip() == "---":
            in_fm = True
            continue
        if in_fm:
            if ln.strip() == "---":
                in_fm = False
            continue

        if "$$" in ln:
            add_issue("error", "unclosed_display_dollar", rel, i, f"存在孤立 $$: {snippet(ln)}")
            continue

        if HTML_TAG_RE.search(ln):
            add_issue("warn", "html_tag", rel, i, f"残留 HTML 标签: {snippet(ln)}")

        if H2_NUM_RE.match(ln):
            add_issue("warn", "h2_numbered_question", rel, i, f"普通题号疑似误标为 ## 标题: {snippet(ln)}")

        if INLINE_BIG_Q_RE.search(ln):
            add_issue("warn", "sticky_chinese_heading", rel, i, f"中文大题号疑似未换行: {snippet(ln)}")

        if SUSPICIOUS_OCR_RE.search(ln):
            add_issue("warn", "suspicious_ocr", rel, i, f"疑似 OCR 错字/丢下划线: {snippet(ln)}")

        if RECALL_NOTE_RE.search(ln):
            add_issue("info", "incomplete_recall", rel, i, f"回忆不全提示（后续 AI 解答需跳过）: {snippet(ln)}")

        # 抓只有题号+分值/几个字且没有任何数学符号的空壳题目
        if re.match(r"^(?:\d+[\.、]|[一二三四五六七八九十]+[\.、])\s*(?:[（(]\s*\d+\s*分\s*[）)])?\s*[\u4e00-\u9fff，。,\.\s]{0,14}$", ln) and "$" not in ln:
            if not re.search(r"计算题|证明题|填空题|选择题|判断题|解答题|论述题|综合题", ln):
                next_nonempty = ""
                for j in range(i, len(lines)):
                    cand = lines[j].strip()
                    if cand:
                        next_nonempty = cand
                        break
                is_leadin = bool(
                    next_nonempty
                    and (
                        "$" in next_nonempty
                        or next_nonempty.startswith("```math")
                        or re.match(r"^(?:[（(]\s*\d+\s*[）)]|[①②③④⑤⑥⑦⑧⑨⑩])", next_nonempty)
                    )
                )
                if not is_leadin:
                    add_issue("info", "possible_empty_question", rel, i, f"疑似题干过短/缺失: {snippet(ln)}")

        dollars = RAW_DOLLAR_RE.findall(ln)
        if len(dollars) % 2 == 1:
            add_issue("error", "odd_dollar", rel, i, f"奇数个 $: {snippet(ln)}")
            continue

        for m in INLINE_DOLLAR_RE.finditer(ln):
            expr = m.group(1)
            if expr != expr.strip():
                add_issue("error", "inline_dollar_space", rel, i, f"行内 $ 内侧有多余空格: ${expr}$")
            if "\\\\" in expr:
                add_issue("warn", "multiline_in_inline", rel, i, f"行内 $ 中含换行 \\\\: {snippet(ln)}")
            if len(LEFT_RE.findall(expr)) != len(RIGHT_RE.findall(expr)):
                add_issue("error", "left_right_unbalanced", rel, i, f"行内 \\left/\\right 不配对: ${expr}$")
            for bm in BAD_MACROS_RE.finditer(expr):
                add_issue("warn", "bad_macro", rel, i, f"行内禁用/未定义宏 \\{bm.group(1)}: {snippet(ln)}")


def main() -> None:
    issues: list[tuple[str, str, str, int, str]] = []
    counts: Counter[str] = Counter()
    by_level: Counter[str] = Counter()
    by_file: dict[str, list[tuple[str, str, int, str]]] = defaultdict(list)

    def add_issue(level: str, code: str, rel: str, line: int, msg: str) -> None:
        issues.append((level, code, rel, line, msg))
        counts[code] += 1
        by_level[level] += 1
        by_file[rel].append((level, code, line, msg))

    files = sorted(
        p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md"
    )
    for f in files:
        scan_file(f, add_issue)

    # 输出 Markdown 报告到 _parsed/lint_report.md
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    out: list[str] = [
        "# ZiiMath 题库自动体检报告",
        "",
        f"- 扫描文件数：**{len(files)}**",
        f"- 严重问题（error）：**{by_level['error']}**",
        f"- 警告/疑似 OCR（warn）：**{by_level['warn']}**",
        f"- 回忆不全提示（info）：**{by_level['info']}**",
        "",
        "## 按问题类型汇总",
        "",
        "| 类型 | 数量 |",
        "| :--- | ---: |",
    ]
    for code, cnt in counts.most_common():
        out.append(f"| `{code}` | {cnt} |")

    out.extend(["", "## 明细（按文件分组，先修 error 再修 warn）", ""])
    severity_order = {"error": 0, "warn": 1, "info": 2}
    for rel in sorted(
        by_file,
        key=lambda r: (min(severity_order[x[0]] for x in by_file[r]), -len(by_file[r]), r),
    ):
        items = sorted(by_file[rel], key=lambda x: (severity_order[x[0]], x[2]))
        out.append(f"### `{rel}`（{len(items)} 处）")
        out.append("")
        out.append("| 级别 | 行号 | 类型 | 说明 |")
        out.append("| :---: | :---: | :--- | :--- |")
        for level, code, ln, msg in items:
            out.append(f"| {level} | {ln} | `{code}` | {msg} |")
        out.append("")

    REPORT_PATH.write_text("\n".join(out), encoding="utf-8")

    print(f"扫描完成：{len(files)} 份文件")
    print(f"汇总：error={by_level['error']}, warn={by_level['warn']}, info={by_level['info']}")
    for code, cnt in counts.most_common():
        print(f"  - {code}: {cnt}")
    print(f"详细报告已保存到：{REPORT_PATH}")


if __name__ == "__main__":
    main()