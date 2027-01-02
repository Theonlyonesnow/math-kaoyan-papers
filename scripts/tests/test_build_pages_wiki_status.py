"""Offline regression tests for Wiki status aggregation in scripts/build_pages.py.

All tests use synthetic pages inside a temporary directory and never read or
write the real ``wiki/`` or ``data/`` trees.
"""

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

import build_pages as bp  # noqa: E402


def _wiki_page(name: str, subject: str, status: str) -> str:
    return (
        f"# {name}\n\n"
        f"> 所属科目：{subject} · 状态：`{status}`\n\n"
        "[← 返回知识点讲解总览](/wiki/)\n\n"
        "## 大纲定位\n\n测试正文。\n\n"
    )


class BuildPagesWikiStatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.wiki_dir = self.root / "wiki"

    def _run_build_wiki(self, knowledge: dict, questions: list[dict], sol_map: dict) -> str:
        alias_to_canon = {}
        for entries in knowledge.values():
            for entry in entries:
                canon = entry["name"].strip()
                alias_to_canon[canon.lower()] = canon
                for alias in entry.get("aliases", []):
                    alias_to_canon[alias.strip().lower()] = canon
        with mock.patch.object(bp, "WIKI_DIR", self.wiki_dir):
            bp.build_wiki(knowledge, questions, sol_map, alias_to_canon)
        return (self.wiki_dir / "README.md").read_text(encoding="utf-8")

    def test_extract_wiki_status_edges(self) -> None:
        self.assertEqual(bp._extract_wiki_status(_wiki_page("A", "数学分析", "AI 初稿（Wiki 2.0）")),
                         "AI 初稿（Wiki 2.0）")
        self.assertEqual(bp._extract_wiki_status("# 无状态行\n"), "待撰写")
        self.assertEqual(bp._extract_wiki_status("> 状态：`待补充`\n"), "待撰写")

    def test_normalize_count_status(self) -> None:
        self.assertEqual(bp._normalize_wiki_count_status("AI 初稿（Wiki 2.0）"), "AI 初稿")
        self.assertEqual(bp._normalize_wiki_count_status("AI 初稿"), "AI 初稿")
        self.assertEqual(bp._normalize_wiki_count_status("已人工核验"), "已人工核验")
        # A malformed label is not silently treated as an AI draft.
        self.assertEqual(bp._normalize_wiki_count_status("AI 初稿（未闭合"), "AI 初稿（未闭合")

    def test_all_125_wiki2_pages_count_as_ai_drafts(self) -> None:
        entries = [
            {"name": f"知识点{i:03d}", "aliases": [], "chapter": "测试章", "order": i}
            for i in range(1, 126)
        ]
        knowledge = {"数学分析": entries}
        subj_dir = self.wiki_dir / "数学分析"
        subj_dir.mkdir(parents=True)
        for entry in entries:
            (subj_dir / f"{entry['name']}.md").write_text(
                _wiki_page(entry["name"], "数学分析", "AI 初稿（Wiki 2.0）"),
                encoding="utf-8",
            )

        readme = self._run_build_wiki(knowledge, [], {})

        self.assertIn("全部 125 个核心知识点已撰写 AI 初稿", readme)
        self.assertIn("已人工核验 **0** 个 · AI 初稿 **125** 个", readme)
        self.assertNotIn("其他 **", readme)
        # Page-level descriptive labels must be preserved.
        page = (subj_dir / f"{entries[0]['name']}.md").read_text(encoding="utf-8")
        self.assertIn("状态：`AI 初稿（Wiki 2.0）`", page)

    def test_mixed_statuses_and_question_links(self) -> None:
        entries = [
            {"name": "甲", "aliases": ["甲别名"], "chapter": "章一", "order": 1},
            {"name": "乙", "aliases": [], "chapter": "章一", "order": 2},
            {"name": "丙", "aliases": [], "chapter": "章二", "order": 3},
            {"name": "丁", "aliases": [], "chapter": "章二", "order": 4},
        ]
        knowledge = {"数学分析": entries}
        subj_dir = self.wiki_dir / "数学分析"
        subj_dir.mkdir(parents=True)
        statuses = {
            "甲": "AI 初稿（Wiki 2.0）",
            "乙": "已人工核验",
            "丙": "大纲骨架",
            "丁": "已人工核验",
        }
        for entry in entries:
            (subj_dir / f"{entry['name']}.md").write_text(
                _wiki_page(entry["name"], "数学分析", statuses[entry["name"]]),
                encoding="utf-8",
            )
        questions = [
            {"id": "2026-MA-TEST-01", "year": 2026, "school": "测试大学", "qnum": "1"},
            {"id": "2026-MA-TEST-02", "year": 2026, "school": "测试大学", "qnum": "2"},
        ]
        sol_map = {
            "2026-MA-TEST-01": {
                "knowledge_points": [{"name": "甲别名", "brief": "用甲解题"}],
            },
            "2026-MA-TEST-02": {
                "knowledge_points": [{"name": "乙", "brief": "用乙解题"}],
            },
        }

        readme = self._run_build_wiki(knowledge, questions, sol_map)

        self.assertIn("已人工核验 **2** 个 · AI 初稿 **1** 个 · 大纲骨架 **1** 个 · 待撰写 **0** 个", readme)
        self.assertNotIn("其他 **", readme)
        self.assertIn("已有真题关联：**2** 个", readme)
        self.assertIn("2026-MA-TEST-01", (subj_dir / "甲.md").read_text(encoding="utf-8"))
        self.assertIn("2026-MA-TEST-02", (subj_dir / "乙.md").read_text(encoding="utf-8"))
        # Manual body above AUTO block is preserved verbatim.
        self.assertIn("## 大纲定位\n\n测试正文。", (subj_dir / "甲.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
