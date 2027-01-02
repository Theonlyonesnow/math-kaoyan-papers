"""Shared helpers for ZiiMath v3 sharded static data architecture.

Layout under data/:
  manifest.json              # Lightweight index: years, totals, per-paper progress
  schools.json               # School code / name / aliases dictionary
  taxonomy.json              # Topic classification taxonomy
  knowledge.json             # Canonical wiki knowledge points + pending buffer
  id_map.json                # legacy_id -> new short ID mapping
  <year>/questions.json      # Metadata + stem only (no long solution bodies)
  <year>/solutions/MA-01.json  # Numbered byte-bounded solution shards
  <year>/solutions/HA-01.json
  <year>/solutions/MIX-01.json
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
MANIFEST_PATH = DATA_DIR / "manifest.json"
SCHOOLS_PATH = DATA_DIR / "schools.json"
TAXONOMY_PATH = DATA_DIR / "taxonomy.json"
KNOWLEDGE_PATH = DATA_DIR / "knowledge.json"
ID_MAP_PATH = DATA_DIR / "id_map.json"

SUBJECT_CODES: dict[str, str] = {
    "数学分析": "MA",
    "高等代数": "HA",
    "分析与代数": "AD",
    "数学分析与高等代数": "MH",
    "高等代数与解析几何": "AG",
    "解析几何与高等代数": "GA",
    "高等代数与概率论": "AP",
    "线性代数与常微分方程": "LO",
    "线性代数与解析几何": "LG",
}

PACK_NAMES = ("MA", "HA", "MIX")
DEFAULT_SHARD_TARGET_BYTES = 125 * 1024
DEFAULT_SHARD_MAX_BYTES = 160 * 1024


def get_subject_code(subject: str) -> str:
    return SUBJECT_CODES.get(subject.strip(), "OT")


def get_solution_pack(subject_or_code: str) -> str:
    code = subject_or_code if subject_or_code in SUBJECT_CODES.values() else get_subject_code(subject_or_code)
    if code == "MA":
        return "MA"
    if code == "HA":
        return "HA"
    return "MIX"


def list_data_years() -> list[int]:
    if not DATA_DIR.exists():
        return []
    years: list[int] = []
    for p in DATA_DIR.iterdir():
        if p.is_dir() and re.match(r"^\d{4}$", p.name) and (p / "questions.json").exists():
            years.append(int(p.name))
    return sorted(years, reverse=True)


def load_schools() -> list[dict]:
    if not SCHOOLS_PATH.exists():
        return []
    return json.loads(SCHOOLS_PATH.read_text(encoding="utf-8"))


def build_school_code_map(schools: list[dict] | None = None) -> dict[str, str]:
    items = schools if schools is not None else load_schools()
    return {s["name"]: s["code"] for s in items}


def load_year_questions(year: int) -> list[dict]:
    p = DATA_DIR / str(year) / "questions.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def save_year_questions(year: int, questions: list[dict]) -> None:
    d = DATA_DIR / str(year)
    d.mkdir(parents=True, exist_ok=True)
    (d / "questions.json").write_text(
        json.dumps(questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def load_year_solutions(year: int) -> dict[str, dict[str, dict]]:
    """Return {shard_id: {qid: solution_entry}}, including legacy pack files."""
    packs: dict[str, dict[str, dict]] = {}
    sol_dir = DATA_DIR / str(year) / "solutions"
    if not sol_dir.exists():
        return packs
    for p in sorted(sol_dir.glob("*.json")):
        packs[p.stem] = json.loads(p.read_text(encoding="utf-8"))
    return packs


def save_year_solutions(
    year: int,
    packs: dict[str, dict[str, dict]],
    *,
    changed_shards: set[str] | None = None,
    prune_obsolete: bool = False,
) -> None:
    """Write selected solution shards; optionally remove files absent from packs."""
    sol_dir = DATA_DIR / str(year) / "solutions"
    sol_dir.mkdir(parents=True, exist_ok=True)
    shard_ids = set(packs)
    for shard_id in sorted(shard_ids if changed_shards is None else changed_shards):
        if shard_id not in packs:
            continue
        if not re.fullmatch(r"(?:MA|HA|MIX)(?:-[A-Za-z0-9_-]+)?", shard_id):
            raise ValueError(f"Invalid solution shard id: {shard_id}")
        data = packs[shard_id]
        ordered = {k: data[k] for k in sorted(data.keys())}
        serialized = json.dumps(ordered, ensure_ascii=False, indent=2) + "\n"
        target = sol_dir / f"{shard_id}.json"
        if target.exists() and target.read_text(encoding="utf-8") == serialized:
            continue
        temp = target.with_suffix(target.suffix + ".tmp")
        temp.write_text(serialized, encoding="utf-8", newline="\n")
        temp.replace(target)
    if prune_obsolete:
        for old_file in sol_dir.glob("*.json"):
            if old_file.stem not in shard_ids:
                old_file.unlink()


def find_solution_shard(
    question: dict, packs: dict[str, dict[str, dict]]
) -> tuple[str | None, dict | None]:
    """Find a question's entry in a shard, with legacy pack fallback."""
    qid = str(question.get("id", ""))
    if not qid:
        return None, None
    shard_id = question.get("solution_shard")
    if shard_id and qid in packs.get(shard_id, {}):
        return shard_id, packs[shard_id][qid]
    legacy_pack = question.get("solution_pack") or get_solution_pack(
        question.get("subject", "")
    )
    if qid in packs.get(legacy_pack, {}):
        return legacy_pack, packs[legacy_pack][qid]
    for candidate, shard in packs.items():
        if qid in shard:
            question["solution_shard"] = candidate
            return candidate, shard[qid]
    return (shard_id, None) if shard_id else (None, None)


def assign_solution_shard(
    question: dict,
    packs: dict[str, dict[str, dict]],
    questions: list[dict],
    new_entry: dict,
    *,
    max_bytes: int = DEFAULT_SHARD_MAX_BYTES,
) -> str:
    """Keep a paper together when possible; otherwise allocate a numbered shard."""
    qid = str(question["id"])
    current, _ = find_solution_shard(question, packs)
    if current:
        return current

    logical_pack = question.get("solution_pack") or get_solution_pack(
        question.get("subject", "")
    )
    paper_path = str(question.get("source_path") or "").replace("\\", "/")
    peer_shards: list[str] = []
    if paper_path:
        for peer in questions:
            if str(peer.get("source_path") or "").replace("\\", "/") != paper_path:
                continue
            peer_shard = peer.get("solution_shard")
            if peer_shard and peer_shard.startswith(f"{logical_pack}-"):
                peer_shards.append(peer_shard)

    for shard_id in dict.fromkeys(peer_shards):
        candidate = dict(packs.get(shard_id, {}))
        candidate[qid] = new_entry
        if len(json.dumps(candidate, ensure_ascii=False, indent=2).encode("utf-8")) <= max_bytes:
            question["solution_shard"] = shard_id
            return shard_id

    pattern = re.compile(rf"^{re.escape(logical_pack)}-(\d+)$")
    numbers = [
        int(match.group(1))
        for shard_id in packs
        if (match := pattern.match(shard_id))
    ]
    shard_id = f"{logical_pack}-{max(numbers, default=0) + 1:02d}"
    question["solution_shard"] = shard_id
    return shard_id


# P3 origin decoupling: independent provenance fields on questions.json.
ORIGIN_STATUS_VALUES = ("recall", "ai_revised", "ai_generated")


def effective_origin_status(question: dict) -> str:
    """Return the question's origin status, defaulting to 'recall' in transition."""
    status = question.get("origin_status")
    return status if status in ORIGIN_STATUS_VALUES else "recall"


def archive_page_href(archive_ref: str | None) -> str:
    """Map `archive/<year>_raw_issues.json#<QID>` to the read-only archived page anchor."""
    if not isinstance(archive_ref, str) or "#" not in archive_ref:
        return ""
    m = re.match(r"^archive/(\d{4})_raw_issues\.json#(.+)$", archive_ref.strip())
    if not m:
        return ""
    return f"/archived/{m.group(1)}#{m.group(2).lower()}"


def entry_has_human(entry: dict | None) -> bool:
    return bool(entry and entry.get("human_solutions"))


def entry_has_ai(entry: dict | None) -> bool:
    return bool(entry and entry.get("ai_solutions"))


def entry_has_any_solution(entry: dict | None) -> bool:
    return entry_has_human(entry) or entry_has_ai(entry)


def entry_is_verified(entry: dict | None) -> bool:
    if not entry:
        return False
    if entry_has_human(entry):
        return True
    for sol in entry.get("ai_solutions") or []:
        if sol.get("verified"):
            return True
    return False


def load_all_questions_and_solutions() -> tuple[list[dict], dict[str, dict]]:
    """Load all years' questions and merge all solution packs into {qid: entry}."""
    all_q: list[dict] = []
    all_sol: dict[str, dict] = {}
    for year in list_data_years():
        all_q.extend(load_year_questions(year))
        packs = load_year_solutions(year)
        for pack_map in packs.values():
            all_sol.update(pack_map)
    return all_q, all_sol


def sync_question_flags(questions: list[dict], sol_map: dict[str, dict]) -> None:
    """Refresh lightweight solution status flags stored on question metadata."""
    for q in questions:
        entry = sol_map.get(q["id"])
        has_h = entry_has_human(entry)
        has_a = entry_has_ai(entry)
        q["has_human_solution"] = has_h
        q["has_ai_solution"] = has_a
        q["has_solution"] = has_h or has_a
        q["verified"] = entry_is_verified(entry)
        q["difficulty"] = entry.get("difficulty") if entry else None


def _serialized_solution_bytes(entries: dict[str, dict]) -> int:
    return len(json.dumps(entries, ensure_ascii=False, indent=2).encode("utf-8"))


def _question_order(q: dict) -> tuple[str, str]:
    return str(q.get("qnum", "")), str(q.get("id", ""))


def repack_year_solutions(
    year: int,
    *,
    target_bytes: int = DEFAULT_SHARD_TARGET_BYTES,
    max_bytes: int = DEFAULT_SHARD_MAX_BYTES,
) -> dict[str, int | list[dict]]:
    """Repack solution entries by paper into numbered byte-bounded shards."""
    if target_bytes <= 0 or max_bytes < target_bytes:
        raise ValueError("max_bytes must be >= target_bytes > 0")

    questions = load_year_questions(year)
    question_by_id = {str(q["id"]): q for q in questions}
    current_packs = load_year_solutions(year)
    entry_by_id: dict[str, dict] = {}
    for shard_id, shard in current_packs.items():
        for qid, entry in shard.items():
            if qid in entry_by_id:
                raise ValueError(f"duplicate solution QID across shards: {qid}")
            if qid not in question_by_id:
                raise ValueError(f"orphan solution QID cannot be repacked: {qid}")
            entry_by_id[qid] = entry

    papers: dict[tuple[str, str], list[tuple[dict, dict]]] = defaultdict(list)
    for qid, entry in entry_by_id.items():
        question = question_by_id[qid]
        logical_pack = question.get("solution_pack") or get_solution_pack(
            question.get("subject", "")
        )
        paper = str(question.get("source_path") or "").replace("\\", "/")
        if not paper:
            paper = f"{question.get('subject', '')}/{question.get('school_code') or question.get('school', '')}"
        papers[(logical_pack, paper)].append((question, entry))

    bins: dict[str, list[dict[str, dict]]] = defaultdict(list)

    def flush(logical_pack: str, current: dict[str, dict]) -> dict[str, dict]:
        if current:
            bins[logical_pack].append(current)
        return {}

    for (logical_pack, _paper), unit in sorted(papers.items()):
        unit.sort(key=lambda pair: _question_order(pair[0]))
        whole_exam = {str(q["id"]): entry for q, entry in unit}
        if _serialized_solution_bytes(whole_exam) <= max_bytes:
            current = bins[logical_pack][-1] if bins[logical_pack] else {}
            candidate = {**current, **whole_exam}
            if current and _serialized_solution_bytes(candidate) > target_bytes:
                bins[logical_pack].append(whole_exam)
            elif not current:
                bins[logical_pack].append(whole_exam)
            else:
                current.update(whole_exam)
            continue

        # A paper larger than max_bytes is the only case where its entries split.
        current = {}
        for question, entry in unit:
            qid = str(question["id"])
            candidate = {**current, qid: entry}
            if current and _serialized_solution_bytes(candidate) > target_bytes:
                bins[logical_pack].append(current)
                current = {qid: entry}
            else:
                current = candidate
            if _serialized_solution_bytes(current) > max_bytes:
                bins[logical_pack].append(current)
                current = {}
        if current:
            bins[logical_pack].append(current)

    new_packs: dict[str, dict[str, dict]] = {}
    for logical_pack in PACK_NAMES:
        for index, entries in enumerate(bins.get(logical_pack, []), start=1):
            shard_id = f"{logical_pack}-{index:02d}"
            new_packs[shard_id] = entries
            for qid in entries:
                question_by_id[qid]["solution_shard"] = shard_id
                question_by_id[qid]["solution_pack"] = logical_pack

    save_year_solutions(year, new_packs, prune_obsolete=True)
    save_year_questions(year, questions)
    manifest = rebuild_manifest()
    year_summary = next(item for item in manifest["years"] if item["year"] == year)
    return {
        "shards": len(new_packs),
        "entries": len(entry_by_id),
        "files": year_summary["solution_shards"],
    }


def rebuild_manifest() -> dict:
    """Compute and write data/manifest.json from all year shards."""
    years = list_data_years()
    subject_stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "total": 0,
            "complete": 0,
            "incomplete": 0,
            "solved": 0,
            "human_solved": 0,
            "ai_solved": 0,
            "ai_revised": 0,
            "ai_generated": 0,
        }
    )
    papers_map: dict[str, dict] = {}
    year_summaries: list[dict] = []

    grand = {
        "total": 0,
        "complete": 0,
        "incomplete": 0,
        "solved": 0,
        "human_solved": 0,
        "ai_solved": 0,
        "ai_revised": 0,
        "ai_generated": 0,
    }

    for year in years:
        qs = load_year_questions(year)
        packs = load_year_solutions(year)
        sol_flat: dict[str, dict] = {}
        shard_by_qid: dict[str, str] = {}
        for pm in packs.values():
            for qid, entry in pm.items():
                if qid in sol_flat:
                    raise ValueError(f"duplicate solution QID across shards: {qid}")
                sol_flat[qid] = entry

        for shard_id, pm in packs.items():
            for qid in pm:
                shard_by_qid[qid] = shard_id

        # 根治 difficulty/has_* 派生字段不落盘问题：只要 sync_question_flags
        # 改动了任何派生字段（difficulty、has_*、verified），就必然回存 questions.json，
        # 不再依赖 shard 归属恰好变化，也不靠人工自查。
        derived_before = json.dumps(
            [
                [
                    q.get("difficulty"),
                    q.get("has_solution"),
                    q.get("has_human_solution"),
                    q.get("has_ai_solution"),
                    q.get("verified"),
                ]
                for q in qs
            ],
            sort_keys=True,
        )
        sync_question_flags(qs, sol_flat)
        derived_after = json.dumps(
            [
                [
                    q.get("difficulty"),
                    q.get("has_solution"),
                    q.get("has_human_solution"),
                    q.get("has_ai_solution"),
                    q.get("verified"),
                ]
                for q in qs
            ],
            sort_keys=True,
        )
        shard_metadata_changed = False
        for q in qs:
            shard_id = shard_by_qid.get(str(q.get("id", "")))
            if shard_id:
                if q.get("solution_shard") != shard_id:
                    q["solution_shard"] = shard_id
                    shard_metadata_changed = True
            elif "solution_shard" in q:
                del q["solution_shard"]
                shard_metadata_changed = True
        if shard_metadata_changed or derived_before != derived_after:
            save_year_questions(year, qs)
            if derived_before != derived_after:
                print(
                    f"[rebuild_manifest] {year}: 派生字段（difficulty/has_*/verified）有变化，已回存 questions.json"
                )

        q_by_id = {str(q.get("id", "")): q for q in qs}
        shard_descriptors: list[dict] = []
        logical_packs: set[str] = set()
        for shard_id, shard in sorted(packs.items()):
            linked_questions = [q_by_id[qid] for qid in shard if qid in q_by_id]
            logical_pack = next(
                (
                    q.get("solution_pack") or get_solution_pack(q.get("subject", ""))
                    for q in linked_questions
                ),
                shard_id.split("-", 1)[0],
            )
            logical_packs.add(logical_pack)
            solution_path = DATA_DIR / str(year) / "solutions" / f"{shard_id}.json"
            shard_descriptors.append(
                {
                    "id": shard_id,
                    "pack": logical_pack,
                    "path": f"solutions/{shard_id}.json",
                    "count": len(shard),
                    "bytes": solution_path.stat().st_size if solution_path.exists() else 0,
                    "schools": sorted(
                        {
                            str(q.get("school_code") or q.get("school"))
                            for q in linked_questions
                            if q.get("school_code") or q.get("school")
                        }
                    ),
                    "papers": sorted(
                        {
                            str(q.get("source_path")).replace("\\", "/")
                            for q in linked_questions
                            if q.get("source_path")
                        }
                    ),
                }
            )

        y_stat = {
            "year": year,
            "total": 0,
            "complete": 0,
            "incomplete": 0,
            "solved": 0,
            "human_solved": 0,
            "ai_solved": 0,
            "ai_revised": 0,
            "ai_generated": 0,
            "packs": [pack for pack in PACK_NAMES if pack in logical_packs],
            "solution_shards": shard_descriptors,
        }

        for q in qs:
            subj = q.get("subject", "未知科目")
            subj_code = q.get("subject_code") or get_subject_code(subj)
            pack = q.get("solution_pack") or get_solution_pack(subj_code)
            school = q.get("school", "")
            code = q.get("school_code", "")
            sp = str(q.get("source_path") or "").replace("\\", "/")
            is_inc = bool(q.get("incomplete"))
            has_h = bool(q.get("has_human_solution"))
            has_a = bool(q.get("has_ai_solution"))
            has_s = has_h or has_a

            for bucket in (grand, y_stat, subject_stats[subj]):
                bucket["total"] += 1
                if is_inc:
                    bucket["incomplete"] += 1
                else:
                    bucket["complete"] += 1
                    if has_s:
                        bucket["solved"] += 1
                if has_h:
                    bucket["human_solved"] += 1
                if has_a:
                    bucket["ai_solved"] += 1
                origin_status = effective_origin_status(q)
                if origin_status == "ai_revised":
                    bucket["ai_revised"] += 1
                elif origin_status == "ai_generated":
                    bucket["ai_generated"] += 1

            p_key = sp or f"{year}/{subj}/{school}"
            if p_key not in papers_map:
                papers_map[p_key] = {
                    "year": year,
                    "subject": subj,
                    "subject_code": subj_code,
                    "solution_pack": pack,
                    "school": school,
                    "code": code,
                    "source_path": sp,
                    "total": 0,
                    "complete": 0,
                    "incomplete": 0,
                    "solved": 0,
                    "human_solved": 0,
                    "ai_solved": 0,
                    "ai_revised": 0,
                    "ai_generated": 0,
                }
            pm = papers_map[p_key]
            pm["total"] += 1
            if is_inc:
                pm["incomplete"] += 1
            else:
                pm["complete"] += 1
                if has_s:
                    pm["solved"] += 1
            if has_h:
                pm["human_solved"] += 1
            if has_a:
                pm["ai_solved"] += 1
            origin_status = effective_origin_status(q)
            if origin_status == "ai_revised":
                pm["ai_revised"] += 1
            elif origin_status == "ai_generated":
                pm["ai_generated"] += 1

        year_summaries.append(y_stat)

    manifest = {
        "schema_version": 3,
        "years": year_summaries,
        "totals": grand,
        "subjects": {k: subject_stats[k] for k in sorted(subject_stats.keys())},
        "papers": sorted(
            papers_map.values(),
            key=lambda x: (-x["year"], x["subject_code"], x["code"], x["school"]),
        ),
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest
