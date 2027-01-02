#!/usr/bin/env python3
"""Repack a year's solution entries into numbered, size-bounded shards."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402


def _default_year() -> int:
    years = ds.list_data_years()
    return years[0] if years else 2026


def main() -> int:
    parser = argparse.ArgumentParser(description="按试卷分组并重打包年度解答分片")
    parser.add_argument("--year", type=int, default=_default_year())
    parser.add_argument("--target-kb", type=int, default=125)
    parser.add_argument("--max-kb", type=int, default=160)
    args = parser.parse_args()
    if args.target_kb <= 0 or args.max_kb < args.target_kb:
        parser.error("必须满足 max-kb >= target-kb > 0")

    result = ds.repack_year_solutions(
        args.year,
        target_bytes=args.target_kb * 1024,
        max_bytes=args.max_kb * 1024,
    )
    shards = result["files"]
    print(
        f"已重打包 {args.year} 年：{result['entries']} 条解答，"
        f"{result['shards']} 个 shard。"
    )
    if not isinstance(shards, list) or not shards:
        return 0

    by_pack: dict[str, list[dict]] = {}
    for shard in shards:
        by_pack.setdefault(str(shard["pack"]), []).append(shard)
    for pack, items in sorted(by_pack.items()):
        sizes = sorted(int(item["bytes"]) for item in items)
        median = sizes[len(sizes) // 2]
        print(
            f"{pack}: {len(items)} 个；总计 {sum(sizes) / 1024:.1f} KiB；"
            f"最小/中位/最大 {sizes[0] / 1024:.1f}/"
            f"{median / 1024:.1f}/{sizes[-1] / 1024:.1f} KiB；"
            f">160 KiB {sum(size > 160 * 1024 for size in sizes)} 个"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
