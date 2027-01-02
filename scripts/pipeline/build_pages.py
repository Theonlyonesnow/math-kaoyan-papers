"""Build all derived VitePress pages from ZiiMath v3 sharded data store.

Generates / updates:
1. topics/<学科>/<章>.md + topics/<学科>/<章>/<知识点>.md + topics/README.md
   (学科 → 章 → 知识点三级轻量壳页，基于 data/knowledge.json 与 questions.json 的
   `knowledge_tags`；NO duplicated long solution bodies in SSR! Links directly to
   `/filter?id=<new_id>` for lazy solutions.)
2. papers/<year>/README.md (real YAML frontmatter status + proofread_model + solution progress)
3. wiki/<科目>/<知识点>.md + wiki/README.md
   - Preserves any manual/AI explanation above `<!-- AUTO-QUESTIONS-START -->`
   - Auto-refreshes associated question table (year/school/qnum/brief/link, from
     solution `knowledge_points`, independent of topics/)
4. archived/<year>.md (hidden raw-issue archive, excluded from search/sidebar)
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

ROOT = ds.ROOT
KNOWLEDGE_PATH = ds.KNOWLEDGE_PATH
PAPERS_ROOT = ROOT / "papers"
TOPICS_DIR = ROOT / "topics"
WIKI_DIR = ROOT / "wiki"
ARCHIVE_DIR = ds.DATA_DIR / "archive"
ARCHIVED_DIR = ROOT / "archived"

AUTO_START = "<!-- AUTO-QUESTIONS-START -->"
AUTO_END = "<!-- AUTO-QUESTIONS-END -->"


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
                if out and out[-1].strip() != "":
                    out.append("")
                out.append(line)
                in_display_math = True
            else:
                out.append(line)
                out.append("")
                in_display_math = False
            continue
        if not in_display_math and stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            if out and out[-1].strip() != "":
                out.append("")
            out.append(line)
            out.append("")
            continue
        if stripped == "" and out and out[-1] == "":
            continue
        out.append(line)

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


def format_question_block(
    q: dict,
    sol_entry: dict | None,
    alias_to_canon: dict[str, str],
    canon_to_subj: dict[str, str],
) -> str:
    """Render a lightweight topic question entry (no duplicated full solution body in SSR)."""
    year = q["year"]
    school = q["school"]
    qnum = q["qnum"]
    score = q.get("score")
    score_str = f"（{score}分）" if score is not None else ""
    tags_str = "、".join(q.get("topics", [])) or "待分类"
    link = paper_link(q)

    badges: list[str] = []
    if q.get("incomplete"):
        badges.append("`回忆不全`")
    origin_status = ds.effective_origin_status(q)
    if origin_status == "ai_revised":
        badges.append("`AI 修订`")
    elif origin_status == "ai_generated":
        badges.append("`AI 生成`")
    if ds.entry_has_human(sol_entry):
        badges.append("`人工已核验`")
    elif ds.entry_is_verified(sol_entry):
        badges.append("`人工已核验`")
    elif ds.entry_has_any_solution(sol_entry):
        badges.append("`已解答`")
    diff = q.get("difficulty")
    if diff is None and sol_entry:
        diff = sol_entry.get("difficulty")
    if isinstance(diff, (int, float)) and 1 <= int(diff) <= 5:
        d_int = int(diff)
        if d_int <= 2:
            d_label, d_cls = "基础", "easy"
        elif d_int == 3:
            d_label, d_cls = "中等", "medium"
        else:
            d_label, d_cls = "拔高", "hard"
        badges.append(
            f'<span class="zii-diff-badge zii-diff-{d_cls}" title="AI 评估难度：{d_int}/5">{d_label}</span>'
        )
    badge_str = (" " + " ".join(badges)) if badges else ""

    # Build wiki links for knowledge points if present
    kp_links: list[str] = []
    for kp in (sol_entry or {}).get("knowledge_points") or []:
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

    stem_clean = ensure_display_math_blank_lines(str(q.get("stem", "")).strip())

    lines: list[str] = [
        f"### [{year}] {school} · 第 {qnum} 题{score_str}{badge_str}",
        "",
        f"> 来源：[原整卷（{year} {school} · {q['subject']}）]({link}) · 标签：{tags_str}",
        "",
        stem_clean,
        "",
    ]

    if kp_links:
        lines.append(f"**涉及知识点：** {' · '.join(kp_links)}")
        lines.append("")

    if ds.entry_has_any_solution(sol_entry):
        lines.append(f"[查看解答与拓展 →](/filter?id={q['id']})")
    else:
        lines.append(f"[查看单题详情 →](/filter?id={q['id']}) · _暂无解答，欢迎在 GitHub 提交 PR 补充_")

    archive_href = ds.archive_page_href(q.get("archive_ref"))
    if archive_href:
        lines.append("")
        lines.append(f"[查看原回忆记录 →]({archive_href})")

    lines.extend(["", "---", ""])
    return "\n".join(lines)


def build_topics(knowledge: dict, questions: list[dict], sol_map: dict[str, dict]) -> int:
    """Generate 学科 → 章 → 知识点 lightweight shell pages + topics/README.md.

    Driven by `data/knowledge.json` and `questions.json["knowledge_tags"]`;
    `taxonomy.json` / `q["topics"]` are no longer consumed here.
    """
    def qsort(items: list[dict]) -> list[dict]:
        return sorted(
            items,
            key=lambda x: (
                -int(x["year"]) if str(x.get("year", "")).isdigit() else 0,
                str(x.get("school", "")),
                str(x.get("id", "")),
            ),
        )

    def qstats(items: list[dict]) -> tuple[int, int, int, int]:
        inc = sum(1 for x in items if x.get("incomplete"))
        comp = len(items) - inc
        solved = sum(
            1 for x in items
            if not x.get("incomplete") and ds.entry_has_any_solution(sol_map.get(x["id"]))
        )
        return len(items), solved, comp, inc

    def attrs(**kwargs: str) -> str:
        return " ".join(f'{k}="{str(v).replace(chr(34), "&quot;")}"' for k, v in kwargs.items())

    def progress_str(items: list[dict]) -> str:
        _, solved, comp, _ = qstats(items)
        return f"{solved} / {comp}" if comp > 0 else "—"

    # 11 学科 → 49 章 → 126 规范知识点（章名与知识点名全局唯一）
    subject_groups: list[dict] = []
    point_meta: dict[str, dict] = {}
    for subj, raw_entries in knowledge.items():
        if subj == "pending_knowledge" or not isinstance(raw_entries, list):
            continue
        chapters_map: dict[str, list[dict]] = defaultdict(list)
        for entry in raw_entries:
            if not isinstance(entry, dict):
                continue
            name = str(entry.get("name", "")).strip()
            chapter = str(entry.get("chapter") or "未分章").strip()
            if not name:
                continue
            order = entry.get("order")
            order = int(order) if isinstance(order, (int, float)) else 10**9
            chapters_map[chapter].append({"name": name, "order": order})
            point_meta[name] = {"subject": subj, "chapter": chapter}
        chapter_list = []
        for chapter, pts in sorted(
            chapters_map.items(),
            key=lambda item: (min(p["order"] for p in item[1]), item[0]),
        ):
            pts.sort(key=lambda p: (p["order"], p["name"]))
            chapter_list.append({"chapter": chapter, "points": [p["name"] for p in pts]})
        subject_groups.append({"subject": subj, "chapters": chapter_list})

    point_questions: dict[str, list[dict]] = defaultdict(list)
    untagged_questions: list[dict] = []
    for q in questions:
        tags = [t for t in (q.get("knowledge_tags") or []) if t in point_meta]
        if not tags:
            untagged_questions.append(q)
            continue
        for tag in dict.fromkeys(tags):
            point_questions[tag].append(q)

    chapter_questions: dict[tuple[str, str], list[dict]] = {}
    for group in subject_groups:
        subj = group["subject"]
        for ch in group["chapters"]:
            seen: dict[str, dict] = {}
            for point in ch["points"]:
                for q in point_questions.get(point, []):
                    seen[q["id"]] = q
            chapter_questions[(subj, ch["chapter"])] = qsort(list(seen.values()))

    if TOPICS_DIR.exists():
        shutil.rmtree(TOPICS_DIR)
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)

    def render_shell(
        path: Path,
        title: str,
        items: list[dict],
        component_attrs: str,
        backlinks: list[tuple[str, str]],
        wiki_href: str | None = None,
    ) -> None:
        total, solved, comp, inc = qstats(items)
        lines: list[str] = [
            f"# {title}",
            "",
            f"共收录 **{total}** 道题（已解答 **{solved} / {comp}**"
            + (f"，回忆不全 **{inc}** 道" if inc else "")
            + "）。",
            "",
        ]
        if wiki_href:
            lines.extend([f"[📖 查看讲义 →]({wiki_href})", ""])
        lines.extend([f"[{label}]({url})" for label, url in backlinks])
        lines.extend([
            "",
            "> 本页由轻量化动态组件按年份与分页按需渲染（每页 20 题），点击「查看解答与拓展 →」可跳转筛题页懒加载完整多解法。",
            "",
            "<ClientOnly>",
            f"  <TopicView {component_attrs} />",
            "</ClientOnly>",
            "",
        ])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines), encoding="utf-8")

    generated_pages = 0
    for group in subject_groups:
        subj = group["subject"]
        subject_url = encode_md_url(f"/topics/{subj}")
        for ch in group["chapters"]:
            chapter = ch["chapter"]
            chapter_url = encode_md_url(f"/topics/{subj}/{chapter}")
            chapter_items = chapter_questions[(subj, chapter)]
            render_shell(
                TOPICS_DIR / subj / f"{chapter}.md",
                f"{subj} · {chapter}",
                chapter_items,
                attrs(subject=subj, chapter=chapter),
                [("← 返回按知识点刷题总览", "/topics/")],
            )
            generated_pages += 1
            for point in ch["points"]:
                wiki_path = WIKI_DIR / subj / f"{point}.md"
                wiki_href = encode_md_url(f"/wiki/{subj}/{point}") if wiki_path.exists() else None
                render_shell(
                    TOPICS_DIR / subj / chapter / f"{point}.md",
                    f"{subj} · {chapter} · {point}",
                    qsort(point_questions.get(point, [])),
                    attrs(subject=subj, chapter=chapter, point=point),
                    [
                        (f"← 返回「{chapter}」章节", chapter_url),
                        ("← 返回按知识点刷题总览", "/topics/"),
                    ],
                    wiki_href=wiki_href,
                )
                generated_pages += 1

    # 未打标兜底桶：保证「已标注 + 未打标 = 收录总题数」口径透明
    untagged_sorted = qsort(untagged_questions)
    render_shell(
        TOPICS_DIR / "未打标.md",
        "未打标题目",
        untagged_sorted,
        attrs(untagged="true"),
        [("← 返回按知识点刷题总览", "/topics/")],
    )
    generated_pages += 1

    # Generate topics/README.md
    total_q = len(questions)
    tagged_q = total_q - len(untagged_questions)
    total_chapters = sum(len(g["chapters"]) for g in subject_groups)
    total_points = len(point_meta)
    incomplete_q = sum(1 for q in questions if q.get("incomplete"))
    solved_q = sum(
        1 for q in questions if not q.get("incomplete") and ds.entry_has_any_solution(sol_map.get(q["id"]))
    )
    pct = f"{tagged_q / total_q * 100:.1f}%" if total_q else "0.0%"

    readme: list[str] = [
        "# 按知识点刷题总览",
        "",
        "本页由 `scripts/pipeline/build_pages.py` 根据 `data/knowledge.json` 与题库 `knowledge_tags` 自动生成，支持「学科 → 章 → 知识点」三级浏览单题（一题可对应 1–3 个知识点）。",
        "",
        f"- 收录总题数：**{total_q}**",
        f"- 已标注知识点：**{tagged_q}**（{pct}）",
        f"- 未打标：**{len(untagged_questions)}**（见底部「未打标」兜底桶）",
        f"- 知识点体系：**{len(subject_groups)} 学科 / {total_chapters} 章 / {total_points} 知识点**",
        f"- 已解答进度：**{solved_q} / {total_q - incomplete_q}**",
        f"- 回忆不全：**{incomplete_q}**",
        "",
        "> 一题可对应多个知识点，因此下方各知识点题数之和大于去重后的已标注总数。",
        "",
    ]

    for group in subject_groups:
        subj = group["subject"]
        subj_items: dict[str, dict] = {}
        for ch in group["chapters"]:
            for q in chapter_questions[(subj, ch["chapter"])]:
                subj_items[q["id"]] = q
        readme.extend([
            f"## {subj}（{len(group['chapters'])} 章 · {sum(len(ch['points']) for ch in group['chapters'])} 知识点 · {len(subj_items)} 题）",
            "",
        ])
        for ch in group["chapters"]:
            chapter = ch["chapter"]
            chapter_url = encode_md_url(f"/topics/{subj}/{chapter}")
            chapter_items = chapter_questions[(subj, chapter)]
            _, ch_solved, ch_comp, ch_inc = qstats(chapter_items)
            readme.extend([
                f"### [{chapter}]({chapter_url})（{len(chapter_items)} 题 · 已解答 {ch_solved}/{ch_comp} · 回忆不全 {ch_inc}）",
                "",
                "| 知识点 | 题数 | 解答进度 | 回忆不全 |",
                "| :--- | ---: | :---: | ---: |",
            ])
            for point in ch["points"]:
                items = point_questions.get(point, [])
                cnt, p_solved, p_comp, p_inc = qstats(items)
                progress = f"{p_solved} / {p_comp}" if p_comp > 0 else "—"
                if cnt > 0:
                    point_url = encode_md_url(f"/topics/{subj}/{chapter}/{point}")
                    readme.append(f"| [{point}]({point_url}) | {cnt} | {progress} | {p_inc} |")
                else:
                    readme.append(f"| {point} | 0 | — | 0 |")
            readme.append("")

    _, u_solved, u_comp, u_inc = qstats(untagged_sorted)
    readme.extend([
        "## 未打标（兜底桶）",
        "",
        f"暂无 `knowledge_tags` 的题目单独收录，保证口径透明：**{tagged_q} 已标注 + {len(untagged_sorted)} 未打标 = {total_q} 收录总题数**。",
        "",
        f"- [未打标题目（{len(untagged_sorted)}）](/topics/未打标) | 已解答 {u_solved} / {u_comp} | 回忆不全 {u_inc} |",
        "",
    ])

    (TOPICS_DIR / "README.md").write_text("\n".join(readme), encoding="utf-8")
    return generated_pages


def build_year_readmes(questions: list[dict], sol_map: dict[str, dict]) -> int:
    """Refresh papers/<year>/README.md from real YAML frontmatter and solution progress."""
    if not PAPERS_ROOT.exists():
        return 0

    paper_progress: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [solved, complete]
    for q in questions:
        sp = str(q.get("source_path") or "").replace("\\", "/")
        if not sp or q.get("incomplete"):
            continue
        paper_progress[sp][1] += 1
        if ds.entry_has_any_solution(sol_map.get(q["id"])):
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
                "> 暂无已生成解答的关联真题。随着 `scripts/content/solve_questions.py` 逐步运行，这里会自动汇总引用本知识点的真题年份、学校、题号与一句话用法。",
                "",
                AUTO_END,
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"共关联 **{len(q_rows)}** 道已解答真题（按年份倒序）：",
            "",
            "| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |",
            "| :---: | :--- | :---: | :--- | :--- |",
        ]
    )
    q_rows_sorted = sorted(
        q_rows,
        key=lambda pair: (-int(pair[0]["year"]) if str(pair[0]["year"]).isdigit() else 0, pair[0]["school"], pair[0]["id"]),
    )
    for q, brief in q_rows_sorted:
        brief_clean = (brief or "—").replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {q['year']} | {q['school']} | {q['qnum']} | {brief_clean} | [查看解析](/filter?id={q['id']}) |"
        )
    lines.extend(["", AUTO_END])
    return "\n".join(lines)


def _extract_wiki_status(text: str) -> str:
    match = re.search(r"状态：`([^`]+)`", text)
    if not match:
        return "待撰写"
    raw = match.group(1).strip()
    if not raw or raw == "待补充":
        return "待撰写"
    return raw


def _normalize_wiki_count_status(page_status: str) -> str:
    """Map descriptive status labels to the aggregate status buckets.

    Labels such as ``AI 初稿（Wiki 2.0）`` are descriptive variants of the
    AI-draft status. They must count as ``AI 初稿`` instead of falling into the
    uncounted "其他" bucket; the original label is still preserved on the page.
    """
    if page_status.startswith("AI 初稿（") and page_status.endswith("）"):
        return "AI 初稿"
    return page_status


def _default_wiki_skeleton(subj: str, entry: dict) -> str:
    name = entry["name"].strip()
    aliases = entry.get("aliases", [])
    chapter = str(entry.get("chapter", "待整理"))
    syllabus = entry.get("syllabus_points", [])
    alias_line = f"> 常见别名：{' / '.join(aliases)}\n" if aliases else ""
    syllabus_lines = "\n".join(f"- {point}" for point in syllabus) or "- 待补充"
    return (
        f"# {name}\n\n"
        f"> 所属科目：{subj} · 章节：{chapter} · 状态：`大纲骨架`\n"
        + alias_line
        + "\n[← 返回知识点讲解总览](/wiki/)\n\n"
        "## 大纲定位\n\n"
        f"- 所属章节：{chapter}\n"
        f"- 大纲要点：\n{syllabus_lines}\n\n"
        "## 核心定义与适用条件\n\n"
        "_大纲骨架：待补充定义、定理条件与结论。_\n\n"
        "## 二级结论与常用推论\n\n"
        "_待补充。_\n\n"
        "## 适用边界与反例\n\n"
        "_待补充适用条件、常见误用与反例。_\n\n"
        "## 高频例题与套路\n\n"
        "_待补充例题与解题步骤。_\n\n"
    )


def _update_wiki_alias_hint(text: str, aliases: list[str]) -> str:
    lines = text.splitlines()
    alias_prefix = "> 常见别名："
    alias_line = f"{alias_prefix}{' / '.join(aliases)}" if aliases else ""
    alias_index = next((i for i, line in enumerate(lines) if line.startswith(alias_prefix)), None)
    if alias_index is not None:
        if alias_line:
            lines[alias_index] = alias_line
        else:
            lines.pop(alias_index)
    elif alias_line:
        meta_index = next((i for i, line in enumerate(lines) if line.startswith("> 所属科目：")), None)
        if meta_index is not None:
            lines.insert(meta_index + 1, alias_line)
        else:
            title_index = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
            lines.insert((title_index + 1) if title_index is not None else 0, alias_line)
    return "\n".join(lines)


def build_wiki(
    knowledge: dict,
    questions: list[dict],
    sol_map: dict[str, dict],
    alias_to_canon: dict[str, str],
) -> int:
    """Create/update wiki/<科目>/<知识点>.md while preserving manual content above AUTO_START."""
    WIKI_DIR.mkdir(parents=True, exist_ok=True)

    kp_to_questions: dict[str, list[tuple[dict, str]]] = defaultdict(list)
    for q in questions:
        entry = sol_map.get(q["id"])
        if not entry:
            continue
        for kp in entry.get("knowledge_points") or []:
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
        active_entries = [
            entry for entry in entries
            if kp_to_questions.get(entry["name"].strip()) or (subj_dir / f"{entry['name'].strip()}.md").exists()
        ]
        if not active_entries:
            continue
        subj_dir.mkdir(parents=True, exist_ok=True)
        active_entries.sort(key=lambda entry: (int(entry.get("order", 10**9)), entry["name"].strip()))
        chapter_rows: dict[str, list[dict]] = {}

        for entry in active_entries:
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
                existing = _update_wiki_alias_hint(existing, aliases)
                if AUTO_START in existing and AUTO_END in existing:
                    pre = existing.split(AUTO_START)[0].rstrip()
                    post = existing.split(AUTO_END, 1)[1].lstrip()
                    new_text = pre + "\n\n" + auto_block + ("\n\n" + post if post else "\n")
                else:
                    new_text = existing.rstrip() + "\n\n" + auto_block + "\n"
            else:
                new_text = _default_wiki_skeleton(subj, entry) + auto_block + "\n"

            page_status = _extract_wiki_status(new_text)
            # Wiki 2.0 labels are descriptive variants of the AI-draft status;
            # normalize only for aggregate counts and preserve the page label.
            count_status = _normalize_wiki_count_status(page_status)
            status_counts[count_status] += 1

            if not page_path.exists() or new_text != page_path.read_text(encoding="utf-8"):
                page_path.write_text(new_text, encoding="utf-8")
                updated_pages += 1

            alias_str = " / ".join(aliases) if aliases else "—"
            wiki_url = encode_md_url(f"/wiki/{subj}/{name}")
            status_cell = "AI初稿" if page_status == "AI 初稿" else page_status
            chapter_rows.setdefault(str(entry.get("chapter", "未分章")), []).append(
                {
                    "order": int(entry.get("order", 10**9)),
                    "line": f"| [{name}]({wiki_url}) | {alias_str} | `{status_cell}` | {len(q_rows)} |",
                }
            )

        table_lines = [f"## {subj}（{len(active_entries)} 个活跃知识点）", ""]
        chapter_order = {chapter: min(row["order"] for row in rows) for chapter, rows in chapter_rows.items()}
        for chapter in sorted(chapter_rows, key=lambda value: (chapter_order[value], value)):
            table_lines.extend([
                f"### {chapter}",
                "",
                "| 知识点 | 常见别名 | 状态 | 真题数 |",
                "| :--- | :--- | :---: | ---: |",
                *[row["line"] for row in sorted(chapter_rows[chapter], key=lambda item: item["order"])],
                "",
            ])
        summary_sections.append("\n".join(table_lines).rstrip())

    verified_count = status_counts.get("已人工核验", 0) + status_counts.get("已核验", 0)
    draft_count = status_counts.get("AI 初稿", 0) + status_counts.get("AI初稿", 0)
    pending_count = status_counts.get("待撰写", 0)
    skeleton_count = status_counts.get("大纲骨架", 0)
    other_count = total_kps - verified_count - draft_count - pending_count - skeleton_count

    if total_kps > 0 and verified_count == total_kps:
        status_summary = f"全部 {total_kps} 个核心知识点已人工核验；真题关联表将随解答生成持续自动填充。"
    elif total_kps > 0 and draft_count == total_kps:
        status_summary = (
            f"全部 {total_kps} 个核心知识点已撰写 AI 初稿，未经完全人工核验；"
            "真题关联表将随解答生成持续自动填充。"
        )
    elif total_kps > 0 and pending_count == 0 and other_count == 0 and skeleton_count == 0:
        status_summary = (
            f"全部 {total_kps} 个核心知识点已撰写讲解"
            f"（已人工核验 {verified_count} / AI 初稿 {draft_count}）；"
            "真题关联表将随解答生成持续自动填充。"
        )
    else:
        status_summary = (
            f"当前展示 {total_kps} 个有真题关联或已有正文的知识点"
            f"（已人工核验 {verified_count} / AI 初稿 {draft_count} / 大纲骨架 {skeleton_count} / 待撰写 {pending_count}）；"
            "真题关联表将随解答生成持续自动填充。"
        )

    status_bullet = (
        f"- 撰写状态：已人工核验 **{verified_count}** 个 · AI 初稿 **{draft_count}** 个 · 大纲骨架 **{skeleton_count}** 个 · 待撰写 **{pending_count}** 个"
    )
    if other_count > 0:
        status_bullet += f" · 其他 **{other_count}** 个"

    wiki_readme = [
        "# 知识点讲解 Wiki",
        "",
        f"> **当前状态：{status_summary}**",
        ">",
        "> 每个知识点页面保留人工正文，新增页面先生成大纲骨架；脚本重跑**不会覆盖**手写内容，仅刷新别名提示与真题反链。"
        "下方 `AUTO-QUESTIONS` 区块由 `scripts/pipeline/build_pages.py` 自动从 ZiiMath v3 分片题库汇总关联真题表。",
        "",
        f"- 预置核心知识点：**{total_kps}** 个",
        status_bullet,
        f"- 已有真题关联：**{total_linked_kps}** 个",
        "",
        "## 如何使用",
        "",
        "1. 运行 `scripts/content/solve_questions.py` 为单题生成 AI 参考解答与 `knowledge_points`；",
        "2. 运行 `scripts/pipeline/build_pages.py` 自动刷新本目录真题关联表及单题知识点双链；",
        "3. 欢迎提交 PR 完善任意知识点的定义、定理证明与常见反例。",
        "",
    ]
    wiki_readme.extend(sec + "\n" for sec in summary_sections)
    (WIKI_DIR / "README.md").write_text("\n".join(wiki_readme), encoding="utf-8")
    return updated_pages


def build_archived_pages() -> int:
    """Generate read-only archived/<year>.md pages from data/archive/<year>_raw_issues.json.

    These pages are excluded from localSearch (config.mts `_render`) and from the
    main sidebar; they are reachable only via explicit `archive_ref` links.
    """
    if not ARCHIVE_DIR.is_dir():
        return 0
    ARCHIVED_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    for path in sorted(ARCHIVE_DIR.glob("*_raw_issues.json")):
        year = path.stem.split("_", 1)[0]
        payload = json.loads(path.read_text(encoding="utf-8"))
        items = payload.get("items") or []
        lines = [
            "---",
            f"title: {year} 年原回忆问题题归档",
            "aside: false",
            "pageClass: zii-archived-page",
            "---",
            "",
            f"# {year} 年原回忆问题题归档",
            "",
            "> 本页为隐藏归档，仅用于追溯原回忆题干与 AI 校对说明；**不进入默认刷题库与搜索结果**。"
            f"完整旧解答快照见 `data/archive/{year}_raw_issues.json`。",
            "",
            f"共 **{len(items)}** 条原始记录。",
            "",
        ]
        for item in items:
            tags = "、".join(item.get("issue_tags") or []) or "incomplete"
            qid_lower = str(item["id"]).lower()
            lines.extend(
                [
                    # VitePress 会给数字开头的标题 slug 加 "_" 前缀（id="_2026-…"），
                    # 与 archive_page_href 的 `#<qid_lower>` 不匹配；注入显式锚点保证跳转。
                    f'<a id="{qid_lower}"></a>',
                    "",
                    f"## {item['id']}",
                    "",
                    f"- 来源：{item.get('year')} {item.get('school')} · {item.get('subject')} · 第 {item.get('qnum')} 题",
                    f"- 标记：{tags}" + (" · 含旧解答快照" if item.get("old_solution") else ""),
                ]
            )
            for note in item.get("proofread_notes") or []:
                lines.append(f"- {note}")
            lines.extend(["", str(item.get("stem") or "").strip(), "", "---", ""])
        (ARCHIVED_DIR / f"{year}.md").write_text("\n".join(lines), encoding="utf-8")
        written += 1
    return written


def main() -> None:
    knowledge: dict = (
        json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
        if KNOWLEDGE_PATH.exists()
        else {"pending_knowledge": []}
    )
    ds.rebuild_manifest()
    questions, sol_map = ds.load_all_questions_and_solutions()
    alias_to_canon, _canon_to_subj = build_knowledge_index(knowledge)

    # build_wiki 先于 build_topics，确保知识点页的「查看讲义 →」互链与当前 wiki/ 完全一致
    wiki_pages = build_wiki(knowledge, questions, sol_map, alias_to_canon)
    years_updated = build_year_readmes(questions, sol_map)
    topic_pages = build_topics(knowledge, questions, sol_map)
    archived_pages = build_archived_pages()

    print(f"已生成 topics/ 三级壳页：{topic_pages} 页 + topics/README.md（轻量化动态渲染）")
    print(f"已同步 papers/<year>/README.md：{years_updated} 个年份目录")
    print(f"已生成/更新 wiki/ 知识点页：{wiki_pages} 页 + wiki/README.md")
    print(f"已生成/更新 archived/ 隐藏归档页：{archived_pages} 页")


if __name__ == "__main__":
    main()
