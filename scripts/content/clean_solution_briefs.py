"""Normalize residual \\(...\\) / \\[...\\] delimiters inside solution ``brief`` fields.

Only ``knowledge_points[].brief`` in ``data/<year>/solutions/*.json`` is touched.
Files are rewritten with ``indent=2``, UTF-8 and a trailing newline only when changed.

Usage:
    python scripts/content/clean_solution_briefs.py --dry-run
    python scripts/content/clean_solution_briefs.py --write
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"

OLD_DELIM_RE = re.compile(r"\\\(|\\\)|\\\[|\\\]")


def clean_brief(text: str) -> str:
    return text.replace(r"\(", "$").replace(r"\)", "$").replace(r"\[", "$").replace(r"\]", "$")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="仅统计，不写文件")
    mode.add_argument("--write", action="store_true", help="写回修改")
    args = parser.parse_args()
    write = bool(args.write)

    shards = sorted(p for p in DATA_DIR.glob("*/solutions/*.json"))
    changed_files = 0
    changed_fields = 0
    changed_delims = 0
    for path in shards:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        file_changed = False
        for entry in data.values():
            if not isinstance(entry, dict):
                continue
            for kp in entry.get("knowledge_points") or []:
                if not isinstance(kp, dict):
                    continue
                brief = kp.get("brief")
                if not isinstance(brief, str) or not OLD_DELIM_RE.search(brief):
                    continue
                new_brief = clean_brief(brief)
                n = len(OLD_DELIM_RE.findall(brief))
                changed_fields += 1
                changed_delims += n
                file_changed = True
                if write:
                    kp["brief"] = new_brief
                print(f"{path.name}: {n} delimiters cleaned in a brief")
        if write and file_changed:
            new_raw = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
            path.write_text(new_raw, encoding="utf-8")
            path.chmod(path.stat().st_mode)
            changed_files += 1

    print(f"mode: {'write' if write else 'dry-run'}")
    print(f"shards scanned: {len(shards)}")
    print(f"brief fields changed: {changed_fields}")
    print(f"delimiters replaced: {changed_delims}")
    print(f"files written: {changed_files if write else 0}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
