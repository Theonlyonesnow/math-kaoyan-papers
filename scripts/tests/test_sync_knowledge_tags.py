"""Offline tests for scripts/pipeline/sync_knowledge_tags.py.

All tests operate exclusively on synthetic data inside a temporary directory.
No real data/ files are read or modified.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "scripts"
for _sub in ("core", "pipeline", "content"):
    _p = str(SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)

import data_store as ds  # noqa: E402
import sync_knowledge_tags as skt  # noqa: E402

SYNTHETIC_KNOWLEDGE = {
    "数学分析": [
        {
            "name": "数列极限",
            "chapter": "实数集与函数基础",
            "order": 101,
            "aliases": ["极限存在性"],
        },
        {
            "name": "定积分",
            "chapter": "定积分与应用",
            "order": 501,
            "aliases": [],
        },
    ],
    "高等代数": [
        {
            "name": "线性变换",
            "chapter": "线性变换",
            "order": 801,
            "aliases": ["线性映射"],
        },
    ],
    "pending_knowledge": [{"name": "某未归类点"}],
}

Q1 = {
    "id": "2026-MA-TEST-01",
    "year": 2026,
    "school": "测试大学",
    "school_code": "TEST",
    "subject": "数学分析",
    "subject_code": "MA",
    "qnum": 1,
    "score": 10,
    "source_type": "exam",
    "topics": ["数列极限"],
    "difficulty": 2,
    "incomplete": False,
    "solution_shard": "MA-01",
    "solution_pack": "MA",
    "stem": "1. 求 $\\lim_{n\\to\\infty} a_n$。",
}
Q2 = {
    "id": "2026-MA-TEST-02",
    "year": 2026,
    "school": "测试大学",
    "school_code": "TEST",
    "subject": "数学分析",
    "subject_code": "MA",
    "qnum": 2,
    "score": 12,
    "source_type": "exam",
    "topics": ["定积分"],
    "difficulty": 3,
    "incomplete": True,
    "solution_shard": "MA-01",
    "solution_pack": "MA",
    "stem": "2. **[回忆不全]** 计算 $\\int_0^1 x^2\\,\\mathrm{d}x$。",
}
Q3 = {  # no solution entry
    "id": "2026-MA-TEST-03",
    "year": 2026,
    "school": "测试大学",
    "school_code": "TEST",
    "subject": "高等代数",
    "subject_code": "HA",
    "qnum": 3,
    "score": 8,
    "source_type": "exam",
    "topics": ["线性变换"],
    "difficulty": None,
    "incomplete": False,
    "solution_pack": "HA",
    "stem": "3. 设线性变换 $T$。",
}

SOLUTIONS = {
    "MA-01": {
        Q1["id"]: {
            "ai_solutions": [{"content": "解：……", "verified": False}],
            "human_solutions": [],
            "difficulty": 2,
            "knowledge_points": [
                {"name": "数列极限", "brief": "长描述……"},
            ],
        },
        Q2["id"]: {
            "ai_solutions": [{"content": "解：……", "verified": False}],
            "human_solutions": [],
            "difficulty": 3,
            "knowledge_points": [
                {"name": "极限存在性", "brief": "别名……"},  # alias -> 数列极限
                {"name": "定积分", "brief": "……"},
                {"name": "定积分", "brief": "重复出现"},  # dedup
            ],
        },
    }
}

SYNTHETIC_QUESTIONS = [Q1, Q2, Q3]


class SyncKnowledgeTagsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "data"
        year_dir = self.data / "2026"
        year_dir.mkdir(parents=True)
        (self.data / "knowledge.json").write_text(
            json.dumps(SYNTHETIC_KNOWLEDGE, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (year_dir / "questions.json").write_text(
            json.dumps(SYNTHETIC_QUESTIONS, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        sol_dir = year_dir / "solutions"
        sol_dir.mkdir()
        (sol_dir / "MA-01.json").write_text(
            json.dumps(SOLUTIONS["MA-01"], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        patches = [
            mock.patch.object(ds, "DATA_DIR", self.data),
            mock.patch.object(ds, "MANIFEST_PATH", self.data / "manifest.json"),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def _load_questions(self) -> list[dict]:
        return json.loads((self.data / "2026" / "questions.json").read_text(encoding="utf-8"))

    # ---------- build_canonical_maps ----------

    def test_canonical_maps_exclude_pending(self):
        canonical, alias_map = skt.build_canonical_maps()
        self.assertEqual(canonical, {"数列极限", "定积分", "线性变换"})
        self.assertEqual(alias_map.get("极限存在性"), "数列极限")
        self.assertEqual(alias_map.get("线性映射"), "线性变换")
        self.assertNotIn("某未归类点", canonical)

    # ---------- collect_solution_knowledge ----------

    def test_collect_maps_aliases_and_dedups(self):
        per_qid, unknown = skt.collect_solution_knowledge(2026)
        self.assertEqual(unknown, {})
        self.assertEqual(per_qid[Q1["id"]], ["数列极限"])
        self.assertEqual(per_qid[Q2["id"]], ["数列极限", "定积分"])  # alias mapped + deduped
        self.assertNotIn(Q3["id"], per_qid)

    def test_collect_reports_unknown_names(self):
        sols = json.loads((self.data / "2026" / "solutions" / "MA-01.json").read_text(encoding="utf-8"))
        sols[Q1["id"]]["knowledge_points"].append({"name": "神秘考点", "brief": ""})
        (self.data / "2026" / "solutions" / "MA-01.json").write_text(
            json.dumps(sols, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        per_qid, unknown = skt.collect_solution_knowledge(2026)
        self.assertEqual(unknown, {"神秘考点": 1})
        self.assertEqual(per_qid[Q1["id"]], ["数列极限", "神秘考点"])

    # ---------- sync_year / main ----------

    def test_sync_year_writes_tags_and_rebuilds_manifest(self):
        argv = ["sync_knowledge_tags.py", "--year", "2026"]
        with mock.patch.object(sys, "argv", argv):
            code = skt.main()
        self.assertEqual(code, 0)

        qs = {q["id"]: q for q in self._load_questions()}
        self.assertEqual(qs[Q1["id"]]["knowledge_tags"], ["数列极限"])
        self.assertEqual(qs[Q2["id"]]["knowledge_tags"], ["数列极限", "定积分"])
        # Q3 has no solution entry: untouched, no knowledge_tags key.
        self.assertNotIn("knowledge_tags", qs[Q3["id"]])
        # Other fields intact.
        self.assertEqual(qs[Q1["id"]]["topics"], Q1["topics"])
        self.assertEqual(qs[Q2["id"]]["incomplete"], True)
        self.assertTrue((self.data / "manifest.json").exists())

    def test_sync_year_idempotent(self):
        for _ in range(2):
            argv = ["sync_knowledge_tags.py", "--year", "2026"]
            with mock.patch.object(sys, "argv", argv):
                code = skt.main()
            self.assertEqual(code, 0)
        qs = self._load_questions()
        tags = {q["id"]: q.get("knowledge_tags") for q in qs}
        self.assertEqual(
            tags,
            {
                Q1["id"]: ["数列极限"],
                Q2["id"]: ["数列极限", "定积分"],
                Q3["id"]: None,
            },
        )

    def test_sync_year_dry_run_writes_nothing(self):
        argv = ["sync_knowledge_tags.py", "--year", "2026", "--dry-run"]
        with mock.patch.object(sys, "argv", argv):
            code = skt.main()
        self.assertEqual(code, 0)
        self.assertFalse((self.data / "manifest.json").exists())
        self.assertEqual(self._load_questions(), SYNTHETIC_QUESTIONS)

    def test_sync_year_strict_aborts_on_unknown(self):
        sols = json.loads((self.data / "2026" / "solutions" / "MA-01.json").read_text(encoding="utf-8"))
        sols[Q1["id"]]["knowledge_points"].append({"name": "神秘考点", "brief": ""})
        (self.data / "2026" / "solutions" / "MA-01.json").write_text(
            json.dumps(sols, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        argv = ["sync_knowledge_tags.py", "--year", "2026", "--strict"]
        with mock.patch.object(sys, "argv", argv):
            code = skt.main()
        self.assertEqual(code, 1)
        self.assertEqual(self._load_questions(), SYNTHETIC_QUESTIONS)


if __name__ == "__main__":
    unittest.main()
