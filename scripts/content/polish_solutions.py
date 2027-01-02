#!/usr/bin/env python3
"""Conservatively normalize AI solution headings and short display formulas.

Defaults to a read-only dry run. Pass --write only after reviewing the samples.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
MAX_INLINE_MATH_CHARS = 45
MAX_SAMPLES = 5

MULTI_METHOD_HEADING_RE = re.compile(
    r"(?im)^[ \t]*#{1,6}[ \t]*(?:"
    r"解法\s*(?:二|三|四|五|六|七|八|九|十|[2-9]\d*)"
    r"|方法\s*(?:二|三|四|五|六|七|八|九|十|[2-9]\d*)"
    r"|第\s*(?:二|三|四|五|六|七|八|九|十|[2-9]\d*)\s*种(?:解法|方法)"
    r")[^\r\n]*$"
)
SINGLE_METHOD_HEADING_RE = re.compile(
    r"(?m)^(?P<prefix>[ \t]*#{1,6}[ \t]*)解法[ \t]*一"
    r"(?P<suffix>[ \t]*(?:[（(][^）)\n]*[）)]|[:：—-][^\n]*))?"
    r"[ \t]*$"
)

SHORT_LEAD_RE = re.compile(
    r"^[ \t]*.{0,56}(?:因此|故|所以|从而|于是|即|可得|得到|解得|可知|"
    r"结论是|结果为|故有|所以有|从而有|有|为|等于|如下)[，,:：]?[ \t]*$"
)
SHORT_DISPLAY_BLOCK_RE = re.compile(
    r"(?m)^(?P<lead>[ \t]*[^\r\n]{1,64})\r?\n"
    r"(?:[ \t]*\r?\n)?[ \t]*\$\$[ \t]*(?P<math>[^$\r\n]{1,110}?)"
    r"(?P<inside_punct>[,.]?)[ \t]*\$\$(?P<outside_punct>[,.]?)[ \t]*$"
)
UNSAFE_MATH_RE = re.compile(
    r"[，。；：;!！?？]"
    r"|\\(?:begin|end|tag|label|text|intertext|cases|array|matrix|pmatrix|"
    r"bmatrix|vmatrix|Vmatrix|aligned|align|gathered|split|substack)\b"
    r"|(?:\.{3,}|…|\\(?:cdots|ldots|dots)\b)"
    r"|\\left\s*\\?\{"
)


def is_short_inline_math(math: str, max_chars: int = MAX_INLINE_MATH_CHARS) -> bool:
    """Accept a short one-line expression with only nested parameter commas."""
    expression = math.strip()
    if not expression or len(expression) > max_chars:
        return False
    if "\n" in expression or "\r" in expression or UNSAFE_MATH_RE.search(expression):
        return False
    if re.search(r"(?<!\d)\.(?!\d)", expression):
        return False
    if not commas_are_nested(expression):
        return False
    return True


def commas_are_nested(expression: str) -> bool:
    """Reject comma-separated top-level clauses while allowing f(x,y), etc."""
    closers = {"(": ")", "[": "]", "{": "}"}
    stack: list[str] = []
    for char in expression:
        if char in closers:
            stack.append(closers[char])
        elif char in ")]}" and stack:
            if stack[-1] != char:
                return False
            stack.pop()
        elif char in ")]}" or (char == "," and not stack):
            return False
    return not stack


def inside_fenced_block(text: str, offset: int) -> bool:
    """Do not rewrite text inside Markdown code fences."""
    fence_count = sum(
        1
        for line in text[:offset].splitlines()
        if re.match(r"^[ \t]*(?:```|~~~)", line)
    )
    return fence_count % 2 == 1


def normalize_solution(content: str) -> tuple[str, dict[str, int]]:
    """Return normalized content and the number of each transformation."""
    counts = {"titles": 0, "annotated_titles": 0, "formulas": 0}
    result = content

    if not MULTI_METHOD_HEADING_RE.search(result):
        def normalize_heading(match: re.Match[str]) -> str:
            counts["titles"] += 1
            suffix = match.group("suffix") or ""
            if not suffix.strip() or suffix.strip() in {"（常规方法）", "(常规方法)"}:
                return "#### 参考解答"
            counts["annotated_titles"] += 1
            return f"{match.group('prefix')}参考解答{suffix}"

        result = SINGLE_METHOD_HEADING_RE.sub(normalize_heading, result)

    def inline_short_formula(match: re.Match[str]) -> str:
        math = match.group("math").strip()
        lead = match.group("lead").rstrip()
        inside_punct = match.group("inside_punct")
        outside_punct = match.group("outside_punct")
        if inside_punct and outside_punct:
            return match.group(0)
        punctuation = inside_punct or outside_punct
        if (
            inside_fenced_block(result, match.start())
            or not SHORT_LEAD_RE.fullmatch(lead)
            or not is_short_inline_math(math)
        ):
            return match.group(0)
        counts["formulas"] += 1
        return f"{lead} ${math}${punctuation}"

    result = SHORT_DISPLAY_BLOCK_RE.sub(inline_short_formula, result)
    return result, counts


def show_diff(pack_name: str, qid: str, solution_index: int, before: str, after: str) -> None:
    label = f"{pack_name} / {qid} / ai_solutions[{solution_index}]"
    print(f"\n--- {label} ---")
    diff = list(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            fromfile="before",
            tofile="after",
            lineterm="",
            n=1,
        )
    )
    for line in diff[:18]:
        print(line)
    if len(diff) > 18:
        print("... (diff sample truncated)")


def polish_pack(
    path: Path, dry_run: bool, sample_budget: int
) -> tuple[dict[str, int], list[tuple[bool, bool, str, int, str, str]]]:
    try:
        raw = path.read_text(encoding="utf-8")
        data: Any = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"无法读取 {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise RuntimeError(f"{path} 顶层应为题目 ID 到条目的 JSON 对象")

    stats = {
        "questions": 0,
        "ai_solutions": 0,
        "changed_solutions": 0,
        "title_headings": 0,
        "annotated_titles": 0,
        "inlined_formulas": 0,
    }
    changed_qids: set[str] = set()
    sample_candidates: list[tuple[bool, bool, str, int, str, str]] = []
    annotated_samples = 0
    formula_samples = 0
    generic_samples = 0

    for qid, entry in data.items():
        if not isinstance(entry, dict):
            continue
        solutions = entry.get("ai_solutions")
        if not isinstance(solutions, list):
            continue

        for index, solution in enumerate(solutions):
            if not isinstance(solution, dict) or not isinstance(solution.get("content"), str):
                continue
            stats["ai_solutions"] += 1
            before = solution["content"]
            after, counts = normalize_solution(before)
            if after == before:
                continue
            if normalize_solution(after)[0] != after:
                raise RuntimeError(f"{path.stem}/{qid} 的规范化结果不是幂等的")

            solution["content"] = after
            changed_qids.add(str(qid))
            stats["changed_solutions"] += 1
            stats["title_headings"] += counts["titles"]
            stats["annotated_titles"] += counts["annotated_titles"]
            stats["inlined_formulas"] += counts["formulas"]
            if sample_budget and (
                (counts["annotated_titles"] and annotated_samples < sample_budget)
                or (counts["formulas"] and formula_samples < sample_budget)
                or (
                    not counts["annotated_titles"]
                    and not counts["formulas"]
                    and generic_samples < sample_budget
                )
            ):
                sample_candidates.append(
                    (
                        counts["annotated_titles"] > 0,
                        counts["formulas"] > 0,
                        str(qid),
                        index,
                        before,
                        after,
                    )
                )
                annotated_samples += bool(counts["annotated_titles"])
                formula_samples += bool(counts["formulas"])
                generic_samples += not counts["annotated_titles"] and not counts["formulas"]

    stats["questions"] = len(changed_qids)

    if not dry_run and stats["changed_solutions"]:
        serialized = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        path.write_text(serialized, encoding="utf-8", newline="\n")

    return stats, sample_candidates


def main() -> int:
    parser = argparse.ArgumentParser(
        description="保守规范化 AI 解答标题和过短的独立展示公式"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="只统计并打印 diff 样本（默认）",
    )
    mode.add_argument(
        "--write",
        action="store_true",
        help="将规范化结果写回原分包；请先检查 dry-run 输出",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=None,
        help="指定年份（如 2026）；不传且未指定 --solution-dir 时扫描全部 data/*/solutions/",
    )
    parser.add_argument(
        "--solution-dir",
        type=Path,
        default=None,
        help="显式指定解答分包目录（优先级高于 --year）",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=MAX_SAMPLES,
        help=f"最多展示多少组 diff 样本（默认 {MAX_SAMPLES}）",
    )
    args = parser.parse_args()
    dry_run = not args.write
    if args.samples < 0:
        parser.error("--samples 不能小于 0")

    total = {
        "questions": 0,
        "ai_solutions": 0,
        "changed_solutions": 0,
        "title_headings": 0,
        "annotated_titles": 0,
        "inlined_formulas": 0,
        "files": 0,
    }
    all_samples: list[tuple[bool, bool, str, int, str, str, str]] = []

    if args.solution_dir is not None:
        solution_paths = sorted(args.solution_dir.glob("*.json"))
    elif args.year is not None:
        solution_paths = sorted((DATA_DIR / str(args.year) / "solutions").glob("*.json"))
    else:
        solution_paths = sorted(DATA_DIR.glob("*/solutions/*.json"))
    for path in solution_paths:
        pack_name = path.stem
        stats, samples = polish_pack(path, dry_run=dry_run, sample_budget=args.samples)
        all_samples.extend(
            (annotated, formula, pack_name, qid, index, before, after)
            for annotated, formula, qid, index, before, after in samples
        )
        for key, value in stats.items():
            total[key] += value
        if stats["changed_solutions"]:
            total["files"] += 1
        print(
            f"[{pack_name}] AI 解答 {stats['ai_solutions']} 条；"
            f"将修改 {stats['changed_solutions']} 条，标题 {stats['title_headings']} 处，"
            f"其中保留说明副标题 {stats['annotated_titles']} 处，"
            f"短公式 {stats['inlined_formulas']} 处"
        )

    # Prioritize all annotated method headings, then formula examples, then generic titles.
    all_samples.sort(key=lambda sample: (not sample[0], not sample[1]))
    seen_samples: set[tuple[str, str, int]] = set()
    shown = 0
    for _, _, pack_name, qid, index, before, after in all_samples:
        sample_key = (pack_name, qid, index)
        if sample_key in seen_samples:
            continue
        seen_samples.add(sample_key)
        show_diff(pack_name, qid, index, before, after)
        shown += 1
        if shown >= args.samples:
            break

    verb = "已写入" if args.write else "预计修改"
    print(
        f"\n{'写入完成' if args.write else 'dry-run 汇总'}：题目 {total['questions']} 条，"
        f"AI 解答 {total['changed_solutions']} 条，文件 {total['files']} 个；"
        f"标题 {total['title_headings']} 处（保留说明副标题 {total['annotated_titles']} 处），"
        f"短公式 {total['inlined_formulas']} 处（{verb}）。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
