"""AI semantic tagging for ZiiMath v3 sharded data (single responsibility: topics only).

Reads/writes:
  data/<year>/questions.json   (via scripts/core/data_store.py)
  data/manifest.json           (rebuilt only after actual question writes)
  data/taxonomy.json           (strict label whitelist)

Safety rules:
- `--year` is required and every read/write is scoped to data/<year>/.
- Only the `topics` field of each question is ever modified; every other v3 field
  (solution_shard, solution_pack, difficulty, legacy_id, incomplete, ...) is kept as-is.
- Non-placeholder existing `topics` are strictly protected unless `--overwrite-existing`
  is explicitly passed (and not restricted by `--only-missing`).
- `--dry-run` is local-only: no API calls and zero disk writes.
- Checkpoint and change log are isolated per year under _parsed/.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # keep unit tests / CI runnable without python-dotenv installed

    def load_dotenv(*args, **kwargs):  # type: ignore[misc]
        return False


ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

PARSED_DIR = ROOT / "_parsed"
PLACEHOLDER_TOPICS = ("待分类", "其他")

MODELSCOPE_BASE_URL = "https://api-inference.modelscope.cn/v1"
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.I)

SYSTEM_PROMPT = """你是数学系考研真题精准分类专家。请根据每道题的「原试卷科目(subject)」和「完整题干(stem)」，从给定的标准考点表中选出 1 到 3 个最准确、最核心的考点标签。

【易混淆区分铁律 — 务必严格遵守！】
1. 「解析几何」vs「曲线与曲面积分」：
   - 空间直线、平面方程、距离/夹角、公垂线、旋转曲面、柱面、锥面、二次曲面分类、母线、叉积/混合积等方程与几何题 -> 必须标为 `解析几何`，**绝不能**标为 `曲线与曲面积分`！
   - 只有真正要求计算曲线积分、曲面积分（或应用 Green/Gauss/Stokes 公式、含 \\oint / \\iint_S / \\iint_\\Sigma）-> 才标 `曲线与曲面积分`。
2. 「解析几何」vs「二次型」：
   - 纯二次曲面/二次曲线化简与类型判别（无正惯性指数/合同等纯代数问法）-> 优先 `解析几何`（若同时考正交变换化标准形，可同时标 `二次型`）。
3. 「数列极限」vs「函数极限与连续」：
   - 求 \\lim_{n\\to\\infty}、递推数列收敛性、Stolz、压缩映射、上/下极限 -> `数列极限`
   - 求 \\lim_{x\\to a}、连续性、间断点、等价无穷小 -> `函数极限与连续`
4. 「矩阵」不要滥标！
   - 只要题目核心考的是特征值/相似对角化、Jordan 标准型、二次型、行列式、线性方程组、线性变换或内积空间，优先标具体核心考点，不要因为题干顺便出现了“矩阵 A”就硬塞 `矩阵`；只有考秩、逆、伴随、分块、初等变换、矩阵分解、矩阵方程等本身时才标 `矩阵`。
5. 尊重原试卷科目（`subject`）：
   - 纯 `高等代数` 试卷里的题优先从「高等代数」或 `解析几何` 里选；
   - 纯 `数学分析` 试卷里的题优先从「数学分析」里选；
   - 综合卷请准确归入对应科目考点（如 `常微分方程`、`概率论`、`复变函数`、`实变函数`、`微分几何`、`近世代数（抽象代数）`）。
6. 只允许使用标准考点表里完全一致的名称，不要自造新标签，不要输出 `待分类`；除非题干确实残缺到无法判断任何考点，否则不要用 `其他`。

【输出格式】
严格输出 JSON 数组，每项格式：{"id": "题目ID", "topics": ["标签1", "标签2"]}，不要输出任何额外说明文字。"""


def flatten_taxonomy(tax: dict) -> set[str]:
    valid: set[str] = set()
    for vals in tax.values():
        if isinstance(vals, list):
            for t in vals:
                valid.add(t)
    return valid


def parse_json_array(text: str):
    t = text.strip()
    m = JSON_FENCE_RE.search(t)
    if m:
        t = m.group(1).strip()
    return json.loads(t, strict=False)


def call_gemini(api_key: str, model: str, prompt: str, max_retries: int = 4) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.0,
        response_mime_type="application/json",
    )
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.models.generate_content(model=model, contents=prompt, config=cfg)
            return resp.text or ""
        except Exception as e:
            msg = str(e)
            if attempt == max_retries:
                raise
            wait = 20 * attempt if ("429" in msg or "503" in msg or "RESOURCE_EXHAUSTED" in msg) else 6
            print(f"  [Gemini 重试 {attempt}/{max_retries}] {msg[:100]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def call_modelscope(api_key: str, model: str, prompt: str, max_retries: int = 4) -> str:
    from openai import OpenAI

    client = OpenAI(base_url=MODELSCOPE_BASE_URL, api_key=api_key, timeout=180.0)
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.0,
                max_tokens=8192,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            msg = str(e)
            if attempt == max_retries:
                raise
            wait = 12 if ("429" in msg or "503" in msg or "Too many requests" in msg) else 5
            print(f"  [ModelScope 重试 {attempt}/{max_retries}] {msg[:100]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def done_path(year: int) -> Path:
    return PARSED_DIR / f"retag_done_{year}.json"


def changes_path(year: int) -> Path:
    return PARSED_DIR / f"retag_changes_{year}.md"


def is_placeholder_topics(topics) -> bool:
    """True when topics is empty or consists solely of placeholder labels."""
    if not topics or not isinstance(topics, list):
        return True
    return all(isinstance(t, str) and t in PLACEHOLDER_TOPICS for t in topics)


def filter_tags(raw, valid_tags: set[str]) -> list[str]:
    """Keep only whitelisted, non-placeholder, de-duplicated tags."""
    if not isinstance(raw, list):
        return []
    result: list[str] = []
    for tag in raw:
        if (
            isinstance(tag, str)
            and tag in valid_tags
            and tag not in PLACEHOLDER_TOPICS
            and tag not in result
        ):
            result.append(tag)
    return result


def select_pending(
    questions: list[dict],
    done: set[str],
    *,
    only_missing: bool,
    overwrite_existing: bool,
) -> tuple[list[dict], dict[str, int]]:
    pending: list[dict] = []
    stats = {
        "total": len(questions),
        "done_skipped": 0,
        "protected": 0,
        "pending_empty": 0,
        "pending_placeholder": 0,
        "pending_overwrite": 0,
    }
    for q in questions:
        qid = str(q.get("id", ""))
        if qid in done:
            stats["done_skipped"] += 1
            continue
        current = q.get("topics")
        placeholder = is_placeholder_topics(current)
        if placeholder:
            pending.append(q)
            if current:
                stats["pending_placeholder"] += 1
            else:
                stats["pending_empty"] += 1
            continue
        if not only_missing and overwrite_existing:
            pending.append(q)
            stats["pending_overwrite"] += 1
        else:
            stats["protected"] += 1
    return pending, stats


def can_update_topics(question: dict, *, only_missing: bool, overwrite_existing: bool) -> bool:
    if is_placeholder_topics(question.get("topics")):
        return True
    return overwrite_existing and not only_missing


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ZiiMath v3 语义考点打标（仅处理 topics）")
    parser.add_argument("--year", type=int, required=True, help="指定年份目录，如 2026 / 2027")
    parser.add_argument("--provider", choices=["gemini", "modelscope"], default="gemini")
    parser.add_argument("--model", default="", help="覆盖默认模型")
    parser.add_argument("--only-missing", action="store_true", help="仅标注空或占位标签题目")
    parser.add_argument(
        "--overwrite-existing",
        action="store_true",
        help="显式允许覆盖已有非占位 topics（与 --only-missing 同用时仍只补缺失）",
    )
    parser.add_argument("--dry-run", action="store_true", help="纯本地预演：不调 API、不写盘")
    parser.add_argument("--batch-size", type=int, default=25)
    parser.add_argument("--sleep", type=float, default=5.0)
    parser.add_argument("--reset", action="store_true", help="清空该年份断点与改动表")
    return parser


def resolve_provider(args: argparse.Namespace) -> tuple[str, str]:
    if args.provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 GEMINI_API_KEY，请检查 .env。")
        model = args.model or "gemini-3.5-flash-lite"
    else:
        api_key = os.getenv("MODELSCOPE_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 MODELSCOPE_API_KEY，请检查 .env。")
        model = args.model or "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
    return api_key, model


def main(argv: list[str] | None = None) -> None:
    load_dotenv(ROOT / ".env")
    parser = build_parser()
    args = parser.parse_args(argv)

    year = args.year
    questions_path = ds.DATA_DIR / str(year) / "questions.json"
    if year not in ds.list_data_years() or not questions_path.exists():
        available = ", ".join(str(y) for y in ds.list_data_years()) or "无"
        raise SystemExit(f"未找到年份数据 data/{year}/questions.json（现有年份：{available}）")

    tax = json.loads(ds.TAXONOMY_PATH.read_text(encoding="utf-8"))
    valid_tags = flatten_taxonomy(tax)
    questions = ds.load_year_questions(year)

    d_path = done_path(year)
    c_path = changes_path(year)
    if args.reset and not args.dry_run:
        if d_path.exists():
            d_path.unlink()
        if c_path.exists():
            c_path.unlink()

    done: set[str] = set()
    if d_path.exists():
        done = {str(x) for x in json.loads(d_path.read_text(encoding="utf-8"))}

    pending, stats = select_pending(
        questions,
        done,
        only_missing=args.only_missing,
        overwrite_existing=args.overwrite_existing,
    )

    mode_desc = "仅补缺失/占位" if args.only_missing else (
        "全量重标（含覆盖已有）" if args.overwrite_existing else "仅补缺失/占位（已有标签受保护）"
    )
    print(
        f"年份：{year} | 总题数：{stats['total']} | 待处理：{len(pending)} | "
        f"受保护已有标签：{stats['protected']} | 断点已完成：{stats['done_skipped']} | 模式：{mode_desc}"
    )

    if args.dry_run:
        print(
            f"[dry-run] 待处理构成：空列表 {stats['pending_empty']}，占位标签 {stats['pending_placeholder']}，"
            f"显式覆盖 {stats['pending_overwrite']}；未调用模型、未写入任何文件。"
        )
        if args.reset:
            print("[dry-run] 已忽略 --reset。")
        if pending:
            sample = ", ".join(str(q.get("id", "")) for q in pending[:10])
            suffix = " ..." if len(pending) > 10 else ""
            print(f"[dry-run] 待处理示例：{sample}{suffix}")
        return

    if not pending:
        print("无待处理题目，未调用模型、未写入任何文件。")
        return

    api_key, model = resolve_provider(args)
    tagger = call_gemini if args.provider == "gemini" else call_modelscope

    id_to_q = {str(q.get("id", "")): q for q in questions}
    tax_str = json.dumps(tax, ensure_ascii=False, indent=2)
    batches = [pending[i : i + args.batch_size] for i in range(0, len(pending), args.batch_size)]
    changed_total = 0
    protected_at_apply = 0

    print(f"后端：{args.provider} | 模型：{model} | 待精标：{len(pending)} 题 | 批次数：{len(batches)}")

    for idx, batch in enumerate(batches, 1):
        batch_ids = {str(q.get("id", "")) for q in batch}
        items = [
            {
                "id": q["id"],
                "subject": q.get("subject", ""),
                "school": q.get("school", ""),
                "stem": q.get("stem", "")[:900],
            }
            for q in batch
        ]
        prompt = f"标准考点表：\n{tax_str}\n\n待分类题目列表：\n{json.dumps(items, ensure_ascii=False)}"
        print(f"[{idx}/{len(batches)}] 精标 {len(batch)} 题...")
        raw = tagger(api_key, model, prompt)
        try:
            parsed = parse_json_array(raw)
            if not isinstance(parsed, list):
                raise ValueError("响应不是 JSON 数组")
        except Exception as e:
            print(f"  [警告] JSON 解析失败（跳过本批，不记断点）: {e}")
            if idx < len(batches):
                time.sleep(args.sleep)
            continue

        change_lines: list[str] = []
        batch_ok = 0
        batch_changed = 0
        done_changed = False
        seen_in_batch: set[str] = set()

        for row in parsed:
            if not isinstance(row, dict):
                continue
            qid = str(row.get("id", ""))
            if qid not in batch_ids or qid in seen_in_batch:
                continue
            q = id_to_q.get(qid)
            if q is None:
                continue
            new_tags = filter_tags(row.get("topics"), valid_tags)
            if not new_tags:
                continue
            seen_in_batch.add(qid)
            if not can_update_topics(
                q, only_missing=args.only_missing, overwrite_existing=args.overwrite_existing
            ):
                protected_at_apply += 1
                continue
            old_tags = list(q.get("topics") or [])
            if set(old_tags) != set(new_tags):
                snip = str(q.get("stem", "")).replace("\n", " ").replace("|", "\\|")[:45]
                change_lines.append(
                    f"| `{qid}` | {q.get('subject', '')} | {'、'.join(old_tags)} | "
                    f"{'、'.join(new_tags)} | {snip} |"
                )
                q["topics"] = new_tags
                changed_total += 1
                batch_changed += 1
            if qid not in done:
                done.add(qid)
                done_changed = True
            batch_ok += 1

        if batch_changed:
            # Writes only this year's questions.json via data_store; other fields stay intact.
            ds.save_year_questions(year, questions)
            ds.rebuild_manifest()

        if change_lines:
            PARSED_DIR.mkdir(parents=True, exist_ok=True)
            if not c_path.exists():
                c_path.write_text(
                    f"# {year} 年考点重标改动对照表\n\n"
                    "| 题目 ID | 试卷科目 | 旧标签 | 新标签 | 题干摘要 |\n"
                    "| :--- | :--- | :--- | :--- | :--- |\n",
                    encoding="utf-8",
                )
            with c_path.open("a", encoding="utf-8") as f:
                f.write("\n".join(change_lines) + "\n")

        if done_changed:
            PARSED_DIR.mkdir(parents=True, exist_ok=True)
            d_path.write_text(
                json.dumps(sorted(done), ensure_ascii=False, indent=2), encoding="utf-8"
            )

        print(
            f"  完成 {batch_ok}/{len(batch)} 题 | 本批改动 {batch_changed} 题"
            f"（累计改动 {changed_total}）"
        )
        if idx < len(batches):
            time.sleep(args.sleep)

    if protected_at_apply:
        print(f"写回阶段额外拦截受保护已有标签 {protected_at_apply} 题。")
    print(f"\n全部完成！累计修正 {changed_total} 道题的标签。")
    print(f"改动对照表：{c_path}")
    print("请接着运行：.\\.venv\\Scripts\\python.exe scripts/pipeline/build_pages.py")


if __name__ == "__main__":
    main()
