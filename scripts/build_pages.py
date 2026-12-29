"""Build all derived VitePress pages from data/questions.json, data/knowledge.json, and papers/.

Generates / updates:
1. topics/<分类>/<考点>.md + topics/README.md (skips empty 其他.md / 待分类.md)
   - Syncs wiki links inside single-question <details> solution blocks when knowledge_points exist
2. papers/<year>/README.md (reads real YAML frontmatter status & proofread_model)
3. wiki/<科目>/<知识点>.md + wiki/README.md
   - Preserves any manual/AI explanation above `<!-- AUTO-QUESTIONS-START -->`
   - Auto-refreshes associated question table (year/school/qnum/brief/link) without copying full stems
"""

from __future__ import annotations

import json
import re
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
QUESTIONS_PATH = ROOT / "data" / "questions.json"
KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
PAPERS_ROOT = ROOT / "papers"
TOPICS_DIR = ROOT / "topics"
WIKI_DIR = ROOT / "wiki"

AUTO_START = "<!-- AUTO-QUESTIONS-START -->"
AUTO_END = "<!-- AUTO-QUESTIONS-END -->"


def build_topic_to_category(taxonomy: dict[str, list[str]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for cat, topics in taxonomy.items():
        for t in topics:
            if t != "其他":
                mapping[t] = cat
    return mapping


def build_knowledge_index(knowledge: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Return (alias_or_name_lower -> canonical_name, canonical_name -> subject)."""
    alias_to_canon: dict[str, str] = {}
    canon_to_subj: dict[str, str] = {}
    for subj, entries in knowledge.items():
        if subj == "pending_knowledge" or not isinstance(entries, list):
            continue
        for entry in entries:
            canon = entry["name"].strip()
            canon_to_subj[canon] = subj
            alias_to_canon[canon.lower()] = canon
            for al in entry.get("aliases", []):
                alias_to_canon[al.strip().lower()] = canon
    return alias_to_canon, canon_to_subj


def infer_fallback_category(q: dict) -> str:
    sp = q.get("source_path", "")
    parts = Path(sp).parts
    if len(parts) >= 3 and parts[2] in ("数学分析", "高等代数"):
        return parts[2]
    subj = str(q.get("subject", ""))
    if "数学分析" in subj:
        return "数学分析"
    if "高等代数" in subj or "线性代数" in subj:
        return "高等代数"
    return "其他科目"


def encode_md_url(url: str) -> str:
    """Percent-encode spaces in Markdown link targets so CommonMark parses them."""
    return url.replace(" ", "%20")


def ensure_display_math_blank_lines(md_text: str) -> str:
    """Ensure every $$ display math block outside code fences has blank lines before and after."""
    lines = md_text.splitlines()
    out: list[str] = []
    in_fence = False
    in_display_math = False

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue

        if in_fence:
            out.append(line)
            continue

        if stripped == "$$":
            if not in_display_math:
                # Opening $$: ensure blank line before
                if out and out[-1].strip() != "":
                    out.append("")
                out.append(line)
                in_display_math = True
            else:
                # Closing $$: ensure blank line after (next non-blank line triggers or append now)
                out.append(line)
                out.append("")
                in_display_math = False
            continue

        # Single-line block math: $$...$$
        if not in_display_math and stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            if out and out[-1].strip() != "":
                out.append("")
            out.append(line)
            out.append("")
            continue

        # Avoid duplicate blank lines right after a closing $$
        if stripped == "" and out and out[-1] == "":
            continue

        out.append(line)

    # Trim trailing blank lines
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out)


def paper_link(q: dict) -> str:
    sp = q.get("source_path", "")
    if sp.endswith(".md"):
        return encode_md_url("/" + sp[:-3])
    return encode_md_url(f"/papers/{q['year']}/{q['subject']}/{q['school']}")


def read_frontmatter_fields(md_path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    if not md_path.exists():
        return fields
    with md_path.open("r", encoding="utf-8", errors="replace") as f:
        first = f.readline()
        if first.strip() != "---":
            return fields
        for _ in range(30):
            ln = f.readline()
            if not ln or ln.strip() == "---":
                break
            if ":" in ln:
                k, v = ln.split(":", 1)
                fields[k.strip()] = v.strip().strip('"').strip("'")
    return fields


def format_solution_meta(q: dict) -> tuple[str, str]:
    """Return (summary_label, callout_line) showing author and date only."""
    author = str(q.get("solution_author") or "").strip()
    date_str = str(q.get("solution_solved_at") or "").strip()[:10]
    if q.get("verified"):
        parts = ["已人工核验"]
        if author:
            parts.append(author)
        if date_str:
            parts.append(date_str)
        label = " · ".join(parts)
        return label, f"> ✅ **{label}**"
    parts = ["AI 参考解答"]
    if author:
        parts.append(author)
    if date_str:
        parts.append(date_str)
    parts.append("待人工核验")
    label = " · ".join(parts)
    return label, f"> ⚠️ **{label}**"


def format_question_block(
    q: dict,
    alias_to_canon: dict[str, str],
    canon_to_subj: dict[str, str],
) -> str:
    year = q["year"]
    school = q["school"]
    qnum = q["qnum"]
    score = q.get("score")
    score_str = f"（{score}分）" if score is not None else ""
    incomplete_badge = " `回忆不全`" if q.get("incomplete") else ""
    tags_str = "、".join(q.get("topics", [])) or "待分类"
    link = paper_link(q)

    # Build wiki links for knowledge points if present
    kp_links: list[str] = []
    for kp in q.get("knowledge_points") or []:
        raw_name = kp.get("name", "").strip() if isinstance(kp, dict) else str(kp).strip()
        if not raw_name:
            continue
        canon = alias_to_canon.get(raw_name.lower(), raw_name)
        subj = canon_to_subj.get(canon)
        if subj:
            kp_url = encode_md_url(f"/wiki/{subj}/{canon}")
            kp_links.append(f"[{canon}]({kp_url})")
        else:
            kp_links.append(canon)

    lines: list[str] = [
        f"### [{year}] {school} · 第 {qnum} 题{score_str}{incomplete_badge}",
        "",
        f"> 来源：[原整卷（{year} {school} · {q['subject']}）]({link}) · 标签：{tags_str} · ID：`{q['id']}`",
        "",
        q["stem"].strip(),
        "",
    ]

    ai_sol = q.get("ai_solution")
    if ai_sol:
        meta_label, callout_line = format_solution_meta(q)
        lines.extend(
            [
                "<details>",
                f"<summary>查看参考解答（{meta_label}）</summary>",
                "",
                callout_line,
                "",
            ]
        )
        if kp_links:
            lines.append(f"**涉及知识点：** {' · '.join(kp_links)}")
            lines.append("")
        lines.extend(
            [
                ensure_display_math_blank_lines(str(ai_sol).strip()),
                "",
                "</details>",
            ]
        )
    else:
        lines.extend(
            [
                "<details>",
                "<summary>查看参考解答（待补充）</summary>",
                "",
                "暂无解答，欢迎在 GitHub 提交 PR 补充或勘误。",
                "",
                "</details>",
            ]
        )

    lines.extend(["", "---", ""])
    return "\n".join(lines)


def build_topics(
    taxonomy: dict[str, list[str]],
    questions: list[dict],
    alias_to_canon: dict[str, str],
    canon_to_subj: dict[str, str],
) -> int:
    topic_to_cat = build_topic_to_category(taxonomy)
    buckets: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))

    for q in questions:
        topics = q.get("topics") or []
        if not topics:
            buckets[infer_fallback_category(q)]["待分类"].append(q)
            continue
        for t in topics:
            if t in ("待分类", "其他"):
                buckets[infer_fallback_category(q)][t].append(q)
            else:
                cat = topic_to_cat.get(t, infer_fallback_category(q))
                buckets[cat][t].append(q)

    if TOPICS_DIR.exists():
        shutil.rmtree(TOPICS_DIR)
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)

    generated_pages = 0
    for cat in list(taxonomy.keys()):
        topics_order = [t for t in taxonomy.get(cat, []) if t != "其他"]
        # Only include 其他 / 待分类 if they actually contain questions
        for extra in ("其他", "待分类"):
            if buckets.get(cat, {}).get(extra):
                topics_order.append(extra)

        for topic in topics_order:
            items = buckets.get(cat, {}).get(topic, [])
            if not items:
                continue
            items_sorted = sorted(
                items,
                key=lambda x: (-int(x["year"]) if str(x["year"]).isdigit() else 0, x["school"], x["id"]),
            )
            incomplete_cnt = sum(1 for x in items_sorted if x.get("incomplete"))
            page_dir = TOPICS_DIR / cat
            page_dir.mkdir(parents=True, exist_ok=True)
            page_path = page_dir / f"{topic}.md"

            content: list[str] = [
                f"# {cat} · {topic}",
                "",
                f"共收录 **{len(items_sorted)}** 道题"
                + (f"（其中回忆不全 **{incomplete_cnt}** 道）" if incomplete_cnt else "")
                + "。",
                "",
                "[← 返回按考点刷题总览](/topics/)",
                "",
            ]
            for q in items_sorted:
                content.append(format_question_block(q, alias_to_canon, canon_to_subj))

            page_path.write_text("\n".join(content), encoding="utf-8")
            generated_pages += 1

    # Generate topics/README.md
    total_q = len(questions)
    unclassified_q = sum(1 for q in questions if not q.get("topics") or "待分类" in q.get("topics", []))
    classified_q = total_q - unclassified_q
    incomplete_q = sum(1 for q in questions if q.get("incomplete"))

    readme: list[str] = [
        "# 按考点刷题总览",
        "",
        "本页由 `scripts/build_pages.py` 根据 `data/questions.json` 自动生成，支持按科目与考点浏览单题（一题可属于多个考点）。",
        "",
        f"- 收录总题数：**{total_q}**",
        f"- 已标注考点：**{classified_q}**（{classified_q / total_q * 100:.1f}%）" if total_q else "- 已标注考点：**0**",
        f"- 待分类：**{unclassified_q}**",
        f"- 回忆不全：**{incomplete_q}**",
        "",
    ]

    for cat in list(taxonomy.keys()):
        topics_order = [t for t in taxonomy.get(cat, []) if t != "其他"]
        for extra in ("其他", "待分类"):
            if buckets.get(cat, {}).get(extra):
                topics_order.append(extra)

        readme.extend(
            [
                f"## {cat}",
                "",
                "| 考点 | 题数 | 解答进度 | 回忆不全 |",
                "| :--- | ---: | :---: | ---: |",
            ]
        )
        for topic in topics_order:
            items = buckets.get(cat, {}).get(topic, [])
            cnt = len(items)
            inc = sum(1 for x in items if x.get("incomplete"))
            comp = cnt - inc
            solved = sum(1 for x in items if not x.get("incomplete") and x.get("ai_solution"))
            progress = f"{solved} / {comp}" if comp > 0 else "—"
            if cnt > 0:
                topic_url = encode_md_url(f"/topics/{cat}/{topic}")
                readme.append(f"| [{topic}]({topic_url}) | {cnt} | {progress} | {inc} |")
            else:
                readme.append(f"| {topic} | 0 | — | 0 |")
        readme.append("")

    (TOPICS_DIR / "README.md").write_text("\n".join(readme), encoding="utf-8")
    return generated_pages


def build_year_readmes(questions: list[dict]) -> int:
    """Refresh papers/<year>/README.md from real YAML frontmatter and solution progress."""
    if not PAPERS_ROOT.exists():
        return 0

    paper_progress: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [solved, complete]
    for q in questions:
        sp = str(q.get("source_path") or "").replace("\\", "/")
        if not sp or q.get("incomplete"):
            continue
        paper_progress[sp][1] += 1
        if q.get("ai_solution"):
            paper_progress[sp][0] += 1

    years_updated = 0
    for year_dir in sorted(PAPERS_ROOT.iterdir()):
        if not year_dir.is_dir() or not re.match(r"^\d{4}$", year_dir.name):
            continue
        year = year_dir.name
        subject_dirs = sorted(
            d for d in year_dir.iterdir() if d.is_dir() and not d.name.startswith(".")
        )
        counts_parts: list[str] = []
        tables: list[str] = []
        total = 0

        for sdir in subject_dirs:
            subj = sdir.name
            mds = sorted(
                (p for p in sdir.iterdir() if p.is_file() and p.suffix == ".md" and p.name.lower() != "readme.md"),
                key=lambda p: p.name,
            )
            if not mds:
                continue
            total += len(mds)
            counts_parts.append(f"{subj} {len(mds)} 份")
            tables.append(f"## {subj}（共 {len(mds)} 份）\n")
            tables.append("| 序号 | 学校 | 科目 | 校对状态 | 校对模型 | 解答进度 | 链接 |")
            tables.append("| :---: | :--- | :--- | :---: | :--- | :---: | :--- |")
            for idx, md in enumerate(mds, 1):
                meta = read_frontmatter_fields(md)
                school = meta.get("school", md.stem)
                p_subj = meta.get("subject", subj)
                status = meta.get("status", "未校对")
                model = meta.get("proofread_model", "")
                model_cell = f"`{model}`" if model else "-"
                rel_sp = f"papers/{year}/{subj}/{md.name}"
                prog = paper_progress.get(rel_sp)
                prog_cell = f"{prog[0]} / {prog[1]}" if prog and prog[1] > 0 else "—"
                encoded = quote(f"./{subj}/{md.name}", safe="/:._-()")
                tables.append(
                    f"| {idx} | {school} | {p_subj} | {status} | {model_cell} | {prog_cell} | [{md.name}]({encoded}) |"
                )
            tables.append("")

        header = (
            f"# {year} 年各高校数学考研真题索引\n\n"
            f"> 本目录共收录 **{total}** 份试卷（{'、'.join(counts_parts)}），状态与校对模型自动同步自每份试卷的 YAML Frontmatter。\n\n"
        )
        (year_dir / "README.md").write_text(header + "\n".join(tables), encoding="utf-8")
        years_updated += 1
    return years_updated


def _render_wiki_auto_block(q_rows: list[tuple[dict, str]]) -> str:
    lines = [
        AUTO_START,
        "",
        "## 关联真题索引",
        "",
    ]
    if not q_rows:
        lines.extend(
            [
                "> 暂无已生成解答的关联真题。随着 `scripts/solve_questions.py` 逐步运行，这里会自动汇总引用本知识点的真题年份、学校、题号与一句话用法。",
                "",
                AUTO_END,
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"共关联 **{len(q_rows)}** 道已解答真题（按年份倒序）：",
            "",
            "| 年份 | 学校 | 题号 | 一句话用法 | 原卷链接 |",
            "| :---: | :--- | :---: | :--- | :--- |",
        ]
    )
    q_rows_sorted = sorted(
        q_rows,
        key=lambda pair: (-int(pair[0]["year"]) if str(pair[0]["year"]).isdigit() else 0, pair[0]["school"], pair[0]["id"]),
    )
    for q, brief in q_rows_sorted:
        brief_clean = (brief or "—").replace("|", "\\|").replace("\n", " ")
        link = paper_link(q)
        lines.append(
            f"| {q['year']} | {q['school']} | {q['qnum']} | {brief_clean} | [原整卷]({link}) |"
        )
    lines.extend(["", AUTO_END])
    return "\n".join(lines)


def _extract_wiki_status(text: str) -> str:
    """Read status label from a wiki page header line, defaulting to '待撰写'."""
    match = re.search(r"状态：`([^`]+)`", text)
    if not match:
        return "待撰写"
    raw = match.group(1).strip()
    if not raw or raw == "待补充":
        return "待撰写"
    return raw


def _default_wiki_skeleton(subj: str, name: str, aliases: list[str]) -> str:
    alias_line = f"> 常见别名：{' / '.join(aliases)}\n\n" if aliases else ""
    return (
        f"# {name}\n\n"
        f"> 所属科目：{subj} · 状态：`待撰写`\n\n"
        + alias_line
        + "[← 返回知识点讲解总览](/wiki/)\n\n"
        "## 核心概念 / 定理\n\n"
        "_待补充：核心定义、定理条件与结论。_\n\n"
        "## 常见题型与解题套路\n\n"
        "_待补充：典型考研考法与破题思路。_\n\n"
        "## 易错点与反例\n\n"
        "_待补充：常见误用条件与反例提醒。_\n\n"
    )


def build_wiki(
    knowledge: dict,
    questions: list[dict],
    alias_to_canon: dict[str, str],
    canon_to_subj: dict[str, str],
) -> int:
    """Create/update wiki/<科目>/<知识点>.md while preserving manual content above AUTO_START."""
    WIKI_DIR.mkdir(parents=True, exist_ok=True)

    kp_to_questions: dict[str, list[tuple[dict, str]]] = defaultdict(list)
    for q in questions:
        for kp in q.get("knowledge_points") or []:
            raw_name = kp.get("name", "").strip() if isinstance(kp, dict) else str(kp).strip()
            brief = kp.get("brief", "").strip() if isinstance(kp, dict) else ""
            if not raw_name:
                continue
            canon = alias_to_canon.get(raw_name.lower(), raw_name)
            kp_to_questions[canon].append((q, brief))

    updated_pages = 0
    summary_sections: list[str] = []
    total_kps = 0
    total_linked_kps = 0
    status_counts: dict[str, int] = defaultdict(int)

    for subj, entries in knowledge.items():
        if subj == "pending_knowledge" or not isinstance(entries, list):
            continue
        subj_dir = WIKI_DIR / subj
        subj_dir.mkdir(parents=True, exist_ok=True)

        table_lines = [
            f"## {subj}（{len(entries)} 个核心知识点）",
            "",
            "| 知识点 | 常见别名 | 状态 | 真题数 |",
            "| :--- | :--- | :---: | ---: |",
        ]

        for entry in entries:
            name = entry["name"].strip()
            aliases = entry.get("aliases", [])
            q_rows = kp_to_questions.get(name, [])
            total_kps += 1
            if q_rows:
                total_linked_kps += 1

            page_path = subj_dir / f"{name}.md"
            auto_block = _render_wiki_auto_block(q_rows)

            if page_path.exists():
                existing = page_path.read_text(encoding="utf-8")
                if AUTO_START in existing and AUTO_END in existing:
                    pre = existing.split(AUTO_START)[0].rstrip()
                    post = existing.split(AUTO_END, 1)[1].lstrip()
                    new_text = pre + "\n\n" + auto_block + ("\n\n" + post if post else "\n")
                else:
                    new_text = existing.rstrip() + "\n\n" + auto_block + "\n"
            else:
                new_text = _default_wiki_skeleton(subj, name, aliases) + auto_block + "\n"

            page_status = _extract_wiki_status(new_text)
            status_counts[page_status] += 1

            page_path.write_text(new_text, encoding="utf-8")
            updated_pages += 1

            alias_str = " / ".join(aliases) if aliases else "—"
            wiki_url = encode_md_url(f"/wiki/{subj}/{name}")
            status_cell = "AI初稿" if page_status == "AI 初稿" else page_status
            table_lines.append(
                f"| [{name}]({wiki_url}) | {alias_str} | `{status_cell}` | {len(q_rows)} |"
            )

        summary_sections.append("\n".join(table_lines))

    verified_count = status_counts.get("已人工核验", 0) + status_counts.get("已核验", 0)
    draft_count = status_counts.get("AI 初稿", 0) + status_counts.get("AI初稿", 0)
    pending_count = status_counts.get("待撰写", 0)
    other_count = total_kps - verified_count - draft_count - pending_count

    if total_kps > 0 and verified_count == total_kps:
        status_summary = f"全部 {total_kps} 个核心知识点已人工核验；真题关联表将随解答生成持续自动填充。"
    elif total_kps > 0 and draft_count == total_kps:
        status_summary = (
            f"全部 {total_kps} 个核心知识点已撰写 AI 初稿，未经完全人工核验；"
            "真题关联表将随解答生成持续自动填充。"
        )
    elif total_kps > 0 and pending_count == 0 and other_count == 0:
        status_summary = (
            f"全部 {total_kps} 个核心知识点已撰写讲解"
            f"（已人工核验 {verified_count} / AI 初稿 {draft_count}）；"
            "真题关联表将随解答生成持续自动填充。"
        )
    else:
        status_summary = (
            f"已撰写 {verified_count + draft_count} / {total_kps} 个核心知识点"
            f"（已人工核验 {verified_count} / AI 初稿 {draft_count} / 待撰写 {pending_count}）；"
            "真题关联表将随解答生成持续自动填充。"
        )

    status_bullet = (
        f"- 撰写状态：已人工核验 **{verified_count}** 个 · AI 初稿 **{draft_count}** 个 · 待撰写 **{pending_count}** 个"
    )
    if other_count > 0:
        status_bullet += f" · 其他 **{other_count}** 个"

    # Generate wiki/README.md dynamically from actual page statuses
    wiki_readme = [
        "# 知识点讲解 Wiki",
        "",
        f"> **当前状态：{status_summary}**",
        ">",
        "> 每个知识点页面分为两部分：上方为「核心定义与基本定理 / 高频题型与解题套路 / 易错点与经典反例」（人工或 AI 撰写，脚本重跑**不会覆盖**）；"
        "下方 `AUTO-QUESTIONS` 区块由 `scripts/build_pages.py` 自动从 `data/questions.json` 汇总关联真题表（仅存年份/学校/题号/一句话用法/链接，节省站点构建内存）。",
        "",
        f"- 预置核心知识点：**{total_kps}** 个",
        status_bullet,
        f"- 已有真题关联：**{total_linked_kps}** 个",
        "",
        "## 如何使用",
        "",
        "1. 运行 `scripts/solve_questions.py` 为单题生成 AI 参考解答与 `knowledge_points`；",
        "2. 运行 `scripts/build_pages.py` 自动刷新本目录真题关联表及单题折叠块里的知识点双链；",
        "3. 欢迎提交 PR 完善任意知识点的定义、定理证明与常见反例。",
        "",
    ]
    wiki_readme.extend(sec + "\n" for sec in summary_sections)
    (WIKI_DIR / "README.md").write_text("\n".join(wiki_readme), encoding="utf-8")
    return updated_pages


def main() -> None:
    taxonomy: dict[str, list[str]] = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    questions: list[dict] = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    knowledge: dict = (
        json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
        if KNOWLEDGE_PATH.exists()
        else {"pending_knowledge": []}
    )
    alias_to_canon, canon_to_subj = build_knowledge_index(knowledge)

    topic_pages = build_topics(taxonomy, questions, alias_to_canon, canon_to_subj)
    years_updated = build_year_readmes(questions)
    wiki_pages = build_wiki(knowledge, questions, alias_to_canon, canon_to_subj)

    print(f"已生成 topics/ 考点页：{topic_pages} 页 + topics/README.md")
    print(f"已同步 papers/<year>/README.md：{years_updated} 个年份目录")
    print(f"已生成/更新 wiki/ 知识点页：{wiki_pages} 页 + wiki/README.md")


if __name__ == "__main__":
    main()
