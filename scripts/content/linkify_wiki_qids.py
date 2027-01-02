"""Linkify bare question IDs in wiki page bodies (above AUTO-QUESTIONS-START).

Only the hand-written / AI-written body before ``<!-- AUTO-QUESTIONS-START -->`` is
modified. Fenced code blocks, inline math, display math, HTML comments, existing
Markdown links/images and non-QID inline code spans are left untouched. A backtick
code span whose content is exactly a QID is converted to a normal link (backticks
removed).

Usage:
    python scripts/content/linkify_wiki_qids.py --dry-run
    python scripts/content/linkify_wiki_qids.py --write
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI_DIR = ROOT / "wiki"
AUTO_START = "<!-- AUTO-QUESTIONS-START -->"

QID_RE = re.compile(
    r"(?<![0-9A-Za-z-])\d{4}-[A-Z]{2}-[A-Z0-9]+-\d+(?:-\d+)?(?![0-9A-Za-z-])"
)
PURE_QID_RE = re.compile(
    r"^(?:\d{4}-[A-Z]{2}-[A-Z0-9]+-\d+(?:-\d+)?)$"
)

# Order matters: fenced code, display math, inline math, markdown links/images,
# HTML comments, inline code spans.
PROTECT_RE = re.compile(
    r"(?ms)^[ \t]*(```|~~~)[^\n]*\n.*?^[ \t]*\1[ \t]*$"
    r"|\$\$.*?\$\$"
    r"|(?<!\\)\$(?!\$)(?:\\.|[^$\n\\])*?(?<!\\)\$(?!\$)"
    r"|!?\[[^\]\n]*\]\([^)\n]*\)"
    r"|<!--.*?-->"
    r"|`[^`\n]*`"
)

CN_NUM = "一二三四五六七八九十百零〇两"


def format_qnum(qnum: object) -> str:
    """Turn raw qnum like '3', '三-2', '7-(2)', '一-1-(1)', '八' into '第…题'."""
    s = str(qnum or "").strip()
    if not s:
        return "第?题"
    if re.fullmatch(r"\d+", s):
        return f"第{s}题"
    m = re.fullmatch(rf"[{CN_NUM}]+-(\d+)(?:-(?:\((\d+)\)|(\d+)))?", s)
    if m:
        base = f"第{m.group(1)}题"
        sub = m.group(2) or m.group(3)
        return base + (f"({sub})" if sub else "")
    m = re.fullmatch(r"(\d+)(?:-(?:\((\d+)\)|(\d+)))?", s)
    if m:
        base = f"第{m.group(1)}题"
        sub = m.group(2) or m.group(3)
        return base + (f"({sub})" if sub else "")
    if re.fullmatch(rf"[{CN_NUM}]+", s):
        return f"第{s}题"
    return f"第{s}题"


def make_link(qid: str, qmap: dict[str, dict]) -> str:
    q = qmap[qid]
    year = q.get("year") or qid.split("-")[0]
    school = str(q.get("school") or "").strip()
    label = f"{year} {school}·{format_qnum(q.get('qnum'))}" if school else f"{year}·{format_qnum(q.get('qnum'))}"
    return f"[{label}](/filter?id={qid})"


class Stats:
    def __init__(self) -> None:
        self.replacements = 0
        self.samples: list[tuple[str, str, str]] = []
        self.unmatched: list[tuple[str, str]] = []

    def add_sample(self, rel: str, old: str, new: str) -> None:
        if len(self.samples) < 5:
            self.samples.append((rel, old, new))


def linkify_segment(
    text: str, rel: str, qmap: dict[str, dict], stats: Stats
) -> str:
    if not text:
        return text

    def on_protected(m: re.Match[str]) -> str:
        token = m.group(0)
        if token.startswith("`") and not token.startswith("```") and token.endswith("`"):
            inner = token[1:-1]
            stripped = inner.strip()
            if PURE_QID_RE.fullmatch(stripped):
                if stripped in qmap:
                    link = make_link(stripped, qmap)
                    stats.replacements += 1
                    stats.add_sample(rel, token, link)
                    return link
                stats.unmatched.append((rel, stripped))
        return token

    parts: list[str] = []
    pos = 0
    for m in PROTECT_RE.finditer(text):
        if m.start() > pos:
            parts.append(linkify_plain(text[pos:m.start()], rel, qmap, stats))
        parts.append(on_protected(m))
        pos = m.end()
    if pos < len(text):
        parts.append(linkify_plain(text[pos:], rel, qmap, stats))
    return "".join(parts)


def linkify_plain(
    text: str, rel: str, qmap: dict[str, dict], stats: Stats
) -> str:
    def repl(m: re.Match[str]) -> str:
        qid = m.group(0)
        if qid in qmap:
            link = make_link(qid, qmap)
            stats.replacements += 1
            stats.add_sample(rel, qid, link)
            return link
        stats.unmatched.append((rel, qid))
        return qid

    return QID_RE.sub(repl, text)


def process_file(path: Path, qmap: dict[str, dict], write: bool, stats: Stats) -> bool:
    original = path.read_text(encoding="utf-8")
    if AUTO_START not in original:
        return False
    body, rest = original.split(AUTO_START, 1)
    rel = path.relative_to(ROOT).as_posix()
    new_body = linkify_segment(body, rel, qmap, stats)
    new_text = new_body + AUTO_START + rest
    if write and new_text != original:
        path.write_text(new_text, encoding="utf-8")
        return True
    return new_text != original


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="仅统计与预览，不写文件")
    mode.add_argument("--write", action="store_true", help="写回修改")
    args = parser.parse_args()
    write = bool(args.write)

    questions: list[dict] = []
    for qpath in sorted((ROOT / "data").glob("*/questions.json")):
        questions.extend(json.loads(qpath.read_text(encoding="utf-8")))
    qmap = {str(q["id"]): q for q in questions}

    pages = sorted(
        p for p in WIKI_DIR.rglob("*.md")
        if p.name.lower() != "readme.md"
    )
    stats = Stats()
    changed_files: list[str] = []
    for page in pages:
        if process_file(page, qmap, write, stats):
            changed_files.append(page.relative_to(ROOT).as_posix())

    print(f"mode: {'write' if write else 'dry-run'}")
    print(f"wiki pages scanned: {len(pages)}")
    print(f"files changed: {len(changed_files)}")
    print(f"total replacements: {stats.replacements}")
    print(f"unmatched occurrences: {len(stats.unmatched)}")
    if stats.unmatched:
        print("unmatched list:")
        for rel, qid in stats.unmatched[:50]:
            print(f"  - {rel}: {qid}")
        if len(stats.unmatched) > 50:
            print(f"  ... and {len(stats.unmatched) - 50} more")
    if stats.samples:
        print("samples:")
        for rel, old, new in stats.samples:
            print(f"  - {rel}: {old} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
