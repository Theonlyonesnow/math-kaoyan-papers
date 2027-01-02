"""Offline tests for scripts/pipeline/export_issue_archive.py.

All tests operate exclusively on synthetic data inside a temporary directory.
No real data/ files are read or modified, and nothing is written outside the
temporary root.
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
import export_issue_archive as exa  # noqa: E402

STEM_SUSPECTED = (
    "4. **[疑似有误]** 设 $f(x,y)$ 为待求函数。\n\n"
    "> **[AI 校对说明]** 被积函数出现循环定义；\n"
    "> 疑为 OCR 漏字，需核对。\n"
)
STEM_RECALL = "2. **[回忆不全]** 求 $\\lim_{n\\to\\infty} a_n$。"
STEM_CLEAN = "1. 计算 $\\int_0^1 x^2\\,\\mathrm{d}x$。"
STEM_MISSING = "3. **[题目缺失]**（原卷此题缺失）"

OLD_SOLUTION_ENTRY = {
    "ai_solutions": ["解：由对称性……"],
    "human_solutions": [],
    "difficulty": 3,
    "knowledge_points": [{"name": "曲线积分", "brief": "……"}],
}

SYNTHETIC_QUESTIONS = [
    {
        "id": "2026-MA-TEST-01",
        "year": 2026,
        "school": "测试大学",
        "school_code": "TEST",
        "subject": "数学分析",
        "subject_code": "MA",
        "qnum": 1,
        "score": 10,
        "source_path": "papers/2026/数学分析/测试大学.md",
        "source_type": "exam",
        "topics": ["定积分"],
        "difficulty": 2,
        "verified": False,
        "incomplete": False,
        "solution_shard": "MA-01",
        "solution_pack": "MA",
        "stem": STEM_CLEAN,
    },
    {
        "id": "2026-MA-TEST-02",
        "year": 2026,
        "school": "测试大学",
        "school_code": "TEST",
        "subject": "数学分析",
        "subject_code": "MA",
        "qnum": 2,
        "score": 12,
        "source_path": "papers/2026/数学分析/测试大学.md",
        "source_type": "exam",
        "topics": ["曲线积分"],
        "difficulty": 4,
        "verified": False,
        "incomplete": False,
        "solution_shard": "MA-01",
        "solution_pack": "MA",
        "stem": STEM_SUSPECTED,
    },
    {
        "id": "2026-MA-TEST-03",
        "year": 2026,
        "school": "测试大学",
        "school_code": "TEST",
        "subject": "数学分析",
        "subject_code": "MA",
        "qnum": 3,
        "score": 8,
        "source_path": "papers/2026/数学分析/测试大学.md",
        "source_type": "exam",
        "topics": ["数列极限"],
        "difficulty": 3,
        "verified": False,
        "incomplete": True,
        "solution_shard": None,
        "solution_pack": "MA",
        "stem": STEM_RECALL,
    },
    {
        "id": "2026-MA-TEST-04",
        "year": 2026,
        "school": "测试大学",
        "school_code": "TEST",
        "subject": "数学分析",
        "subject_code": "MA",
        "qnum": 4,
        "score": 8,
        "source_path": "papers/2026/数学分析/测试大学.md",
        "source_type": "exam",
        "topics": [],
        "difficulty": None,
        "verified": False,
        "incomplete": True,
        "solution_shard": None,
        "solution_pack": "MA",
        "stem": STEM_MISSING,
    },
]


class ExportIssueArchiveTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "data"
        year_dir = self.data / "2026"
        year_dir.mkdir(parents=True)
        (year_dir / "questions.json").write_text(
            json.dumps(SYNTHETIC_QUESTIONS, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        sol_dir = year_dir / "solutions"
        sol_dir.mkdir()
        (sol_dir / "MA-01.json").write_text(
            json.dumps({"2026-MA-TEST-01": OLD_SOLUTION_ENTRY, "2026-MA-TEST-02": OLD_SOLUTION_ENTRY}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.archive_dir = self.data / "archive"

        patches = [
            mock.patch.object(ds, "DATA_DIR", self.data),
            mock.patch.object(exa, "ROOT", self.root),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    # ---------- helper functions ----------

    def test_extract_issue_tags(self):
        self.assertEqual(exa.extract_issue_tags(STEM_SUSPECTED), ["疑似有误"])
        self.assertEqual(exa.extract_issue_tags(STEM_RECALL), ["回忆不全"])
        self.assertEqual(exa.extract_issue_tags(STEM_MISSING), ["题目缺失"])
        self.assertEqual(exa.extract_issue_tags(STEM_CLEAN), [])

    def test_extract_proofread_notes(self):
        notes = exa.extract_proofread_notes(STEM_SUSPECTED)
        self.assertEqual(len(notes), 1)
        self.assertIn("循环定义", notes[0])
        self.assertIn("OCR 漏字", notes[0])
        self.assertNotIn(">", notes[0])
        self.assertEqual(exa.extract_proofread_notes(STEM_CLEAN), [])

    # ---------- build_year_archive ----------

    def test_build_year_archive_selection_and_fields(self):
        payload, _ = exa.build_year_archive(2026, self.archive_dir)
        self.assertEqual(payload["counts"]["total_questions"], 4)
        self.assertEqual(payload["counts"]["issue_questions"], 3)
        self.assertEqual(payload["counts"]["incomplete_flag"], 2)
        self.assertEqual(payload["counts"]["疑似有误"], 1)
        self.assertEqual(payload["counts"]["回忆不全"], 1)
        self.assertEqual(payload["counts"]["题目缺失"], 1)
        self.assertEqual(payload["counts"]["with_old_solution"], 1)

        ids = [item["id"] for item in payload["items"]]
        self.assertEqual(ids, sorted(ids))
        self.assertNotIn("2026-MA-TEST-01", ids)
        self.assertIn("2026-MA-TEST-02", ids)

        item = payload["items"][0]
        self.assertEqual(item["id"], "2026-MA-TEST-02")
        self.assertEqual(item["archive_ref"], "archive/2026_raw_issues.json#2026-MA-TEST-02")
        self.assertEqual(item["issue_tags"], ["疑似有误"])
        self.assertEqual(len(item["proofread_notes"]), 1)
        self.assertIn("循环定义", item["proofread_notes"][0])
        self.assertEqual(item["stem"], STEM_SUSPECTED)
        self.assertEqual(item["old_solution"], OLD_SOLUTION_ENTRY)
        self.assertEqual(item["school_code"], "TEST")

        recall_item = payload["items"][1]
        self.assertIsNone(recall_item["old_solution"])
        self.assertEqual(recall_item["issue_tags"], ["回忆不全"])

    def test_build_year_archive_does_not_mutate_source(self):
        before = json.loads((self.data / "2026" / "questions.json").read_text(encoding="utf-8"))
        payload, _ = exa.build_year_archive(2026, self.archive_dir)
        payload["items"][0]["stem"] = "tampered"
        payload["items"][0]["old_solution"]["difficulty"] = 999
        after = json.loads((self.data / "2026" / "questions.json").read_text(encoding="utf-8"))
        self.assertEqual(before, after)

    # ---------- main() end-to-end on synthetic data ----------

    def test_main_dry_run_writes_nothing(self):
        argv = ["export_issue_archive.py", "--years", "2026", "--archive-dir", str(self.archive_dir), "--dry-run"]
        with mock.patch.object(sys, "argv", argv):
            code = exa.main()
        self.assertEqual(code, 0)
        self.assertFalse(self.archive_dir.exists())

    def test_main_writes_archive_and_index(self):
        argv = ["export_issue_archive.py", "--years", "2026", "--archive-dir", str(self.archive_dir)]
        with mock.patch.object(sys, "argv", argv):
            code = exa.main()
        self.assertEqual(code, 0)

        year_file = self.archive_dir / "2026_raw_issues.json"
        index_file = self.archive_dir / "_index.json"
        self.assertTrue(year_file.exists())
        self.assertTrue(index_file.exists())

        payload = json.loads(year_file.read_text(encoding="utf-8"))
        self.assertEqual(payload["counts"]["issue_questions"], 3)
        self.assertEqual(len(payload["items"]), 3)

        index = json.loads(index_file.read_text(encoding="utf-8"))
        self.assertEqual(index["years"][0]["year"], 2026)
        self.assertEqual(index["years"][0]["issue_questions"], 3)
        self.assertEqual(index["years"][0]["file"], "archive/2026_raw_issues.json")

        # Source data must remain untouched.
        self.assertEqual(
            json.loads((self.data / "2026" / "questions.json").read_text(encoding="utf-8")),
            SYNTHETIC_QUESTIONS,
        )

    def test_main_scans_all_years_when_not_specified(self):
        # Only 2026 exists in the synthetic root; list_data_years must find it.
        argv = ["export_issue_archive.py", "--archive-dir", str(self.archive_dir)]
        with mock.patch.object(sys, "argv", argv):
            code = exa.main()
        self.assertEqual(code, 0)
        self.assertTrue((self.archive_dir / "2026_raw_issues.json").exists())


if __name__ == "__main__":
    unittest.main()
