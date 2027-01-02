"""Sync canonical knowledge point names from solutions into questions.json (P3 main line 2, step 1).

Reads (read-only):
  data/knowledge.json            (canonical names + aliases)
  data/<year>/solutions/*.json   (knowledge_points: [{name, brief}, ...])

Writes:
  data/<year>/questions.json     (adds `knowledge_tags`: list[str], names only)
  data/manifest.json             (rebuilt only after actual writes)

Rules:
- `--year` is required; every read/write is scoped to data/<year>/.
- Only the `knowledge_tags` field of each question is ever modified; all other
  v3 fields (topics, difficulty, solution_shard, incomplete, ...) are kept as-is.
- A question gets `knowledge_tags` only when its solution entry has
  non-empty `knowledge_points`; questions without solutions are left untouched.
- Long `brief` text is NOT copied — only the canonical name strings, so the
  questions.json size grows by a negligible amount.
- Alias names are normalized to their canonical knowledge.json name.
- Unknown names (not in knowledge.json) are reported; `--strict` aborts instead.
- `--dry-run` performs the full scan and prints the summary without any writes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

PENDING_KEY = "pending_knowledge"


def build_canonical_maps() -> tuple[set[str], dict[str, str]]:
    """Return (canonical_names, alias -> canonical name)."""
    path = ds.DATA_DIR / "knowledge.json"
    if not path.exists():
        return set(), {}
    knowledge = json.loads(path.read_text(encoding="utf-8"))
    canonical: set[str] = set()
    alias_map: dict[str, str] = {}
    for subject, points in knowledge.items():
        if subject == PENDING_KEY:
            continue
        for entry in points:
            name = entry.get("name")
            if not name:
                continue
            canonical.add(name)
            for alias in entry.get("aliases", []):
                # First definition wins on conflict (knowledge.json is hand-maintained).
                alias_map.setdefault(alias, name)
    return canonical, alias_map


def collect_solution_knowledge(year: int) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Return ({qid: [canonical names]}, {unknown_name: occurrences})."""
    canonical, alias_map = build_canonical_maps()
    sol_map = ds.load_year_solutions(year)
    per_qid: dict[str, list[str]] = {}
    unknown: dict[str, int] = {}
    for shard in sol_map.values():
        for qid, entry in shard.items():
            points = entry.get("knowledge_points") or []
            names: list[str] = []
            for point in points:
                raw = point.get("name") or ""
                name = raw if raw in canonical else alias_map.get(raw)
                if name is None:
                    unknown[raw] = unknown.get(raw, 0) + 1
                    name = raw  # keep as-is; reported below
                if name not in names:
                    names.append(name)
            if names:
                per_qid[qid] = names
    return per_qid, unknown


def sync_year(year: int, *, strict: bool = False) -> int:
    questions = ds.load_year_questions(year)
    per_qid, unknown = collect_solution_knowledge(year)

    if unknown:
        print(f"  ⚠ {year}: {len(unknown)} 个未知知识点名称（不在 knowledge.json）:")
        for name, count in sorted(unknown.items()):
            print(f"    - {name!r} ×{count}")
        if strict:
            print("  --strict 模式：存在未知名称，中止（未写入任何文件）")
            return 1

    updated = 0
    covered = 0
    for q in questions:
        names = per_qid.get(q["id"])
        if names is None:
            continue
        covered += 1
        if q.get("knowledge_tags") != names:
            q["knowledge_tags"] = names
            updated += 1

    print(
        f"  [{year}] questions={len(questions)} solution_kp={len(per_qid)} "
        f"matched={covered} will_update={updated}"
    )
    if updated:
        ds.save_year_questions(year, questions)
        manifest = ds.rebuild_manifest()
        print(
            f"  -> 写入 data/{year}/questions.json，重建 manifest.json "
            f"(papers={manifest.get('total_papers')}, questions={manifest.get('total_questions')})"
        )
    else:
        print("  -> 无变更，不重写文件")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="把 solutions 的 canonical 知识点名冗余写入 questions.json 的 knowledge_tags"
    )
    parser.add_argument("--year", type=int, required=True, help="目标年份（必填，如 2026）")
    parser.add_argument("--strict", action="store_true", help="发现未知知识点名称时中止而不写入")
    parser.add_argument("--dry-run", action="store_true", help="只扫描打印摘要，不写任何文件")
    args = parser.parse_args()

    if not (ds.DATA_DIR / str(args.year) / "questions.json").exists():
        print(f"未找到 data/{args.year}/questions.json")
        return 1

    if args.dry_run:
        # Dry-run: full scan/summary without saving.
        questions = ds.load_year_questions(args.year)
        per_qid, unknown = collect_solution_knowledge(args.year)
        if unknown:
            print(f"  ⚠ {args.year}: {len(unknown)} 个未知知识点名称: {unknown}")
        would_update = sum(
            1 for q in questions
            if q["id"] in per_qid and q.get("knowledge_tags") != per_qid[q["id"]]
        )
        print(
            f"  [{args.year}] questions={len(questions)} solution_kp={len(per_qid)} "
            f"matched={sum(1 for q in questions if q['id'] in per_qid)} "
            f"would_update={would_update}"
        )
        print("dry-run 完成：未写入任何文件")
        return 0

    return sync_year(args.year, strict=args.strict)


if __name__ == "__main__":
    sys.exit(main())
