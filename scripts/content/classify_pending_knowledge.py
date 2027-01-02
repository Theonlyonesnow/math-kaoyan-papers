"""Classify pending knowledge names against the private v2 taxonomy draft.

This script never writes under data/. The only result target is
_info_and_todo/drafts/pending_mapping_draft.json; resumable state lives under _parsed/.
By default it performs a local dry-run and makes no network request.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)

KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
TAXONOMY_PATH = ROOT / "_info_and_todo" / "drafts" / "knowledge_v2_draft.json"
AUDIT_PATH = ROOT / "_parsed" / "knowledge_audit.md"
CHECKPOINT_PATH = ROOT / "_parsed" / "classify_pending_knowledge_checkpoint.json"
OUTPUT_PATH = ROOT / "_info_and_todo" / "drafts" / "pending_mapping_draft.json"
DEFAULT_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"

CLASSIFIER_SYSTEM_PROMPT = """你是考研数学知识词典的分类助手。只依据用户给出的封闭标准词表分类，不得新造 target。
输出必须是 JSON 数组，数组中每个对象严格包含 id、action、target、note 四个字段；id 必须原样对应输入整数编号。
action 只能为 alias、method_tag、keep_pending。alias 的 target 必须逐字等于词表中的某个标准 name；另两种 action 的 target 必须为空字符串。
反证法、反例构造、数学归纳法、AM-GM 不等式等跨章节纯解题方法标为 method_tag，不要硬塞进知识小节。
概念明确落入一个标准小节，或是其直接子技巧/同义词时才标 alias。确实没有合适小节时标 keep_pending。
保留输入顺序，每个 pending 恰好输出一次。note 用简短中文说明理由。只输出 JSON 数组，不要代码围栏或额外文字。"""


def normalize(value: str) -> str:
    return re.sub(r"\s+", "", value).casefold()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_audit_counts() -> dict[str, dict[str, Any]]:
    """Read only compact pending rows from the local audit Markdown table."""
    if not AUDIT_PATH.exists():
        return {}
    lines = AUDIT_PATH.read_text(encoding="utf-8").splitlines()
    in_pending = False
    result: dict[str, dict[str, Any]] = {}
    for line in lines:
        if line.startswith("## 待审知识点"):
            in_pending = True
            continue
        if in_pending and line.startswith("## "):
            break
        if not in_pending or not line.startswith("|") or line.startswith("| :"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if len(cells) < 7 or cells[0] == "pending 知识点":
            continue
        try:
            counts = {"MA": int(cells[1]), "HA": int(cells[2]), "MIX": int(cells[3])}
        except ValueError:
            continue
        result[cells[0]] = {"counts": counts, "main_source": cells[5]}
    return result


def build_targets(taxonomy: dict[str, list[dict[str, Any]]]) -> tuple[list[dict[str, str]], dict[str, set[str]]]:
    targets: list[dict[str, str]] = []
    aliases: dict[str, set[str]] = defaultdict(set)
    for subject, entries in taxonomy.items():
        for item in entries:
            name = item["name"]
            targets.append({"subject": subject, "chapter": item["chapter"], "name": name})
            for value in [name, *item.get("aliases", [])]:
                aliases[normalize(value)].add(name)
    conflicts = {key: sorted(names) for key, names in aliases.items() if len(names) > 1}
    if conflicts:
        raise ValueError(f"词典别名存在多义冲突，停止分类：{list(conflicts.items())[:8]}")
    return targets, aliases


def load_pending() -> list[dict[str, Any]]:
    source = load_json(KNOWLEDGE_PATH)
    rows = source.get("pending_knowledge", [])
    if not isinstance(rows, list):
        raise ValueError("data/knowledge.json 的 pending_knowledge 不是数组")
    stats = load_audit_counts()
    pending: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        name = str(row.get("name", "")).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        audit = stats.get(name, {})
        counts = audit.get("counts") or {"MA": 0, "HA": 0, "MIX": 0}
        main_source = audit.get("main_source") or row.get("subject", "未知")
        pending.append({"name": name, "counts": counts, "main_source": main_source})
    return pending


def make_prompt(batch: list[dict[str, Any]], targets: list[dict[str, str]]) -> str:
    target_text = "\n".join(
        f"- {item['name']}（{item['subject']} / {item['chapter']}）" for item in targets
    )
    items = [
        {
            "id": index,
            "pending": item["name"],
            "MA": item["counts"]["MA"],
            "HA": item["counts"]["HA"],
            "MIX": item["counts"]["MIX"],
            "主要来源": item["main_source"],
        }
        for index, item in enumerate(batch, 1)
    ]
    return (
        "将下列 pending 项逐条分类。各学科出现频次和主要来源仅用于消歧。\n\n"
        "封闭标准词表（alias 的 target 只能取这里的 name）：\n"
        f"{target_text}\n\n待分类条目：\n"
        f"{json.dumps(items, ensure_ascii=False, indent=2)}\n\n"
        '格式示例：[ {"id":1,"action":"alias","target":"标准词名","note":"直接同义"} ]'
    )


def parse_model_array(raw: str) -> list[dict[str, Any]]:
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip(), flags=re.I)
    start = text.find("[")
    if start < 0:
        raise ValueError("返回中没有 JSON 数组")
    value, _ = json.JSONDecoder().raw_decode(text[start:])
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError("模型返回不是对象数组")
    return value


def validate_batch(
    rows: list[dict[str, Any]], expected: list[dict[str, Any]], target_names: set[str]
) -> tuple[dict[int, dict[str, str]], dict[int, str]]:
    """Return individually valid rows and per-id errors; never fail the whole batch."""
    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        value = row.get("id")
        if isinstance(value, int) and not isinstance(value, bool):
            grouped[value].append(row)
    valid: dict[int, dict[str, str]] = {}
    errors: dict[int, str] = {}
    for index, item in enumerate(expected, 1):
        matches = grouped.get(index, [])
        if not matches:
            errors[index] = "missing id"
            continue
        if len(matches) != 1:
            errors[index] = "duplicate id"
            continue
        row = matches[0]
        action = row.get("action")
        target = row.get("target", "")
        if action not in {"alias", "method_tag", "keep_pending"}:
            errors[index] = f"invalid action: {action!r}"
            continue
        if action == "alias" and (not isinstance(target, str) or target not in target_names):
            errors[index] = f"target outside vocabulary: {target!r}"
            continue
        if action != "alias" and target not in ("", None):
            errors[index] = f"target must be empty for {action}"
            continue
        valid[index] = {
            "pending": item["name"],
            "action": str(action),
            "target": target or "",
            "note": str(row.get("note", "")).strip(),
        }
    return valid, errors


def save_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="将 pending_knowledge 映射到私密 v2 标准词典草案")
    parser.add_argument("--batch-size", type=int, default=25)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="write", action="store_false", help="只读预览（默认）")
    mode.add_argument("--write", dest="write", action="store_true", help="调用 ModelScope 并写映射草案")
    parser.set_defaults(write=False)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size 必须大于 0")

    taxonomy = load_json(TAXONOMY_PATH)
    targets, alias_lookup = build_targets(taxonomy)
    pending = load_pending()
    auto = [item for item in pending if normalize(item["name"]) in alias_lookup]
    unmatched = [item for item in pending if normalize(item["name"]) not in alias_lookup]
    prior_checkpoint = load_json(CHECKPOINT_PATH) if CHECKPOINT_PATH.exists() else {"completed": {}}
    completed: dict[str, dict[str, str]] = prior_checkpoint.get("completed", {})
    remaining = [item for item in unmatched if item["name"] not in completed]
    batches = [remaining[i : i + args.batch_size] for i in range(0, len(remaining), args.batch_size)]
    print(f"标准词条：{len(targets)} | pending 总数：{len(pending)} | 明确规则自动命中：{len(auto)}")
    print(f"模型待归类总数：{len(unmatched)} | checkpoint 已完成：{len(completed)} | 本次待处理：{len(remaining)}")
    print(f"批大小：{args.batch_size} | 剩余批次：{len(batches)}")
    if not args.write:
        if batches:
            preview = make_prompt(batches[0], targets)
            print("\n脱敏 prompt 预览（展示词表开头与首批待分类内容；未加载密钥、未联网）：\n")
            if len(preview) > 1500:
                print(preview[:520] + "\n…[中间为其余封闭标准词表，完整词表会随请求发送]…\n" + preview[-900:])
            else:
                print(preview)
        return

    from dotenv import load_dotenv
    import solve_questions as solver

    load_dotenv(ROOT / ".env")
    api_key = (os.getenv("CUSTOM_API_KEY") or os.getenv("MODELSCOPE_API_KEY") or "").strip()
    if not api_key or "粘贴" in api_key:
        raise SystemExit("未检测到有效 ModelScope API key；未写入结果。")
    solver.SYSTEM_PROMPT = CLASSIFIER_SYSTEM_PROMPT
    model = DEFAULT_MODEL
    target_names = {item["name"] for item in targets}
    checkpoint = prior_checkpoint
    checkpoint.setdefault("completed", completed)
    target_names = {item["name"] for item in targets}

    def save_progress(errors: dict[str, str] | None = None) -> None:
        save_json(CHECKPOINT_PATH, {"model": model, "completed": completed})
        current_mappings = [completed[item["name"]] for item in unmatched if item["name"] in completed]
        unresolved = [item["name"] for item in remaining if item["name"] not in completed]
        save_json(OUTPUT_PATH, {
            "source": "data/knowledge.json pending_knowledge",
            "taxonomy": "_info_and_todo/drafts/knowledge_v2_draft.json",
            "model": model,
            "pending_total": len(pending),
            "auto_matched_count": len(auto),
            "mappings": current_mappings,
            "unresolved": [{"pending": name, "last_error": (errors or {}).get(name, "needs retry")} for name in unresolved],
        })

    for index, batch in enumerate(batches, 1):
        todo = list(batch)
        last_errors: dict[str, str] = {}
        for attempt in range(3):  # first call plus two local retries
            if not todo:
                break
            print(f"处理批次 {index}/{len(batches)}，尝试 {attempt + 1}/3（{len(todo)} 条）")
            try:
                raw, _finish_reason = solver.call_modelscope(api_key, model, make_prompt(todo, targets))
                rows = parse_model_array(raw)
                valid, invalid = validate_batch(rows, todo, target_names)
            except Exception as exc:
                valid, invalid = {}, {i: f"response error: {type(exc).__name__}: {exc}" for i in range(1, len(todo) + 1)}
            for local_id, item in valid.items():
                completed[item["pending"]] = item
            last_errors = {
                todo[local_id - 1]["name"]: reason
                for local_id, reason in invalid.items()
                if 1 <= local_id <= len(todo)
            }
            save_progress(last_errors)
            todo = [todo[local_id - 1] for local_id in sorted(invalid) if 1 <= local_id <= len(todo)]
        if todo:
            names = ", ".join(item["name"] for item in todo)
            print(f"  留待下次重试：{names}")
        save_progress(last_errors)

    final_count = sum(item["name"] in completed for item in unmatched)
    unresolved_count = len(unmatched) - final_count
    print(f"映射草案已增量保存：{OUTPUT_PATH.relative_to(ROOT)}（已完成 {final_count}/{len(unmatched)}，待重试 {unresolved_count}）")


if __name__ == "__main__":
    main()
