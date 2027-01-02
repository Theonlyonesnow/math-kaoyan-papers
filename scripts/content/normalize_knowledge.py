"""Safely merge knowledge aliases differing only by spacing/case/brackets."""

from __future__ import annotations

import argparse
import json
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


def normalize(value: str) -> str:
    return re.sub(r"[\s()（）\[\]【】{}]", "", str(value)).casefold()


def main() -> int:
    parser = argparse.ArgumentParser(description="合并仅存在空格、大小写或括号差异的知识点别名")
    parser.add_argument("--dry-run", action="store_true", help="只预览；默认模式")
    parser.add_argument("--write", action="store_true", help="写入 knowledge.json 与受影响 shard")
    args = parser.parse_args()
    if args.dry_run and args.write:
        parser.error("--dry-run 与 --write 不能同时使用")

    knowledge = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    formal: list[tuple[str, dict]] = [
        (subject, row)
        for subject, entries in knowledge.items()
        if subject != "pending_knowledge" and isinstance(entries, list)
        for row in entries
        if isinstance(row, dict) and row.get("name")
    ]
    formal_by_norm: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for subject, row in formal:
        canonical = str(row["name"])
        for label in [canonical] + [str(x) for x in (row.get("aliases") or [])]:
            formal_by_norm[normalize(label)].add((subject, canonical))

    conflicts = [rows for rows in formal_by_norm.values() if len(rows) > 1]
    pending = [row for row in knowledge.get("pending_knowledge", []) if isinstance(row, dict)]
    candidates: list[tuple[dict, str, str]] = []
    ambiguous: list[tuple[str, list[str]]] = []
    for row in pending:
        raw = str(row.get("name") or "").strip()
        matches = sorted({canonical for _, canonical in formal_by_norm.get(normalize(raw), set())})
        if len(matches) == 1:
            if raw != matches[0]:
                candidates.append((row, raw, matches[0]))
        elif len(matches) > 1:
            ambiguous.append((raw, matches))

    questions, solution_map = ds.load_all_questions_and_solutions()
    q_by_id = {str(q.get("id")): q for q in questions}
    packs_by_year: dict[int, dict] = {}
    for year in ds.list_data_years():
        packs_by_year[year] = ds.load_year_solutions(year)

    candidate_names = {normalize(raw): (raw, canonical) for _, raw, canonical in candidates}
    affected: dict[str, set[str]] = defaultdict(set)
    affected_shards: dict[str, set[tuple[int, str]]] = defaultdict(set)
    for qid, entry in solution_map.items():
        q = q_by_id.get(str(qid))
        if not q:
            continue
        year = int(q.get("year") or 0)
        packs = packs_by_year.get(year, {})
        shard_id, actual_entry = ds.find_solution_shard(q, packs)
        if not shard_id or actual_entry is None:
            continue
        for kp in actual_entry.get("knowledge_points") or []:
            name = kp.get("name", "") if isinstance(kp, dict) else str(kp)
            item = candidate_names.get(normalize(name))
            if item:
                raw, canonical = item
                if name != canonical:
                    affected[raw].add(str(qid))
                    affected_shards[raw].add((year, shard_id))

    print(f"正式知识点：{len(formal)}；pending：{len(pending)}")
    if conflicts:
        print("正式词表存在规范化多义冲突：")
        for rows in conflicts:
            print("  " + " / ".join(f"{subject}:{name}" for subject, name in sorted(rows)))
    if ambiguous:
        print("pending 对应多个正式知识点：")
        for raw, matches in ambiguous:
            print(f"  {raw} -> {' / '.join(matches)}")
    print(f"明确格式别名候选：{len(candidates)}")
    all_affected_qids: set[str] = set()
    all_affected_shards: set[tuple[int, str]] = set()
    for _, raw, canonical in candidates:
        all_affected_qids.update(affected.get(raw, set()))
        all_affected_shards.update(affected_shards.get(raw, set()))
        print(
            f"  {raw} -> {canonical} | 题目记录 {len(affected.get(raw, set()))} | "
            f"受影响 shard {len(affected_shards.get(raw, set()))}"
        )
    print(f"合计去重影响：{len(all_affected_qids)} 条题目记录 | {len(all_affected_shards)} 个 shard")

    if conflicts or ambiguous:
        print("发现规范化多义冲突；不继续处理。")
        return 2
    if not args.write:
        print("dry-run：未写入任何文件。")
        return 0
    if not candidates:
        print("没有可安全合并的别名。")
        return 0

    canonical_by_norm = {normalize(raw): canonical for _, raw, canonical in candidates}
    changed_by_year: dict[int, set[str]] = defaultdict(set)
    for year in ds.list_data_years():
        questions_for_year = ds.load_year_questions(year)
        packs = ds.load_year_solutions(year)
        for question in questions_for_year:
            shard_id, entry = ds.find_solution_shard(question, packs)
            if not shard_id or entry is None:
                continue
            changed = False
            for kp in entry.get("knowledge_points") or []:
                if isinstance(kp, dict):
                    new_name = canonical_by_norm.get(normalize(kp.get("name", "")))
                    if new_name and kp.get("name") != new_name:
                        kp["name"] = new_name
                        changed = True
                elif normalize(str(kp)) in canonical_by_norm:
                    idx = entry["knowledge_points"].index(kp)
                    entry["knowledge_points"][idx] = canonical_by_norm[normalize(str(kp))]
                    changed = True
            if changed:
                changed_by_year[year].add(shard_id)
        if changed_by_year.get(year):
            ds.save_year_solutions(year, packs, changed_shards=changed_by_year[year])

    for row, raw, canonical in candidates:
        for subject, entries in knowledge.items():
            if subject == "pending_knowledge" or not isinstance(entries, list):
                continue
            for entry in entries:
                if isinstance(entry, dict) and entry.get("name") == canonical:
                    aliases = entry.setdefault("aliases", [])
                    if raw not in aliases and raw != canonical:
                        aliases.append(raw)
                    break
    merged_names = {id(row) for row, _, _ in candidates}
    knowledge["pending_knowledge"] = [
        row for row in knowledge.get("pending_knowledge", []) if id(row) not in merged_names
    ]
    KNOWLEDGE_PATH.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ds.rebuild_manifest()
    print(f"已更新 {sum(len(v) for v in changed_by_year.values())} 个 shard 并重建 manifest。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
