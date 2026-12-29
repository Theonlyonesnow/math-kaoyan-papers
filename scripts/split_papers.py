"""Split MinerU-parsed full.md files into per-school Markdown papers.

Reads _parsed/<folder>/full.md, skips cover & TOC, splits by numbered headings,
recovers missing OCR headings using TOC + section-reset heuristics, cleans minor
artifacts, copies referenced images, writes YAML frontmatter, generates README
indexes, and prints a concise quality-check summary.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARSED_ROOT = PROJECT_ROOT / "_parsed"
PAPERS_ROOT = PROJECT_ROOT / "papers" / "2026"

SOURCES = [
    {
        "year": 2026,
        "subject": "数学分析",
        "parsed_dir": PARSED_ROOT / "2026各高校数学分析真题",
        "out_dir": PAPERS_ROOT / "数学分析",
    },
    {
        "year": 2026,
        "subject": "高等代数",
        "parsed_dir": PARSED_ROOT / "2026各高校高等代数真题",
        "out_dir": PAPERS_ROOT / "高等代数",
    },
]

HEADING_RE = re.compile(r"^#{1,6}\s+(\d+)\s+(.+?)\s*$")
TOC_ENTRY_RE = re.compile(r"^(\d+)\s+(.+?)(?:[\s.．…·]+\d+)?\s*$")
TITLE_SPLIT_RE = re.compile(r"^(.+?)\s*2026\s*年\s*(.+?)\s*$")
FIRST_SECTION_RE = re.compile(r"^#{1,6}\s*一\s*[、.．]")
IMG_REF_RE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)(\))")
PAGE_NUM_RE = re.compile(r"^\s*(?:[-—–]\s*)?\d{1,3}(?:\s*[-—–])?\s*$")
PAGE_CN_RE = re.compile(r"^\s*第\s*\d+\s*页(?:\s*/\s*共\s*\d+\s*页)?\s*$")
WATERMARK_RE = re.compile(
    r"(?:公众号|微信号|扫码|二维码|版权所有|关注我们|闲鱼|咸鱼|淘宝店铺)"
)
INVALID_FILENAME_CHARS_RE = re.compile(r'[\\/:*?"<>|]')
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
INLINE_DD_LINE_RE = re.compile(r"\$\$(.+?)\$\$")
SINGLE_MATH_RE = re.compile(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)")
PRIME_SUP_RE = re.compile(
    r"([A-Za-z])<sup>([′'’]+)</sup>"
)
SHORT_MATH_SUP_RE = re.compile(
    r"\b([A-Za-z0-9]+)<sup>([A-Za-z0-9+\-−nrt]+)</sup>"
)
HTML_TAG_RE = re.compile(r"</?(?:sub|sup)\b[^>]*>", re.IGNORECASE)
QUESTION_START_RE = re.compile(
    r"^(?:[一二三四五六七八九十]+[、.．]|\d{1,2}[、.．]\s*|\(\d+\)|（\d+）)"
)
OPERATORNAME_RE = re.compile(r"\\operatorname\s*\*?\s*\{\s*([^{}]+?)\s*\}")
STD_LATEX_OPERATORS = {
    "lim",
    "limsup",
    "liminf",
    "sup",
    "inf",
    "max",
    "min",
    "sin",
    "cos",
    "tan",
    "cot",
    "sec",
    "csc",
    "arcsin",
    "arccos",
    "arctan",
    "sinh",
    "cosh",
    "tanh",
    "ln",
    "log",
    "exp",
    "det",
    "dim",
    "ker",
    "deg",
    "gcd",
    "arg",
    "hom",
    "Pr",
}
CASES_ARRAY_RE = re.compile(
    r"\\left\s*\\\{\s*\\begin\{array\}\s*\{[lcr| ]+\}(.*?)\\end\{array\}\s*(?:\\right\s*\.)?",
    re.S,
)
SINGLE_ARRAY_OPEN_RE = re.compile(r"\\begin\{array\}\s*\{[lcr| ]+\}")
INLINE_STUCK_Q_RE = re.compile(
    r"([。；！？.;!?\$）\)])([ \t]+)(?=(?:[1-9]\d?)\.\s+[\u4e00-\u9fff])"
)
INLINE_STUCK_CN_RE = re.compile(
    r"([。；！？.;!?])([ \t]*)(?=[一二三四五六七八九十]+[、.．]\s*)"
)
NUMBERED_HEADING_RE = re.compile(r"^#{2,3}\s*(\d+[\.、]\s*.+)$")
NONSTD_OPERATOR_RE = re.compile(
    r"\\(rank|tr|diag|span|sgn|adj|Res|grad|rot|Vol|cov|Var)(?![a-zA-Z])"
)
OLD_INLINE_DELIM_RE = re.compile(r"\\\((.+?)\\\)", re.S)
OLD_DISPLAY_DELIM_RE = re.compile(r"\\\[(.+?)\\\]", re.S)
SUBQ_DD_RE = re.compile(r"^([（(]\d+[）)])\s*(\$\$.+?\$\$)\s*$")
MULTILINE_ENV_RE = re.compile(
    r"\\\\|\\begin\{(?:array|pmatrix|bmatrix|vmatrix|Vmatrix|cases|matrix)\}"
)
CJK_TO_DOLLAR_RE = re.compile(r"([\u4e00-\u9fff])(\$(?!\$))")
DOLLAR_TO_CJK_RE = re.compile(r"((?<!\$)\$)([\u4e00-\u9fff])")

# Fix known typos in source PDF TOC/headings
SCHOOL_ALIASES: Dict[str, str] = {
    "福州师范大学": "福建师范大学",
}

# Verified manual OCR patches (applied after auto-normalization so re-runs keep them)
MANUAL_PATCHES: Dict[str, List[Tuple[str, str]]] = {
    "高等代数/上海大学.md": [
        (
            "```math\nA = \\left( \\begin{array}{c c c c c c}",
            "2. 设\n\n```math\nA = \\left( \\begin{array}{c c c c c c}",
        ),
        (
            "U∗ 是 U 的共轭转置",
            "$U^*$ 是 $U$ 的共轭转置",
        ),
        (
            "\n\n , 其中 $r =",
            "\n\n其中 $r =",
        ),
        (
            "\n\n, 其中 $r =",
            "\n\n其中 $r =",
        ),
    ],
    "高等代数/山东大学_线性代数与常微分方程.md": [
        (
            "$y \\ : = \\ : y \\left( x \\right)$",
            "$y = y(x)$",
        ),
    ],
    "高等代数/江西师范大学.md": [
        (
            "的逆矩阵 = 。",
            "的逆矩阵 = ____。",
        ),
        (
            "{ } & { } & { } & { } & { a _{n - 1} } & { }",
            "{ } & { b _{n - 1} } & { } & { } & { a _{n - 1} } & { }",
        ),
        (
            "的行列式等于\n",
            "的行列式等于 ____。\n",
        ),
        (
            "4. 设集合 $P = \\lbrace A$ 是4 阶复矩阵 $\\mid A ^{2} = 0 \\rbrace$ ，那么把集合 P 中的矩阵等价分类共有类。",
            "4. 设集合 $P = \\lbrace A \\text{ 是 4 阶复矩阵} \\mid A^2 = 0 \\rbrace$，那么把集合 $P$ 中的矩阵等价分类共有 ____ 类。",
        ),
        (
            "4. 设集合 $P = \\lbrace  A$ 是4 阶复矩阵 $\\mid A ^{2} = 0 \\rbrace$ ，那么把集合 P 中的矩阵等价分类共有类。",
            "4. 设集合 $P = \\lbrace A \\text{ 是 4 阶复矩阵} \\mid A^2 = 0 \\rbrace$，那么把集合 $P$ 中的矩阵等价分类共有 ____ 类。",
        ),
        (
            "则 W 的维数为 。",
            "则 $W$ 的维数为 ____。",
        ),
    ],
}


@dataclass
class Paper:
    num: int
    raw_title: str
    school: str
    paper_subject: str
    base_subject: str
    year: int
    body_lines: List[str] = field(default_factory=list)
    filename: str = ""
    rel_path: str = ""
    recovered: bool = False
    image_count: int = 0
    char_count: int = 0
    line_count: int = 0


def parse_toc(lines: List[str]) -> Tuple[Dict[int, str], int]:
    """Parse TOC entries and return (toc_map, first_body_line_index)."""
    in_toc = False
    toc: Dict[int, str] = {}
    first_body_idx = 0

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped == "## 目录":
            in_toc = True
            continue
        if in_toc:
            m_head = HEADING_RE.match(stripped)
            if m_head and "2026" in m_head.group(2):
                first_body_idx = idx
                break
            m_toc = TOC_ENTRY_RE.match(stripped)
            if m_toc:
                toc[int(m_toc.group(1))] = m_toc.group(2).strip()

    return toc, first_body_idx


def parse_title(raw_title: str, base_subject: str) -> Tuple[str, str]:
    """Extract (school, paper_subject) from a title like '华中科技大学 2026 年数学分析'."""
    cleaned = re.sub(r"\s+", " ", raw_title).strip()
    m = TITLE_SPLIT_RE.match(cleaned)
    if not m:
        return cleaned, base_subject

    school = m.group(1).strip()
    # Normalize ASCII parens to full-width for consistent filenames
    school = school.replace("(", "（").replace(")", "）")
    # Remove spaces right before full-width parentheses
    school = re.sub(r"\s+（", "（", school)
    school = SCHOOL_ALIASES.get(school, school)

    subj = m.group(2).strip()
    subj = re.sub(r"试卷$", "", subj).strip() or base_subject
    return school, subj


def make_filename(school: str, paper_subject: str, base_subject: str) -> str:
    """Keep <school>.md for standard subject, else <school>_<paper_subject>.md."""
    base_name = school if paper_subject == base_subject else f"{school}_{paper_subject}"
    safe = INVALID_FILENAME_CHARS_RE.sub("_", base_name).strip()
    return f"{safe}.md"


def clean_html_and_control(text: str) -> Tuple[str, Dict[str, int]]:
    """Remove NUL/control bytes and convert/strip MinerU sub/sup HTML tags."""
    counts = {"control_chars": 0, "prime_sup": 0, "math_sup": 0, "html_stripped": 0}

    text, n = CONTROL_CHARS_RE.subn("", text)
    counts["control_chars"] = n

    # f<sup>′</sup> -> $f'$, f<sup>′′</sup> -> $f''$
    def _prime_repl(m: re.Match[str]) -> str:
        primes = m.group(2).replace("′", "'").replace("’", "'")
        return f"${m.group(1)}{primes}$"

    text, n = PRIME_SUP_RE.subn(_prime_repl, text)
    counts["prime_sup"] = n

    # R<sup>3</sup> -> $R^{3}$, e<sup>x</sup> -> $e^{x}$, 2<sup>n</sup> -> $2^{n}$
    def _math_sup_repl(m: re.Match[str]) -> str:
        exp = m.group(2).replace("−", "-")
        return f"${m.group(1)}^{{{exp}}}$"

    text, n = SHORT_MATH_SUP_RE.subn(_math_sup_repl, text)
    counts["math_sup"] = n

    # Strip remaining <sub>/</sub>/<sup>/</sup> tags (e.g. wrapping Chinese text)
    text, n = HTML_TAG_RE.subn("", text)
    counts["html_stripped"] = n

    return text, counts


def _tighten_latex_braces(expr: str) -> str:
    """Safely remove MinerU extra spaces around ^ { ... } and _ { ... } inside math."""
    # Only target script braces without touching \begin{array}{r} or \operatorname*{lim}
    expr = re.sub(r"\^\s*\{\s*([^{}]*?)\s*\}", r"^{\1}", expr)
    expr = re.sub(r"_\s*\{\s*([^{}]*?)\s*\}", r"_{\1}", expr)
    return expr


def _strip_outer_braces_once(expr: str) -> str:
    """If expr is enclosed in a single balanced {...} pair, unwrap it once."""
    s = expr.strip()
    if not (s.startswith("{") and s.endswith("}")):
        return s
    depth = 0
    for i, ch in enumerate(s):
        if ch == "{" and (i == 0 or s[i - 1] != "\\"):
            depth += 1
        elif ch == "}" and (i == 0 or s[i - 1] != "\\"):
            depth -= 1
            if depth == 0 and i < len(s) - 1:
                return s  # Not a single outer pair
    return s[1:-1].strip()


def _replace_operatorname(text: str) -> Tuple[str, int]:
    """Replace \\operatorname / \\operatorname* with GitHub MathJax-compatible commands."""
    count = 0

    def _repl(m: re.Match[str]) -> str:
        nonlocal count
        count += 1
        name = re.sub(r"\s+", "", m.group(1))
        if name in STD_LATEX_OPERATORS:
            return f"\\{name}"
        return f"\\mathrm{{{name}}}"

    return OPERATORNAME_RE.sub(_repl, text), count


def _convert_cases_arrays(text: str) -> Tuple[str, int]:
    """Convert \\left\\{\\begin{array}{ll}...\\end{array}\\right. to \\begin{cases}...\\end{cases}."""
    count = 0

    def _repl(m: re.Match[str]) -> str:
        nonlocal count
        inner = m.group(1)
        if r"\begin{array}" in inner:
            return m.group(0)
        count += 1
        return f"\\begin{{cases}}{inner}\\end{{cases}}"

    return CASES_ARRAY_RE.sub(_repl, text), count


def _strip_single_cell_arrays(text: str) -> Tuple[str, int]:
    """Strip \\begin{array}{r} { ... } \\end{array} shells that contain no \\\\ or &."""
    count = 0
    out: List[str] = []
    pos = 0
    end_token = r"\end{array}"

    while pos < len(text):
        m = SINGLE_ARRAY_OPEN_RE.search(text, pos)
        if not m:
            out.append(text[pos:])
            break
        start = m.start()
        body_start = m.end()
        end_pos = text.find(end_token, body_start)
        if end_pos == -1:
            out.append(text[pos:])
            break
        inner = text[body_start:end_pos]
        # Skip if nested array, multi-row (\\), or multi-column (&)
        if r"\begin{array}" in inner or r"\\" in inner or "&" in inner:
            out.append(text[pos:body_start])
            pos = body_start
            continue
        unwrapped = _strip_outer_braces_once(inner)
        out.append(text[pos:start])
        out.append(unwrapped)
        pos = end_pos + len(end_token)
        count += 1

    return "".join(out), count


def normalize_mathjax_macros(text: str) -> Tuple[str, Dict[str, int]]:
    """Apply GitHub MathJax compatibility fixes and return replacement counts."""
    counts = {
        "operatorname": 0,
        "nonstd_ops": 0,
        "cases_converted": 0,
        "single_array_stripped": 0,
    }
    text, counts["operatorname"] = _replace_operatorname(text)
    text, counts["nonstd_ops"] = NONSTD_OPERATOR_RE.subn(r"\\mathrm{\1}", text)
    text = text.replace(r"\displaylimits", r"\limits").replace(r"\oiint", r"\iint")
    text, counts["cases_converted"] = _convert_cases_arrays(text)
    text, counts["single_array_stripped"] = _strip_single_cell_arrays(text)
    return text, counts


def _replace_braces_in_math(expr: str) -> Tuple[str, int]:
    """Replace \\{ and \\} with \\lbrace and \\rbrace inside math so GFM won't eat them."""
    n_l = expr.count(r"\{")
    n_r = expr.count(r"\}")
    if n_l:
        expr = re.sub(r"\\\{(?=[A-Za-z])", r"\\lbrace ", expr)
        expr = expr.replace(r"\{", r"\lbrace")
    if n_r:
        expr = re.sub(r"\\\}(?=[A-Za-z])", r"\\rbrace ", expr)
        expr = expr.replace(r"\}", r"\rbrace")
    return expr, n_l + n_r


def _add_cjk_dollar_spaces(text: str) -> Tuple[str, int]:
    """Add a single space between CJK characters and inline $ delimiters (outside math)."""
    # Only touch lines outside fenced ```math blocks
    out_lines: List[str] = []
    in_fence = False
    total = 0

    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue
        # Protect $$ tokens temporarily
        tmp = line.replace("$$", "\x02DD\x02")
        # Walk inline $...$ pairs so we only add spaces OUTSIDE the $ pair
        parts: List[str] = []
        last = 0
        for m in re.finditer(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", tmp):
            before = tmp[last : m.start()]
            math_span = m.group(0)
            after_start = m.end()
            # If char right before $ is CJK, insert space
            if before and re.match(r"[\u4e00-\u9fff]", before[-1]):
                before += " "
                total += 1
            parts.append(before)
            parts.append(math_span)
            # If char right after $ is CJK, insert space
            if after_start < len(tmp) and re.match(r"[\u4e00-\u9fff]", tmp[after_start]):
                parts.append(" ")
                total += 1
            last = after_start
        parts.append(tmp[last:])
        rebuilt = "".join(parts).replace("\x02DD\x02", "$$")
        out_lines.append(rebuilt)

    return "\n".join(out_lines), total


def normalize_latex_and_spacing(text: str) -> Tuple[str, Dict[str, int]]:
    """Normalize GFM-compatible LaTeX delimiters, math fences, braces, and spacing."""
    counts = {
        "inline_promoted": 0,
        "math_fences": 0,
        "lbrace_rbrace": 0,
        "cjk_dollar_spaces": 0,
    }

    # Step 0: Convert legacy \(...\) -> $...$ and \[...\] -> standalone $$...$$
    text = OLD_INLINE_DELIM_RE.sub(lambda m: f"${m.group(1).strip()}$", text)
    text = OLD_DISPLAY_DELIM_RE.sub(lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text)

    # Step 1: Handle lines where $$...$$ is mixed with prose or sub-question numbers on the same line
    new_lines: List[str] = []
    for line in text.splitlines():
        m_subq = SUBQ_DD_RE.match(line)
        if m_subq:
            inner = _tighten_latex_braces(m_subq.group(2)[2:-2].strip())
            new_lines.extend([m_subq.group(1), "", "$$", inner, "$$", ""])
            continue
        if "$$" in line and line.strip() != "$$":
            if re.match(r"^\s*\$\$(.+?)\$\$\s*$", line):
                inner = re.match(r"^\s*\$\$(.+?)\$\$\s*$", line).group(1).strip()
                new_lines.extend(["", "$$", _tighten_latex_braces(inner), "$$", ""])
                continue

            def _mixed_repl(m: re.Match[str]) -> str:
                inner = _tighten_latex_braces(m.group(1).strip())
                if len(inner) > 60 or MULTILINE_ENV_RE.search(inner):
                    return f"\n\n$$\n{inner}\n$$\n\n"
                return f"${inner}$"

            replaced = INLINE_DD_LINE_RE.sub(_mixed_repl, line)
            new_lines.extend(replaced.splitlines())
        else:
            new_lines.append(line)

    text = "\n".join(new_lines)

    # Step 2: Ensure blank lines around standalone $$...$$ display blocks
    text = re.sub(r"([^\n])\n(\s*\$\$\s*\n)", r"\1\n\n\2", text)
    text = re.sub(r"(\n\s*\$\$\s*)\n([^\n])", r"\1\n\n\2", text)

    # Step 3: Trim inner spaces of inline $...$, tighten braces, replace \{/\},
    # and promote inline $...$ containing \\ or matrix/cases envs to display blocks
    def _inline_repl(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if not inner:
            return ""
        inner = _tighten_latex_braces(inner)
        inner, n_br = _replace_braces_in_math(inner)
        inner = inner.strip()
        counts["lbrace_rbrace"] += n_br
        if MULTILINE_ENV_RE.search(inner):
            counts["inline_promoted"] += 1
            return f"\n\n$$\n{inner}\n$$\n\n"
        return f"${inner}$"

    text = SINGLE_MATH_RE.sub(_inline_repl, text)

    # Step 4: Tighten braces, replace \{/\}, and convert \\ blocks to ```math fences
    def _block_repl(m: re.Match[str]) -> str:
        inner = _tighten_latex_braces(m.group(1).strip())
        inner, n_br = _replace_braces_in_math(inner)
        counts["lbrace_rbrace"] += n_br
        if MULTILINE_ENV_RE.search(inner):
            counts["math_fences"] += 1
            return f"\n\n```math\n{inner}\n```\n\n"
        return f"$$\n{inner}\n$$"

    text = re.sub(r"\$\$\s*\n(.*?)\n\s*\$\$", _block_repl, text, flags=re.S)

    # Step 5: Add space between CJK characters and inline $ delimiters
    text, n_sp = _add_cjk_dollar_spaces(text)
    counts["cjk_dollar_spaces"] = n_sp

    # Step 6: Split inline-stuck numbered questions and Chinese section headers
    text = INLINE_STUCK_Q_RE.sub(r"\1\n\n", text)
    text = INLINE_STUCK_CN_RE.sub(r"\1\n\n", text)

    # Step 7: Demote mis-labeled ## / ### numbered questions, ensure blank lines
    out_lines: List[str] = []
    in_fence = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            if not in_fence and out_lines and out_lines[-1].strip():
                out_lines.append("")
            out_lines.append(line)
            in_fence = not in_fence
            continue
        if in_fence:
            out_lines.append(line)
            continue
        m_num_h = NUMBERED_HEADING_RE.match(s)
        if m_num_h:
            line = m_num_h.group(1)
            s = line.strip()
        if out_lines and out_lines[-1].strip():
            prev = out_lines[-1].strip()
            if s.startswith("#") or prev.startswith("#") or prev.startswith("```"):
                out_lines.append("")
            elif QUESTION_START_RE.match(s) and prev != "$$":
                out_lines.append("")
        out_lines.append(line)

    text = "\n".join(out_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip(), counts


def clean_body_lines(lines: List[str]) -> Tuple[str, Dict[str, int]]:
    """Remove stray page numbers, watermark lines, control bytes, HTML tags, and normalize GFM/LaTeX."""
    cleaned: List[str] = []
    for line in lines:
        r = line.rstrip()
        if PAGE_NUM_RE.match(r) or PAGE_CN_RE.match(r):
            continue
        if WATERMARK_RE.search(r):
            continue
        cleaned.append(r)

    text = "\n".join(cleaned)
    text, counts = clean_html_and_control(text)
    text, mj_counts = normalize_mathjax_macros(text)
    counts.update(mj_counts)
    text, sp_counts = normalize_latex_and_spacing(text)
    counts.update(sp_counts)
    return text, counts


def rewrite_and_copy_images(
    text: str, parsed_dir: Path, out_images_dir: Path
) -> Tuple[str, int]:
    """Copy referenced local images to out_images_dir and rewrite links to images/<name>."""
    copied = 0

    def _replace(match: re.Match[str]) -> str:
        nonlocal copied
        prefix, target, suffix = match.group(1), match.group(2), match.group(3)
        if target.startswith(("http://", "https://", "data:")):
            return match.group(0)
        src = (parsed_dir / target).resolve()
        if not src.exists():
            return match.group(0)
        out_images_dir.mkdir(parents=True, exist_ok=True)
        dst = out_images_dir / src.name
        if not dst.exists():
            shutil.copy2(src, dst)
        copied += 1
        return f"{prefix}images/{src.name}{suffix}"

    new_text = IMG_REF_RE.sub(_replace, text)
    return new_text, copied


def split_single_source(
    cfg: dict,
) -> Tuple[List[Paper], Dict[int, str], List[Paper], Dict[str, int]]:
    """Split one full.md into Paper objects. Returns (papers, toc, recovered_papers, cleanup_counts)."""
    year: int = cfg["year"]
    base_subject: str = cfg["subject"]
    parsed_dir: Path = cfg["parsed_dir"]
    out_dir: Path = cfg["out_dir"]
    md_path = parsed_dir / "full.md"
    total_counts = {
        "control_chars": 0,
        "prime_sup": 0,
        "math_sup": 0,
        "html_stripped": 0,
        "operatorname": 0,
        "cases_converted": 0,
        "single_array_stripped": 0,
    }

    if not md_path.exists():
        raise FileNotFoundError(f"Missing {md_path}")

    lines = md_path.read_text(encoding="utf-8", errors="replace").splitlines()
    toc, first_body_idx = parse_toc(lines)

    # Locate all strict numbered paper headings in the body
    markers: List[Tuple[int, int, str]] = []  # (line_idx, num, raw_title)
    for idx in range(first_body_idx, len(lines)):
        m = HEADING_RE.match(lines[idx].strip())
        if m and "2026" in m.group(2):
            markers.append((idx, int(m.group(1)), m.group(2).strip()))

    papers: List[Paper] = []
    recovered: List[Paper] = []

    for i, (start_idx, num, raw_title) in enumerate(markers):
        end_idx = markers[i + 1][0] if i + 1 < len(markers) else len(lines)
        body_lines = lines[start_idx + 1 : end_idx]

        # Check if a TOC number is missing immediately after `num`
        next_num = markers[i + 1][1] if i + 1 < len(markers) else num + 1
        missing_nums = [
            m for m in sorted(toc) if num < m < next_num
        ]

        if missing_nums:
            # Heuristic: split on the first `## 一[、.]` reset inside the merged block
            split_at: Optional[int] = None
            for offset, ln in enumerate(body_lines):
                if offset > 3 and FIRST_SECTION_RE.match(ln.strip()):
                    split_at = offset
                    break

            if split_at is not None and len(missing_nums) == 1:
                m_num = missing_nums[0]
                m_title = toc[m_num]

                school, p_subj = parse_title(raw_title, base_subject)
                papers.append(
                    Paper(
                        num=num,
                        raw_title=raw_title,
                        school=school,
                        paper_subject=p_subj,
                        base_subject=base_subject,
                        year=year,
                        body_lines=body_lines[:split_at],
                    )
                )

                m_school, m_subj = parse_title(m_title, base_subject)
                rec_paper = Paper(
                    num=m_num,
                    raw_title=m_title,
                    school=m_school,
                    paper_subject=m_subj,
                    base_subject=base_subject,
                    year=year,
                    body_lines=body_lines[split_at:],
                    recovered=True,
                )
                papers.append(rec_paper)
                recovered.append(rec_paper)
                continue

        school, p_subj = parse_title(raw_title, base_subject)
        papers.append(
            Paper(
                num=num,
                raw_title=raw_title,
                school=school,
                paper_subject=p_subj,
                base_subject=base_subject,
                year=year,
                body_lines=body_lines,
            )
        )

    # Write output files
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove old generated .md files to keep output deterministic
    for old_md in out_dir.glob("*.md"):
        old_md.unlink()

    out_images_dir = out_dir / "images"
    used_names: Dict[str, int] = {}

    for paper in papers:
        fname = make_filename(paper.school, paper.paper_subject, base_subject)
        if fname in used_names:
            used_names[fname] += 1
            stem = fname[:-3]
            fname = f"{stem}_{used_names[fname]}.md"
        else:
            used_names[fname] = 1
        paper.filename = fname
        paper.rel_path = f"{base_subject}/{fname}"

        body_text, counts = clean_body_lines(paper.body_lines)
        for k, v in counts.items():
            total_counts[k] = total_counts.get(k, 0) + v
        body_text, img_count = rewrite_and_copy_images(
            body_text, parsed_dir, out_images_dir
        )
        # Apply verified manual OCR patches if any
        patch_key = f"{base_subject}/{fname}"
        for old_str, new_str in MANUAL_PATCHES.get(patch_key, []):
            if old_str in body_text:
                body_text = body_text.replace(old_str, new_str)
        paper.image_count = img_count
        paper.char_count = len(body_text)
        paper.line_count = len(body_text.splitlines())

        frontmatter = (
            "---\n"
            f"year: {paper.year}\n"
            f"subject: {paper.paper_subject}\n"
            f"school: {paper.school}\n"
            "source: 考生回忆版整理\n"
            "status: 未校对\n"
            "---\n\n"
            f"# {paper.school} {paper.year} 年{paper.paper_subject}\n\n"
        )
        (out_dir / fname).write_text(frontmatter + body_text + "\n", encoding="utf-8")

    return papers, toc, recovered, total_counts


def _read_frontmatter_field(md_path: Path, field: str, default: str = "") -> str:
    """Read a single field from YAML frontmatter without loading the whole file body."""
    if not md_path.exists():
        return default
    with md_path.open("r", encoding="utf-8", errors="replace") as f:
        first = f.readline()
        if first.strip() != "---":
            return default
        for _ in range(25):
            ln = f.readline()
            if not ln or ln.strip() == "---":
                break
            if ln.startswith(f"{field}:"):
                return ln.split(":", 1)[1].strip().strip('"').strip("'")
    return default


def build_index_tables(all_papers: Dict[str, List[Paper]], link_prefix: str) -> str:
    """Build Markdown tables grouped by subject with real YAML frontmatter status & model."""
    parts: List[str] = []
    for subject, papers in all_papers.items():
        parts.append(f"## {subject}（共 {len(papers)} 份）\n")
        parts.append("| 序号 | 学校 | 科目 | 状态 | 校对模型 | 链接 |")
        parts.append("| :---: | :--- | :--- | :---: | :--- | :--- |")
        for p in papers:
            target = f"{link_prefix}{subject}/{p.filename}"
            encoded = quote(target, safe="/:._-()")
            md_path = PAPERS_ROOT / subject / p.filename
            status = _read_frontmatter_field(md_path, "status", "未校对")
            model = _read_frontmatter_field(md_path, "proofread_model", "-")
            model_cell = f"`{model}`" if model and model != "-" else "-"
            parts.append(
                f"| {p.num} | {p.school} | {p.paper_subject} | {status} | {model_cell} | [{p.filename}]({encoded}) |"
            )
        parts.append("")
    return "\n".join(parts)


def write_readmes(all_papers: Dict[str, List[Paper]]) -> None:
    """Write papers/<year>/README.md from real frontmatter (does not overwrite root README.md)."""
    total = sum(len(v) for v in all_papers.values())
    counts_str = "、".join(f"{subj} {len(ps)} 份" for subj, ps in all_papers.items())

    year_readme = (
        f"# {PAPERS_ROOT.name} 年各高校数学考研真题索引\n\n"
        f"> 本目录共收录 **{total}** 份试卷（{counts_str}），状态与校对模型自动同步自每份试卷的 YAML Frontmatter。\n\n"
        + build_index_tables(all_papers, "./")
    )
    (PAPERS_ROOT / "README.md").write_text(year_readme, encoding="utf-8")


def run_formula_health_check(all_papers: Dict[str, List[Paper]]) -> List[str]:
    """Scan all generated papers for \\ufffd, control chars, odd $, HTML tags, and MathJax macros."""
    ufffd_files: List[str] = []
    ctrl_files: List[str] = []
    odd_dollar_files: List[str] = []
    html_files: List[str] = []
    unmatched_lr: List[str] = []
    macro_hits: Dict[str, int] = {}
    check_macros = [
        r"\operatorname",
        r"\newcommand",
        r"\def",
        r"\xymatrix",
        r"\mathbbm",
        r"\cancel",
        r"\bold",
        r"\mathscr",
    ]
    bs_dollar_count = 0
    lead_ws_count = 0
    trail_ws_count = 0

    for subject, papers in all_papers.items():
        for p in papers:
            path = PAPERS_ROOT / subject / p.filename
            text = path.read_text(encoding="utf-8")
            body = re.sub(r"^---.*?---\s*", "", text, flags=re.S)
            label = f"{subject}/{p.filename}"

            if "\ufffd" in body:
                ufffd_files.append(f"{label} ({body.count(chr(0xFFFD))})")
            if CONTROL_CHARS_RE.search(body):
                ctrl_files.append(label)
            no_esc = body.replace(r"\$", "")
            no_fence = re.sub(r"```math.*?```", "", no_esc, flags=re.S)
            no_dd = re.sub(r"\$\$.*?\$\$", "", no_fence, flags=re.S)
            if no_dd.count("$") % 2 == 1:
                odd_dollar_files.append(f"{label} ($={no_dd.count('$')})")
            for im in re.finditer(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", no_dd):
                inner = im.group(1)
                if inner != inner.lstrip():
                    lead_ws_count += 1
                if inner != inner.rstrip():
                    trail_ws_count += 1
            if HTML_TAG_RE.search(body):
                html_files.append(label)

            # Check \left / \right balance per math block (including ```math fences)
            for m in re.finditer(
                r"```math\s*\n(.*?)\n\s*```|\$\$(.*?)\$\$|(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)",
                body,
                flags=re.S,
            ):
                expr = next(g for g in m.groups() if g is not None)
                nl = len(re.findall(r"\\left(?![a-zA-Z])", expr))
                nr = len(re.findall(r"\\right(?![a-zA-Z])", expr))
                if nl != nr:
                    unmatched_lr.append(f"{label} (L={nl}, R={nr})")

            # Count risky/notable macros
            for kw in check_macros:
                c = body.count(kw)
                if c:
                    macro_hits[kw] = macro_hits.get(kw, 0) + c
            bs_dollar_count += body.count(r"\\$")

    macro_summary = (
        ", ".join(f"{k}={v}" for k, v in sorted(macro_hits.items()))
        if macro_hits
        else "none"
    )
    lines = [
        "[HEALTH CHECK]",
        f"  - Replacement char (\\ufffd): {len(ufffd_files)}"
        + (f" -> {', '.join(ufffd_files)}" if ufffd_files else ""),
        f"  - Control chars (NUL/SOH/...): {len(ctrl_files)}"
        + (f" -> {', '.join(ctrl_files)}" if ctrl_files else ""),
        f"  - Odd single '$': {len(odd_dollar_files)}"
        + (f" -> {', '.join(odd_dollar_files)}" if odd_dollar_files else ""),
        f"  - Residual <sub>/<sup> tags: {len(html_files)}"
        + (f" -> {', '.join(html_files)}" if html_files else ""),
        f"  - Unmatched \\left / \\right: {len(unmatched_lr)}"
        + (f" -> {', '.join(unmatched_lr[:10])}" if unmatched_lr else ""),
        f"  - Inline math edge whitespace: leading={lead_ws_count}, trailing={trail_ws_count}",
        f"  - Notable macros remaining: {macro_summary}; \\\\$={bs_dollar_count}",
    ]
    return lines


def main() -> int:
    all_papers: Dict[str, List[Paper]] = {}
    qc_lines: List[str] = []
    grand_counts = {
        "control_chars": 0,
        "prime_sup": 0,
        "math_sup": 0,
        "html_stripped": 0,
        "operatorname": 0,
        "cases_converted": 0,
        "single_array_stripped": 0,
        "inline_promoted": 0,
        "math_fences": 0,
        "lbrace_rbrace": 0,
        "cjk_dollar_spaces": 0,
    }

    for cfg in SOURCES:
        subj = cfg["subject"]
        papers, toc, recovered, counts = split_single_source(cfg)
        all_papers[subj] = papers
        for k, v in counts.items():
            grand_counts[k] = grand_counts.get(k, 0) + v

        toc_count = len(toc)
        got_nums = {p.num for p in papers}
        still_missing = sorted(set(toc) - got_nums)
        total_imgs = sum(p.image_count for p in papers)

        qc_lines.append(
            f"[{subj}] TOC={toc_count}, split={len(papers)}, "
            f"recovered={len(recovered)}, missing={still_missing}, images_copied={total_imgs}"
        )
        if recovered:
            rec_list = ", ".join(f"#{p.num} {p.filename}" for p in recovered)
            qc_lines.append(f"  - Auto-recovered (please verify boundary): {rec_list}")

        # Flag short/anomalous papers
        anomalies = [
            p for p in papers if p.char_count < 500 or p.line_count < 15
        ]
        if anomalies:
            qc_lines.append(f"  - Short/anomalous (<500 chars or <15 lines): {len(anomalies)}")
            for p in anomalies:
                qc_lines.append(
                    f"      #{p.num} {p.filename} (lines={p.line_count}, chars={p.char_count})"
                )
        else:
            qc_lines.append("  - Short/anomalous: none")

    write_readmes(all_papers)
    qc_lines.append(
        "[CLEANUP] "
        f"control_chars_removed={grand_counts['control_chars']}, "
        f"prime_sup_converted={grand_counts['prime_sup']}, "
        f"math_sup_converted={grand_counts['math_sup']}, "
        f"html_tags_stripped={grand_counts['html_stripped']}, "
        f"operatorname_replaced={grand_counts['operatorname']}, "
        f"cases_converted={grand_counts['cases_converted']}, "
        f"single_array_stripped={grand_counts['single_array_stripped']}, "
        f"inline_promoted={grand_counts['inline_promoted']}, "
        f"math_fences={grand_counts['math_fences']}, "
        f"lbrace_rbrace={grand_counts['lbrace_rbrace']}, "
        f"cjk_dollar_spaces={grand_counts['cjk_dollar_spaces']}"
    )
    qc_lines.extend(run_formula_health_check(all_papers))
    print("\n".join(qc_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
