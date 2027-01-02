"""Offline tests for scripts/tag_questions.py (v3 sharded data, topics-only).

All tests operate exclusively on synthetic data inside a temporary directory.
No real data/2026 files are read or modified, and all provider/network entry
points are mocked (unmocked calls raise AssertionError; sockets are disabled).
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import socket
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
import tag_questions as tq  # noqa: E402

SYNTHETIC_TAXONOMY = {
    "数学分析": ["数列极限", "函数极限与连续", "定积分"],
    "高等代数": ["线性变换", "矩阵"],
    "其他科目": ["解析几何", "常微分方程", "其他"],
}


class TagQuestionsV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.data = self.tmp / "data"
        self.data.mkdir()
        self.parsed = self.tmp / "_parsed"
        (self.data / "taxonomy.json").write_text(
            json.dumps(SYNTHETIC_TAXONOMY, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        patches = [
            mock.patch.object(ds, "DATA_DIR", self.data),
            mock.patch.object(ds, "MANIFEST_PATH", self.data / "manifest.json"),
            mock.patch.object(ds, "TAXONOMY_PATH", self.data / "taxonomy.json"),
            mock.patch.object(tq, "PARSED_DIR", self.parsed),
            mock.patch.object(tq, "load_dotenv", lambda *a, **k: False),
            mock.patch.object(
                tq, "call_modelscope", side_effect=AssertionError("unmocked modelscope call")
            ),
            mock.patch.object(
                tq, "call_gemini", side_effect=AssertionError("unmocked gemini call")
            ),
            mock.patch.object(
                socket, "socket", side_effect=AssertionError("network disabled in tests")
            ),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

        env_patch = mock.patch.dict(
            os.environ,
            {"MODELSCOPE_API_KEY": "test-key", "GEMINI_API_KEY": "test-key"},
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

    # ---------- fixtures / helpers ----------

    def _write_year(self, year: int, items: list[dict]) -> None:
        """Create synthetic data/<year>/questions.json + solutions shards + manifest."""
        ydir = self.data / str(year)
        sol_dir = ydir / "solutions"
        sol_dir.mkdir(parents=True, exist_ok=True)

        questions: list[dict] = []
        shards: dict[str, dict[str, dict]] = {}
        for item in items:
            qid = item["id"]
            shard = item.get("shard", "MA-01")
            subject = item.get("subject", "数学分析")
            subject_code = item.get("subject_code", "MA")
            difficulty = item.get("difficulty", 3)
            q = {
                "id": qid,
                "legacy_id": f"{year}-{subject}-测试大学-{qid.split('-')[-1]}",
                "year": year,
                "subject": subject,
                "subject_code": subject_code,
                "solution_pack": item.get("pack", "MA"),
                "school": "测试大学",
                "school_code": "TEST",
                "source_type": "整卷",
                "source_path": f"papers/{year}/{subject}/测试大学.md",
                "qnum": qid.split("-")[-1],
                "score": None,
                "topics": list(item.get("topics", [])),
                "stem": item.get("stem", f"题干 {qid}"),
                "incomplete": item.get("incomplete", False),
                "has_solution": True,
                "has_human_solution": False,
                "has_ai_solution": True,
                "verified": False,
                "difficulty": difficulty,
                "solution_shard": shard,
            }
            q.update(item.get("extra", {}))
            questions.append(q)
            shards.setdefault(shard, {})[qid] = {
                "ai_solutions": [{"model": "mock-model", "content": "mock"}],
                "human_solutions": [],
                "difficulty": difficulty,
                "knowledge_points": [],
            }

        (ydir / "questions.json").write_text(
            json.dumps(questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        for shard, entries in shards.items():
            (sol_dir / f"{shard}.json").write_text(
                json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        ds.rebuild_manifest()

    def _load_questions(self, year: int) -> dict[str, dict]:
        return {q["id"]: q for q in ds.load_year_questions(year)}

    def _snapshot(self) -> dict[str, bytes]:
        result: dict[str, bytes] = {}
        for path in sorted(self.tmp.rglob("*")):
            if path.is_file():
                result[path.relative_to(self.tmp).as_posix()] = path.read_bytes()
        return result

    def _fake_tagger(self, mapping: dict[str, list[str]], *, fence: bool = False):
        calls: list[list[str]] = []

        def _call(api_key: str, model: str, prompt: str, **kwargs) -> str:
            items = json.loads(prompt.split("待分类题目列表：\n", 1)[1])
            ids = [item["id"] for item in items]
            calls.append(ids)
            rows = [{"id": qid, "topics": mapping[qid]} for qid in ids if qid in mapping]
            text = json.dumps(rows, ensure_ascii=False)
            return f"```json\n{text}\n```" if fence else text

        return _call, calls

    def _run(self, argv: list[str]) -> str:
        if "--provider" not in argv:
            argv = ["--provider", "modelscope", *argv]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            tq.main(argv)
        return out.getvalue()

    # ---------- tests ----------

    def test_dry_run_is_local_and_zero_write(self) -> None:
        self._write_year(
            2026,
            [
                {"id": "2026-MA-TEST-01", "topics": ["数列极限"]},
                {"id": "2026-MA-TEST-02", "topics": []},
                {"id": "2026-MA-TEST-03", "topics": ["待分类"]},
                {"id": "2026-MA-TEST-04", "topics": ["其他"]},
                {"id": "2026-MA-TEST-05", "topics": ["其他", "矩阵"]},
            ],
        )
        before = self._snapshot()
        with mock.patch.dict(
            os.environ, {"MODELSCOPE_API_KEY": "", "GEMINI_API_KEY": ""}, clear=False
        ):
            out = self._run(["--year", "2026", "--only-missing", "--dry-run"])
        self.assertEqual(before, self._snapshot())
        self.assertFalse(self.parsed.exists())
        self.assertIn("待处理：3", out)
        self.assertIn("受保护已有标签：2", out)
        self.assertIn("空列表 1", out)
        self.assertIn("占位标签 2", out)
        self.assertIn("未调用模型、未写入任何文件", out)

    def test_only_missing_fills_placeholders_and_protects_existing(self) -> None:
        self._write_year(
            2026,
            [
                {"id": "2026-MA-TEST-01", "topics": ["数列极限"]},
                {"id": "2026-MA-TEST-02", "topics": []},
                {"id": "2026-MA-TEST-03", "topics": ["待分类"]},
                {"id": "2026-MA-TEST-04", "topics": ["其他"]},
                {"id": "2026-MA-TEST-05", "topics": ["其他", "矩阵"]},
            ],
        )
        mapping = {
            "2026-MA-TEST-01": ["定积分"],
            "2026-MA-TEST-02": ["函数极限与连续"],
            "2026-MA-TEST-03": ["数列极限"],
            "2026-MA-TEST-04": ["解析几何"],
            "2026-MA-TEST-05": ["定积分"],
        }
        fake, calls = self._fake_tagger(mapping, fence=True)
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2026", "--only-missing", "--sleep", "0"])

        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-01"]["topics"], ["数列极限"])
        self.assertEqual(qs["2026-MA-TEST-02"]["topics"], ["函数极限与连续"])
        self.assertEqual(qs["2026-MA-TEST-03"]["topics"], ["数列极限"])
        self.assertEqual(qs["2026-MA-TEST-04"]["topics"], ["解析几何"])
        self.assertEqual(qs["2026-MA-TEST-05"]["topics"], ["其他", "矩阵"])

        sent = {qid for batch in calls for qid in batch}
        self.assertEqual(sent, {"2026-MA-TEST-02", "2026-MA-TEST-03", "2026-MA-TEST-04"})
        done = json.loads((self.parsed / "retag_done_2026.json").read_text(encoding="utf-8"))
        self.assertEqual(done, ["2026-MA-TEST-02", "2026-MA-TEST-03", "2026-MA-TEST-04"])
        changes = (self.parsed / "retag_changes_2026.md").read_text(encoding="utf-8")
        for qid in ("2026-MA-TEST-02", "2026-MA-TEST-03", "2026-MA-TEST-04"):
            self.assertIn(qid, changes)
        self.assertNotIn("2026-MA-TEST-01", changes)
        self.assertNotIn("2026-MA-TEST-05", changes)

    def test_overwrite_existing_requires_explicit_flag(self) -> None:
        self._write_year(2026, [{"id": "2026-MA-TEST-01", "topics": ["数列极限"]}])
        mapping = {"2026-MA-TEST-01": ["定积分"]}
        fake, calls = self._fake_tagger(mapping)

        with mock.patch.object(tq, "call_modelscope", fake):
            # --only-missing + --overwrite-existing still only fills missing.
            self._run(
                ["--year", "2026", "--only-missing", "--overwrite-existing", "--sleep", "0"]
            )
            self.assertEqual(calls, [])
            self.assertEqual(
                self._load_questions(2026)["2026-MA-TEST-01"]["topics"], ["数列极限"]
            )

            # Without --only-missing and without --overwrite-existing: still protected.
            out = self._run(["--year", "2026", "--sleep", "0"])
            self.assertIn("无待处理题目", out)
            self.assertEqual(calls, [])
            self.assertEqual(
                self._load_questions(2026)["2026-MA-TEST-01"]["topics"], ["数列极限"]
            )

            # Explicit --overwrite-existing allows retagging.
            self._run(["--year", "2026", "--overwrite-existing", "--sleep", "0"])
            self.assertEqual(
                self._load_questions(2026)["2026-MA-TEST-01"]["topics"], ["定积分"]
            )
            self.assertEqual(calls, [["2026-MA-TEST-01"]])

    def test_invalid_model_tags_are_filtered(self) -> None:
        self._write_year(
            2026,
            [
                {"id": "2026-MA-TEST-01", "topics": []},
                {"id": "2026-MA-TEST-02", "topics": []},
                {"id": "2026-MA-TEST-03", "topics": ["待分类"]},
            ],
        )
        mapping = {
            "2026-MA-TEST-01": ["不存在的标签", "其他", "待分类", "矩阵", "矩阵"],
            "2026-MA-TEST-02": ["不存在", "待分类"],
            "2026-MA-TEST-03": ["线性变换"],
        }
        fake, _ = self._fake_tagger(mapping)
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2026", "--only-missing", "--batch-size", "5", "--sleep", "0"])

        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-01"]["topics"], ["矩阵"])
        self.assertEqual(qs["2026-MA-TEST-02"]["topics"], [])
        self.assertEqual(qs["2026-MA-TEST-03"]["topics"], ["线性变换"])
        done = json.loads((self.parsed / "retag_done_2026.json").read_text(encoding="utf-8"))
        self.assertEqual(done, ["2026-MA-TEST-01", "2026-MA-TEST-03"])

    def test_malformed_batch_not_marked_done_and_resumable(self) -> None:
        self._write_year(
            2026,
            [
                {"id": "2026-MA-TEST-01", "topics": []},
                {"id": "2026-MA-TEST-02", "topics": []},
            ],
        )

        def flaky(api_key: str, model: str, prompt: str, **kwargs) -> str:
            items = json.loads(prompt.split("待分类题目列表：\n", 1)[1])
            if items[0]["id"] == "2026-MA-TEST-01":
                return "这不是 JSON"
            rows = [{"id": item["id"], "topics": ["定积分"]} for item in items]
            return json.dumps(rows, ensure_ascii=False)

        with mock.patch.object(tq, "call_modelscope", flaky):
            self._run(["--year", "2026", "--only-missing", "--batch-size", "1", "--sleep", "0"])

        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-01"]["topics"], [])
        self.assertEqual(qs["2026-MA-TEST-02"]["topics"], ["定积分"])
        done = json.loads((self.parsed / "retag_done_2026.json").read_text(encoding="utf-8"))
        self.assertEqual(done, ["2026-MA-TEST-02"])

        fake, calls = self._fake_tagger(
            {"2026-MA-TEST-01": ["数列极限"], "2026-MA-TEST-02": ["定积分"]}
        )
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2026", "--only-missing", "--batch-size", "1", "--sleep", "0"])
        self.assertEqual(calls, [["2026-MA-TEST-01"]])
        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-01"]["topics"], ["数列极限"])
        done = json.loads((self.parsed / "retag_done_2026.json").read_text(encoding="utf-8"))
        self.assertEqual(done, ["2026-MA-TEST-01", "2026-MA-TEST-02"])

    def test_mid_run_exception_preserves_prior_checkpoint_only(self) -> None:
        self._write_year(
            2026,
            [
                {"id": "2026-MA-TEST-01", "topics": []},
                {"id": "2026-MA-TEST-02", "topics": []},
                {"id": "2026-MA-TEST-03", "topics": []},
            ],
        )
        state = {"calls": 0}

        def crashing(api_key: str, model: str, prompt: str, **kwargs) -> str:
            state["calls"] += 1
            items = json.loads(prompt.split("待分类题目列表：\n", 1)[1])
            if state["calls"] == 2:
                raise RuntimeError("simulated interruption")
            return json.dumps(
                [{"id": item["id"], "topics": ["数列极限"]} for item in items],
                ensure_ascii=False,
            )

        with mock.patch.object(tq, "call_modelscope", crashing):
            with self.assertRaises(RuntimeError):
                self._run(["--year", "2026", "--only-missing", "--batch-size", "1", "--sleep", "0"])

        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-01"]["topics"], ["数列极限"])
        self.assertEqual(qs["2026-MA-TEST-02"]["topics"], [])
        self.assertEqual(qs["2026-MA-TEST-03"]["topics"], [])
        done = json.loads((self.parsed / "retag_done_2026.json").read_text(encoding="utf-8"))
        self.assertEqual(done, ["2026-MA-TEST-01"])

        fake, calls = self._fake_tagger(
            {
                "2026-MA-TEST-02": ["函数极限与连续"],
                "2026-MA-TEST-03": ["定积分"],
            }
        )
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2026", "--only-missing", "--batch-size", "2", "--sleep", "0"])
        self.assertEqual(calls, [["2026-MA-TEST-02", "2026-MA-TEST-03"]])
        qs = self._load_questions(2026)
        self.assertEqual(qs["2026-MA-TEST-02"]["topics"], ["函数极限与连续"])
        self.assertEqual(qs["2026-MA-TEST-03"]["topics"], ["定积分"])

    def test_v3_fields_preserved_and_incomplete_untouched(self) -> None:
        self._write_year(
            2026,
            [
                {
                    "id": "2026-HA-TEST-01",
                    "topics": [],
                    "shard": "HA-01",
                    "pack": "HA",
                    "subject": "高等代数",
                    "subject_code": "HA",
                    "difficulty": 4,
                    "stem": "求矩阵的秩 [回忆不全]",
                    "extra": {"legacy_id": "2026-高等代数-旧ID-01", "custom_note": "keep-me"},
                },
                {"id": "2026-MA-TEST-02", "topics": ["数列极限"]},
            ],
        )
        before_qs = self._load_questions(2026)
        shard_before = (self.data / "2026" / "solutions" / "HA-01.json").read_bytes()

        fake, _ = self._fake_tagger({"2026-HA-TEST-01": ["矩阵"]})
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2026", "--only-missing", "--sleep", "0"])

        after_qs = self._load_questions(2026)
        q1 = after_qs["2026-HA-TEST-01"]
        self.assertEqual(q1["topics"], ["矩阵"])
        expected = dict(before_qs["2026-HA-TEST-01"])
        expected["topics"] = ["矩阵"]
        self.assertEqual(q1, expected)
        self.assertEqual(q1["solution_shard"], "HA-01")
        self.assertEqual(q1["solution_pack"], "HA")
        self.assertEqual(q1["difficulty"], 4)
        self.assertEqual(q1["legacy_id"], "2026-高等代数-旧ID-01")
        self.assertEqual(q1["custom_note"], "keep-me")
        # Single responsibility: incomplete must not be modified by tag_questions.
        self.assertIs(q1["incomplete"], False)
        # Protected question and shard files untouched.
        self.assertEqual(after_qs["2026-MA-TEST-02"], before_qs["2026-MA-TEST-02"])
        self.assertEqual(
            (self.data / "2026" / "solutions" / "HA-01.json").read_bytes(), shard_before
        )

    def test_year_scoping_2027_and_manifest_rebuild(self) -> None:
        self._write_year(2026, [{"id": "2026-MA-TEST-01", "topics": ["数列极限"]}])
        self._write_year(
            2027,
            [
                {"id": "2027-MA-TEST-01", "topics": []},
                {"id": "2027-MA-TEST-02", "topics": ["其他"]},
            ],
        )
        # Make manifest stale to prove it gets rebuilt after writes.
        (self.data / "manifest.json").write_text("{}", encoding="utf-8")

        files_2026_before = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in (self.data / "2026").rglob("*")
            if p.is_file()
        }

        fake, _ = self._fake_tagger(
            {
                "2027-MA-TEST-01": ["函数极限与连续"],
                "2027-MA-TEST-02": ["定积分"],
            }
        )
        with mock.patch.object(tq, "call_modelscope", fake):
            self._run(["--year", "2027", "--only-missing", "--sleep", "0"])

        qs_2027 = self._load_questions(2027)
        self.assertEqual(qs_2027["2027-MA-TEST-01"]["topics"], ["函数极限与连续"])
        self.assertEqual(qs_2027["2027-MA-TEST-02"]["topics"], ["定积分"])

        files_2026_after = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in (self.data / "2026").rglob("*")
            if p.is_file()
        }
        self.assertEqual(files_2026_before, files_2026_after)

        manifest = json.loads((self.data / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], 3)
        years = {item["year"]: item for item in manifest["years"]}
        self.assertEqual(set(years), {2026, 2027})
        self.assertEqual(years[2027]["total"], 2)
        self.assertEqual(manifest["totals"]["total"], 3)

        self.assertTrue((self.parsed / "retag_done_2027.json").exists())
        self.assertFalse((self.parsed / "retag_done_2026.json").exists())

    def test_unmocked_provider_call_is_blocked(self) -> None:
        self._write_year(2026, [{"id": "2026-MA-TEST-01", "topics": []}])
        with self.assertRaises(AssertionError):
            self._run(["--year", "2026", "--only-missing", "--sleep", "0"])
        self.assertEqual(self._load_questions(2026)["2026-MA-TEST-01"]["topics"], [])
        self.assertFalse((self.parsed / "retag_done_2026.json").exists())

    def test_year_argument_validation(self) -> None:
        self._write_year(2026, [{"id": "2026-MA-TEST-01", "topics": []}])
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                tq.main([])
            with self.assertRaises(SystemExit):
                tq.main(["--year", "2099", "--dry-run"])


if __name__ == "__main__":
    unittest.main()
