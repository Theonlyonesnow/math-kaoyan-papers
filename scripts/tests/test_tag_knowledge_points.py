"""Offline tests for scripts/pipeline/tag_knowledge_points.py.

All tests operate exclusively on synthetic data inside a temporary directory.
No API is ever called (the provider caller is mocked; sockets are disabled).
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
import tag_knowledge_points as tkp  # noqa: E402

SYNTHETIC_KNOWLEDGE = {
    "数学分析": [
        {"name": "数列极限", "chapter": "实数集与函数基础", "order": 101, "aliases": ["极限存在性"]},
        {"name": "定积分", "chapter": "定积分与应用", "order": 501, "aliases": []},
    ],
    "高等代数": [
        {"name": "线性变换", "chapter": "线性变换", "order": 801, "aliases": ["线性映射"]},
    ],
    "pending_knowledge": [{"name": "某未归类点"}],
}

Q_OK = {
    "id": "2025-MA-T-01", "year": 2025, "school": "测试大学", "school_code": "T",
    "subject": "数学分析", "subject_code": "MA", "qnum": 1, "score": 10,
    "source_type": "exam", "topics": ["数列极限"], "difficulty": None,
    "incomplete": False, "solution_pack": "MA", "stem": "1. 求 $\\lim_{n\\to\\infty} a_n$。",
}
Q_TRUNCATED = {
    "id": "2025-MA-T-02", "year": 2025, "school": "测试大学", "school_code": "T",
    "subject": "数学分析", "subject_code": "MA", "qnum": 2, "score": 12,
    "source_type": "exam", "topics": [], "difficulty": None,
    "incomplete": True, "solution_pack": "MA", "stem": "2. **[回忆不全]** 设函数 $f(x)$",
}
Q_PHANTOM = {
    "id": "2025-MA-T-03", "year": 2025, "school": "测试大学", "school_code": "T",
    "subject": "数学分析", "subject_code": "MA", "qnum": 3, "score": None,
    "source_type": "exam", "topics": [], "difficulty": None,
    "incomplete": True, "solution_pack": "MA", "stem": "3. **[题目缺失]**（此题缺失）",
}
QUESTIONS = [Q_OK, Q_TRUNCATED, Q_PHANTOM]

MODEL_BATCH1 = [
    {"id": Q_OK["id"], "knowledge_tags": ["数列极限"], "validity": "ok", "validity_note": ""},
    {
        "id": Q_TRUNCATED["id"],
        "knowledge_tags": ["极限存在性"],  # alias -> 数列极限
        "validity": "truncated",
        "validity_note": "句子中断",
    },
    {"id": Q_PHANTOM["id"], "knowledge_tags": [], "validity": "phantom", "validity_note": "占位说明句"},
]


class TagKnowledgePointsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "data"
        year_dir = self.data / "2025"
        year_dir.mkdir(parents=True)
        (self.data / "knowledge.json").write_text(
            json.dumps(SYNTHETIC_KNOWLEDGE, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (year_dir / "questions.json").write_text(
            json.dumps(QUESTIONS, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        self.parsed = self.root / "_parsed"

        patches = [
            mock.patch.object(ds, "DATA_DIR", self.data),
            mock.patch.object(ds, "MANIFEST_PATH", self.data / "manifest.json"),
            mock.patch.object(tkp, "ROOT", self.root),
            mock.patch.object(tkp, "PARSED_DIR", self.parsed),
            mock.patch.dict("os.environ", {"MODELSCOPE_API_KEY": "test-key"}),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def _load_questions(self) -> list[dict]:
        return json.loads((self.data / "2025" / "questions.json").read_text(encoding="utf-8"))

    # ---------- vocabulary ----------

    def test_build_canonical_maps_excludes_pending(self):
        canonical, alias_map, grouped = tkp.build_canonical_maps()
        self.assertEqual(canonical, {"数列极限", "定积分", "线性变换"})
        self.assertEqual(alias_map.get("极限存在性"), "数列极限")
        self.assertEqual(set(grouped), {"数学分析", "高等代数"})

    def test_build_vocab_text_groups_and_lists_aliases(self):
        text = tkp.build_vocab_text(tkp.build_canonical_maps()[2])
        self.assertIn("# 数学分析", text)
        self.assertIn("## 实数集与函数基础", text)
        self.assertIn("数列极限（别名：极限存在性）", text)
        self.assertNotIn("某未归类点", text)

    # ---------- parsing / normalization ----------

    def test_parse_json_array_with_fence(self):
        text = "前置说明\n```json\n[{\"id\": \"a\"}]\n```\n"
        self.assertEqual(tkp.parse_json_array(text), [{"id": "a"}])
        self.assertEqual(tkp.parse_json_array('[{"id": "b"}]'), [{"id": "b"}])

    def test_normalize_tags_alias_dedup_cap(self):
        canonical, alias_map, _ = tkp.build_canonical_maps()
        tags = tkp.normalize_tags(["极限存在性", "数列极限", "定积分", "神秘考点", "线性变换"], canonical, alias_map)
        self.assertEqual(tags, ["数列极限", "定积分", "线性变换"])  # alias归一+去重+截断到3

    def test_normalize_validity_whitelist(self):
        self.assertEqual(tkp.normalize_validity("ok")[0], "ok")
        self.assertEqual(tkp.normalize_validity("phantom")[0], "phantom")
        self.assertEqual(tkp.normalize_validity("bad-value")[0], "unknown")
        self.assertEqual(tkp.normalize_validity(None)[0], "unknown")

    # ---------- dry-run ----------

    def test_dry_run_writes_nothing_and_estimates_cost(self):
        argv = ["tkp", "--year", "2025", "--dry-run"]
        with mock.patch.object(sys, "argv", argv):
            code = tkp.main()
        self.assertEqual(code, 0)
        self.assertFalse(self.parsed.exists())
        self.assertEqual(self._load_questions(), QUESTIONS)

    # ---------- full run with mocked API ----------

    def test_run_writes_tags_checkpoint_and_report(self):
        with mock.patch.object(tkp, "call_modelscope", return_value=json.dumps(MODEL_BATCH1, ensure_ascii=False)) as m:
            argv = ["tkp", "--year", "2025", "--provider", "modelscope", "--batch-size", "25", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        self.assertEqual(m.call_count, 1)  # 3 题一批 → 1 次请求

        qs = {q["id"]: q for q in self._load_questions()}
        self.assertEqual(qs[Q_OK["id"]]["knowledge_tags"], ["数列极限"])
        self.assertEqual(qs[Q_TRUNCATED["id"]]["knowledge_tags"], ["数列极限"])  # 别名归一
        self.assertNotIn("knowledge_tags", qs[Q_PHANTOM["id"]])  # 空标签不写入
        # 其他字段不动
        self.assertEqual(qs[Q_OK["id"]]["topics"], Q_OK["topics"])
        self.assertTrue((self.data / "manifest.json").exists())

        checkpoint = json.loads((self.parsed / "kp_tag_results_2025.json").read_text(encoding="utf-8"))
        self.assertEqual(set(checkpoint), {Q_OK["id"], Q_TRUNCATED["id"], Q_PHANTOM["id"]})
        self.assertEqual(checkpoint[Q_TRUNCATED["id"]]["validity"], "truncated")

        report = (self.parsed / "kp_validity_2025.md").read_text(encoding="utf-8")
        self.assertIn("truncated", report)
        self.assertIn("2025-MA-T-02", report)
        self.assertIn("phantom", report)

    def test_rerun_resumes_from_checkpoint_without_api(self):
        # 预置断点，重跑不应再调用 API
        self.parsed.mkdir(parents=True)
        (self.parsed / "kp_tag_results_2025.json").write_text(
            json.dumps(
                {
                    Q_OK["id"]: {"knowledge_tags": ["数列极限"], "validity": "ok", "validity_note": ""},
                    Q_TRUNCATED["id"]: {"knowledge_tags": ["数列极限"], "validity": "truncated", "validity_note": "句子中断"},
                    Q_PHANTOM["id"]: {"knowledge_tags": [], "validity": "phantom", "validity_note": "占位"},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        with mock.patch.object(tkp, "call_modelscope") as m:
            argv = ["tkp", "--year", "2025", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        m.assert_not_called()
        self.assertTrue((self.parsed / "kp_validity_2025.md").exists())
        self.assertEqual(self._load_questions(), QUESTIONS)  # 无待处理 → 未写 questions.json

    def test_apply_only_merges_checkpoint_without_api(self):
        self.parsed.mkdir(parents=True)
        (self.parsed / "kp_tag_results_2025.json").write_text(
            json.dumps(
                {
                    Q_OK["id"]: {"knowledge_tags": ["定积分"], "validity": "ok", "validity_note": ""},
                    Q_TRUNCATED["id"]: {"knowledge_tags": ["极限存在性"], "validity": "truncated", "validity_note": ""},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        with mock.patch.object(tkp, "call_modelscope") as m:
            argv = ["tkp", "--year", "2025", "--apply-only"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        m.assert_not_called()
        qs = {q["id"]: q for q in self._load_questions()}
        self.assertEqual(qs[Q_OK["id"]]["knowledge_tags"], ["定积分"])
        self.assertEqual(qs[Q_TRUNCATED["id"]]["knowledge_tags"], ["数列极限"])  # alias归一

    def test_max_batches_limits_api_calls(self):
        # batch-size 1 → 3 批；--max-batches 1 → 只调 1 次 API
        with mock.patch.object(tkp, "call_modelscope", return_value=json.dumps([MODEL_BATCH1[0]], ensure_ascii=False)) as m:
            argv = ["tkp", "--year", "2025", "--batch-size", "1", "--max-batches", "1", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        self.assertEqual(m.call_count, 1)
        qs = {q["id"]: q for q in self._load_questions()}
        self.assertIn("knowledge_tags", qs[Q_OK["id"]])
        self.assertNotIn("knowledge_tags", qs[Q_TRUNCATED["id"]])

    def test_overwrite_existing_protected_by_default(self):
        q_with_tags = dict(Q_OK, knowledge_tags=["定积分"])
        (self.data / "2025" / "questions.json").write_text(
            json.dumps([q_with_tags, Q_TRUNCATED, Q_PHANTOM], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        with mock.patch.object(tkp, "call_modelscope", return_value=json.dumps(MODEL_BATCH1, ensure_ascii=False)) as m:
            argv = ["tkp", "--year", "2025", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        qs = {q["id"]: q for q in self._load_questions()}
        self.assertEqual(qs[Q_OK["id"]]["knowledge_tags"], ["定积分"])  # 未被覆盖
        self.assertEqual(qs[Q_TRUNCATED["id"]]["knowledge_tags"], ["数列极限"])

    # ---------- quota / persistent-failure abort ----------

    def test_quota_error_aborts_immediately(self):
        with mock.patch.object(tkp, "call_modelscope", side_effect=tkp.QuotaExhaustedError("insufficient balance")) as m, \
             mock.patch.object(tkp.time, "sleep"):
            argv = ["tkp", "--year", "2025", "--batch-size", "1", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 2)  # 截断退出码
        self.assertEqual(m.call_count, 1)  # 额度错误不重试、不继续下一批
        # 未完成任何批：断点不应存在（或为空），questions.json 未写入
        results_file = self.parsed / "kp_tag_results_2025.json"
        self.assertFalse(results_file.exists() and json.loads(results_file.read_text(encoding="utf-8")))
        self.assertEqual(self._load_questions(), QUESTIONS)

    def test_consecutive_failures_truncate_run(self):
        with mock.patch.object(tkp, "call_modelscope", side_effect=RuntimeError("Error code: 429 - Too many requests")) as m, \
             mock.patch.object(tkp.time, "sleep"):
            argv = ["tkp", "--year", "2025", "--batch-size", "1", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 2)
        self.assertEqual(m.call_count, 2)  # 默认阈值 2：连续 2 批失败即截断

    def test_single_transient_failure_continues(self):
        responses = [
            RuntimeError("Error code: 429 - Too many requests"),          # 第 1 批（2 题）失败
            json.dumps([MODEL_BATCH1[2]], ensure_ascii=False),            # 第 2 批（1 题）成功
        ]
        with mock.patch.object(tkp, "call_modelscope", side_effect=responses) as m, \
             mock.patch.object(tkp.time, "sleep"):
            argv = ["tkp", "--year", "2025", "--batch-size", "2", "--sleep", "0"]
            with mock.patch.object(sys, "argv", argv):
                code = tkp.main()
        self.assertEqual(code, 0)
        self.assertEqual(m.call_count, 2)  # 单次瞬时失败后继续下一批
        checkpoint = json.loads((self.parsed / "kp_tag_results_2025.json").read_text(encoding="utf-8"))
        self.assertEqual(set(checkpoint), {Q_PHANTOM["id"]})  # 第 2 批结果已入断点


if __name__ == "__main__":
    unittest.main()
