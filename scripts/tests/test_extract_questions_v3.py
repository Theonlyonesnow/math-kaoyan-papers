"""Offline tests for scripts/extract_questions.py (v3 sharded data).

All tests run strictly inside tempfile directories with synthetic papers /
schools / taxonomy. All data_store.* and lint_papers path globals are patched
to the temporary root, and every lint invocation asserts that the real
repository data/ and papers/ trees are untouched (stat-only snapshot).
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
import extract_questions as eq  # noqa: E402
import lint_papers  # noqa: E402

REAL_ROOT = ROOT


def _real_repo_snapshot() -> dict[str, tuple[int, int]]:
    """Stat-only snapshot of real data/ and papers/ plus lint report path."""
    snap: dict[str, tuple[int, int]] = {}
    for base in (REAL_ROOT / "data", REAL_ROOT / "papers"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file():
                st = path.stat()
                snap[path.relative_to(REAL_ROOT).as_posix()] = (st.st_size, st.st_mtime_ns)
    report = REAL_ROOT / "_parsed" / "lint_report.md"
    if report.exists():
        st = report.stat()
        snap["_parsed/lint_report.md"] = (st.st_size, st.st_mtime_ns)
    return snap


class ExtractQuestionsV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.data = self.tmp / "data"
        self.data.mkdir()
        self.papers = self.tmp / "papers"
        self.papers.mkdir()

        taxonomy: dict[str, list[str]] = {}
        for grp in ("数学分析", "高等代数"):
            taxonomy[grp] = sorted({t for t in eq.RULES[grp]})
        taxonomy["其他科目"] = sorted({t for t in eq.RULES["其他科目"]})
        (self.data / "taxonomy.json").write_text(
            json.dumps(taxonomy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        self.schools = [
            {
                "code": "TEST",
                "name": "测试大学",
                "aliases": ["测试", "CESHI", "Test University"],
            },
            {"code": "DEMO", "name": "示例大学", "aliases": ["示例", "DEMO"]},
        ]
        self._write_schools(self.schools)

        self.patches = [
            mock.patch.object(ds, "ROOT", self.tmp),
            mock.patch.object(ds, "DATA_DIR", self.data),
            mock.patch.object(ds, "MANIFEST_PATH", self.data / "manifest.json"),
            mock.patch.object(ds, "SCHOOLS_PATH", self.data / "schools.json"),
            mock.patch.object(ds, "TAXONOMY_PATH", self.data / "taxonomy.json"),
            mock.patch.object(ds, "KNOWLEDGE_PATH", self.data / "knowledge.json"),
            mock.patch.object(ds, "ID_MAP_PATH", self.data / "id_map.json"),
            mock.patch.object(lint_papers, "ROOT", self.tmp),
            mock.patch.object(lint_papers, "PAPERS_DIR", self.papers),
            mock.patch.object(lint_papers, "REPORT_PATH", self.tmp / "_parsed" / "lint_report.md"),
            mock.patch.object(
                socket, "socket", side_effect=AssertionError("network disabled in tests")
            ),
        ]
        for patcher in self.patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    # ---------- helpers ----------

    def _write_schools(self, schools: list[dict]) -> None:
        (self.data / "schools.json").write_text(
            json.dumps(schools, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def _paper_path(self, year: int, subject: str, stem: str) -> Path:
        d = self.papers / str(year) / subject
        d.mkdir(parents=True, exist_ok=True)
        return d / f"{stem}.md"

    def _write_paper(
        self,
        year: int,
        subject: str,
        school: str,
        body_questions: str,
        *,
        filename: str | None = None,
        meta_year: int | None = None,
        meta_subject: str | None = None,
        meta_school: str | None = None,
        cn_section: bool = False,
    ) -> Path:
        path = self._paper_path(year, subject, filename or school)
        meta_subject = subject if meta_subject is None else meta_subject
        meta_school = school if meta_school is None else meta_school
        content = (
            "---\n"
            f"year: {meta_year if meta_year is not None else year}\n"
            f"subject: {meta_subject}\n"
            f"school: {meta_school}\n"
            "source: 测试来源\n"
            "status: 测试状态\n"
            "---\n\n"
            f"# {meta_school} {meta_year if meta_year is not None else year} 年{meta_subject}\n\n"
            + ("## 一、解答题（每题 10 分）\n\n" if cn_section else "")
            + f"{body_questions.strip()}\n"
        )
        path.write_text(content, encoding="utf-8")
        return path

    def _seed_questions(self, year: int, questions: list[dict], solutions: dict[str, dict] | None = None) -> None:
        ydir = self.data / str(year)
        (ydir / "solutions").mkdir(parents=True, exist_ok=True)
        (ydir / "questions.json").write_text(
            json.dumps(questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if solutions is not None:
            for shard, entries in solutions.items():
                (ydir / "solutions" / f"{shard}.json").write_text(
                    json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
        ds.rebuild_manifest()

    def _existing_q(
        self,
        year: int,
        qid: str,
        *,
        subject: str = "数学分析",
        subject_code: str = "MA",
        school: str = "测试大学",
        school_code: str = "TEST",
        source_path: str,
        qnum: str = "1",
        stem: str = "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。",
        score: int | None = 10,
        topics: list[str] | None = None,
        incomplete: bool = False,
        has_solution: bool = False,
        shard: str | None = None,
        difficulty: int | None = None,
    ) -> dict:
        q = {
            "id": qid,
            "legacy_id": f"{year}-{subject}-{school}-{qid.rsplit('-', 1)[-1]}",
            "year": year,
            "subject": subject,
            "subject_code": subject_code,
            "solution_pack": ds.get_solution_pack(subject_code),
            "school": school,
            "school_code": school_code,
            "source_type": "整卷",
            "source_path": source_path,
            "qnum": qnum,
            "score": score,
            "topics": topics if topics is not None else ["数列极限"],
            "stem": stem,
            "incomplete": incomplete,
            "has_solution": has_solution,
            "has_human_solution": False,
            "has_ai_solution": has_solution,
            "verified": False,
            "difficulty": difficulty,
        }
        if shard:
            q["solution_shard"] = shard
        return q

    def _load_year(self, year: int) -> list[dict]:
        return ds.load_year_questions(year)

    def _run_extract(self, argv: list[str]) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = eq.main(argv)
        return code, out.getvalue()

    def _run_temp_lint(self) -> str:
        # Ensure lint paths are fully isolated in temp root.
        self.assertEqual(lint_papers.ROOT, self.tmp)
        self.assertEqual(lint_papers.PAPERS_DIR, self.papers)
        self.assertTrue(str(lint_papers.REPORT_PATH).startswith(str(self.tmp)))
        for attr in (
            "ROOT",
            "DATA_DIR",
            "MANIFEST_PATH",
            "SCHOOLS_PATH",
            "TAXONOMY_PATH",
            "KNOWLEDGE_PATH",
            "ID_MAP_PATH",
        ):
            value = getattr(ds, attr)
            self.assertTrue(str(value).startswith(str(self.tmp)), f"ds.{attr} not in tmp: {value}")

        before = _real_repo_snapshot()
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["lint_papers.py", "--check-questions"]):
            with contextlib.redirect_stdout(out):
                lint_papers.main()
        after = _real_repo_snapshot()
        self.assertEqual(before, after, "real repo data/ or papers/ or lint report was modified")
        return out.getvalue()

    # ---------- tests ----------

    def _split_body(self, body: str, subject: str = "数学分析") -> list[dict]:
        return eq.split_paper_into_questions(body.strip("\n").splitlines(), subject)

    def test_dry_run_zero_writes(self) -> None:
        self._write_paper(
            2026,
            "数学分析",
            "测试大学",
            "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。\n\n"
            "2. 计算积分 $\\int_0^1 x \\,\\mathrm{d}x$。",
        )
        before = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in self.tmp.rglob("*")
            if p.is_file()
        }
        code, out = self._run_extract(["--year", "2026", "--dry-run"])
        self.assertEqual(code, 0)
        after = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in self.tmp.rglob("*")
            if p.is_file()
        }
        self.assertEqual(before, after)
        self.assertFalse((self.data / "2026").exists())
        self.assertFalse((self.data / "manifest.json").exists())
        self.assertIn("扫描试卷：1", out)
        self.assertIn("新增题数：2", out)
        self.assertIn("更新题数：0", out)
        self.assertIn("[dry-run] 未写入任何文件", out)

    def test_new_year_2023_end_to_end_and_lint_then_shard(self) -> None:
        self._write_paper(
            2023,
            "数学分析",
            "测试大学",
            "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。\n\n"
            "2. 计算积分 $\\int_0^1 x \\,\\mathrm{d}x$。",
        )
        self._write_paper(
            2023,
            "高等代数",
            "示例大学",
            "1. 设 $A$ 为 $n$ 阶矩阵，证明 $\\det(A)=\\det(A^T)$。",
        )
        code, out = self._run_extract(["--year", "2023"])
        self.assertEqual(code, 0, out)
        self.assertIn("已写入 data/2023/questions.json", out)

        qs = self._load_year(2023)
        self.assertEqual(len(qs), 3)
        self.assertEqual([q["id"] for q in qs], ["2023-MA-TEST-01", "2023-MA-TEST-02", "2023-HA-DEMO-01"])
        q = qs[0]
        self.assertEqual(
            set(q.keys()),
            {
                "id",
                "legacy_id",
                "year",
                "subject",
                "subject_code",
                "solution_pack",
                "school",
                "school_code",
                "source_type",
                "source_path",
                "qnum",
                "score",
                "topics",
                "stem",
                "incomplete",
                "has_solution",
                "has_human_solution",
                "has_ai_solution",
                "verified",
                "difficulty",
            },
        )
        self.assertEqual(q["legacy_id"], "2023-数学分析-测试大学-01")
        self.assertEqual(q["subject_code"], "MA")
        self.assertEqual(q["school_code"], "TEST")
        self.assertEqual(q["solution_pack"], "MA")
        self.assertIs(q["has_solution"], False)
        self.assertIs(q["verified"], False)
        self.assertIsNone(q["difficulty"])
        self.assertNotIn("ai_solution", q)
        self.assertNotIn("knowledge_points", q)
        self.assertNotIn("solution_shard", q)
        self.assertEqual(qs[2]["solution_pack"], "HA")
        self.assertEqual(qs[2]["subject_code"], "HA")

        id_map = json.loads((self.data / "id_map.json").read_text(encoding="utf-8"))
        self.assertEqual(id_map["2023-数学分析-测试大学-01"], "2023-MA-TEST-01")
        manifest = json.loads((self.data / "manifest.json").read_text(encoding="utf-8"))
        year_entry = next(y for y in manifest["years"] if y["year"] == 2023)
        self.assertEqual(year_entry["total"], 3)
        self.assertEqual(year_entry["solution_shards"], [])

        out_lint = self._run_temp_lint()
        self.assertIn("error=0", out_lint)
        self.assertIn("扫描完成：2 份试卷 + 3 道单题", out_lint)

        # Simulate solve_questions allocating the first shard for MA-01.
        target = qs[0]
        packs: dict[str, dict] = ds.load_year_solutions(2023)
        entry = {
            "human_solutions": [],
            "ai_solutions": [{"model": "mock-model", "content": "mock", "verified": False}],
            "knowledge_points": [],
            "difficulty": 3,
        }
        shard_id = ds.assign_solution_shard(target, packs, qs, entry)
        self.assertEqual(shard_id, "MA-01")
        packs.setdefault(shard_id, {})[target["id"]] = entry
        target["has_ai_solution"] = True
        target["has_solution"] = True
        target["difficulty"] = 3
        ds.save_year_solutions(2023, packs, changed_shards={shard_id})
        ds.save_year_questions(2023, qs)
        ds.rebuild_manifest()
        self.assertTrue((self.data / "2023" / "solutions" / "MA-01.json").exists())

        out_lint_after = self._run_temp_lint()
        self.assertIn("error=0", out_lint_after)

    def test_new_year_2027_alias_resolution(self) -> None:
        self._write_paper(
            2027,
            "数学分析",
            " ceshi ",
            "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。",
            filename="别名测试",
        )
        code, out = self._run_extract(["--year", "2027"])
        self.assertEqual(code, 0, out)
        qs = self._load_year(2027)
        self.assertEqual(len(qs), 1)
        self.assertEqual(qs[0]["school_code"], "TEST")
        self.assertEqual(qs[0]["id"], "2027-MA-TEST-01")

    def test_school_alias_conflict_fails_fast(self) -> None:
        self._write_paper(
            2026,
            "数学分析",
            "共享别名",
            "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。",
            filename="冲突测试",
        )
        self._write_schools(
            [
                {"code": "AAA", "name": "甲大学", "aliases": ["共享别名"]},
                {"code": "BBB", "name": "乙大学", "aliases": ["共享别名"]},
            ]
        )
        with self.assertRaises(SystemExit) as ctx:
            eq.main(["--year", "2026", "--dry-run"])
        self.assertIn("别名冲突", str(ctx.exception))
        self.assertFalse((self.data / "2026").exists())

        # Unused ambiguous aliases must not block extraction of other schools.
        self._write_schools(
            [
                {"code": "AAA", "name": "甲大学", "aliases": ["共享别名"]},
                {"code": "BBB", "name": "乙大学", "aliases": ["共享别名"]},
                {"code": "TEST", "name": "测试大学", "aliases": ["测试", "CESHI"]},
            ]
        )
        other = self._paper_path(2026, "数学分析", "其他卷")
        other.write_text(
            "---\nyear: 2026\nsubject: 数学分析\nschool: 测试大学\nsource: 测试\nstatus: 测试\n---\n\n"
            "# 测试大学 2026 年数学分析\n\n1. 其他题 $x$。\n",
            encoding="utf-8",
        )
        self._write_schools(
            [
                {"code": "AAA", "name": "甲大学", "aliases": ["共享别名"]},
                {"code": "BBB", "name": "乙大学", "aliases": ["共享别名"]},
            ]
        )
        # Remove the conflicting paper from temp papers to test unused conflict tolerance.
        (self.papers / "2026" / "数学分析" / "冲突测试.md").unlink()
        self._write_schools(
            [
                {"code": "AAA", "name": "甲大学", "aliases": ["共享别名"]},
                {"code": "BBB", "name": "乙大学", "aliases": ["共享别名"]},
                {"code": "TEST", "name": "测试大学", "aliases": ["测试", "CESHI"]},
            ]
        )
        code, out = self._run_extract(["--year", "2026", "--dry-run"])
        self.assertEqual(code, 0, out)
        self.assertIn("歧义别名", out)
        self.assertFalse((self.data / "2026").exists())

    def test_unknown_school_and_subject_block(self) -> None:
        self._write_paper(
            2026,
            "数学分析",
            "未知大学",
            "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。",
        )
        self._write_paper(
            2026,
            "神秘科目",
            "测试大学",
            "1. 这是未知科目的题目 $x$。",
        )
        before = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in self.data.rglob("*")
            if p.is_file()
        }
        code, out = self._run_extract(["--year", "2026", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("未知学校警告", out)
        self.assertIn("未知科目警告", out)
        self.assertIn("未知大学", out)
        self.assertIn("神秘科目", out)
        self.assertIn("[dry-run] 未写入任何文件", out)

        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                eq.main(["--year", "2026"])
        self.assertIn("未识别学校或科目", str(ctx.exception))
        after = {
            p.relative_to(self.tmp).as_posix(): p.read_bytes()
            for p in self.data.rglob("*")
            if p.is_file()
        }
        self.assertEqual(before, after)
        self.assertFalse((self.data / "2026" / "questions.json").exists())

    def test_incremental_merge_protects_fields_and_solved_stem(self) -> None:
        rel = "papers/2026/数学分析/测试大学.md"
        old_stem_1 = "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。"
        old_stem_2 = "2. 计算积分 $\\int_0^1 x \\,\\mathrm{d}x$。"
        seeded = [
            self._existing_q(
                2026,
                "2026-MA-TEST-01",
                source_path=rel,
                qnum="1",
                stem=old_stem_1,
                score=10,
                topics=["数列极限"],
                has_solution=True,
                shard="MA-01",
                difficulty=4,
            ),
            self._existing_q(
                2026,
                "2026-MA-TEST-02",
                source_path=rel,
                qnum="2",
                stem=old_stem_2,
                score=10,
                topics=["定积分"],
                has_solution=False,
                incomplete=False,
            ),
        ]
        solutions = {
            "MA-01": {
                "2026-MA-TEST-01": {
                    "human_solutions": [],
                    "ai_solutions": [{"model": "mock", "content": "old solution"}],
                    "knowledge_points": [],
                    "difficulty": 4,
                }
            }
        }
        self._seed_questions(2026, seeded, solutions)
        shard_before = (self.data / "2026" / "solutions" / "MA-01.json").read_bytes()
        (self.data / "id_map.json").write_text(
            json.dumps({"2026-数学分析-测试大学-01": "2026-MA-TEST-01"}, ensure_ascii=False), encoding="utf-8"
        )
        # Make manifest stale to prove rebuild.
        (self.data / "manifest.json").write_text("{}", encoding="utf-8")

        self._write_paper(
            2026,
            "数学分析",
            "测试大学",
            # q1: substantive stem change on solved question -> must keep old stem, update score
            "1. （15 分）求极限并说明理由 $\\lim_{n\\to\\infty} \\frac{1}{n}$。\n\n"
            # q2: substantive stem change on unsolved question (+ marker must NOT flip incomplete)
            "2. （20 分）计算定积分 [回忆不全] $\\int_0^1 x \\,\\mathrm{d}x$。\n\n"
            "3. 新增题目：求导数 $f(x)=x^2$ 的导数。",
            meta_subject="数学分析",
        )
        code, out = self._run_extract(["--year", "2026"])
        self.assertEqual(code, 1)  # protected solved stem is a conflict report item
        self.assertIn("已解题目题干保护冲突", out)
        self.assertIn("2026-MA-TEST-01", out)
        self.assertIn("新增题数：1", out)
        self.assertIn("更新题数：2", out)

        qs = {q["id"]: q for q in self._load_year(2026)}
        q1 = qs["2026-MA-TEST-01"]
        self.assertEqual(q1["stem"], old_stem_1)  # old stem kept
        self.assertEqual(q1["score"], 15)
        self.assertEqual(q1["topics"], ["数列极限"])
        self.assertEqual(q1["difficulty"], 4)
        self.assertEqual(q1["solution_shard"], "MA-01")
        assert q1["solution_pack"] == "MA"
        q2 = qs["2026-MA-TEST-02"]
        self.assertIn("计算定积分", q2["stem"])
        self.assertIn("[回忆不全]", q2["stem"])
        self.assertIs(q2["incomplete"], False)  # existing incomplete never re-inferred
        self.assertEqual(q2["topics"], ["定积分"])
        self.assertEqual(q2["score"], 20)
        new_q = qs["2026-MA-TEST-03"]
        self.assertEqual(new_q["legacy_id"], "2026-数学分析-测试大学-03")
        self.assertIs(new_q["has_solution"], False)
        self.assertNotIn("solution_shard", new_q)
        self.assertEqual(
            (self.data / "2026" / "solutions" / "MA-01.json").read_bytes(), shard_before
        )

        id_map = json.loads((self.data / "id_map.json").read_text(encoding="utf-8"))
        self.assertEqual(id_map["2026-数学分析-测试大学-01"], "2026-MA-TEST-01")
        self.assertEqual(id_map["2026-数学分析-测试大学-03"], "2026-MA-TEST-03")

        manifest = json.loads((self.data / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], 3)
        year_entry = next(y for y in manifest["years"] if y["year"] == 2026)
        self.assertEqual(year_entry["total"], 3)
        self.assertIn("error=0", self._run_temp_lint())

        # Explicit --update-solved-stems allows replacing the solved stem.
        code2, out2 = self._run_extract(["--year", "2026", "--update-solved-stems"])
        self.assertEqual(code2, 0, out2)
        qs2 = {q["id"]: q for q in self._load_year(2026)}
        self.assertIn("求极限并说明理由", qs2["2026-MA-TEST-01"]["stem"])
        self.assertEqual(qs2["2026-MA-TEST-01"]["topics"], ["数列极限"])
        self.assertEqual(qs2["2026-MA-TEST-01"]["solution_shard"], "MA-01")
        self.assertIn("error=0", self._run_temp_lint())

    def test_whitespace_only_stem_change_is_not_substantive(self) -> None:
        rel = "papers/2026/数学分析/测试大学.md"
        old_stem = "1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。"
        self._seed_questions(
            2026,
            [
                self._existing_q(
                    2026,
                    "2026-MA-TEST-01",
                    source_path=rel,
                    qnum="1",
                    stem=old_stem,
                    score=None,
                    topics=["数列极限"],
                    has_solution=True,
                    shard="MA-01",
                )
            ],
            solutions={
                "MA-01": {
                    "2026-MA-TEST-01": {
                        "human_solutions": [],
                        "ai_solutions": [],
                        "knowledge_points": [],
                        "difficulty": None,
                    }
                }
            },
        )
        self._write_paper(
            2026,
            "数学分析",
            "测试大学",
            "1.   求极限   $\\lim_{n\\to\\infty} \\frac{1}{n}$。",
        )
        code, out = self._run_extract(["--year", "2026"])
        self.assertEqual(code, 0, out)
        self.assertIn("更新题数：0", out)
        self.assertNotIn("已解题目题干保护冲突", out)
        q = self._load_year(2026)[0]
        self.assertEqual(q["stem"], old_stem)

    def test_bidirectional_split_conflict_skips_whole_paper(self) -> None:
        # Paper A: old has sub-questions 1-(1), 1-(2); new extraction gives "1" (new prefix of old)
        rel_a = "papers/2026/数学分析/测试大学.md"
        # Paper B: reverse direction; old qnum "一", new extraction gives "一-1" (old prefix of new)
        rel_b = "papers/2026/数学分析/示例大学.md"
        # Paper C: clean paper that should still be written.
        rel_c = "papers/2026/数学分析/第三大学.md"
        seeded = [
            self._existing_q(
                2026,
                "2026-MA-TEST-01-01",
                source_path=rel_a,
                qnum="1-(1)",
                stem="1-(1) 旧子题一",
                topics=["数列极限"],
                has_solution=True,
                shard="MA-01",
            ),
            self._existing_q(
                2026,
                "2026-MA-TEST-01-02",
                source_path=rel_a,
                qnum="1-(2)",
                stem="1-(2) 旧子题二",
                topics=["数列极限"],
            ),
            self._existing_q(
                2026,
                "2026-MA-DEMO-01",
                subject="数学分析",
                subject_code="MA",
                school="示例大学",
                school_code="DEMO",
                source_path=rel_b,
                qnum="一",
                stem="一、旧整题",
                topics=["函数极限与连续"],
            ),
        ]
        self._seed_questions(
            2026,
            seeded,
            solutions={
                "MA-01": {
                    "2026-MA-TEST-01-01": {
                        "human_solutions": [],
                        "ai_solutions": [],
                        "knowledge_points": [],
                        "difficulty": None,
                    }
                }
            },
        )
        self._write_paper(
            2026,
            "数学分析",
            "测试大学",
            "1. 判断命题并说明理由。\n\n"
            "(1) 第一个小题 $a_n$ 收敛。\n\n"
            "(2) 第二个小题 $b_n$ 收敛。\n\n"
            "2. 另一题 $x^2+1$。",
        )
        self._write_paper(
            2026,
            "数学分析",
            "示例大学",
            "1. 示例大学的新题 $\\lim_{x\\to 0} x$。",
            filename="示例大学",
            cn_section=True,
        )
        self._write_schools(self.schools + [{"code": "THI", "name": "第三大学", "aliases": ["第三"]}])
        self._write_paper(
            2026,
            "数学分析",
            "第三大学",
            "1. 第三大学新增题 $\\int_0^1 x \\,\\mathrm{d}x$。",
        )
        code, out = self._run_extract(["--year", "2026"])
        self.assertEqual(code, 1, out)
        self.assertIn("整卷跳过冲突", out)
        self.assertIn("papers/2026/数学分析/测试大学.md", out)
        self.assertIn("papers/2026/数学分析/示例大学.md", out)

        qs = {q["id"]: q for q in self._load_year(2026)}
        # Conflict papers untouched: no new questions, old fields intact.
        self.assertEqual(qs["2026-MA-TEST-01-01"]["stem"], "1-(1) 旧子题一")
        self.assertEqual(qs["2026-MA-TEST-01-01"]["topics"], ["数列极限"])
        self.assertEqual(qs["2026-MA-DEMO-01"]["stem"], "一、旧整题")
        self.assertFalse(any(k.startswith("2026-MA-TEST-02") for k in qs))
        self.assertFalse(any(k.startswith("2026-MA-DEMO-01-") for k in qs))
        # Clean paper still written.
        new_ids = [k for k in qs if k.startswith("2026-MA-THI-")]
        self.assertEqual(len(new_ids), 1)
        self.assertEqual(new_ids[0], "2026-MA-THI-01")

    def test_identity_conflict_skips_whole_paper(self) -> None:
        rel = "papers/2026/数学分析/测试大学.md"
        self._seed_questions(
            2026,
            [
                self._existing_q(
                    2026,
                    "2026-MA-TEST-01",
                    source_path=rel,
                    qnum="1",
                    stem="1. 原题干 $x$。",
                    topics=["数列极限"],
                )
            ],
        )
        # Same source_path but subject changed from 数学分析(MA) to 高等代数(HA).
        path = self.papers / "2026" / "高等代数" / "测试大学.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "---\n"
            "year: 2026\n"
            "subject: 高等代数\n"
            "school: 测试大学\n"
            "source: 测试\n"
            "status: 测试\n"
            "---\n\n"
            "# 测试大学 2026 年高等代数\n\n"
            "## 一、解答题（每题 10 分）\n\n"
            "1. 改科后的题目 $x$。\n",
            encoding="utf-8",
        )
        # Use the same source_path via seeding (simulate file moved/edited in place).
        seeded = self._load_year(2026)
        seeded[0]["source_path"] = "papers/2026/高等代数/测试大学.md"
        self._seed_questions(2026, seeded)
        before = (self.data / "2026" / "questions.json").read_text(encoding="utf-8")
        code, out = self._run_extract(["--year", "2026"])
        self.assertEqual(code, 1, out)
        self.assertIn("整卷跳过冲突", out)
        self.assertIn("不一致", out)
        after = (self.data / "2026" / "questions.json").read_text(encoding="utf-8")
        self.assertEqual(before, after)

    def test_same_school_multi_paper_qid_dedupe(self) -> None:
        self._write_paper(
            2027,
            "数学分析",
            "测试大学",
            "1. 第一卷第一题 $x$。\n\n2. 第一卷第二题 $y$。",
            filename="测试大学",
        )
        self._write_paper(
            2027,
            "数学分析",
            "测试大学",
            "1. 补卷第一题 $z$。\n\n2. 补卷第二题 $w$。",
            filename="测试大学_补卷",
        )
        code, out = self._run_extract(["--year", "2027"])
        self.assertEqual(code, 0, out)
        qs = self._load_year(2027)
        self.assertEqual(len(qs), 4)
        ids = [q["id"] for q in qs]
        self.assertEqual(len(set(ids)), 4)
        self.assertEqual(
            sorted(ids),
            [
                "2027-MA-TEST-01",
                "2027-MA-TEST-02",
                "2027-MA-TEST-03",
                "2027-MA-TEST-04",
            ],
        )
        legacy = [q["legacy_id"] for q in qs]
        self.assertEqual(len(set(legacy)), 4)
        id_map = json.loads((self.data / "id_map.json").read_text(encoding="utf-8"))
        self.assertEqual(len(id_map), 4)

    def test_year_argument_and_existing_id_gap_allocation(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                eq.main([])
        with self.assertRaises(SystemExit):
            eq.main(["--year", "2099", "--dry-run"])

        rel = "papers/2026/数学分析/测试大学.md"
        self._seed_questions(
            2026,
            [
                self._existing_q(
                    2026,
                    f"2026-MA-TEST-{i:02d}",
                    source_path=rel,
                    qnum=str(i),
                    stem=f"{i}. 既有题 {i} $x$。",
                    topics=["数列极限"],
                )
                for i in range(1, 6)
            ],
        )
        self._write_paper(
            2026,
            "数学分析",
            "测试大学",
            "1. 既有题 1 $x$。\n\n2. 既有题 2 $x$。\n\n3. 既有题 3 $x$。\n\n"
            "4. 既有题 4 $x$。\n\n5. 既有题 5 $x$。\n\n6. 新增题 $y$。",
        )
        code, out = self._run_extract(["--year", "2026"])
        self.assertEqual(code, 0, out)
        ids = [q["id"] for q in self._load_year(2026)]
        self.assertIn("2026-MA-TEST-06", ids)
        self.assertEqual(len(ids), 6)


    def test_section_helpers_strip_numbers_and_subjects(self) -> None:
        self.assertEqual(eq.detect_section_subject("一、高等代数部分"), "高等代数")
        self.assertEqual(eq.detect_section_subject("二、常微分方程部分"), "常微分方程")
        self.assertEqual(
            eq.detect_section_subject("二、高等代数部分（每题 15 分，共 120 分）"),
            "高等代数",
        )
        self.assertIsNone(eq.detect_section_subject("一、解答题（每题 15 分）"))
        self.assertTrue(eq.is_section_header("高等代数部分"))
        self.assertTrue(eq.is_section_header("解析几何部分（每题 15 分，共 30 分）"))
        self.assertFalse(eq.is_section_header("（15 分）"))
        self.assertTrue(
            eq.is_topic_section_heading("平面图形面积与旋转体体积（15 分）", "1. 求面积。")
        )
        self.assertFalse(eq.is_topic_section_heading("（15 分）", "设实数列 $a_n$。"))

    def test_sdu_mixed_subject_sections_no_heading_phantom(self) -> None:
        body = """
## 一、高等代数部分

1. 已知线性方程组 $Ax=b$，讨论解的结构。

2. 设 $A$ 为 $n$ 阶方阵，证明 $r(A)=1$ 时 $A^2=kA$。

## 二、常微分方程部分

1. 求解 $y'=y$，初值 $y(0)=1$。

2. 求解 $y''=0$。
"""
        self._write_paper(2027, "数学分析", "测试大学", body)
        code, out = self._run_extract(["--year", "2027"])
        self.assertEqual(code, 0, out)
        qs = self._load_year(2027)
        self.assertEqual(len(qs), 4)
        self.assertEqual([q["qnum"] for q in qs], ["一-1", "一-2", "二-1", "二-2"])
        self.assertTrue(all("部分" not in q["stem"] for q in qs))
        self.assertTrue(all(q["stem"][0].isdigit() for q in qs))

    def test_nenu_topic_sections_keep_real_questions(self) -> None:
        qs = self._split_body(
            """
## 一、计算题（每题 6 分，共 30 分）

1. 求极限 $\\lim_{n\\to\\infty} \\frac{1}{n}$。

## 五、平面图形面积与旋转体体积（15 分）

1. 求由曲线 $y=2x^{2}$ 与 $y=x$ 所围图形的面积。

## 六、二元函数最值（15 分）

1. 求函数 $f(x,y)=x^{2}+y^{2}$ 在区域 $D$ 上的最大值与最小值。

## 七、函数列一致收敛（20 分）

1. 设 $f_n(x)=x^{n}$，讨论其在 $[0,1]$ 上的一致收敛性。
"""
        )
        self.assertEqual(len(qs), 4)
        self.assertEqual([q["qnum"] for q in qs], ["一-1", "五-1", "六-1", "七-1"])
        self.assertTrue(all(not q["stem"].startswith(("五、", "六、", "七、")) for q in qs))
        self.assertTrue(all(q["stem"][0].isdigit() for q in qs))

    def test_xdu_judgment_preamble_not_extracted(self) -> None:
        qs = self._split_body(
            """
## 一、计算题（每题 7 分，共 42 分）

1. 计算积分 $\\int_0^1 x\\,\\mathrm{d}x$。

## 二、判断题（每题 6 分，共 24 分）

正确说明理由，错误给出反例。

7. 若 $a_n>0$ 且 $\\lim_{n\\to\\infty}\\frac{a_{n+1}}{a_n}>1$，则级数 $\\sum a_n$ 发散。

8. 任意数列都有单调子列。
"""
        )
        self.assertEqual(len(qs), 3)
        self.assertEqual([q["qnum"] for q in qs], ["一-1", "二-7", "二-8"])
        self.assertTrue(all(q["stem"] != "正确说明理由，错误给出反例。" for q in qs))
        self.assertIn("任意数列都有单调子列", qs[-1]["stem"])

    def test_sufe_style_proof_sections_keep_numbered_questions(self) -> None:
        qs = self._split_body(
            """
## 一、解答题（每题 15 分，共 90 分）

1. 计算 $\\int_0^1 x\\,\\mathrm{d}x$。

2. 求极限 $\\lim_{n\\to\\infty}\\frac{1}{n}$。

## 二、证明题（每题 10 分，共 60 分）

7. 设 $f(x)$ 在 $[a,b]$ 上可导，证明存在 $\\xi$ 使 $f'(\\xi)=0$。
"""
        )
        self.assertEqual(len(qs), 3)
        self.assertEqual([q["qnum"] for q in qs], ["一-1", "一-2", "二-7"])
        self.assertTrue(all("解答题" not in q["stem"] and "证明题" not in q["stem"] for q in qs))

    def test_dhu_score_only_heading_stays_question(self) -> None:
        qs = self._split_body(
            """
## 一、计算题（每题 8 分，共 40 分）

1. 求积分 $\\int_0^1 x\\,\\mathrm{d}x$。

## 二、（15 分）

设实数列 $\\lbrace a_n \\rbrace$ 满足 $a_1>0$，证明 $\\lim_{n\\to\\infty} a_n=2$。
"""
        )
        self.assertEqual(len(qs), 2)
        self.assertEqual([q["qnum"] for q in qs], ["一-1", "二"])
        self.assertIn("设实数列", qs[1]["stem"])
        self.assertIn("（15 分）", qs[1]["stem"])


if __name__ == "__main__":
    unittest.main()
