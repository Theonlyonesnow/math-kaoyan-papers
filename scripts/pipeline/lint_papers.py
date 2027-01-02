"""Unified ZiiMath health check for papers/ and data/questions.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

ROOT = ds.ROOT
PAPERS_DIR = ROOT / "papers"
REPORT_PATH = ROOT / "_parsed" / "lint_report.md"

BAD_MACROS_RE = re.compile(
    r"\\(operatorname|rank|displaylimits|oiint|tr|diag|span|sgn|adj|Res|grad|rot|Vol|cov|Var|newcommand|def)(?![a-zA-Z])"
)
CTRL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
HTML_TAG_RE = re.compile(r"</?(?:sub|sup|b|i|u|br|font|span|div|p)\b[^>]*>", re.I)
MATRIX_RE = re.compile(
    r"\\begin\{(pmatrix|bmatrix|vmatrix|Vmatrix|Bmatrix|matrix)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)
MATH_FENCE_RE = re.compile(r"```math\s*\n(.*?)```", re.DOTALL)
DISPLAY_DOLLAR_RE = re.compile(r"\$\$(.*?)\$\$", re.DOTALL)
INLINE_DOLLAR_RE = re.compile(r"(?<!\\)\$(?!\$)([^$\n]+?)(?<!\\)\$(?!\$)")
LEFT_RE = re.compile(r"\\left(?![a-zA-Z])")
RIGHT_RE = re.compile(r"\\right(?![a-zA-Z])")
RAW_DOLLAR_RE = re.compile(r"(?<!\\)\$")
H2_NUM_RE = re.compile(r"^##\s*\d+[\.、]")
INLINE_BIG_Q_RE = re.compile(r"。\s*[一二三四五六七八九十]+[\.、]")
OLD_LATEX_DELIM_RE = re.compile(r"\\\(|\\\)|\\\[|\\\]")
MIXED_SUBQ_DD_RE = re.compile(r"[（(]\d+[）)]\s*\$\$")
MISSING_TO_RE = re.compile(r"[xn]\s{2,}\\infty")
OTHER_PAPER_HEADER_RE = re.compile(r"20\d{2}\s*年.{0,12}(?:数学分析|高等代数)")
SUSPICIOUS_OCR_RE = re.compile(
    r":=\s*:|\\(?:bar|overline)\s*\{\s*\{?\s*\\Gamma\s*\}?\s*\}|\\notin\s*\\setminus|忘\s*\$|等于\s*。|=\s*。|共有\s*类|维数为\s*。|\$\s+o\s*$|(?<=[\u4e00-\u9fff])\s+o\s*$"
)
RECALL_NOTE_RE = re.compile(
    r"忘|记不清|记不太清|不太记得|不记得|没记住|记不得|具体数据|数据不全|具体.{0,4}(?:忘了|不知|不详|记不清)"
    r"|巨麻烦|巨复杂|挺难|回忆不全|题目缺失|暂缺|待补|缺失|残缺|未回忆|不详|暂无"
    r"|大概是|好像是|似乎是|不确定|不太确定|只记得|类似.{0,8}题|考了一?道|一个.{0,10}(?:证明|计算|不等式|极限|积分)"
    r"|（?\s*略\s*）?$|^\s*\d+[\.、]\s*(?:（\d+分）|\(\d+分\))?\s*$"
)
PURE_SECTION_HEADER_RE = re.compile(
    r"^(?:#{1,6}\s*)?[一二三四五六七八九十]+[、.．]\s*(?:填空题?|选择题?|判断题?|计算题?|证明题?|解答题?|综合题?|论述题?|简答题?|概念题?|应用题?|问答题?)(?:[（(][^）)]*[）)])?\s*$"
)
STUB_MISSING_RE = re.compile(
    r"^(?:\d+[\.、]\s*)?(?:[（(]\s*\d+\s*分\s*[）)]\s*)?(?:\*\*)?\[题目缺失\](?:\*\*)?(?:\s*[（(]暂无回忆.*?[）)])?\s*$"
)
# P3：AI 修订/生成说明 blockquote 行不参与 incomplete_recall 误报（其行文常含"缺失/不足"等字样）。
AI_NOTE_LINE_RE = re.compile(r"^>\s*\*\*\[AI (?:修订|生成)说明\]\*\*")


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def snippet(line: str, limit: int = 80) -> str:
    s = line.strip().replace("|", "\\|")
    return s if len(s) <= limit else s[:limit] + "…"


def check_math_block(rel: str, block: str, start_line: int, add_issue) -> None:
    if len(LEFT_RE.findall(block)) != len(RIGHT_RE.findall(block)):
        add_issue("error", "left_right_unbalanced", rel, start_line, "块公式 \\left / \\right 不配对")

    for m in BAD_MACROS_RE.finditer(block):
        add_issue(
            "warn",
            "bad_macro",
            rel,
            start_line + block.count("\n", 0, m.start()),
            f"禁用/未定义宏: \\{m.group(1)}",
        )

    if MISSING_TO_RE.search(block):
        add_issue("warn", "missing_to", rel, start_line, "疑似丢 \\to（如 n   \\infty）")

    for m in MATRIX_RE.finditer(block):
        body = m.group(2)
        if "\\begin{" in body:
            continue
        rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
        if len(rows) >= 2:
            counts = [len(re.findall(r"(?<!\\)&", r)) + 1 for r in rows]
            if len(set(counts)) > 1:
                ln = start_line + block.count("\n", 0, m.start())
                add_issue(
                    "error",
                    "matrix_col_mismatch",
                    rel,
                    ln,
                    f"{m.group(1)} 各行列数不一致: {counts}",
                )


def scan_file(path: Path, add_issue) -> None:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()

    if not raw.startswith("---\n"):
        add_issue("warn", "missing_frontmatter", rel, 1, "缺少 YAML Frontmatter")

    h1_line_idx = next((idx for idx, ln in enumerate(lines, 1) if re.match(r"^#\s+\S+", ln)), None)
    if h1_line_idx is None:
        add_issue("error", "missing_h1", rel, 1, "缺少 # 一级标题")

    if CTRL_CHAR_RE.search(raw):
        for i, ln in enumerate(lines, 1):
            if CTRL_CHAR_RE.search(ln):
                add_issue("error", "control_char", rel, i, f"存在不可见控制字符: {snippet(ln)}")

    if "\ufffd" in raw:
        for i, ln in enumerate(lines, 1):
            if "\ufffd" in ln:
                add_issue("error", "replacement_char", rel, i, f"存在乱码替换符: {snippet(ln)}")

    if raw.count("```math") > raw.count("```") // 2:
        add_issue("error", "unclosed_math_fence", rel, 1, "疑似存在未闭合的 ```math 代码块")

    # 1. Check ```math fences
    def _mask_fence(m: re.Match) -> str:
        check_math_block(rel, m.group(1), line_of(raw, m.start()), add_issue)
        return "\n" * m.group(0).count("\n")

    no_fence = MATH_FENCE_RE.sub(_mask_fence, raw)

    # 2. Check $$ blocks
    def _mask_display(m: re.Match) -> str:
        ln = line_of(no_fence, m.start())
        ls = no_fence.rfind("\n", 0, m.start()) + 1
        le = no_fence.find("\n", m.end())
        if le == -1:
            le = len(no_fence)
        before = no_fence[ls:m.start()].strip()
        after = no_fence[m.end():le].strip()
        if MIXED_SUBQ_DD_RE.search(no_fence[ls:m.start() + 2]):
            add_issue("warn", "mixed_subq_display_dollar", rel, ln, "存在 (1) $$...$$ 混排")
        elif (before and re.search(r"[\u4e00-\u9fff]", before)) or (
            after and re.search(r"[\u4e00-\u9fff]", after)
        ):
            add_issue("warn", "inline_display_dollar", rel, ln, "存在 $$ 与中文正文混在同一行")
        check_math_block(rel, m.group(1), ln, add_issue)
        return "\n" * m.group(0).count("\n")

    no_display = DISPLAY_DOLLAR_RE.sub(_mask_display, no_fence)

    # Line-by-line scan (skip frontmatter)
    in_fm = False
    for i, ln in enumerate(no_display.splitlines(), 1):
        if i == 1 and ln.strip() == "---":
            in_fm = True
            continue
        if in_fm:
            if ln.strip() == "---":
                in_fm = False
            continue

        if "$$" in ln:
            add_issue("error", "unclosed_display_dollar", rel, i, f"存在孤立 $$: {snippet(ln)}")
            continue

        if OLD_LATEX_DELIM_RE.search(ln):
            add_issue("warn", "old_latex_delimiter", rel, i, f"残留 \\(...\\) 或 \\[...\\]: {snippet(ln)}")

        if HTML_TAG_RE.search(ln):
            add_issue("warn", "html_tag", rel, i, f"残留 HTML 标签: {snippet(ln)}")

        if H2_NUM_RE.match(ln):
            add_issue("warn", "h2_numbered_question", rel, i, f"普通题号疑似误标为 ## 标题: {snippet(ln)}")

        if INLINE_BIG_Q_RE.search(ln):
            add_issue("warn", "sticky_chinese_heading", rel, i, f"中文大题号疑似未换行: {snippet(ln)}")

        if MISSING_TO_RE.search(ln):
            add_issue("warn", "missing_to", rel, i, f"疑似丢 \\to: {snippet(ln)}")

        if h1_line_idx is not None and i > h1_line_idx and OTHER_PAPER_HEADER_RE.search(ln):
            # Ignore generic note lines
            if not ln.lstrip().startswith(">"):
                add_issue("warn", "cross_paper_leak", rel, i, f"正文疑似串台（含其他试卷年份科目）: {snippet(ln)}")

        if SUSPICIOUS_OCR_RE.search(ln):
            add_issue("warn", "suspicious_ocr", rel, i, f"疑似 OCR 错字/乱码公式: {snippet(ln)}")

        if RECALL_NOTE_RE.search(ln) and not AI_NOTE_LINE_RE.match(ln):
            add_issue("info", "incomplete_recall", rel, i, f"回忆不全提示（后续 AI 解答需跳过）: {snippet(ln)}")

        dollars = RAW_DOLLAR_RE.findall(ln)
        if len(dollars) % 2 == 1:
            add_issue("error", "odd_dollar", rel, i, f"奇数个 $: {snippet(ln)}")
            continue

        for m in INLINE_DOLLAR_RE.finditer(ln):
            expr = m.group(1)
            if expr != expr.strip():
                add_issue("error", "inline_dollar_space", rel, i, f"行内 $ 内侧有多余空格: ${expr}$")
            if "\\\\" in expr:
                add_issue("warn", "multiline_in_inline", rel, i, f"行内 $ 中含换行 \\\\: {snippet(ln)}")
            if len(LEFT_RE.findall(expr)) != len(RIGHT_RE.findall(expr)):
                add_issue("error", "left_right_unbalanced", rel, i, f"行内 \\left/\\right 不配对: ${expr}$")
            for bm in BAD_MACROS_RE.finditer(expr):
                add_issue("warn", "bad_macro", rel, i, f"行内禁用/未定义宏 \\{bm.group(1)}: {snippet(ln)}")


def _load_archive_ids(archive_dir: Path) -> dict[int, set[str]]:
    """Return {year: set(QID)} from data/archive/<year>_raw_issues.json (cached once)."""
    result: dict[int, set[str]] = {}
    if not archive_dir.is_dir():
        return result
    for path in archive_dir.glob("*_raw_issues.json"):
        try:
            year = int(path.stem.split("_", 1)[0])
            payload = json.loads(path.read_text(encoding="utf-8"))
            result[year] = {str(it.get("id")) for it in payload.get("items") or []}
        except (ValueError, json.JSONDecodeError):
            continue
    return result


def scan_questions_json(add_issue) -> int:
    years = ds.list_data_years()
    if not years:
        add_issue("warn", "missing_questions_shards", "data/manifest.json", 0, "未找到 data/<year>/questions.json 分片")
        return 0

    total = 0
    seen_ids: set[str] = set()
    archive_ids = _load_archive_ids(ds.ROOT / "data" / "archive")
    for year in years:
        rel = f"data/{year}/questions.json"
        qs = ds.load_year_questions(year)
        packs = ds.load_year_solutions(year)
        sol_flat: dict[str, dict] = {}
        solution_shards_by_qid: dict[str, str] = {}
        for pm in packs.values():
            for qid, entry in pm.items():
                if qid in solution_shards_by_qid:
                    add_issue(
                        "error",
                        "sol_duplicate_shard_id",
                        f"data/{year}/solutions/",
                        0,
                        f"解答 ID {qid} 同时出现在 {solution_shards_by_qid[qid]}.json 和另一分包",
                    )
                    continue
                sol_flat[qid] = entry
                solution_shards_by_qid[qid] = next(
                    name for name, shard in packs.items() if qid in shard
                )

        year_qids = {str(q.get("id", "")) for q in qs}

        for idx, q in enumerate(qs, 1):
            total += 1
            qid = q.get("id", f"#{idx}")
            if qid in seen_ids:
                add_issue("error", "q_duplicate_id", rel, idx, f"重复题目 ID: {qid}")
            seen_ids.add(qid)

            stem = str(q.get("stem", "")).strip()
            topics = q.get("topics") or []

            if stem.startswith("> 注：") or re.search(r"(?m)^>\s*注[：:]", stem):
                add_issue("error", "q_contains_note", rel, idx, f"{qid} 混入 `> 注：` 行")

            if PURE_SECTION_HEADER_RE.match(stem):
                add_issue("error", "q_pure_section_header", rel, idx, f"{qid} 是纯章节标题: {snippet(stem)}")

            if STUB_MISSING_RE.match(stem):
                add_issue("warn", "q_missing_stub", rel, idx, f"{qid} 是纯 [题目缺失] 占坑题")

            if "待分类" in topics:
                add_issue("warn", "q_unclassified", rel, idx, f"{qid} 残留 `待分类` 标签")

            if "其他" in topics:
                add_issue("warn", "q_other_topic", rel, idx, f"{qid} 残留 `其他` 标签")

            # Ensure no long solution body leaked into questions.json shard
            if "ai_solution" in q:
                add_issue("error", "q_unsharded_solution", rel, idx, f"{qid} 残留未分片的 ai_solution 字段")

            # P3 origin_status provenance validation (fields optional during transition)
            origin_status = q.get("origin_status")
            if origin_status is not None and origin_status not in ds.ORIGIN_STATUS_VALUES:
                add_issue(
                    "error",
                    "q_invalid_origin_status",
                    rel,
                    idx,
                    f"{qid} origin_status={origin_status!r} 不在 {list(ds.ORIGIN_STATUS_VALUES)}",
                )
            if "origin_verified" in q and not isinstance(q["origin_verified"], bool):
                add_issue("error", "q_invalid_origin_verified", rel, idx, f"{qid} origin_verified 必须为布尔值")
            if "origin_note" in q and not isinstance(q["origin_note"], str):
                add_issue("error", "q_invalid_origin_note", rel, idx, f"{qid} origin_note 必须为字符串")
            archive_ref = q.get("archive_ref")
            if archive_ref is not None:
                if not isinstance(archive_ref, str) or not re.match(
                    r"^archive/\d{4}_raw_issues\.json#.+$", archive_ref
                ):
                    add_issue(
                        "error",
                        "q_invalid_archive_ref",
                        rel,
                        idx,
                        f"{qid} archive_ref={archive_ref!r} 格式应为 archive/<year>_raw_issues.json#<QID>",
                    )
                elif not ds.archive_page_href(archive_ref):
                    add_issue("warn", "q_unlinked_archive_ref", rel, idx, f"{qid} archive_ref 无法生成归档页链接")
                else:
                    # P3 防呆：archive_ref 必须指向 data/archive/ 中真实存在的条目。
                    ref_year = int(re.match(r"^archive/(\d{4})_", archive_ref).group(1))
                    ref_qid = archive_ref.split("#", 1)[1]
                    if ref_year not in archive_ids:
                        add_issue(
                            "error",
                            "q_archive_ref_missing",
                            rel,
                            idx,
                            f"{qid} archive_ref 指向的 data/archive/{ref_year}_raw_issues.json 不存在",
                        )
                    elif ref_qid not in archive_ids[ref_year]:
                        add_issue(
                            "error",
                            "q_archive_ref_missing",
                            rel,
                            idx,
                            f"{qid} archive_ref 指向的条目 {ref_qid} 不在 {ref_year} 年归档中",
                        )

            # P3 交叉校验：修订/生成题必须挂 archive_ref；显式 recall（误标恢复）不挂。
            if origin_status in ("ai_revised", "ai_generated") and archive_ref is None:
                add_issue(
                    "error",
                    "q_origin_missing_archive_ref",
                    rel,
                    idx,
                    f"{qid} origin_status={origin_status} 但未挂 archive_ref",
                )
            if origin_status == "recall" and archive_ref is not None:
                add_issue(
                    "error",
                    "q_recall_with_archive_ref",
                    rel,
                    idx,
                    f"{qid} origin_status=recall（误标恢复）不应挂 archive_ref",
                )

            actual_shard = solution_shards_by_qid.get(str(qid))
            declared_shard = q.get("solution_shard")
            if actual_shard and declared_shard != actual_shard:
                add_issue(
                    "error",
                    "q_solution_shard_mismatch",
                    rel,
                    idx,
                    f"{qid} 声明 shard={declared_shard!r}，实际位于 {actual_shard}.json",
                )
            if q.get("has_solution") and not actual_shard:
                add_issue("error", "q_solution_missing_shard", rel, idx, f"{qid} 标记有解答但未找到解答条目")
            if declared_shard and declared_shard not in packs:
                add_issue("error", "q_solution_shard_missing", rel, idx, f"{qid} 引用不存在的 shard {declared_shard}")

        # Validate solution pack entries have required structure
        for pack_name, pack_map in packs.items():
            srel = f"data/{year}/solutions/{pack_name}.json"
            for qid, entry in pack_map.items():
                if str(qid) not in year_qids:
                    add_issue("warn", "sol_orphan_id", srel, 0, f"解答条目 {qid} 未匹配到对应题目")
                if not isinstance(entry, dict):
                    add_issue("error", "sol_invalid_entry", srel, 0, f"{qid} 解答条目不是对象")
                    continue
                if "human_solutions" not in entry or "ai_solutions" not in entry:
                    add_issue("warn", "sol_missing_lists", srel, 0, f"{qid} 缺少 human_solutions 或 ai_solutions 字段")

        if ds.MANIFEST_PATH.exists():
            manifest = json.loads(ds.MANIFEST_PATH.read_text(encoding="utf-8"))
            summary = next(
                (item for item in manifest.get("years", []) if item.get("year") == year),
                None,
            )
            if summary is None:
                add_issue("error", "manifest_year_missing", "data/manifest.json", 0, f"manifest 缺少 {year} 年索引")
            else:
                descriptors = summary.get("solution_shards")
                if not isinstance(descriptors, list):
                    add_issue("error", "manifest_shards_missing", "data/manifest.json", 0, f"manifest 缺少 {year} 年 solution_shards")
                    descriptors = []
                described_ids = [str(item.get("id", "")) for item in descriptors]
                if len(described_ids) != len(set(described_ids)):
                    add_issue("error", "manifest_shard_duplicate", "data/manifest.json", 0, f"{year} 年 manifest 有重复 shard ID")
                if set(described_ids) != set(packs):
                    add_issue("error", "manifest_shard_files_mismatch", "data/manifest.json", 0, f"{year} 年 manifest shard 清单与实际分包不一致")
                sol_dir = ds.DATA_DIR / str(year) / "solutions"
                for descriptor in descriptors:
                    shard_id = str(descriptor.get("id", ""))
                    if shard_id not in packs:
                        continue
                    shard_path = sol_dir / f"{shard_id}.json"
                    if descriptor.get("path") != f"solutions/{shard_id}.json":
                        add_issue("error", "manifest_shard_path", "data/manifest.json", 0, f"{shard_id} 的 manifest path 不匹配")
                    if descriptor.get("count") != len(packs[shard_id]):
                        add_issue("error", "manifest_shard_count", "data/manifest.json", 0, f"{shard_id} 的 manifest count 不匹配")
                    if descriptor.get("bytes") != shard_path.stat().st_size:
                        add_issue("error", "manifest_shard_bytes", "data/manifest.json", 0, f"{shard_id} 的 manifest bytes 不匹配")
                    actual_schools = sorted(
                        {
                            str(q.get("school_code") or q.get("school"))
                            for q in qs
                            if str(q.get("id", "")) in packs[shard_id]
                            and (q.get("school_code") or q.get("school"))
                        }
                    )
                    if descriptor.get("schools") != actual_schools:
                        add_issue("error", "manifest_shard_schools", "data/manifest.json", 0, f"{shard_id} 的 schools 列表不匹配")
                expected_packs = sorted({str(item.get("pack")) for item in descriptors})
                if sorted(summary.get("packs", [])) != expected_packs:
                    add_issue("error", "manifest_pack_summary", "data/manifest.json", 0, f"{year} 年逻辑 packs 汇总不匹配")

    if not ds.MANIFEST_PATH.exists():
        add_issue("warn", "missing_manifest", "data/manifest.json", 0, "缺少 data/manifest.json")

    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="ZiiMath 统一体检入口（检查 papers/ 与可选 data/questions.json）")
    parser.add_argument("--check-questions", action="store_true", help="同时检查 data/questions.json")
    args = parser.parse_args()

    counts: Counter[str] = Counter()
    by_level: Counter[str] = Counter()
    by_file: dict[str, list[tuple[str, str, int, str]]] = defaultdict(list)

    def add_issue(level: str, code: str, rel: str, line: int, msg: str) -> None:
        counts[code] += 1
        by_level[level] += 1
        by_file[rel].append((level, code, line, msg))

    files = sorted(p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md")
    for f in files:
        scan_file(f, add_issue)

    q_count = 0
    if args.check_questions:
        q_count = scan_questions_json(add_issue)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    out: list[str] = [
        "# ZiiMath 题库自动体检报告",
        "",
        f"- 扫描试卷数：**{len(files)}**",
    ]
    if args.check_questions:
        out.append(f"- 扫描单题数：**{q_count}**")
    out.extend([
        f"- 严重问题（error）：**{by_level['error']}**",
        f"- 警告/疑似 OCR（warn）：**{by_level['warn']}**",
        f"- 回忆不全提示（info）：**{by_level['info']}**",
        "",
        "## 按问题类型汇总",
        "",
        "| 类型 | 数量 |",
        "| :--- | ---: |",
    ])
    for code, cnt in counts.most_common():
        out.append(f"| `{code}` | {cnt} |")

    out.extend(["", "## 明细（按文件分组，先修 error 再修 warn）", ""])
    severity_order = {"error": 0, "warn": 1, "info": 2}
    for rel in sorted(
        by_file,
        key=lambda r: (min(severity_order[x[0]] for x in by_file[r]), -len(by_file[r]), r),
    ):
        items = sorted(by_file[rel], key=lambda x: (severity_order[x[0]], x[2]))
        out.append(f"### `{rel}`（{len(items)} 处）")
        out.append("")
        out.append("| 级别 | 行号 | 类型 | 说明 |")
        out.append("| :---: | :---: | :--- | :--- |")
        for level, code, ln, msg in items:
            out.append(f"| {level} | {ln} | `{code}` | {msg} |")
        out.append("")

    REPORT_PATH.write_text("\n".join(out), encoding="utf-8")

    print(f"扫描完成：{len(files)} 份试卷" + (f" + {q_count} 道单题" if args.check_questions else ""))
    print(f"汇总：error={by_level['error']}, warn={by_level['warn']}, info={by_level['info']}")
    for code, cnt in counts.most_common():
        print(f"  - {code}: {cnt}")
    print(f"详细报告已保存到：{REPORT_PATH}")


if __name__ == "__main__":
    main()
