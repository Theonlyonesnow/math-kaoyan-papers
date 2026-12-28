from __future__ import annotations

import json
import shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
QUESTIONS_PATH = ROOT / "data" / "questions.json"
TOPICS_DIR = ROOT / "topics"


def build_topic_to_category(taxonomy: dict[str, list[str]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for cat, topics in taxonomy.items():
        for t in topics:
            if t != "其他":
                mapping[t] = cat
    return mapping


def infer_fallback_category(q: dict) -> str:
    sp = q.get("source_path", "")
    parts = Path(sp).parts
    # papers/<year>/<subject>/<school>.md
    if len(parts) >= 3 and parts[2] in ("数学分析", "高等代数"):
        return parts[2]
    subj = str(q.get("subject", ""))
    if "数学分析" in subj:
        return "数学分析"
    if "高等代数" in subj or "线性代数" in subj:
        return "高等代数"
    return "其他科目"


def paper_link(q: dict) -> str:
    sp = q.get("source_path", "")
    if sp.endswith(".md"):
        return "/" + sp[:-3]
    return f"/papers/{q['year']}/{q['subject']}/{q['school']}"


def format_question_block(q: dict) -> str:
    year = q["year"]
    school = q["school"]
    qnum = q["qnum"]
    score = q.get("score")
    score_str = f"（{score}分）" if score is not None else ""
    incomplete_badge = " `回忆不全`" if q.get("incomplete") else ""
    other_topics = [t for t in q.get("topics", [])]
    tags_str = "、".join(other_topics) if other_topics else "待分类"
    link = paper_link(q)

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
        lines.extend(
            [
                "<details>",
                "<summary>查看参考解答（AI 参考解答，待人工核验）</summary>",
                "",
                "> ⚠️ **AI 参考解答，待人工核验**",
                "",
                str(ai_sol).strip(),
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


def main() -> None:
    taxonomy: dict[str, list[str]] = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    questions: list[dict] = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    topic_to_cat = build_topic_to_category(taxonomy)

    # Group questions by (category, topic)
    buckets: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for q in questions:
        topics = q.get("topics") or ["待分类"]
        for t in topics:
            if t == "待分类":
                cat = infer_fallback_category(q)
                buckets[cat]["待分类"].append(q)
            elif t == "其他":
                cat = infer_fallback_category(q)
                buckets[cat]["其他"].append(q)
            else:
                cat = topic_to_cat.get(t, infer_fallback_category(q))
                buckets[cat][t].append(q)

    # Clean old generated topics/ directory for idempotency
    if TOPICS_DIR.exists():
        shutil.rmtree(TOPICS_DIR)
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate topic markdown pages
    generated_pages = 0
    for cat in list(taxonomy.keys()):
        topics_order = list(taxonomy.get(cat, []))
        # Append 待分类 if present in this category
        if "待分类" in buckets.get(cat, {}) and "待分类" not in topics_order:
            topics_order.append("待分类")

        for topic in topics_order:
            items = buckets.get(cat, {}).get(topic, [])
            if not items:
                continue
            # Sort by year desc, school asc, id asc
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
                content.append(format_question_block(q))

            page_path.write_text("\n".join(content), encoding="utf-8")
            generated_pages += 1

    # Generate topics/README.md overview
    total_q = len(questions)
    unclassified_q = sum(1 for q in questions if q.get("topics") == ["待分类"])
    classified_q = total_q - unclassified_q
    incomplete_q = sum(1 for q in questions if q.get("incomplete"))

    readme: list[str] = [
        "# 按考点刷题总览",
        "",
        "本页由 `scripts/build_topic_pages.py` 根据 `data/questions.json` 自动生成，支持按科目与考点浏览单题（一题可属于多个考点）。",
        "",
        f"- 收录总题数：**{total_q}**",
        f"- 已标注考点：**{classified_q}**（{classified_q / total_q * 100:.1f}%）" if total_q else "- 已标注考点：**0**",
        f"- 待分类：**{unclassified_q}**（{unclassified_q / total_q * 100:.1f}%）" if total_q else "- 待分类：**0**",
        f"- 回忆不全：**{incomplete_q}**",
        "",
    ]

    for cat in list(taxonomy.keys()):
        topics_order = list(taxonomy.get(cat, []))
        if "待分类" in buckets.get(cat, {}) and "待分类" not in topics_order:
            topics_order.append("待分类")

        readme.extend(
            [
                f"## {cat}",
                "",
                "| 考点 | 题数 | 回忆不全 |",
                "| :--- | ---: | ---: |",
            ]
        )
        for topic in topics_order:
            items = buckets.get(cat, {}).get(topic, [])
            cnt = len(items)
            inc = sum(1 for x in items if x.get("incomplete"))
            if cnt > 0:
                readme.append(f"| [{topic}](/topics/{cat}/{topic}) | {cnt} | {inc} |")
            else:
                readme.append(f"| {topic} | 0 | 0 |")
        readme.append("")

    (TOPICS_DIR / "README.md").write_text("\n".join(readme), encoding="utf-8")

    print(f"已生成考点页面：{generated_pages} 页 + topics/README.md")
    print(f"输出目录：{TOPICS_DIR}")


if __name__ == "__main__":
    main()
