"""Apply the reviewed Wiki 2.0 dictionary and pending mapping locally.

Default mode is a read-only dry-run. --write updates data/knowledge.json and
only solution shards whose knowledge_points change. It never calls a model.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
KNOWLEDGE_PATH = DATA_DIR / "knowledge.json"
DRAFT_PATH = ROOT / "_info_and_todo" / "drafts" / "knowledge_v2_draft.json"
MAPPING_PATH = ROOT / "_info_and_todo" / "drafts" / "pending_mapping_draft.json"


def normalize(value: str) -> str:
    return re.sub(r"\s+", "", value).casefold()


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json_atomic(path: Path, value: Any) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def make_dictionary_plan() -> tuple[dict[str, Any], dict[str, str], dict[str, str], dict[str, Any]]:
    old = read_json(KNOWLEDGE_PATH)
    draft = read_json(DRAFT_PATH)
    mapping_doc = read_json(MAPPING_PATH)
    if not isinstance(draft, dict):
        raise ValueError("knowledge_v2_draft.json 必须是 subject -> array 对象")

    entries = [entry for subject, rows in draft.items() for entry in rows]
    names = [entry.get("name", "").strip() for entry in entries]
    if len(entries) != 126 or any(not name for name in names) or len(set(names)) != len(names):
        raise ValueError(f"词典条目数/名称无效：count={len(entries)}, unique={len(set(names))}")
    for entry in entries:
        required = {"name", "chapter", "order", "syllabus_points", "aliases"}
        if not required.issubset(entry):
            raise ValueError(f"词条字段不完整：{entry.get('name', '<unnamed>')}")

    target_names = set(names)
    alias_to_name: dict[str, str] = {}
    conflict: dict[str, set[str]] = defaultdict(set)
    for entry in entries:
        name = entry["name"].strip()
        for value in [name, *entry.get("aliases", [])]:
            key = normalize(str(value))
            conflict[key].add(name)
            alias_to_name[key] = name
    bad_aliases = {key: sorted(values) for key, values in conflict.items() if len(values) > 1}
    if bad_aliases:
        raise ValueError(f"标准词典存在别名冲突：{list(bad_aliases.items())[:8]}")

    mapping_rows = mapping_doc.get("mappings", [])
    by_pending: dict[str, dict[str, str]] = {}
    for item in mapping_rows:
        pending_name = str(item.get("pending", "")).strip()
        if not pending_name or pending_name in by_pending:
            raise ValueError(f"pending 映射名称为空或重复：{pending_name!r}")
        action, target = item.get("action"), item.get("target", "")
        if action == "alias":
            if target not in target_names:
                raise ValueError(f"非法 alias target：{pending_name} -> {target!r}")
            alias_to_name[normalize(pending_name)] = target
        elif action in {"method_tag", "keep_pending"}:
            if target not in ("", None):
                raise ValueError(f"{action} 必须没有 target：{pending_name}")
        else:
            raise ValueError(f"未知 action：{pending_name} -> {action!r}")
        by_pending[pending_name] = {"action": action, "target": target or "", "note": str(item.get("note", ""))}

    old_pending = old.get("pending_knowledge", [])
    old_pending_names = {str(item.get("name", "")).strip() for item in old_pending}
    existing_formal_names = {
        normalize(str(value))
        for subject, rows in old.items()
        if subject != "pending_knowledge" and isinstance(rows, list)
        for item in rows
        for value in [item.get("name", ""), *item.get("aliases", [])]
    }
    missing_mapping = sorted(
        name for name in old_pending_names
        if name not in by_pending and normalize(name) not in alias_to_name
    )
    extra_mapping = sorted(
        name for name in by_pending
        if name not in old_pending_names and normalize(name) not in existing_formal_names
    )
    if missing_mapping or extra_mapping:
        raise ValueError(f"pending 映射不完整：missing={missing_mapping[:8]}, extra={extra_mapping[:8]}")

    # Carry forward any additional fields on existing formal entries, plus aliases.
    old_formal = {
        item.get("name", "").strip(): item
        for subject, rows in old.items()
        if subject != "pending_knowledge" and isinstance(rows, list)
        for item in rows
    }
    output: dict[str, Any] = {}
    for subject, rows in draft.items():
        output_rows: list[dict[str, Any]] = []
        for draft_entry in rows:
            item = dict(draft_entry)
            previous = old_formal.get(item["name"], {})
            for key, value in previous.items():
                if key not in item:
                    item[key] = value
                elif key == "aliases":
                    item[key] = list(dict.fromkeys([*item[key], *value]))
            item["aliases"] = list(dict.fromkeys(item.get("aliases", [])))
            output_rows.append(item)
        output[subject] = output_rows

    pending_output: list[dict[str, Any]] = []
    action_counts = Counter()
    for item in old_pending:
        name = str(item.get("name", "")).strip()
        record = by_pending.get(name)
        if record is None:
            # A normalization-only match was automatically resolved to one standard name.
            target = alias_to_name.get(normalize(name))
            if target is None:
                raise ValueError(f"pending 未分类：{name}")
            action = "alias"
        else:
            action, target = record["action"], record["target"]
        action_counts[action] += 1
        if action == "alias":
            target_entry = next(entry for rows in output.values() for entry in rows if entry["name"] == target)
            if name != target and name not in target_entry["aliases"]:
                target_entry["aliases"].append(name)
        else:
            pending_item = dict(item)
            pending_item["classification"] = action
            if record and record.get("note"):
                pending_item["classification_note"] = record["note"]
            pending_output.append(pending_item)
    output["pending_knowledge"] = pending_output

    # Recheck collisions after all reviewed pending aliases have been folded in.
    final_aliases: dict[str, set[str]] = defaultdict(set)
    for subject, rows in output.items():
        if subject == "pending_knowledge":
            continue
        for entry in rows:
            for value in [entry["name"], *entry.get("aliases", [])]:
                final_aliases[normalize(str(value))].add(entry["name"])
    final_conflicts = {key: sorted(value) for key, value in final_aliases.items() if len(value) > 1}
    if final_conflicts:
        raise ValueError(f"应用 pending 别名后发生冲突：{list(final_conflicts.items())[:8]}")
    # Include all preserved legacy aliases when normalizing shard names.
    alias_to_name = {}
    for subject, rows in output.items():
        if subject == "pending_knowledge":
            continue
        for entry in rows:
            for value in [entry["name"], *entry.get("aliases", [])]:
                alias_to_name[normalize(str(value))] = entry["name"]
    return output, alias_to_name, {normalize(name): rec["action"] for name, rec in by_pending.items()}, {
        "mapping_doc": mapping_doc,
        "old_pending": old_pending,
        "action_counts": action_counts,
        "final_conflicts": final_conflicts,
    }


def merge_named_rows(rows: list[Any]) -> tuple[list[Any], int]:
    merged: list[Any] = []
    positions: dict[str, int] = {}
    brief_parts: dict[int, list[str]] = {}
    duplicates = 0
    for raw in rows:
        if isinstance(raw, dict):
            row = dict(raw)
            original = str(row.get("name", "")).strip()
        else:
            original = str(raw).strip()
            row = {"name": original}
        if not original:
            merged.append(row)
            continue
        key = normalize(str(row.get("name", original)))
        if key not in positions:
            positions[key] = len(merged)
            merged.append(row)
            if isinstance(row, dict):
                initial_brief = str(row.get("brief", "") or "").strip()
                brief_parts[positions[key]] = [initial_brief] if initial_brief else []
            continue
        duplicates += 1
        existing = merged[positions[key]]
        if isinstance(existing, dict) and isinstance(row, dict):
            parts = brief_parts.setdefault(positions[key], [])
            clean = str(row.get("brief", "") or "").strip()
            if clean and clean not in parts:
                parts.append(clean)
            if parts:
                existing["brief"] = "；".join(parts)
            elif "brief" in existing or "brief" in row:
                existing["brief"] = ""
            for field, value in row.items():
                if field not in {"name", "brief"} and field not in existing:
                    existing[field] = value
                elif field not in {"name", "brief"} and existing.get(field) != value:
                    # Preserve differing auxiliary values without replacing the first value.
                    alternatives = existing.setdefault("_merged_values", {}).setdefault(field, [existing[field]])
                    if value not in alternatives:
                        alternatives.append(value)
    return merged, duplicates


def merge_solution_knowledge(solution: dict[str, Any], alias_to_name: dict[str, str], pending_action: dict[str, str]) -> tuple[int, int, Counter[str]]:
    standard: list[Any] = []
    methods: list[Any] = list(solution.get("method_tags") or [])
    pending: list[Any] = list(solution.get("pending_knowledge_points") or [])
    renamed = 0
    duplicates = 0
    unresolved: Counter[str] = Counter()
    raw_rows = solution.get("knowledge_points") or []
    for raw in raw_rows:
        name = raw.get("name", "").strip() if isinstance(raw, dict) else str(raw).strip()
        key = normalize(name)
        canonical = alias_to_name.get(key)
        if canonical:
            item = dict(raw) if isinstance(raw, dict) else {"name": name}
            if canonical != name:
                renamed += 1
            item["name"] = canonical
            standard.append(item)
            continue
        status = pending_action.get(key)
        if status == "method_tag":
            methods.append(dict(raw) if isinstance(raw, dict) else {"name": name})
            unresolved["method_tag"] += 1
        elif status == "keep_pending":
            pending.append(dict(raw) if isinstance(raw, dict) else {"name": name})
            unresolved["keep_pending"] += 1
        else:
            unresolved["unknown"] += 1
            unresolved[name] += 1
    standard, standard_dupes = merge_named_rows(standard)
    methods, method_dupes = merge_named_rows(methods)
    pending, pending_dupes = merge_named_rows(pending)
    duplicates += standard_dupes + method_dupes + pending_dupes
    solution["knowledge_points"] = standard
    if methods:
        solution["method_tags"] = methods
    else:
        solution.pop("method_tags", None)
    if pending:
        solution["pending_knowledge_points"] = pending
    else:
        solution.pop("pending_knowledge_points", None)
    return renamed, duplicates, unresolved


def main() -> None:
    parser = argparse.ArgumentParser(description="应用审核后的 Wiki 2.0 词典与知识点映射")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="write", action="store_false", help="只读预览（默认）")
    mode.add_argument("--write", dest="write", action="store_true", help="写入 knowledge.json 与受影响的 solution shards")
    parser.set_defaults(write=False)
    args = parser.parse_args()

    output, alias_to_name, pending_action, details = make_dictionary_plan()
    old_pending = details["old_pending"]
    print(f"标准词条：{sum(len(v) for k, v in output.items() if k != 'pending_knowledge')} / 126")
    print(f"pending 分类：alias {details['action_counts']['alias']}（含自动命中） / method_tag {details['action_counts']['method_tag']} / keep_pending {details['action_counts']['keep_pending']}")
    print(f"保留在 pending_knowledge：{len(output['pending_knowledge'])} 条；别名冲突：0；非法 target：0")

    shard_paths = sorted(DATA_DIR.glob("*/solutions/*.json"))
    shard_count = 0
    solution_count = 0
    kp_total = 0
    renamed_total = 0
    duplicate_groups = 0
    changed_paths: list[tuple[Path, dict[str, Any]]] = []
    unresolved: Counter[str] = Counter()
    for path in shard_paths:
        pack = read_json(path)
        shard_count += 1
        solution_count += len(pack)
        changed = False
        for qid, solution in pack.items():
            kps = solution.get("knowledge_points") or []
            kp_total += len(kps)
            renamed, local_dupes, local_unresolved = merge_solution_knowledge(solution, alias_to_name, pending_action)
            renamed_total += renamed
            duplicate_groups += local_dupes
            unresolved.update(local_unresolved)
            if (solution.get("knowledge_points") or []) != kps or local_unresolved["method_tag"] or local_unresolved["keep_pending"]:
                changed = True
        if changed:
            changed_paths.append((path, pack))

    unknown_names = [(key, count) for key, count in unresolved.items() if key not in {"method_tag", "keep_pending", "unknown"}]
    print(f"分包扫描：{shard_count} 个 shard / {solution_count} 条解答 / {kp_total} 个 knowledge_points")
    print(f"预计改名：{renamed_total} 项；合并重复项：{duplicate_groups} 组；受影响 shard：{len(changed_paths)}")
    print(f"非标准 method_tag/keep_pending 引用：{unresolved['method_tag']} / {unresolved['keep_pending']}；未识别名称：{unresolved['unknown']}")
    if unknown_names:
        print("未识别名称样例：" + "、".join(f"{name} ({count})" for name, count in unknown_names[:12]))
    if unresolved["unknown"]:
        raise SystemExit("发现词典与 pending 映射均无法识别的 knowledge_points；为避免误写入，停止。")
    if not args.write:
        print("dry-run 完成：未写入任何文件。")
        return

    # Write only affected shards, then the canonical dictionary. Each file is replaced atomically.
    for path, pack in changed_paths:
        write_json_atomic(path, pack)
    write_json_atomic(KNOWLEDGE_PATH, output)
    print(f"已写入 data/knowledge.json；更新 {len(changed_paths)} 个 shard，缩进 2、UTF-8。")


if __name__ == "__main__":
    main()
