"""Shared helpers for ZiiMath v3 sharded static data architecture.

Layout under data/:
  manifest.json              # Lightweight index: years, totals, per-paper progress
  schools.json               # School code / name / aliases dictionary
  taxonomy.json              # Topic classification taxonomy
  knowledge.json             # Canonical wiki knowledge points + pending buffer
  id_map.json                # legacy_id -> new short ID mapping
  <year>/questions.json      # Metadata + stem only (no long solution bodies)
  <year>/solutions/MA.json   # Math Analysis solution pack
  <year>/solutions/HA.json   # Higher Algebra solution pack
  <year>/solutions/MIX.json  # Combined / other subjects solution pack
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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
    """Return {pack_name: {qid: solution_entry}} for a given year."""
    packs: dict[str, dict[str, dict]] = {}
    sol_dir = DATA_DIR / str(year) / "solutions"
    for pack in PACK_NAMES:
        p = sol_dir / f"{pack}.json"
        if p.exists():
            packs[pack] = json.loads(p.read_text(encoding="utf-8"))
        else:
            packs[pack] = {}
    return packs


def save_year_solutions(year: int, packs: dict[str, dict[str, dict]]) -> None:
    sol_dir = DATA_DIR / str(year) / "solutions"
    sol_dir.mkdir(parents=True, exist_ok=True)
    for pack in PACK_NAMES:
        data = packs.get(pack, {})
        # Keep deterministic key ordering
        ordered = {k: data[k] for k in sorted(data.keys())}
        (sol_dir / f"{pack}.json").write_text(
            json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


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
    }

    for year in years:
        qs = load_year_questions(year)
        packs = load_year_solutions(year)
        sol_flat: dict[str, dict] = {}
        for pm in packs.values():
            sol_flat.update(pm)

        sync_question_flags(qs, sol_flat)
        y_stat = {
            "year": year,
            "total": 0,
            "complete": 0,
            "incomplete": 0,
            "solved": 0,
            "human_solved": 0,
            "ai_solved": 0,
            "packs": [p for p in PACK_NAMES if (DATA_DIR / str(year) / "solutions" / f"{p}.json").exists()],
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
