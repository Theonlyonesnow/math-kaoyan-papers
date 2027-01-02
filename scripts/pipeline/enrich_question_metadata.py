"""Fill missing difficulty / knowledge_points in v3 solution shards.

Default mode is local-only dry-run. API and data writes require --write.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402
import solve_questions as sq  # noqa: E402

MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
CHECKPOINT = ROOT / "_parsed" / "enrich_metadata_done.json"
BLOCK_RE = re.compile(r"===QID:\s*([^\r\n=]+?)\s*===\s*(.*?)===END===", re.DOTALL)
SECTION_MARKER_RE = re.compile(
    r"===\s*(DIFFICULTY|KNOWLEDGE_JSON)(?:\s*[:：]\s*([^\r\n=]*?))?\s*==="
)

RUBRIC = """难度按 1 到 5 分级：
1 = 基础概念或直接计算；
2 = 常规基础题；
3 = 中等综合题；
4 = 较难、技巧性强或复杂证明；
5 = 压轴题或竞赛级难题。
请综合题干与已有 AI 解答判断，不因解答写得长就抬高难度。"""


def solution_text(entry: dict, limit: int) -> str:
    solutions = entry.get("ai_solutions") or []
    for solution in reversed(solutions):
        content = str(solution.get("content") or "").strip()
        if content:
            return content[:limit] + ("\n[解答已截断]" if len(content) > limit else "")
    return "（没有可用 AI 解答正文）"


def candidates_for_year(year: int) -> tuple[list[dict], dict[str, dict], list[dict]]:
    questions = ds.load_year_questions(year)
    packs = ds.load_year_solutions(year)
    result = []
    for q in questions:
        if q.get("incomplete"):
            continue
        shard_id, entry = ds.find_solution_shard(q, packs)
        if not shard_id or entry is None:
            continue
        missing_difficulty = entry.get("difficulty") is None
        kps = entry.get("knowledge_points")
        missing_kps = not isinstance(kps, list) or len(kps) == 0
        if missing_difficulty or missing_kps:
            result.append(
                {
                    "year": year,
                    "question": q,
                    "entry": entry,
                    "shard_id": shard_id,
                    "need_difficulty": missing_difficulty,
                    "need_knowledge_points": missing_kps,
                }
            )
    return result, packs, questions


def build_prompt(batch: list[dict], solution_limit: int, stem_limit: int) -> str:
    lines = [
        "为每道考研数学题补充缺失的 difficulty 和 knowledge_points。不要生成解答正文。",
        RUBRIC,
        "仅输出下列分隔符格式，每题都要有 QID、DIFFICULTY、KNOWLEDGE_JSON、END。",
        "KNOWLEDGE_JSON 是 1 至 4 项 JSON 数组，每项为 {\"name\":\"知识点\",\"brief\":\"本题中的用法\"}。",
        "优先复用现有标准知识点名；difficulty 必须是 1 至 5 的单个整数。",
    ]
    for item in batch:
        q = item["question"]
        fields = []
        if item["need_difficulty"]:
            fields.append("difficulty")
        if item["need_knowledge_points"]:
            fields.append("knowledge_points")
        stem = str(q.get("stem") or "")
        stem = stem[:stem_limit] + ("\n[题干已截断]" if len(stem) > stem_limit else "")
        lines += [
            f"\n===QID: {q['id']}===",
            f"科目：{q.get('subject', '')}",
            f"学校：{q.get('school', '')}",
            f"本题需要补充：{', '.join(fields)}",
            "题干：\n" + stem,
            "现有 AI 参考解答：\n" + solution_text(item["entry"], solution_limit),
        ]
    return "\n".join(lines)


def parse_metadata(raw: str) -> list[dict]:
    rows = []
    for match in BLOCK_RE.finditer(raw):
        qid = match.group(1).strip().strip("`\"' ")
        body = match.group(2)
        markers = list(SECTION_MARKER_RE.finditer(body))
        sections: dict[str, str] = {}
        for idx, marker in enumerate(markers):
            end = markers[idx + 1].start() if idx + 1 < len(markers) else len(body)
            inline_value = (marker.group(2) or "").strip()
            section_body = body[marker.end() : end].strip()
            sections[marker.group(1)] = "\n".join(
                part for part in (inline_value, section_body) if part
            )
        difficulty = sq.parse_difficulty(sections.get("DIFFICULTY", ""))
        try:
            kps = sq.parse_json_array(sections.get("KNOWLEDGE_JSON", ""))
        except Exception:
            kps = []
        rows.append({"id": qid, "difficulty": difficulty, "knowledge_points": kps})
    return rows


def apply_missing_metadata(
    entry: dict,
    item: dict,
    parsed: dict,
    alias_to_canon: dict[str, str],
    pending_knowledge: list[dict],
) -> bool:
    """Fill only requested missing fields; preserve all existing solution data."""
    changed = False
    q = item["question"]
    qid = str(q["id"])
    if item["need_difficulty"] and entry.get("difficulty") is None:
        value = parsed.get("difficulty")
        if isinstance(value, int) and value in {1, 2, 3, 4, 5}:
            entry["difficulty"] = value
            changed = True
    existing_kps = entry.get("knowledge_points")
    if item["need_knowledge_points"] and (not isinstance(existing_kps, list) or not existing_kps):
        raw_kps = parsed.get("knowledge_points") or []
        normalized = sq.normalize_knowledge_points(
            raw_kps, alias_to_canon, pending_knowledge, qid, str(q.get("subject") or "")
        )
        if normalized:
            entry["knowledge_points"] = normalized
            changed = True
    q["difficulty"] = entry.get("difficulty")
    return changed


def _default_year() -> int:
    years = ds.list_data_years()
    return years[0] if years else 2026


def main() -> int:
    parser = argparse.ArgumentParser(description="补齐 v3 解答 shard 中缺失的难度与知识点")
    parser.add_argument("--year", type=int, default=_default_year())
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--sleep", type=float, default=4.0)
    parser.add_argument("--stem-chars", type=int, default=4000)
    parser.add_argument("--solution-chars", type=int, default=6000)
    parser.add_argument("--only-missing", action="store_true", default=True,
                        help="仅填缺失字段，不覆盖已有有效值（默认且唯一写入策略）")
    parser.add_argument("--dry-run", action="store_true", help="仅本地统计和 prompt 预览（默认）")
    parser.add_argument("--write", action="store_true", help="调用 ModelScope 并写回缺失字段")
    parser.add_argument("--reset-checkpoint", action="store_true")
    args = parser.parse_args()
    if args.write and args.dry_run:
        parser.error("--write 与 --dry-run 不能同时使用")
    batch_size = max(1, args.batch_size)

    candidates, packs, questions = candidates_for_year(args.year)
    missing_diff = sum(item["need_difficulty"] for item in candidates)
    missing_kp = sum(item["need_knowledge_points"] for item in candidates)
    overlap = sum(item["need_difficulty"] and item["need_knowledge_points"] for item in candidates)
    print(f"年份：{args.year} | 完整题候选：{len(candidates)}")
    print(f"缺 difficulty：{missing_diff} | 空/缺 knowledge_points：{missing_kp} | 同时缺失：{overlap}")
    print(f"batch-size：{batch_size} | 总批次数：{(len(candidates) + batch_size - 1) // batch_size}")
    if candidates:
        preview = build_prompt(candidates[:1], args.solution_chars, args.stem_chars)
        qid = str(candidates[0]["question"].get("id", ""))
        preview = preview.replace(qid, "<QID_REDACTED>")
        # Keep the preview structural and short; never echo source question/solution text.
        preview = re.sub(r"学校：.*", "学校：<已省略>", preview)
        preview = re.sub(r"题干：\n.*?(?=\n现有 AI 参考解答：)", "题干：\n[题干正文省略]", preview, flags=re.DOTALL)
        preview = re.sub(r"现有 AI 参考解答：\n.*", "现有 AI 参考解答：\n[AI 解答正文省略]", preview, flags=re.DOTALL)
        print("脱敏 prompt 预览：\n" + preview[:1200])
    if not args.write:
        print("dry-run：未读取 .env、未调用 API、未写入题库。")
        return 0

    if args.reset_checkpoint and CHECKPOINT.exists():
        CHECKPOINT.unlink()
    done = set(json.loads(CHECKPOINT.read_text(encoding="utf-8"))) if CHECKPOINT.exists() else set()
    pending = [item for item in candidates if str(item["question"]["id"]) not in done]
    if not pending:
        print("没有未处理候选。")
        return 0

    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    api_key = (os.getenv("CUSTOM_API_KEY") or os.getenv("MODELSCOPE_API_KEY") or "").strip()
    if not api_key or "粘贴" in api_key:
        raise SystemExit("未检测到有效 ModelScope API key；请在获准调用时配置本地环境。")
    knowledge = json.loads(ds.KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    alias_to_canon, _ = sq.build_alias_map(knowledge)
    pending_knowledge = knowledge.setdefault("pending_knowledge", [])
    changed_shards: dict[int, set[str]] = defaultdict(set)
    year_packs: dict[int, dict] = {args.year: packs}
    year_questions = {args.year: questions}

    for offset in range(0, len(pending), batch_size):
        batch = pending[offset : offset + batch_size]
        prompt = build_prompt(batch, args.solution_chars, args.stem_chars)
        raw, _ = sq.call_modelscope(api_key, args.model, prompt)
        by_id = {row["id"]: row for row in parse_metadata(raw)}
        updated_ids = []
        completed_ids = []
        for item in batch:
            q = item["question"]
            qid = str(q["id"])
            row = by_id.get(qid)
            if not row:
                continue
            entry = item["entry"]
            changed = apply_missing_metadata(entry, item, row, alias_to_canon, pending_knowledge)
            if changed:
                updated_ids.append(qid)
                changed_shards[args.year].add(item["shard_id"])
            if entry.get("difficulty") is not None and isinstance(entry.get("knowledge_points"), list) and entry["knowledge_points"]:
                completed_ids.append(qid)
        if updated_ids:
            ds.save_year_solutions(args.year, packs, changed_shards=changed_shards[args.year])
            ds.save_year_questions(args.year, questions)
            ds.KNOWLEDGE_PATH.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            done.update(completed_ids)
            CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
            CHECKPOINT.write_text(json.dumps(sorted(done), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            ds.rebuild_manifest()
        print(f"批次 {offset // batch_size + 1}：有更新 {len(updated_ids)} 题，字段补全完成 {len(completed_ids)} 题")
        if offset + batch_size < len(pending):
            time.sleep(max(0.0, args.sleep))
    print(f"完成；已保存 {len(done)} 个 QID。断点：{CHECKPOINT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
