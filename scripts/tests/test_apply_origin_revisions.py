"""Regression tests for apply_origin_revisions.process() 同卷多题累积写回。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
for _sub in ("core", "pipeline"):
    _p = str(ROOT / "scripts" / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)

import data_store as ds  # noqa: E402
import apply_origin_revisions as aor  # noqa: E402


class SamePaperMultiQuestionTests(unittest.TestCase):
    """同一份 paper 出现多题时，前序题的改动不能被后序题覆盖（原 bug 回归测试）。"""

    PAPER_REL = "papers/2026/数学分析/同卷测试.md"

    def _run(self, spec: dict, paper_text: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paper_path = root / self.PAPER_REL
            paper_path.parent.mkdir(parents=True)
            paper_path.write_bytes(paper_text.replace("\n", "\r\n").encode("utf-8"))

            s1 = "1. （10 分）**[疑似有误]** 第一题条件 $a=1$。\n\n> **[AI 校对说明]** 第一题说明。"
            s2 = "2. （10 分）**[疑似有误]** 第二题条件 $b=2$。\n\n> **[AI 校对说明]** 第二题说明。"
            questions = [
                {"id": "2026-MA-TEST-01", "stem": s1, "source_path": self.PAPER_REL},
                {"id": "2026-MA-TEST-02", "stem": s2, "source_path": self.PAPER_REL},
            ]
            packs = {"MA-01": {
                "2026-MA-TEST-01": {"ai_solutions": [{"content": "第一题解答。"}]},
                "2026-MA-TEST-02": {"ai_solutions": [{"content": "第二题解答。"}]},
            }}

            patches = [
                mock.patch.object(aor, "ROOT", root),
                mock.patch.object(ds, "load_year_questions", return_value=questions),
                mock.patch.object(ds, "load_year_solutions", return_value=packs),
                mock.patch.object(ds, "save_year_questions"),
                mock.patch.object(ds, "save_year_solutions"),
                mock.patch.object(ds, "rebuild_manifest"),
                mock.patch.object(aor, "resolve_spec_path", return_value=Path("dummy")),
                mock.patch.object(aor, "load_spec", return_value=spec),
                mock.patch.object(sys, "argv", ["apply_origin_revisions.py", "--spec", "dummy", "--apply"]),
            ]
            for p in patches:
                p.start()
                self.addCleanup(p.stop)
            self.assertEqual(aor.process(), 0)
            return paper_path.read_text(encoding="utf-8").replace("\r\n", "\n")

    @classmethod
    def _revise_item(cls, qid: str, old: str, new: str, note_id: str) -> dict:
        """仿真实 spec：ops 去标注并改条件，paper_only 加 [AI 修订] 与修订说明。"""
        first_old = ("1. （10 分）**[疑似有误]** 第一题条件 $a=1$。" if qid.endswith("01")
                     else "2. （10 分）**[疑似有误]** 第二题条件 $b=2$。")
        first_clean = ("1. （10 分）第一题条件 $a=2$。" if qid.endswith("01")
                       else "2. （10 分）第二题条件 $b=3$。")
        first_tagged = ("1. （10 分）**[AI 修订]** 第一题条件 $a=2$。" if qid.endswith("01")
                        else "2. （10 分）**[AI 修订]** 第二题条件 $b=3$。")
        old_note = ("> **[AI 校对说明]** 第一题说明。" if qid.endswith("01")
                    else "> **[AI 校对说明]** 第二题说明。")
        return {
            "id": qid, "action": "revise", "shard": "MA-01",
            "origin": {"status": "ai_revised", "verified": False, "note": "测试修订"},
            "ops": [{"find": first_old, "new": first_clean}],
            "paper_only": [
                {"find": first_clean, "new": first_tagged},
                {"find": old_note,
                 "new": f"> **[AI 修订说明]** 修订说明（[查看原记录](/archived/2026#{note_id})）"},
            ],
        }

    def test_revise_plus_revise_keeps_both(self):
        paper = (
            "1. （10 分）**[疑似有误]** 第一题条件 $a=1$。\n\n"
            "> **[AI 校对说明]** 第一题说明。\n\n"
            "2. （10 分）**[疑似有误]** 第二题条件 $b=2$。\n\n"
            "> **[AI 校对说明]** 第二题说明。\n"
        )
        spec = {"year": 2026, "questions": [
            self._revise_item("2026-MA-TEST-01", "$a=1$", "$a=2$", "2026-ma-test-01"),
            self._revise_item("2026-MA-TEST-02", "$b=2$", "$b=3$", "2026-ma-test-02"),
        ]}
        out = self._run(spec, paper)
        self.assertIn("**[AI 修订]** 第一题条件 $a=2$。", out)
        self.assertIn("**[AI 修订]** 第二题条件 $b=3$。", out)
        self.assertIn("/archived/2026#2026-ma-test-01", out)
        self.assertIn("/archived/2026#2026-ma-test-02", out)
        self.assertNotIn("[疑似有误]", out)
        self.assertNotIn("[AI 校对说明]", out)

    def test_revise_plus_keep_keeps_both(self):
        paper = (
            "1. （10 分）**[疑似有误]** 第一题条件 $a=1$。\n\n"
            "> **[AI 校对说明]** 第一题说明。\n\n"
            "2. （10 分）**[疑似有误]** 第二题条件 $b=2$。\n\n"
            "> **[AI 校对说明]** 第二题说明。\n"
        )
        spec = {"year": 2026, "questions": [
            self._revise_item("2026-MA-TEST-01", "$a=1$", "$a=2$", "2026-ma-test-01"),
            {"id": "2026-MA-TEST-02", "action": "keep", "shard": "MA-01",
             "origin": {"status": "recall", "verified": False, "note": "误标恢复"}},
        ]}
        out = self._run(spec, paper)
        self.assertIn("**[AI 修订]** 第一题条件 $a=2$。", out)
        self.assertIn("/archived/2026#2026-ma-test-01", out)
        self.assertIn("2. （10 分） 第二题条件 $b=2$。", out)
        self.assertNotIn("[疑似有误]", out)
        self.assertNotIn("[AI 校对说明]", out)


class SpecResolutionTests(unittest.TestCase):
    """--spec 短名自动解析到 scripts/specs/，显式路径保持兼容。"""

    def test_short_name_resolves_to_specs_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            specs = Path(tmp) / "specs"
            specs.mkdir()
            (specs / "revision_spec_2026_demo.py").write_text("YEAR = 2026\nQUESTIONS = []\n", encoding="utf-8")
            with mock.patch.object(aor, "_SCRIPTS_DIR", Path(tmp)):
                self.assertEqual(
                    aor.resolve_spec_path("revision_spec_2026_demo"),
                    specs / "revision_spec_2026_demo.py",
                )

    def test_explicit_path_takes_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "custom.json"
            path.write_text('{"year": 2026, "questions": []}', encoding="utf-8")
            self.assertEqual(aor.resolve_spec_path(str(path)), path)

    def test_missing_spec_raises(self):
        with self.assertRaises(FileNotFoundError):
            aor.resolve_spec_path("revision_spec_not_exist")


if __name__ == "__main__":
    unittest.main()
