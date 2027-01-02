"""Export a local, aggregate-only knowledge point audit to _parsed/."""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

ROOT = ds.ROOT
KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
OUTPUT_PATH = ROOT / "_parsed" / "knowledge_audit.md"


def normalize(value: str) -> str:
    return re.sub(r"[\s()（）\[\]【】{}]", "", str(value)).casefold()


def pack_for_question(question: dict) -> str:
    pack = question.get("solution_pack")
    if pack in {"MA", "HA", "MIX"}:
        return pack
    shard = str(question.get("solution_shard") or "")
    if shard.startswith(("MA-", "HA-", "MIX-")):
        return shard.split("-", 1)[0]
    return ds.get_solution_pack(str(question.get("subject") or ""))


def labels(row: dict) -> list[str]:
    return [str(row.get("name") or "")] + [
        str(alias) for alias in (row.get("aliases") or []) if str(alias).strip()
    ]


def main() -> None:
    import json

    knowledge = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    questions, solution_map = ds.load_all_questions_and_solutions()
    q_by_id = {str(q.get("id")): q for q in questions}

    formal: list[tuple[str, dict]] = [
        (subject, row)
        for subject, entries in knowledge.items()
        if subject != "pending_knowledge" and isinstance(entries, list)
        for row in entries
        if isinstance(row, dict) and row.get("name")
    ]
    pending = [row for row in knowledge.get("pending_knowledge", []) if isinstance(row, dict)]

    formal_lookup: dict[str, set[str]] = defaultdict(set)
    pending_lookup: dict[str, set[str]] = defaultdict(set)
    for _, row in formal:
        for label in labels(row):
            formal_lookup[normalize(label)].add(str(row["name"]))
    for row in pending:
        pending_lookup[normalize(str(row.get("name") or ""))].add(str(row.get("name") or ""))

    formal_ids: dict[str, set[str]] = defaultdict(set)
    pending_ids: dict[str, set[str]] = defaultdict(set)
    formal_packs: dict[str, set[str]] = defaultdict(set)
    pending_packs: dict[str, set[str]] = defaultdict(set)
    for qid, entry in solution_map.items():
        q = q_by_id.get(str(qid), {})
        pack = pack_for_question(q)
        for kp in entry.get("knowledge_points") or []:
            raw_name = kp.get("name", "") if isinstance(kp, dict) else str(kp)
            key = normalize(raw_name)
            for name in formal_lookup.get(key, set()):
                formal_ids[name].add(str(qid))
                formal_packs[name].add(pack)
            for name in pending_lookup.get(key, set()):
                pending_ids[name].add(str(qid))
                pending_packs[name].add(pack)

    # Pending records keep first_seen_in; include it as a source association even
    # if the entry's point spelling has not yet been normalized.
    for row in pending:
        name = str(row.get("name") or "")
        qid = str(row.get("first_seen_in") or "")
        if qid and qid in q_by_id:
            pending_ids[name].add(qid)
            pending_packs[name].add(pack_for_question(q_by_id[qid]))

    suffixes = ("判别法", "定理", "公式", "准则", "原理", "定律", "方法", "法")
    near: dict[str, list[tuple[str, str]]] = defaultdict(list)
    all_names = [
        ("formal", label)
        for _, row in formal
        for label in labels(row)
    ] + [("pending", str(row.get("name") or "")) for row in pending]
    seen_pairs: set[tuple[str, str]] = set()
    bases: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for kind, name in all_names:
        base = normalize(name)
        for suffix in suffixes:
            if base.endswith(normalize(suffix)) and len(base) - len(normalize(suffix)) >= 3:
                base = base[: -len(normalize(suffix))]
                break
        bases[base].append((kind, name))
    for rows in bases.values():
        unique = sorted(set(rows))
        if len(unique) < 2:
            continue
        for idx, first in enumerate(unique):
            for second in unique[idx + 1 :]:
                if first[1] == second[1]:
                    continue
                pair = tuple(sorted((first[1], second[1])))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    near[pair[0]].append((pair[1], "近似词条/后缀差异，需人工确认"))

    non_core_keywords = {
        "解析几何": ("解析几何", "二次曲线", "二次曲面", "柱面", "锥面"),
        "常微分方程": ("常微分", "微分方程", "ode"),
        "复变函数": ("复变", "解析函数", "留数", "复积分", "柯西积分"),
        "实变函数": ("实变", "勒贝格", "测度", "可测"),
        "概率论": ("概率", "随机变量", "期望", "方差"),
        "微分几何": ("微分几何", "曲率", "测地线"),
        "近世代数": ("近世代数", "抽象代数", "群论", "环论", "域论"),
    }

    def pack_counts(ids: set[str], all_packs: dict[str, set[str]], name: str) -> dict[str, int]:
        counts = {pack: 0 for pack in ("MA", "HA", "MIX")}
        for qid in ids:
            pack = pack_for_question(q_by_id.get(qid, {}))
            if pack in counts:
                counts[pack] += 1
        for pack in all_packs.get(name, set()):
            counts.setdefault(pack, 0)
        return counts

    lines = [
        "# 全库知识点审计",
        "",
        "> 由 `scripts/content/audit_knowledge.py` 本地生成；关联数按不同题目 ID 去重。",
        f"> 正式知识点：{len(formal)}；pending：{len(pending)}；当前题目：{len(questions)}。",
        "",
        "## 正式知识点（按科目）",
        "",
        "| 科目 | 正式知识点 | MA | HA | MIX | 合计 |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for subject, row in formal:
        name = str(row["name"])
        ids = formal_ids[name]
        counts = pack_counts(ids, formal_packs, name)
        lines.append(
            f"| {subject} | {name} | {counts.get('MA', 0)} | {counts.get('HA', 0)} | "
            f"{counts.get('MIX', 0)} | {len(ids)} |"
        )

    lines += [
        "",
        "## 待审知识点（按关联题数降序）",
        "",
        "| pending 知识点 | MA | HA | MIX | 合计 | 主要来源 | 审计标记 |",
        "| :--- | ---: | ---: | ---: | ---: | :--- | :--- |",
    ]
    pending_rows = []
    for row in pending:
        name = str(row.get("name") or "")
        ids = pending_ids[name]
        counts = pack_counts(ids, pending_packs, name)
        major = max(("MA", "HA", "MIX"), key=lambda p: counts.get(p, 0))
        tags = []
        nkey = normalize(name)
        if formal_lookup.get(nkey):
            tags.append("格式变体候选：" + " / ".join(sorted(formal_lookup[nkey])))
        tags.extend(note for _, note in near.get(name, []))
        for label, words in non_core_keywords.items():
            if any(word.casefold() in name.casefold() for word in words):
                tags.append(f"疑似非数分/高代板块：{label}")
        if not tags:
            tags.append("—")
        pending_rows.append((len(ids), name, counts, major, "; ".join(dict.fromkeys(tags))))
    for total, name, counts, major, audit in sorted(pending_rows, key=lambda x: (-x[0], x[1])):
        lines.append(
            f"| {name} | {counts.get('MA', 0)} | {counts.get('HA', 0)} | {counts.get('MIX', 0)} | "
            f"{total} | {major} | {audit} |"
        )

    lines += ["", "## 近似词条候选", "", "| 词条 A | 词条 B | 原因 |", "| :--- | :--- | :--- |"]
    for first in sorted(near):
        for second, reason in sorted(set(near[first])):
            lines.append(f"| {first} | {second} | {reason} |")
    if not seen_pairs:
        lines.append("| — | — | 未发现后缀近似候选 |")

    conflicts = [
        (key, sorted(names)) for key, names in formal_lookup.items() if len(names) > 1
    ]
    lines += ["", "## 规范化后指向多个正式知识点的冲突", ""]
    if conflicts:
        lines += ["| 规范化键 | 正式知识点候选 |", "| :--- | :--- |"]
        for key, names in sorted(conflicts):
            lines.append(f"| `{key}` | {' / '.join(names)} |")
    else:
        lines.append("未发现。")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"审计报告：{OUTPUT_PATH}")
    print(f"正式知识点：{len(formal)}；pending：{len(pending)}；近似词条对：{len(seen_pairs)}；多义冲突：{len(conflicts)}")
    print("非数分/高代板块标记：" + str(sum("疑似非数分/高代板块" in row[4] for row in pending_rows)))


if __name__ == "__main__":
    main()
