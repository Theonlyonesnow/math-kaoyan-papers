"""Batch parse PDFs in _raw_pdfs/ (or a folder of images via --images-dir) using MinerU Cloud SDK (VLM mode).

Results are saved to _parsed/<stem>/ (including .md, images, and .json).
Already-parsed items are skipped automatically to avoid consuming extra quota.
"""

from __future__ import annotations

import argparse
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
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def is_already_parsed(out_dir: Path) -> bool:
    """Return True if output directory already contains at least one .md file."""
    return out_dir.exists() and any(out_dir.rglob("*.md"))


def images_dir_to_pdf(images_dir: Path, out_pdf: Path | None = None) -> Path:
    """Merge all JPG/PNG images in images_dir (sorted by filename) into a single PDF."""
    if not images_dir.exists() or not images_dir.is_dir():
        raise FileNotFoundError(f"图片目录不存在：{images_dir}")

    img_paths = sorted(
        p for p in images_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )
    if not img_paths:
        raise ValueError(f"目录中没有找到支持的图片文件（{', '.join(sorted(IMAGE_EXTS))}）：{images_dir}")

    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "合成图片 PDF 需要安装 Pillow：pip install Pillow"
        ) from exc

    target_pdf = out_pdf or (RAW_PDF_DIR / f"{images_dir.name}.pdf")
    target_pdf.parent.mkdir(parents=True, exist_ok=True)

    pil_images = []
    for p in img_paths:
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            pil_images.append(rgb.copy())

    first, rest = pil_images[0], pil_images[1:]
    first.save(str(target_pdf), "PDF", resolution=150.0, save_all=True, append_images=rest)
    print(f"[INFO] 已按文件名顺序将 {len(img_paths)} 张图片合成为 PDF -> {target_pdf}")
    return target_pdf


def parse_single_pdf(client: MinerU, pdf_path: Path, prefix: str) -> bool:
    """Parse one PDF with MinerU VLM mode. Returns True on success/skip, False on error."""
    out_dir = PARSED_DIR / pdf_path.stem
    if is_already_parsed(out_dir):
        print(f"{prefix} -> SKIP (already parsed)")
        return True

    start = time.perf_counter()
    print(f"{prefix} -> PARSING (model=vlm)...")
    try:
        result = client.extract(str(pdf_path), model="vlm")
        out_dir.mkdir(parents=True, exist_ok=True)
        result.save_all(str(out_dir))
        elapsed = time.perf_counter() - start
        rel_out = out_dir.relative_to(PROJECT_ROOT) if out_dir.is_relative_to(PROJECT_ROOT) else out_dir
        print(f"{prefix} -> DONE ({elapsed:.1f}s) -> {rel_out}")
        return True
    except Exception as exc:
        elapsed = time.perf_counter() - start
        print(
            f"{prefix} -> ERROR ({elapsed:.1f}s): {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="使用 MinerU Cloud SDK (VLM) 解析 _raw_pdfs/ 下的 PDF 或图片文件夹"
    )
    parser.add_argument(
        "--images-dir",
        type=str,
        default="",
        help="将指定文件夹内的 JPG/PNG 图片按文件名排序合成为 PDF 后再解析（如微信收集的 2027 照片版真题）",
    )
    parser.add_argument(
        "--out-pdf",
        type=str,
        default="",
        help="配合 --images-dir 使用，指定合成后的 PDF 输出路径（默认存入 _raw_pdfs/<目录名>.pdf）",
    )
    parser.add_argument(
        "--pdf-only",
        action="store_true",
        help="配合 --images-dir 使用，仅合成 PDF 不调用 MinerU API",
    )
    args = parser.parse_args()

    # If --images-dir is given, convert images to PDF first
    target_pdfs: list[Path] = []
    if args.images_dir:
        img_dir = Path(args.images_dir).expanduser().resolve()
        out_pdf = Path(args.out_pdf).expanduser().resolve() if args.out_pdf else None
        merged_pdf = images_dir_to_pdf(img_dir, out_pdf)
        if args.pdf_only:
            return 0
        target_pdfs = [merged_pdf]
    else:
        if not RAW_PDF_DIR.exists():
            print(f"[ERROR] Input directory not found: {RAW_PDF_DIR}", file=sys.stderr)
            return 1
        target_pdfs = sorted(
            p for p in RAW_PDF_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"
        )
        if not target_pdfs:
            print(f"[INFO] No PDF files found in {RAW_PDF_DIR}")
            return 0

    load_dotenv(ENV_FILE)
    token = os.getenv("MINERU_TOKEN", "").strip()
    if not token or token == TOKEN_PLACEHOLDER:
        print(
            "[ERROR] MINERU_TOKEN is missing or still a placeholder. "
            f"Please set your real token in {ENV_FILE}",
            file=sys.stderr,
        )
        return 1

    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    client = MinerU(token)

    total = len(target_pdfs)
    succeeded = 0
    failed = 0
    total_start = time.perf_counter()

    print(f"[INFO] Found {total} PDF(s) to process")
    for idx, pdf_path in enumerate(target_pdfs, start=1):
        prefix = f"[{idx}/{total}] {pdf_path.name}"
        ok = parse_single_pdf(client, pdf_path, prefix)
        if ok:
            succeeded += 1
        else:
            failed += 1

    total_elapsed = time.perf_counter() - total_start
    print(
        f"[SUMMARY] total={total}, ok_or_skipped={succeeded}, "
        f"failed={failed}, elapsed={total_elapsed:.1f}s"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
