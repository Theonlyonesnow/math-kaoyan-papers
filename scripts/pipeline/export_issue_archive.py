"""Export raw issue questions to a hidden archive snapshot (P3 main line 1, step 1).

Reads (read-only):
  data/<year>/questions.json
  data/<year>/solutions/*.json (only for the snapshot of old solutions)

Writes:
  data/archive/<year>_raw_issues.json   (full snapshot of issue questions)
  data/archive/_index.json              (small cross-year index for archive_ref links)

Selection criteria per question:
  - `incomplete: true`, or
  - stem contains any of the markers [回忆不全] / [疑似有误] / [题目缺失].

The archive is NOT part of the default question bank: `syncPublicData()` in
`.vitepress/config.mts` only syncs data/<year> directories (\\d{4}) and named
top-level files, so `data/archive/` never reaches the site. `lint_papers.py`
only scans papers/*.md and data/<year>/questions.json shards, so archive files
are out of lint scope as well.

The script never modifies questions.json or solutions/: it is export-only.
`--dry-run` performs the full scan and prints the summary without any writes.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

RECALL_TAG = "回忆不全"
SUSPECTED_TAG = "疑似有误"
MISSING_TAG = "题目缺失"
ISSUE_TAGS = (RECALL_TAG, SUSPECTED_TAG, MISSING_TAG)

# Any bracketed marker inside the stem worth reporting (unexpected ones are
# surfaced in the summary so new marker kinds never slip through silently).
KNOWN_MARKERS = ISSUE_TAGS + ("AI 校对说明", "AI 初校", "AI初校待人工复核", "校对说明")

MARKER_RE = re.compile(r"\[([^\[\]]{1,12})\]")
NOTE_BLOCK_RE = re.compile(r"^>+\s*\*\*\[(?:AI 校对说明|AI初校待人工复核|校对说明)\]\*\*", re.M)

# Metadata fields copied from questions.json into every archive item.
ITEM_FIELDS = (
    "id",
    "year",
    "school",
    "school_code",
    "subject",
    "subject_code",
    "qnum",
    "score",
    "source_path",
    "source_type",
    "topics",
    "difficulty",
    "verified",
    "incomplete",
    "solution_shard",
    "solution_pack",
)


def extract_issue_tags(stem: str) -> list[str]:
    """Return the issue markers present in the stem (known issue tags only)."""
    return [tag for tag in ISSUE_TAGS if f"[{tag}]" in stem]


def extract_all_markers(stem: str) -> list[str]:
    """Return every bracketed marker found in the stem (for anomaly reporting)."""
    seen: list[str] = []
    for m in MARKER_RE.finditer(stem):
        token = m.group(1).strip()
        if token in KNOWN_MARKERS and token not in seen:
            seen.append(token)
    return seen


def extract_proofread_notes(stem: str) -> list[str]:
    """Extract blockquote proofread notes (the `> **[AI 校对说明]** ...` blocks)."""
    lines = stem.splitlines()
    notes: list[str] = []
    collecting = False
    buf: list[str] = []
    for line in lines:
        if NOTE_BLOCK_RE.match(line):
            if buf:
                notes.append("\n".join(buf).strip())
                buf = []
            collecting = True
            buf.append(re.sub(r"^>+\s*", "", line).strip())
        elif collecting and line.startswith(">"):
            buf.append(re.sub(r"^>+\s*", "", line).strip())
        else:
            if buf:
                notes.append("\n".join(buf).strip())
                buf = []
            collecting = False
    if buf:
        notes.append("\n".join(buf).strip())
    return [n for n in notes if n]


def build_year_archive(year: int, archive_dir: Path) -> tuple[dict, list[str]]:
    """Scan one year and build the archive payload (no disk writes)."""
    questions = ds.load_year_questions(year)
    sol_map = ds.load_year_solutions(year)  # {shard_id: {qid: entry}}

    items: list[dict] = []
    counts = {"incomplete_flag": 0, RECALL_TAG: 0, SUSPECTED_TAG: 0, MISSING_TAG: 0}
    with_old_solution = 0
    unexpected_markers: dict[str, int] = {}

    for q in questions:
        stem = q.get("stem") or ""
        tags = extract_issue_tags(stem)
        is_incomplete = bool(q.get("incomplete"))
        if not is_incomplete and not tags:
            continue

        if is_incomplete:
            counts["incomplete_flag"] += 1
        for tag in tags:
            counts[tag] += 1

        for marker in extract_all_markers(stem):
            if marker not in ISSUE_TAGS:
                unexpected_markers[marker] = unexpected_markers.get(marker, 0) + 1

        entry = {field: copy.deepcopy(q.get(field)) for field in ITEM_FIELDS}
        qid = q["id"]
        entry["issue_tags"] = tags
        entry["proofread_notes"] = extract_proofread_notes(stem)
        entry["archive_ref"] = f"archive/{year}_raw_issues.json#{qid}"
        entry["stem"] = stem

        shard = q.get("solution_shard")
        old = sol_map.get(shard, {}).get(qid) if shard else None
        entry["old_solution"] = copy.deepcopy(old) if old else None
        if old:
            with_old_solution += 1

        items.append(entry)

    items.sort(key=lambda e: e["id"])
    payload = {
        "year": year,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": f"data/{year}/questions.json",
        "criteria": {
            "incomplete_flag": "incomplete == true",
            "stem_markers": [f"[{t}]" for t in ISSUE_TAGS],
        },
        "counts": {
            "total_questions": len(questions),
            "issue_questions": len(items),
            **counts,
            "with_old_solution": with_old_solution,
        },
        "unexpected_stem_markers": unexpected_markers,
        "items": items,
    }
    summary_line = (
        f"[{year}] total={len(questions)} issues={len(items)} "
        f"(incomplete={counts['incomplete_flag']}, recall={counts[RECALL_TAG]}, "
        f"suspected={counts[SUSPECTED_TAG]}, missing={counts[MISSING_TAG]}, "
        f"old_solution={with_old_solution})"
    )
    if unexpected_markers:
        summary_line += f" | unexpected markers: {unexpected_markers}"
    return payload, [summary_line]


def write_archive(year: int, payload: dict, archive_dir: Path) -> Path:
    archive_dir.mkdir(parents=True, exist_ok=True)
    out = archive_dir / f"{year}_raw_issues.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


UNFLAGGED_TAG = "漏标补录"  # for manually appended questions whose stems carry no bracket markers


def build_append_entry(question: dict, sol_map: dict[str, dict[str, dict]], year: int) -> dict:
    """Build an archive entry for a manually appended (漏标) question.

    Mirrors build_year_archive() field layout so downstream consumers
    (archived pages, archive_ref links) treat both kinds identically.
    """
    entry = {field: copy.deepcopy(question.get(field)) for field in ITEM_FIELDS}
    qid = question["id"]
    entry["issue_tags"] = [UNFLAGGED_TAG]
    entry["proofread_notes"] = extract_proofread_notes(question.get("stem") or "")
    entry["archive_ref"] = f"archive/{year}_raw_issues.json#{qid}"
    entry["stem"] = question.get("stem") or ""
    shard = question.get("solution_shard")
    old = sol_map.get(shard, {}).get(qid) if shard else None
    entry["old_solution"] = copy.deepcopy(old) if old else None
    return entry


def append_ids(year: int, qids: list[str], archive_dir: Path, dry_run: bool) -> int:
    """Incrementally append manually-specified questions to an existing archive.

    防覆盖红线：existing items are never rewritten; existing file is never
    regenerated from a fresh scan. Ids already archived are skipped (idempotent).
    """
    out = archive_dir / f"{year}_raw_issues.json"
    if not out.exists():
        print(f"[append] 错误：{out.relative_to(ROOT)} 不存在；append 模式不新建归档（请先全量导出）")
        return 1
    payload = json.loads(out.read_text(encoding="utf-8"))
    items: list[dict] = payload.get("items") or []
    existing = {it.get("id") for it in items}

    questions = {q["id"]: q for q in ds.load_year_questions(year)}
    sol_map = ds.load_year_solutions(year)

    missing = [qid for qid in qids if qid not in questions]
    if missing:
        print(f"[append] 错误：以下 QID 不在 data/{year}/questions.json 中，中止零写入：{missing}")
        return 1
    already = [qid for qid in qids if qid in existing]
    to_add = [qid for qid in qids if qid not in existing]

    for qid in to_add:
        entry = build_append_entry(questions[qid], sol_map, year)
        entry["appended_manually"] = True
        items.append(entry)
    items.sort(key=lambda e: e["id"])

    counts = payload.setdefault("counts", {})
    counts["issue_questions"] = len(items)
    counts["with_old_solution"] = sum(1 for it in items if it.get("old_solution"))
    appended_counter = counts.get("appended_manually", 0) + len(to_add)
    counts["appended_manually"] = appended_counter
    payload["appended_log"] = (payload.get("appended_log") or []) + [
        {"ids": to_add, "appended_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        if to_add
        else {}
    ]
    payload["appended_log"] = [e for e in payload["appended_log"] if e]

    print(
        f"[append {year}] 请求 {len(qids)} 条：新增 {len(to_add)}，已存在跳过 {len(already)}"
        + (f" {already}" if already else "")
    )
    for qid in to_add:
        q = questions[qid]
        has_old = "含旧解答快照" if q.get("solution_shard") else "无解答"
        print(f"  + {qid}（{q.get('school')} {q.get('subject')} 第 {q.get('qnum')} 题，{has_old}）")
    if dry_run:
        print("[append] dry-run：未写入任何文件")
        return 0

    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  -> 写入 {out.relative_to(ROOT)}（共 {len(items)} 条）")

    idx_path = archive_dir / "_index.json"
    if idx_path.exists():
        index = json.loads(idx_path.read_text(encoding="utf-8"))
        year_entry = next((e for e in index.get("years", []) if e.get("year") == year), None)
        if year_entry is None:
            index.setdefault("years", []).append(
                {"year": year, "file": f"archive/{year}_raw_issues.json",
                 "issue_questions": len(items), "counts": counts}
            )
        else:
            year_entry["issue_questions"] = len(items)
            year_entry["counts"] = counts
        index["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        idx_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  -> 更新 {idx_path.relative_to(ROOT)}")
    return 0


def write_index(entries: list[dict], archive_dir: Path) -> Path:
    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "Hidden archive of raw issue questions; not synced to the site, not in search.",
        "years": entries,
    }
    archive_dir.mkdir(parents=True, exist_ok=True)
    out = archive_dir / "_index.json"
    out.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="导出问题题原文归档快照（只读主库，仅写 data/archive/）")
    parser.add_argument(
        "--years",
        default="",
        help="逗号分隔年份（如 2024,2025,2026）；默认扫描 data/ 下全部年份",
    )
    parser.add_argument(
        "--archive-dir",
        default=str(ROOT / "data" / "archive"),
        help="归档输出目录（默认 data/archive/）",
    )
    parser.add_argument("--dry-run", action="store_true", help="只扫描打印摘要，不写任何文件")
    parser.add_argument(
        "--append-ids",
        default="",
        help="增量补录模式：逗号分隔 QID，把漏标题（原题干+旧解答快照）补入既有归档；严禁覆写已有条目",
    )
    parser.add_argument(
        "--append-year",
        default="",
        help="append 模式的目标年份（必填当 --append-ids 给出时）",
    )
    args = parser.parse_args()

    if args.append_ids.strip():
        if not args.append_year.strip():
            print("append 模式必须同时给出 --append-year")
            return 1
        qids = [q.strip() for q in args.append_ids.split(",") if q.strip()]
        if not qids:
            print("append 模式需要至少一个 QID")
            return 1
        return append_ids(int(args.append_year), qids, Path(args.archive_dir), args.dry_run)

    if args.years.strip():
        years = [int(y.strip()) for y in args.years.split(",") if y.strip()]
    else:
        years = ds.list_data_years()
    if not years:
        print("未找到任何数据年份（data/<year>/questions.json）")
        return 1

    archive_dir = Path(args.archive_dir)
    index_entries: list[dict] = []
    for year in sorted(years):
        payload, log_lines = build_year_archive(year, archive_dir)
        for line in log_lines:
            print(line)
        if args.dry_run:
            continue
        out = write_archive(year, payload, archive_dir)
        print(f"  -> 写入 {out.relative_to(ROOT)} ({len(payload['items'])} 条)")
        index_entries.append(
            {
                "year": year,
                "file": f"archive/{year}_raw_issues.json",
                "issue_questions": payload["counts"]["issue_questions"],
                "counts": payload["counts"],
            }
        )

    if args.dry_run:
        print("dry-run 完成：未写入任何文件")
        return 0
    idx = write_index(index_entries, archive_dir)
    print(f"  -> 写入 {idx.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
