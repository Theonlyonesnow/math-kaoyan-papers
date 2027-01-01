#!/usr/bin/env python3
"""B-2: wrap overlong single-line display formulas into aligned rows.

Safety rules:
- only own-line `$$...$$` blocks whose math body is one line and > 85 chars
- skip code fences and anything inside a matrix / cases / aligned environment
- split only at top-level `\\qquad`, `\\quad` (when not a trailing condition), or
  top-level relation chains (`=`, `\\le`, `\\ge`, `\\Rightarrow`, `\\iff`, ...)
- require balanced braces / delimiters and no split across `\\left...\\right`
- validate both original and rewritten math with KaTeX 0.19.4
  `renderToString(..., {displayMode: true, throwOnError: true})`
- wiki files keep CRLF; AUTO-QUESTIONS block is never edited
- solutions JSON keeps indent=2 / UTF-8 and rebuilds manifest after writes

Usage:
  python scripts/wrap_long_formulas.py --dry-run
  python scripts/wrap_long_formulas.py --apply
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = "<!-- AUTO-QUESTIONS-START -->"
SAFE_ENV_RE = re.compile(
    r"\\begin\{(?:aligned|align\*?|cases|pmatrix|bmatrix|vmatrix|array|gathered|split|multline)\}"
)
ANY_ENV_RE = re.compile(r"\\begin\{|\\end\{")
CMD_RE = re.compile(r"\\([A-Za-z]+)")
REL_CMDS = {
    "le", "leq", "ge", "geq", "Rightarrow", "Longrightarrow",
    "iff", "Leftrightarrow", "Longleftrightarrow", "Leftarrow", "Longleftarrow",
}
LOGICAL_REL = {
    r"\Rightarrow", r"\Longrightarrow", r"\Leftarrow", r"\Longleftarrow",
    r"\iff", r"\Leftrightarrow", r"\Longleftrightarrow",
}
ARITH_REL = {r"=", r"\le", r"\leq", r"\ge", r"\geq"}
QUAD_CMDS = {"quad", "qquad"}
OPEN_DELIMS = {"left", "bigl", "Bigl", "biggl", "Biggl"}
CLOSE_DELIMS = {"right", "bigr", "Bigr", "biggr", "Biggr"}
CONNECTOR_TEXT = re.compile(r"^\\text\{(?:或|且|与|和|及)\}$")
CONNECTOR_REL = re.compile(
    r"^\\(?:iff|Leftrightarrow|Longleftrightarrow|Rightarrow|Longrightarrow|Leftarrow|Longleftarrow)$"
)


@dataclass
class Op:
    kind: str
    text: str
    start: int
    end: int


@dataclass
class ScanResult:
    ops: list[Op]
    ok: bool
    reason: str = ""


def scan_top(body: str) -> ScanResult:
    """Scan top-level math operators; rejects unbalanced structures."""
    depth = 0
    bracket = 0
    delim = 0
    env = 0
    ops: list[Op] = []
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if c == "\\":
            if body.startswith("\\\\", i):
                if depth == 0 and bracket == 0 and delim == 0 and env == 0:
                    ops.append(Op("linebreak", "\\\\", i, i + 2))
                i += 2
                continue
            m = CMD_RE.match(body, i)
            if m:
                cmd = m.group(1)
                end = m.end()
                if cmd in OPEN_DELIMS:
                    delim += 1
                elif cmd in CLOSE_DELIMS:
                    delim -= 1
                    if delim < 0:
                        return ScanResult([], False, "unbalanced delimiter")
                elif cmd == "begin":
                    env += 1
                elif cmd == "end":
                    env -= 1
                    if env < 0:
                        return ScanResult([], False, "unbalanced environment")
                elif depth == 0 and bracket == 0 and delim == 0 and env == 0:
                    if cmd in QUAD_CMDS:
                        ops.append(Op("quad", "\\" + cmd, i, end))
                    elif cmd in REL_CMDS:
                        ops.append(Op("rel", "\\" + cmd, i, end))
                i = end
                continue
            # escaped single character: \{, \}, \,, \! etc.
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                return ScanResult([], False, "unbalanced braces")
        elif c in "([":
            bracket += 1
        elif c in ")]":
            bracket -= 1
            if bracket < 0:
                return ScanResult([], False, "unbalanced brackets")
        elif c == "=" and depth == 0 and bracket == 0 and delim == 0 and env == 0:
            if i > 0 and body[i - 1] == ":":
                ops.append(Op("rel", ":=", i - 1, i + 1))
            else:
                ops.append(Op("rel", "=", i, i + 1))
        i += 1
    if depth != 0 or bracket != 0 or delim != 0 or env != 0:
        return ScanResult(
            ops,
            False,
            f"unbalanced depth={depth} bracket={bracket} delim={delim} env={env}",
        )
    return ScanResult(ops, True)


def is_safe_math(text: str) -> bool:
    res = scan_top(text)
    if not res.ok:
        return False
    if any(op.kind == "linebreak" for op in res.ops):
        return False
    if "\\begin" in text or "\\end" in text:
        return False
    return True


def split_at(body: str, ops: list[Op]) -> list[str]:
    pieces: list[str] = []
    last = 0
    for op in ops:
        pieces.append(body[last:op.start].strip())
        last = op.end
    pieces.append(body[last:].strip())
    return pieces


def merge_connectors(pieces: list[str]) -> list[str] | None:
    merged: list[str] = []
    i = 0
    while i < len(pieces):
        piece = pieces[i].strip()
        if not piece:
            return None
        if i + 1 < len(pieces) and (CONNECTOR_TEXT.match(piece) or CONNECTOR_REL.match(piece)):
            nxt = pieces[i + 1].strip()
            if not nxt:
                return None
            # Keep connector at the beginning of the following row.
            pieces[i + 1] = f"{piece}\\ {nxt}"
            i += 1
            continue
        merged.append(piece)
        i += 1
    return merged


def credible_first_relation(piece: str) -> tuple[str, Op, str] | None:
    """Return (before, rel_op, after) when a piece can be aligned on a relation."""
    piece = piece.strip()
    if not piece or not is_safe_math(piece):
        return None
    res = scan_top(piece)
    rels = [op for op in res.ops if op.kind == "rel"]
    if not rels:
        return None
    op = rels[0]
    before = piece[: op.start].strip()
    after = piece[op.end :].strip()
    if not before:
        return None
    if re.search(r"\\(?:forall|exists)\b", before):
        return None
    if "<" in before or ">" in before:
        return None
    if re.search(r",\s*\\quad", before):
        return None
    return before, op, after


def format_piece_row(piece: str) -> str | None:
    piece = piece.strip()
    if not piece or not is_safe_math(piece):
        return None
    parts = credible_first_relation(piece)
    if parts is not None:
        before, op, after = parts
        return f"{before} &{op.text} {after}".rstrip()
    res = scan_top(piece)
    rels = [op for op in res.ops if op.kind == "rel"]
    if rels and rels[0].start == 0:
        op = rels[0]
        after = piece[op.end :].strip()
        return f"&{op.text} {after}".rstrip()
    return f"& {piece}"


def format_pieces(pieces: list[str]) -> list[str] | None:
    """Format all pieces with one consistent alignment mode."""
    if all(credible_first_relation(p) is not None for p in pieces):
        rows = []
        for p in pieces:
            parts = credible_first_relation(p)
            assert parts is not None
            before, op, after = parts
            rows.append(f"{before} &{op.text} {after}".rstrip())
        return rows
    # Mixed/condition/quantifier pieces: left-align every row consistently.
    if not all(is_safe_math(p) for p in pieces):
        return None
    return [f"& {p.strip()}" for p in pieces]


def rows_for_qquad(body: str, ops: list[Op]) -> tuple[list[str], str] | None:
    qq = [op for op in ops if op.kind == "quad" and op.text == "\\qquad"]
    if not qq:
        return None
    pieces = split_at(body, qq)
    if len(pieces) < 2:
        return None
    pieces = merge_connectors(pieces)
    if pieces is None or len(pieces) < 2:
        return None
    rows = format_pieces(pieces)
    if rows is None:
        return None
    return rows, "qquad"


def rows_for_quad(body: str, ops: list[Op]) -> tuple[list[str], str] | None:
    quads = [op for op in ops if op.kind == "quad" and op.text == "\\quad"]
    if not quads:
        return None
    breaks = []
    for op in quads:
        rest = body[op.end :].lstrip()
        # `\quad(a>0)` / `(|x|>a)` is an attached domain condition, not a separator.
        if rest.startswith("(") or rest.startswith("（"):
            continue
        breaks.append(op)
    if not breaks:
        return None
    pieces = split_at(body, breaks)
    if len(pieces) < 2:
        return None
    pieces = merge_connectors(pieces)
    if pieces is None or len(pieces) < 2:
        return None
    rows = format_pieces(pieces)
    if rows is None:
        return None
    return rows, "quad"


def _chain_rows(body: str, seps: list[Op]) -> list[str] | None:
    pieces = split_at(body, seps)
    if any(not p for p in pieces):
        # Allow a leading relation (empty first piece): merge it into the first row.
        if pieces and pieces[0] == "":
            pieces = pieces[1:]
        else:
            return None
    if len(pieces) != len(seps) + 1:
        # Leading separator case: one fewer segment than separators.
        if len(pieces) != len(seps):
            return None
        rows = []
        for idx, sep in enumerate(seps):
            seg = pieces[idx]
            if not seg:
                return None
            rows.append(f"&{sep.text} {seg}".rstrip())
        return rows

    rows = []
    for idx, sep in enumerate(seps):
        if idx == 0:
            prefix = pieces[0]
            if not prefix:
                row = f"&{sep.text} {pieces[1]}".rstrip()
            else:
                row = f"{prefix} &{sep.text} {pieces[1]}".rstrip()
        else:
            row = f"&{sep.text} {pieces[idx + 1]}".rstrip()
        rows.append(row)
    return rows


def rows_for_relations(body: str, ops: list[Op]) -> tuple[list[str], str] | None:
    rels = [op for op in ops if op.kind == "rel"]
    if len(rels) < 2:
        return None
    # A `\quad`/`\qquad` between relations means independent clauses, not a chain.
    quads = [op for op in ops if op.kind == "quad"]
    last_rel_start = rels[-1].start
    if any(op.start < last_rel_start for op in quads):
        return None
    # Also reject line breaks anywhere in the candidate body.
    if any(op.kind == "linebreak" for op in ops):
        return None

    logical = [op for op in rels if op.text in LOGICAL_REL]
    if logical:
        if len(logical) >= 2:
            rows = _chain_rows(body, logical)
            return (rows, "relation") if rows and len(rows) >= 2 else None
        # One logical connective between two full statements: break before it.
        sep = logical[0]
        before = body[: sep.start].strip()
        after = body[sep.end :].strip()
        if not before or not after:
            return None
        row1 = format_piece_row(before)
        row2 = format_piece_row(sep.text + " " + after)
        if row1 is None or row2 is None:
            return None
        rows = [row1, row2]
        return rows, "relation"
    # Pure arithmetic chain (=, \le, \ge): all relations are chain links.
    rows = _chain_rows(body, rels)
    return (rows, "relation") if rows and len(rows) >= 2 else None


def transform_body(body: str) -> tuple[list[str] | None, str, str]:
    """Return (rows, strategy, reason). rows is None when not transformable."""
    if ANY_ENV_RE.search(body):
        return None, "", "含矩阵/分段/对齐环境"
    if "\\\\" in body:
        return None, "", "含原有换行符 \\\\"
    scan = scan_top(body)
    if not scan.ok:
        return None, "", scan.reason
    ops = scan.ops
    if any(op.kind == "linebreak" for op in ops):
        return None, "", "顶层存在 \\\\ 换行"

    candidates: list[tuple[int, list[str], str]] = []

    if any(op.kind == "quad" and op.text == "\\qquad" for op in ops):
        cand = rows_for_qquad(body, ops)
        if cand:
            rows, strategy = cand
            if rows and len(rows) >= 2:
                candidates.append((max(len(r) for r in rows), rows, strategy))
    else:
        if any(op.kind == "quad" for op in ops):
            cand = rows_for_quad(body, ops)
            if cand:
                rows, strategy = cand
                if rows and len(rows) >= 2:
                    candidates.append((max(len(r) for r in rows), rows, strategy))
        if len([op for op in ops if op.kind == "rel"]) >= 2:
            cand = rows_for_relations(body, ops)
            if cand:
                rows, strategy = cand
                if rows and len(rows) >= 2:
                    candidates.append((max(len(r) for r in rows), rows, strategy))

    if not candidates:
        # classify reason for report
        quads = [op for op in ops if op.kind == "quad"]
        rels = [op for op in ops if op.kind == "rel"]
        if quads and all(
            body[op.end :].lstrip().startswith(("(", "（")) for op in quads
        ) and len(rels) < 2:
            return None, "", "仅有条件型 \\quad/. 或单一关系，无法安全折行"
        if rels and len(rels) < 2 and not quads:
            return None, "", "单一关系式（非多关系链）"
        if rels and len(rels) < 2 and quads:
            return None, "", "仅条件/单一关系"
        if not rels and quads:
            return None, "", "\\quad 分段后无合适结构"
        return None, "", "无可安全折行的顶层关系/分隔符"

    candidates.sort(key=lambda item: (item[0], len(item[1])))
    best_max, rows, strategy = candidates[0]
    if best_max >= len(body):
        return None, "", "折行后未变短"
    if best_max > 90 or len(body) - best_max < 10:
        return None, "", "折行后仍有较长行或收益不足，留给 Tier 3"
    return rows, strategy, ""


def validate_katex_batch(items: list[dict]) -> list[dict]:
    """items: [{'id': str, 'tex': str}], returns list of errors."""
    script = r"""
import fs from 'fs';
import katex from 'katex';
console.warn = () => {};
const items = JSON.parse(fs.readFileSync(0, 'utf8'));
const errors = [];
for (const item of items) {
  try {
    katex.renderToString(item.tex, { displayMode: true, throwOnError: true });
  } catch (e) {
    errors.push({ id: item.id, error: String(e && e.message ? e.message : e).slice(0, 300) });
  }
}
console.log(JSON.stringify({ total: items.length, errors }));
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        input=json.dumps(items, ensure_ascii=False),
        text=True,
        encoding="utf-8",
        capture_output=True,
        cwd=str(Path(__file__).resolve().parent.parent),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"KaTeX validator failed: {proc.stderr[:1000]}")
    return json.loads(proc.stdout)["errors"]


def filter_invalid_formulas(
    formulas: list[FormulaEdit], validator=None
) -> list[dict]:
    """Drop rewritten rows whose old/new TeX fails KaTeX validation."""
    validate = validator or validate_katex_batch
    to_validate = []
    for idx, f in enumerate(formulas):
        if f.rows:
            to_validate.append({"id": f"old:{idx}", "tex": f.old_tex})
            to_validate.append({"id": f"new:{idx}", "tex": f.new_tex})
    errors = validate(to_validate) if to_validate else []
    if errors:
        by_id = {e["id"]: e["error"] for e in errors}
        for idx, f in enumerate(formulas):
            if f.rows and (f"old:{idx}" in by_id or f"new:{idx}" in by_id):
                f.reason = "KaTeX 校验失败: " + (
                    by_id.get(f"old:{idx}") or by_id.get(f"new:{idx}") or ""
                )
                f.rows = None
                f.new_tex = ""
    return errors


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write via same-directory temp file + os.replace to avoid truncation."""
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


@dataclass
class FormulaEdit:
    kind: str  # wiki | solution
    source: str  # wiki path as posix (relative) or shard path
    qid: str = ""
    start_line: int = 0
    end_line: int = 0
    body: str = ""
    base_indent: str = " "
    rows: list[str] | None = None
    strategy: str = ""
    reason: str = ""
    old_tex: str = ""
    new_tex: str = ""


def extract_wiki() -> tuple[dict[str, str], list[FormulaEdit]]:
    texts: dict[str, str] = {}
    formulas: list[FormulaEdit] = []
    files = sorted(p for p in (ROOT / "wiki").rglob("*.md") if p.name != "README.md")
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        full = p.read_bytes().decode("utf-8")
        idx = full.find(MARKER)
        if idx == -1:
            raise RuntimeError(f"missing AUTO marker: {rel}")
        pre, tail = full[:idx], full[idx:]
        texts[rel] = full
        if "\r\n" in pre and pre.replace("\r\n", "").find("\n") != -1:
            raise RuntimeError(f"mixed EOL: {rel}")
        eol = "\r\n" if "\r\n" in pre else "\n"
        lines = pre.splitlines(keepends=True)
        i = 0
        in_fence = False
        while i < len(lines):
            raw = lines[i]
            stripped = raw.rstrip("\r\n").strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                i += 1
                continue
            if in_fence:
                i += 1
                continue
            start = i
            body = None
            if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
                body = stripped[2:-2].strip()
                end = i
            elif stripped == "$$":
                j = i + 1
                while j < len(lines) and lines[j].rstrip("\r\n").strip() != "$$":
                    j += 1
                if j < len(lines):
                    inner = [l.strip() for l in lines[i + 1 : j] if l.strip()]
                    if len(inner) == 1:
                        body = inner[0]
                    end = j
                else:
                    end = i
            else:
                i += 1
                continue
            if body is not None and len(body) > 85:
                raw_start = lines[start].rstrip("\r\n")
                indent = raw_start[: len(raw_start) - len(raw_start.lstrip())]
                formulas.append(
                    FormulaEdit(
                        kind="wiki",
                        source=rel,
                        start_line=start + 1,
                        end_line=end + 1,
                        body=body,
                        base_indent=indent,
                        old_tex=body,
                    )
                )
            i = end + 1
    return texts, formulas


def extract_solutions() -> tuple[dict[str, dict], list[FormulaEdit]]:
    shards: dict[str, dict] = {}
    formulas: list[FormulaEdit] = []
    files = sorted((ROOT / "data" / "2026" / "solutions").glob("*.json"))
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        data = json.loads(p.read_bytes().decode("utf-8"))
        shards[rel] = data
        for qid, entry in data.items():
            for sol_idx, sol in enumerate(entry.get("ai_solutions", [])):
                content = sol.get("content") or ""
                lines = content.splitlines(keepends=True)
                i = 0
                in_fence = False
                while i < len(lines):
                    raw = lines[i]
                    stripped = raw.rstrip("\r\n").strip()
                    if stripped.startswith("```"):
                        in_fence = not in_fence
                        i += 1
                        continue
                    if in_fence:
                        i += 1
                        continue
                    start = i
                    body = None
                    if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
                        body = stripped[2:-2].strip()
                        end = i
                    elif stripped == "$$":
                        j = i + 1
                        while j < len(lines) and lines[j].rstrip("\r\n").strip() != "$$":
                            j += 1
                        if j < len(lines):
                            inner = [l.strip() for l in lines[i + 1 : j] if l.strip()]
                            if len(inner) == 1:
                                body = inner[0]
                            end = j
                        else:
                            end = i
                    else:
                        i += 1
                        continue
                    if body is not None and len(body) > 85:
                        raw_start = lines[start].rstrip("\r\n")
                        indent = raw_start[: len(raw_start) - len(raw_start.lstrip())]
                        formulas.append(
                            FormulaEdit(
                                kind="solution",
                                source=rel,
                                qid=f"{qid}#{sol_idx}",
                                start_line=start + 1,
                                end_line=end + 1,
                                body=body,
                                base_indent=indent,
                                old_tex=body,
                            )
                        )
                    i = end + 1
    return shards, formulas


def build_new_tex(rows: list[str]) -> str:
    inner = "\\begin{aligned}\n" + " \\\\\n".join(rows) + "\n\\end{aligned}"
    return inner


def apply_wiki_edits(texts: dict[str, str], formulas: list[FormulaEdit]) -> list[str]:
    by_source: dict[str, list[FormulaEdit]] = {}
    for f in formulas:
        if f.rows:
            by_source.setdefault(f.source, []).append(f)
    changed = []
    for rel, edits in by_source.items():
        full = texts[rel]
        idx = full.find(MARKER)
        pre = full[:idx]
        eol = "\r\n" if "\r\n" in pre else "\n"
        lines = pre.splitlines(keepends=True)
        for f in sorted(edits, key=lambda x: x.start_line, reverse=True):
            start = f.start_line - 1
            end = f.end_line - 1
            old_slice = "".join(lines[start : end + 1])
            trailing = eol if old_slice.endswith(eol) else ""
            aligned = build_new_tex(f.rows)
            block_lines = [f.base_indent + "$$"]
            for ln in aligned.split("\n"):
                block_lines.append(f.base_indent + ln)
            block_lines.append(f.base_indent + "$$")
            new_slice = eol.join(block_lines) + trailing
            lines[start : end + 1] = [new_slice]
        new_full = "".join(lines) + full[idx:]
        _atomic_write_bytes(ROOT / rel, new_full.encode("utf-8"))
        changed.append(rel)
    return changed


def print_report(formulas: list[FormulaEdit], kind: str, total_scope: int):
    transformed = [f for f in formulas if f.rows]
    from collections import Counter
    by_strategy = Counter(f.strategy for f in transformed)
    print(f"=== {kind} ===")
    print("long candidates:", len(formulas), "transformed:", len(transformed), "remaining:", len(formulas) - len(transformed))
    print("by strategy:", dict(by_strategy))
    if transformed:
        lens = [
            max(len(r) for r in f.rows)
            for f in transformed
        ]
        print("max row len after:", min(lens), "-", max(lens))
    reasons = Counter(f.reason or "not-auto" for f in formulas if not f.rows)
    print("skip reasons:", dict(reasons.most_common(12)))

    # Examples for dry-run review
    for f in transformed[:12]:
        print(f"\n--- {f.kind} {f.source}:{f.start_line} qid={f.qid} [{f.strategy}] ---")
        print("OLD:", f.old_tex)
        print("NEW:")
        print(build_new_tex(f.rows))


def write_tier3_report(wiki: list[FormulaEdit], sols: list[FormulaEdit]) -> Path:
    from collections import Counter

    out_path = ROOT / "_info_and_todo" / "LONG_FORMULAS_TIER3.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wiki_t3 = [f for f in wiki if not f.rows]
    sol_t3 = [f for f in sols if not f.rows]
    lines: list[str] = [
        "# 超长展示公式 Tier 3 清单（未自动折行）",
        "",
        "- 生成时间：B-2 自动折行脚本执行时",
        "- 口径：Wiki 正文（`AUTO-QUESTIONS-START` 上方）与 `data/2026/solutions/*.json` 中，"
        "单行内容长度 > 85 字符的独立 `$$...$$` 展示公式。",
        "- 自动处理仅覆盖 Tier 1（顶层 `\\qquad` / `\\quad`）与 Tier 2（多关系链）。"
        "含矩阵/分段/对齐环境、跨 `\\left...\\right` 或在阈值内收益不足的公式统一保留在此，不硬拆。",
        f"- Wiki 未自动处理：**{len(wiki_t3)}** 条；解答分包未自动处理：**{len(sol_t3)}** 条。",
        "",
        "## Wiki（未折行清单）",
        "",
    ]
    if wiki_t3:
        reason_counts = Counter(f.reason or "未分类" for f in wiki_t3)
        lines.append("原因统计：" + "；".join(f"{k} {v} 条" for k, v in reason_counts.most_common()))
        lines.append("")
        for idx, f in enumerate(wiki_t3, 1):
            lines.extend(
                [
                    f"### {idx}. `{f.source}:{f.start_line}`",
                    "",
                    f"- 原长度：{len(f.body)} 字符",
                    f"- 未自动折行原因：{f.reason or '未分类'}",
                    "",
                    "```latex",
                    f.body,
                    "```",
                    "",
                ]
            )
    else:
        lines.append("（无）")
        lines.append("")

    lines.extend(["## 解答分包（未折行清单）", ""])
    if sol_t3:
        reason_counts = Counter(f.reason or "未分类" for f in sol_t3)
        lines.append("原因统计：" + "；".join(f"{k} {v} 条" for k, v in reason_counts.most_common()))
        lines.append("")
        for idx, f in enumerate(sol_t3, 1):
            lines.extend(
                [
                    f"### {idx}. `{f.qid}`（`{f.source}`，公式行 {f.start_line}）",
                    "",
                    f"- 原长度：{len(f.body)} 字符",
                    f"- 未自动折行原因：{f.reason or '未分类'}",
                    "",
                    "```latex",
                    f.body,
                    "```",
                    "",
                ]
            )
    else:
        lines.append("（无）")
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="show plan without writing")
    ap.add_argument("--apply", action="store_true", help="write changes")
    args = ap.parse_args(argv)
    write = args.apply and not args.dry_run

    wiki_texts, wiki_formulas = extract_wiki()
    sol_shards, sol_formulas = extract_solutions()

    all_formulas = wiki_formulas + sol_formulas

    # 1) transform computation
    for f in all_formulas:
        rows, strategy, reason = transform_body(f.body)
        f.rows = rows
        f.strategy = strategy
        f.reason = reason
        if rows:
            f.new_tex = build_new_tex(rows)

    # 2) KaTeX validate both original and rewritten formula for every candidate.
    errors = filter_invalid_formulas(all_formulas)
    if errors:
        errors_after = [e for e in errors if e["id"].startswith("new:")]
        if errors_after:
            print("KaTeX errors on rewritten formulas (will skip):", errors_after[:5])

    print_report(wiki_formulas, "WIKI", len(wiki_formulas))
    print_report(sol_formulas, "SOLUTIONS", len(sol_formulas))

    # 3) save Tier3 list (wiki full + solution summary)
    tier3 = [f for f in all_formulas if not f.rows]
    print("TOTAL Tier3 (wiki + solutions):", len(tier3))

    if write:
        wiki_targets = sorted({f.source for f in wiki_formulas if f.rows})
        sol_targets = sorted({f.source for f in sol_formulas if f.rows})
        manifest_path = ROOT / "data" / "manifest.json"
        originals: dict[Path, bytes] = {}
        for rel in wiki_targets + sol_targets:
            path = ROOT / rel
            if path.exists():
                originals[path] = path.read_bytes()
        if manifest_path.exists():
            originals[manifest_path] = manifest_path.read_bytes()
        try:
            changed_wiki = apply_wiki_edits(wiki_texts, wiki_formulas)
            print("WROTE wiki files:", len(changed_wiki))
            # solutions: replace blocks in content strings in memory
            changed_shards = apply_solution_edits(sol_shards, sol_formulas)
            if changed_shards:
                sys.path.insert(0, str(ROOT / "scripts"))
                import data_store
                for rel in changed_shards:
                    data = sol_shards[rel]
                    path = ROOT / rel
                    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
                    _atomic_write_bytes(path, text.encode("utf-8"))
                manifest = data_store.rebuild_manifest()
                print("WROTE solution shards:", len(changed_shards), "manifest totals:", manifest.get("totals"))
            report = write_tier3_report(wiki_formulas, sol_formulas)
            print("WROTE Tier3 report:", report)
        except Exception:
            # Best-effort rollback: restore every touched file if a later
            # write or manifest rebuild fails mid-run.
            for path, data in originals.items():
                try:
                    _atomic_write_bytes(path, data)
                except OSError:
                    pass
            raise
    else:
        print("DRY-RUN ONLY (no files written)")
    return 0


def apply_solution_edits(shards: dict[str, dict], formulas: list[FormulaEdit]) -> list[str]:
    by_source: dict[str, list[FormulaEdit]] = {}
    for f in formulas:
        if f.rows:
            by_source.setdefault(f.source, []).append(f)
    changed = []
    for rel, edits in by_source.items():
        data = shards[rel]
        # group by qid#sol_idx
        by_qid: dict[str, list[FormulaEdit]] = {}
        for f in edits:
            by_qid.setdefault(f.qid, []).append(f)
        for key, group in by_qid.items():
            qid, sol_idx_s = key.rsplit("#", 1)
            sol_idx = int(sol_idx_s)
            sol = data[qid]["ai_solutions"][sol_idx]
            content = sol.get("content") or ""
            eol = "\r\n" if "\r\n" in content else "\n"
            lines = content.splitlines(keepends=True)
            for f in sorted(group, key=lambda x: x.start_line, reverse=True):
                start = f.start_line - 1
                end = f.end_line - 1
                old_slice = "".join(lines[start : end + 1])
                trailing = eol if old_slice.endswith(eol) else ""
                aligned = build_new_tex(f.rows)
                block_lines = [f.base_indent + "$$"]
                for ln in aligned.split("\n"):
                    block_lines.append(f.base_indent + ln)
                block_lines.append(f.base_indent + "$$")
                new_slice = eol.join(block_lines) + trailing
                lines[start : end + 1] = [new_slice]
            sol["content"] = "".join(lines)
        changed.append(rel)
    return changed


if __name__ == "__main__":
    sys.exit(main())
