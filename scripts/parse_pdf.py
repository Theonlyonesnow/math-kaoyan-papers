"""Batch parse PDFs in _raw_pdfs/ using MinerU Cloud SDK (VLM mode).

Results are saved to _parsed/<pdf_stem>/ (including .md, images, and .json).
Already-parsed PDFs are skipped automatically to avoid consuming extra quota.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from mineru import MinerU

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PDF_DIR = PROJECT_ROOT / "_raw_pdfs"
PARSED_DIR = PROJECT_ROOT / "_parsed"
ENV_FILE = PROJECT_ROOT / ".env"
TOKEN_PLACEHOLDER = "这里填你的MinerU新Token"


def is_already_parsed(out_dir: Path) -> bool:
    """Return True if output directory already contains at least one .md file."""
    return out_dir.exists() and any(out_dir.rglob("*.md"))


def main() -> int:
    load_dotenv(ENV_FILE)
    token = os.getenv("MINERU_TOKEN", "").strip()
    if not token or token == TOKEN_PLACEHOLDER:
        print(
            "[ERROR] MINERU_TOKEN is missing or still a placeholder. "
            f"Please set your real token in {ENV_FILE}",
            file=sys.stderr,
        )
        return 1

    if not RAW_PDF_DIR.exists():
        print(f"[ERROR] Input directory not found: {RAW_PDF_DIR}", file=sys.stderr)
        return 1

    pdf_files = sorted(
        p for p in RAW_PDF_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"
    )
    if not pdf_files:
        print(f"[INFO] No PDF files found in {RAW_PDF_DIR}")
        return 0

    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    client = MinerU(token)

    total = len(pdf_files)
    succeeded = 0
    skipped = 0
    failed = 0
    total_start = time.perf_counter()

    print(f"[INFO] Found {total} PDF(s) in {RAW_PDF_DIR.name}/")

    for idx, pdf_path in enumerate(pdf_files, start=1):
        out_dir = PARSED_DIR / pdf_path.stem
        prefix = f"[{idx}/{total}] {pdf_path.name}"

        if is_already_parsed(out_dir):
            skipped += 1
            print(f"{prefix} -> SKIP (already parsed)")
            continue

        start = time.perf_counter()
        print(f"{prefix} -> PARSING (model=vlm)...")
        try:
            result = client.extract(str(pdf_path), model="vlm")
            out_dir.mkdir(parents=True, exist_ok=True)
            result.save_all(str(out_dir))
            elapsed = time.perf_counter() - start
            succeeded += 1
            print(f"{prefix} -> DONE ({elapsed:.1f}s) -> {out_dir.relative_to(PROJECT_ROOT)}")
        except Exception as exc:
            elapsed = time.perf_counter() - start
            failed += 1
            print(
                f"{prefix} -> ERROR ({elapsed:.1f}s): {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )

    total_elapsed = time.perf_counter() - total_start
    print(
        f"[SUMMARY] total={total}, succeeded={succeeded}, "
        f"skipped={skipped}, failed={failed}, elapsed={total_elapsed:.1f}s"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
