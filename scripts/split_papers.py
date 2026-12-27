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

# Fix known typos in source PDF TOC/headings
SCHOOL_ALIASES: Dict[str, str] = {
    "福州师范大学": "福建师范大学",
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


def clean_body_lines(lines: List[str]) -> str:
    """Remove stray page numbers, watermark lines, trailing spaces, and extra blank lines."""
    cleaned: List[str] = []
    for line in lines:
        r = line.rstrip()
        if PAGE_NUM_RE.match(r) or PAGE_CN_RE.match(r):
            continue
        if WATERMARK_RE.search(r):
            continue
        cleaned.append(r)

    text = "\n".join(cleaned)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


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


def split_single_source(cfg: dict) -> Tuple[List[Paper], Dict[int, str], List[Paper]]:
    """Split one full.md into Paper objects. Returns (papers, toc, recovered_papers)."""
    year: int = cfg["year"]
    base_subject: str = cfg["subject"]
    parsed_dir: Path = cfg["parsed_dir"]
    out_dir: Path = cfg["out_dir"]
    md_path = parsed_dir / "full.md"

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

        body_text = clean_body_lines(paper.body_lines)
        body_text, img_count = rewrite_and_copy_images(
            body_text, parsed_dir, out_images_dir
        )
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

    return papers, toc, recovered


def build_index_tables(all_papers: Dict[str, List[Paper]], link_prefix: str) -> str:
    """Build Markdown tables grouped by subject with URL-encoded relative links."""
    parts: List[str] = []
    for subject, papers in all_papers.items():
        parts.append(f"## {subject}（共 {len(papers)} 份）\n")
        parts.append("| 序号 | 学校 | 科目 | 状态 | 链接 |")
        parts.append("| :---: | :--- | :--- | :---: | :--- |")
        for p in papers:
            target = f"{link_prefix}{subject}/{p.filename}"
            encoded = quote(target, safe="/:._-()")
            parts.append(
                f"| {p.num} | {p.school} | {p.paper_subject} | 未校对 | [{p.filename}]({encoded}) |"
            )
        parts.append("")
    return "\n".join(parts)


def write_readmes(all_papers: Dict[str, List[Paper]]) -> None:
    """Write papers/2026/README.md and root README.md."""
    total = sum(len(v) for v in all_papers.values())
    counts_str = "、".join(f"{subj} {len(ps)} 份" for subj, ps in all_papers.items())

    year_readme = (
        "# 2026 年各高校数学考研真题索引\n\n"
        f"> 本目录共收录 **{total}** 份试卷（{counts_str}），均由考生回忆版整理并通过 MinerU VLM 解析拆分，尚未逐题人工校对，欢迎 PR 勘误。\n\n"
        + build_index_tables(all_papers, "./")
    )
    (PAPERS_ROOT / "README.md").write_text(year_readme, encoding="utf-8")

    root_readme = (
        "# ZiiMath — 公益开源数学考研真题库\n\n"
        "这是一个**公益免费、开源协作**的数学系考研真题库，目前收录 **数学分析** 与 **高等代数** 真题，以 Markdown + LaTeX 形式整理，方便检索、排版与社区校对。\n\n"
        "> [!IMPORTANT]\n"
        "> **免责与版权声明**\n"
        "> - 本仓库所有题目均整理自公开的「考生回忆版」，仅供个人学习与交流使用，严禁用于任何商业用途。\n"
        "> - 题目经自动化解析（MinerU VLM）拆分，目前处于初稿状态（`status: 未校对`），可能存在公式或文字识别误差。\n"
        "> - 如有任何版权或权益问题，请通过 GitHub Issue 联系，我们将在核实后第一时间删除。\n\n"
        "## 目录导航\n\n"
        f"- [2026 年真题总览](./papers/2026/README.md)（共 **{total}** 份：{counts_str}）\n"
        "- 2010–2025 年真题：待补充（欢迎投稿 / PR！）\n\n"
        "## 2026 年各高校真题索引\n\n"
        + build_index_tables(all_papers, "./papers/2026/")
        + "## 参与贡献\n\n"
        "欢迎大家一起完善这个公益真题库：\n"
        "- **公式 / 文字勘误**：发现识别错误、题号缺失或学校边界问题，请提交 [勘误 Issue](./.github/ISSUE_TEMPLATE/errata.md) 或直接发起 Pull Request。\n"
        "- **补充历年真题**：非常欢迎通过 Pull Request 补充 **2010–2025 年** 缺失年份的数学分析 / 高等代数真题（请保持相同的目录结构与 YAML Frontmatter）。\n"
    )
    (PROJECT_ROOT / "README.md").write_text(root_readme, encoding="utf-8")


def main() -> int:
    all_papers: Dict[str, List[Paper]] = {}
    qc_lines: List[str] = []

    for cfg in SOURCES:
        subj = cfg["subject"]
        papers, toc, recovered = split_single_source(cfg)
        all_papers[subj] = papers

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
    print("\n".join(qc_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
