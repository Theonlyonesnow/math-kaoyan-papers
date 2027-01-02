#!/usr/bin/env python3
"""Update auto-generated stats, year entry cards, and disclaimer in index.md from data/manifest.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "data" / "manifest.json"
KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
INDEX_PATH = ROOT / "index.md"

START_MARKER = "<!-- AUTO-STATS-START -->"
END_MARKER = "<!-- AUTO-STATS-END -->"
DISCLAIMER_START = "<!-- AUTO-DISCLAIMER-START -->"
DISCLAIMER_END = "<!-- AUTO-DISCLAIMER-END -->"


def count_knowledge_points() -> int:
    """Count canonical knowledge points in data/knowledge.json (11 学科 / 49 章 / 126 点)."""
    if not KNOWLEDGE_PATH.exists():
        return 0
    knowledge = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    names: set[str] = set()
    for subj, entries in knowledge.items():
        if subj == "pending_knowledge" or not isinstance(entries, list):
            continue
        for entry in entries:
            if isinstance(entry, dict) and entry.get("name"):
                names.add(str(entry["name"]).strip())
    return len(names)


def build_stats_block(manifest: dict) -> str:
    totals = manifest.get("totals") or {}
    papers = manifest.get("papers") or []
    years = sorted(manifest.get("years") or [], key=lambda y: int(y["year"]), reverse=True)

    paper_count = len(papers)
    total_q = int(totals.get("total", 0))
    complete_q = int(totals.get("complete", 0))
    solved_q = int(totals.get("solved", 0))
    point_count = count_knowledge_points()
    coverage = (solved_q / complete_q * 100.0) if complete_q else 0.0

    # Group paper counts per year
    papers_by_year: dict[int, int] = {}
    for p in papers:
        yr = int(p["year"])
        papers_by_year[yr] = papers_by_year.get(yr, 0) + 1

    cards: list[str] = []
    for y in years[:4]:
        yr = int(y["year"])
        y_papers = papers_by_year.get(yr, 0)
        y_total = int(y.get("total", 0))
        y_complete = int(y.get("complete", 0))
        y_solved = int(y.get("solved", 0))
        if y_solved > 0 and y_complete > 0:
            pct = y_solved / y_complete * 100.0
            sol_text = f"解答 {pct:.0f}%" if abs(pct - round(pct)) < 0.05 else f"解答 {pct:.1f}%"
        else:
            sol_text = "解答待补"
        cards.append(
            f'  <a href="/math-kaoyan-papers/papers/{yr}/README" class="zii-year-card">\n'
            f'    <div class="zii-year-title">{yr} 年真题</div>\n'
            f'    <div class="zii-year-meta">{y_papers} 卷 · {y_total:,} 题 · {sol_text}</div>\n'
            f"  </a>"
        )

    return "\n".join(
        [
            START_MARKER,
            '<div class="zii-stats-bar">',
            f'  <div class="zii-stat-item"><strong>{paper_count:,}</strong><span>份高校整卷</span></div>',
            f'  <div class="zii-stat-item"><strong>{total_q:,}</strong><span>道单题</span></div>',
            f'  <div class="zii-stat-item"><strong>{point_count}</strong><span>个细粒度知识点</span></div>',
            f'  <div class="zii-stat-item"><strong>{coverage:.1f}%</strong><span>AI 初稿解答覆盖率<br>{solved_q:,} / {complete_q:,} 完整题</span></div>',
            "</div>",
            "",
            '<div class="zii-year-cards">',
            *cards,
            "</div>",
            END_MARKER,
        ]
    )


def build_disclaimer_block(manifest: dict) -> str:
    totals = manifest.get("totals") or {}
    years = sorted(manifest.get("years") or [], key=lambda y: int(y["year"]), reverse=True)
    total_q = int(totals.get("total", 0))
    incomplete_q = int(totals.get("incomplete", 0))
    solved_years = [str(y["year"]) for y in years if int(y.get("solved", 0)) > 0]
    unsolved_years = [str(y["year"]) for y in years if int(y.get("solved", 0)) == 0]

    parts = [f"全库 {total_q:,} 题中回忆不全 {incomplete_q:,} 题不计入解答覆盖率"]
    if solved_years:
        parts.append(f"{'/'.join(solved_years)} 年完整题已有 AI 初稿")
    if unsolved_years:
        parts.append(f"{'/'.join(unsolved_years)} 年解答待生成")
    parts.append("AI 初稿尚未完成人工复核。内容仅供免费学习交流，如有权益问题请联系删除。")

    return "\n".join(
        [
            DISCLAIMER_START,
            '<p class="zii-disclaimer">',
            f"  {'；'.join(parts[:3])}，{parts[3]}" if len(parts) >= 4 else f"  {'，'.join(parts)}",
            "</p>",
            DISCLAIMER_END,
        ]
    )


def replace_block(text: str, start: str, end: str, replacement: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"Missing markers {start} ... {end} in {INDEX_PATH}")
    return pattern.sub(replacement, text, count=1)


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    content = INDEX_PATH.read_text(encoding="utf-8")
    content = replace_block(content, START_MARKER, END_MARKER, build_stats_block(manifest))
    content = replace_block(content, DISCLAIMER_START, DISCLAIMER_END, build_disclaimer_block(manifest))
    INDEX_PATH.write_text(content, encoding="utf-8")
    print(f"Updated {INDEX_PATH.relative_to(ROOT)} from manifest.json")


if __name__ == "__main__":
    main()
