"""Offline tests for P3 origin_status compatibility helpers and archive page badges."""

from __future__ import annotations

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
import build_pages as bp  # noqa: E402


class OriginStatusTests(unittest.TestCase):
    def test_effective_origin_status_defaults_to_recall(self):
        self.assertEqual(ds.effective_origin_status({}), "recall")
        self.assertEqual(ds.effective_origin_status({"origin_status": "recall"}), "recall")
        self.assertEqual(ds.effective_origin_status({"origin_status": "ai_revised"}), "ai_revised")
        self.assertEqual(ds.effective_origin_status({"origin_status": "ai_generated"}), "ai_generated")
        self.assertEqual(ds.effective_origin_status({"origin_status": "unknown"}), "recall")
        self.assertIs(ds.effective_origin_status({"origin_status": None}), "recall")

    def test_archive_page_href(self):
        self.assertEqual(
            ds.archive_page_href("archive/2026_raw_issues.json#2026-PKU-MA-03"),
            "/archived/2026#2026-pku-ma-03",
        )
        self.assertEqual(ds.archive_page_href("archive/2024_raw_issues.json#2024-MA-SHU-01"),
                         "/archived/2024#2024-ma-shu-01")
        self.assertEqual(ds.archive_page_href(""), "")
        self.assertEqual(ds.archive_page_href(None), "")
        self.assertEqual(ds.archive_page_href("archive/2026_raw_issues.json"), "")
        self.assertEqual(ds.archive_page_href("bad-ref#2026-MA-SHU-01"), "")

    def test_format_question_block_origin_badges_and_archive_link(self):
        q = {
            "id": "2026-MA-SHU-04", "year": 2026, "school": "上海大学", "qnum": 4,
            "score": 15, "subject": "数学分析", "subject_code": "MA",
            "stem": "4. 求极限。", "topics": ["数列极限"],
            "source_path": "papers/2026/数学分析/上海大学.md",
            "origin_status": "ai_revised",
            "origin_note": "补全缺失等号",
            "archive_ref": "archive/2026_raw_issues.json#2026-MA-SHU-04",
        }
        block = bp.format_question_block(q, None, {}, {})
        self.assertIn("`AI 修订`", block)
        self.assertIn("[查看原回忆记录 →](/archived/2026#2026-ma-shu-04)", block)
        self.assertNotIn("`AI 生成`", block)

        q2 = dict(q, origin_status="ai_generated", archive_ref=None)
        block2 = bp.format_question_block(q2, None, {}, {})
        self.assertIn("`AI 生成`", block2)
        self.assertNotIn("查看原回忆记录", block2)

        q3 = dict(q, origin_status=None, archive_ref=None, incomplete=True)
        block3 = bp.format_question_block(q3, None, {}, {})
        self.assertIn("`回忆不全`", block3)
        self.assertNotIn("AI 修订", block3)

    def test_build_archived_pages_from_synthetic_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data"
            archive = data / "archive"
            archive.mkdir(parents=True)
            (archive / "2026_raw_issues.json").write_text(
                '{"year": 2026, "items": [{"id": "2026-MA-SHU-04", "year": 2026, '
                '"school": "上海大学", "subject": "数学分析", "qnum": 4, '
                '"issue_tags": ["疑似有误"], "proofread_notes": ["循环定义"], '
                '"stem": "4. 原题干", "old_solution": null}]}',
                encoding="utf-8",
            )
            archived_dir = root / "archived"
            patches = [
                mock.patch.object(ds, "DATA_DIR", data),
                mock.patch.object(bp, "ARCHIVE_DIR", archive),
                mock.patch.object(bp, "ARCHIVED_DIR", archived_dir),
            ]
            for p in patches:
                p.start()
                self.addCleanup(p.stop)
            count = bp.build_archived_pages()
            self.assertEqual(count, 1)
            md = (archived_dir / "2026.md").read_text(encoding="utf-8")
            self.assertIn("## 2026-MA-SHU-04", md)
            self.assertIn("循环定义", md)
            self.assertIn("4. 原题干", md)
            self.assertIn("pageClass: zii-archived-page", md)


if __name__ == "__main__":
    unittest.main()
