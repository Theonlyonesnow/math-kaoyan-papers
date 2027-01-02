"""Offline tests for scripts/wrap_long_formulas.py.

All cases use small synthetic formulas or temporary directories; they never
modify the real wiki/ or data/ trees.
"""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "scripts"
for _sub in ("core", "pipeline", "content"):
    _p = str(SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)

import wrap_long_formulas as wf  # noqa: E402


def _make_temp_repo(root: Path, formula: str) -> Path:
    wiki_dir = root / "wiki" / "数学分析"
    wiki_dir.mkdir(parents=True)
    page = wiki_dir / "test.md"
    text = (
        "# 测试页\n\n"
        "## 高频例题与套路\n\n"
        "$$\n" + formula + "\n$$\n\n"
        "<!-- AUTO-QUESTIONS-START -->\n"
    )
    page.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
    (root / "data" / "2026" / "solutions").mkdir(parents=True)
    return page


class TransformRulesTests(unittest.TestCase):
    def test_qquad_splits_into_aligned_rows(self) -> None:
        body = (
            r"a_1+a_2+a_3+a_4=b_1+b_2+b_3+b_4 \qquad "
            r"c_1+c_2+c_3+c_4=d_1+d_2+d_3+d_4"
        )
        rows, strategy, reason = wf.transform_body(body)
        self.assertIsNotNone(rows, reason)
        self.assertEqual(strategy, "qquad")
        self.assertEqual(len(rows), 2)
        self.assertIn("&=", rows[0])
        self.assertIn("&=", rows[1])

    def test_quad_splits_into_aligned_rows(self) -> None:
        body = (
            r"a_1+a_2+a_3=a_4 \quad b_1+b_2+b_3=b_4 \quad "
            r"c_1+c_2+c_3=c_4"
        )
        rows, strategy, reason = wf.transform_body(body)
        self.assertIsNotNone(rows, reason)
        self.assertEqual(strategy, "quad")
        self.assertEqual(len(rows), 3)
        self.assertTrue(all("&=" in row for row in rows))

    def test_quad_attached_condition_is_not_split(self) -> None:
        body = (
            r"f(x)=x_1^2+x_2^2+x_3^2+x_4^2+x_5^2+x_6^2 \quad (x_i>0)"
        )
        rows, strategy, reason = wf.transform_body(body)
        self.assertIsNone(rows)
        self.assertEqual(strategy, "")
        self.assertIn("条件", reason)

    def test_relation_chain_splits_at_top_level_equals(self) -> None:
        body = r"a_1+a_2+a_3+a_4 = b_1+b_2+b_3+b_4 = c_1+c_2+c_3+c_4"
        rows, strategy, reason = wf.transform_body(body)
        self.assertIsNotNone(rows, reason)
        self.assertEqual(strategy, "relation")
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[0].endswith(r"&= b_1+b_2+b_3+b_4"))
        self.assertTrue(rows[1].startswith(r"&= c_1+c_2+c_3+c_4"))

    def test_logical_connectors_split_with_connector_on_next_row(self) -> None:
        body = (
            r"x_1+x_2+x_3>0 \Rightarrow y_1+y_2+y_3>0 "
            r"\iff z_1+z_2+z_3>0"
        )
        rows, strategy, reason = wf.transform_body(body)
        self.assertIsNotNone(rows, reason)
        self.assertEqual(strategy, "relation")
        self.assertEqual(len(rows), 2)
        self.assertIn(r"&\Rightarrow", rows[0])
        self.assertTrue(rows[1].startswith(r"&\iff"))

    def test_relations_inside_nested_parens_and_braces_not_split(self) -> None:
        parens = (
            r"f(a_1=a_2)+g(b_1=b_2)+h(c_1=c_2)+k(d_1=d_2)+m(e_1=e_2)"
        )
        rows, strategy, reason = wf.transform_body(parens)
        self.assertIsNone(rows)
        self.assertNotIn("折行", strategy)
        self.assertIn("无可安全折行", reason)

        braced = (
            r"\frac{a_1=a_2}{b_1=b_2}+\frac{c_1=c_2}{d_1=d_2}"
            r"+\frac{e_1=e_2}{f_1=f_2}"
        )
        rows, strategy, reason = wf.transform_body(braced)
        self.assertIsNone(rows)
        self.assertIn("无可安全折行", reason)

        left_right = (
            r"\left(a_1=a_2\right)+\left(b_1=b_2\right)"
            r"+\left(c_1=c_2\right)"
        )
        rows, strategy, reason = wf.transform_body(left_right)
        self.assertIsNone(rows)
        self.assertIn("无可安全折行", reason)

    def test_matrix_cases_and_aligned_environments_are_skipped(self) -> None:
        suffix = "+x_1+x_2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10}"
        samples = [
            r"\begin{pmatrix} a & b \\ c & d \end{pmatrix}" + suffix,
            r"\begin{cases} x, & x>0 \\ -x, & x\le 0 \end{cases}" + suffix,
            r"\begin{aligned} a &= b \\ c &= d \end{aligned}" + suffix,
        ]
        for body in samples:
            rows, strategy, reason = wf.transform_body(body)
            self.assertIsNone(rows, body[:40])
            self.assertEqual(strategy, "")
            self.assertIn("环境", reason)

    def test_multiline_and_unbalanced_formulas_are_skipped(self) -> None:
        multiline = r"a_1+a_2+a_3 = b_1+b_2+b_3 \\ c_1+c_2+c_3 = d_1+d_2+d_3"
        rows, strategy, reason = wf.transform_body(multiline)
        self.assertIsNone(rows)
        self.assertIn("换行", reason)

        unbalanced_brace = r"\frac{a_1=a_2}{b_1+b_2+b_3+b_4+b_5"
        rows, strategy, reason = wf.transform_body(unbalanced_brace)
        self.assertIsNone(rows)
        self.assertIn("unbalanced", reason)

        unbalanced_paren = r"f(a_1=a_2+b_1+b_2+b_3+b_4+b_5+b_6"
        rows, strategy, reason = wf.transform_body(unbalanced_paren)
        self.assertIsNone(rows)
        self.assertIn("unbalanced", reason)

        unbalanced_bracket = r"g[a_1=a_2+b_1+b_2+b_3+b_4+b_5+b_6"
        rows, strategy, reason = wf.transform_body(unbalanced_bracket)
        self.assertIsNone(rows)
        self.assertIn("unbalanced", reason)

    def test_already_wrapped_formula_is_not_rewrapped(self) -> None:
        body = r"a_1+a_2+a_3 = b_1+b_2+b_3 = c_1+c_2+c_3"
        rows, _, reason = wf.transform_body(body)
        self.assertIsNotNone(rows, reason)
        wrapped = wf.build_new_tex(rows)
        rows2, strategy2, reason2 = wf.transform_body(wrapped)
        self.assertIsNone(rows2)
        self.assertEqual(strategy2, "")
        self.assertIn("环境", reason2)


class ValidationAndWriteSafetyTests(unittest.TestCase):
    def test_katex_validation_failure_discards_rows(self) -> None:
        f = wf.FormulaEdit(
            kind="wiki",
            source="wiki/数学分析/test.md",
            start_line=5,
            end_line=5,
            body=r"a=b=c",
            rows=["a &= b", "&= c"],
            old_tex=r"a=b=c",
            new_tex=wf.build_new_tex(["a &= b", "&= c"]),
        )
        errors = wf.filter_invalid_formulas(
            [f],
            validator=lambda items: [
                {"id": "new:0", "error": "ParseError: test failure"}
            ],
        )
        self.assertEqual(len(errors), 1)
        self.assertIsNone(f.rows)
        self.assertEqual(f.new_tex, "")
        self.assertIn("KaTeX 校验失败", f.reason)

    def test_katex_failure_writes_no_wiki_or_solution_changes(self) -> None:
        # Undefined command passes transform_body's structural checks but
        # KaTeX throws under throwOnError: true, so --apply must not write.
        formula = (
            r"\notarealcommand{a_1+a_2+a_3} = b_1+b_2+b_3+b_4+b_5+b_6 "
            r"= c_1+c_2+c_3+c_4+c_5+c_6"
        )
        rows, _, reason = wf.transform_body(formula)
        self.assertIsNotNone(rows, reason)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = _make_temp_repo(root, formula)
            before = page.read_bytes()
            with mock.patch.object(wf, "ROOT", root), redirect_stdout(io.StringIO()):
                rc = wf.main(["--apply"])
            self.assertEqual(rc, 0)
            self.assertEqual(page.read_bytes(), before)
            self.assertEqual(list((root / "data" / "2026" / "solutions").glob("*")), [])
            self.assertFalse(list(root.rglob("*.tmp")))

    def test_dry_run_does_not_write_files(self) -> None:
        formula = (
            r"a_1+a_2+a_3+a_4 = b_1+b_2+b_3+b_4 = c_1+c_2+c_3+c_4"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = _make_temp_repo(root, formula)
            before = page.read_bytes()
            with mock.patch.object(wf, "ROOT", root), \
                 mock.patch.object(wf, "validate_katex_batch", return_value=[]), \
                 mock.patch.object(wf, "apply_wiki_edits", side_effect=AssertionError("must not write")), \
                 mock.patch.object(wf, "apply_solution_edits", side_effect=AssertionError("must not write")), \
                 redirect_stdout(io.StringIO()):
                rc = wf.main(["--dry-run"])
            self.assertEqual(rc, 0)
            self.assertEqual(page.read_bytes(), before)
            self.assertFalse((root / "_info_and_todo").exists())

    def test_failure_during_write_rolls_back_wiki(self) -> None:
        formula = (
            r"a_1+a_2+a_3+a_4 = b_1+b_2+b_3+b_4 = c_1+c_2+c_3+c_4"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = _make_temp_repo(root, formula)
            before = page.read_bytes()
            with mock.patch.object(wf, "ROOT", root), \
                 mock.patch.object(wf, "validate_katex_batch", return_value=[]), \
                 mock.patch.object(wf, "apply_solution_edits", side_effect=RuntimeError("boom")), \
                 redirect_stdout(io.StringIO()):
                with self.assertRaises(RuntimeError):
                    wf.main(["--apply"])
            self.assertEqual(page.read_bytes(), before)
            self.assertFalse(list(root.rglob("*.tmp")))


if __name__ == "__main__":
    unittest.main()
