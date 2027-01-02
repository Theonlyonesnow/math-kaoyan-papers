"""Fine-grained knowledge tagging + question validity audit for ZiiMath v3 (P3 mainline-2, step 2).

Reads (read-only):
  data/knowledge.json          (canonical points + aliases, grouped by subject/chapter)
  data/<year>/questions.json   (stems to tag)

Writes:
  data/<year>/questions.json                 (only adds/updates `knowledge_tags`)
  data/manifest.json                         (rebuilt only after actual writes)
  _parsed/kp_tag_results_<year>.json         (per-question checkpoint incl. validity results)
  _parsed/kp_validity_<year>.md              (human-readable validity audit report)

Cost model (ModelScope, per-request billing):
  deepseek-ai/DeepSeek-V4.1-Flash-1214:auto = 2 mo-li/request (flagship tier).
  Default --batch-size 25 groups 25 questions per request, so one year of
  1,293 questions costs ~52 requests ~= 104 mo-li. Use --max-batches to cap
  daily spend; the per-question checkpoint makes reruns free of re-calls.

The validity audit rides in the same request (zero extra cost): each question
is also classified as ok / truncated / phantom / garbled / not_math. Validity
results never modify stems — they only feed the audit report.

`--dry-run`: no API calls, no writes. Existing non-empty `knowledge_tags` are
protected unless `--overwrite-existing` is passed.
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
PENDING_KEY = "pending_knowledge"
MODELSCOPE_BASE_URL = "https://api-inference.modelscope.cn/v1"
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.I)

VALIDITY_VALUES = ("ok", "truncated", "phantom", "garbled", "not_math")
MAX_TAGS = 3


class QuotaExhaustedError(RuntimeError):
    """Raised when the provider reports an unrecoverable quota/billing problem."""


QUOTA_HINTS = (
    "insufficient",
    "quota",
    "balance",
    "arrears",
    "欠费",
    "余额",
    "额度",
    "配额",
)

SYSTEM_PROMPT = """你是数学系考研真题的「细粒度知识点打标 + 题目有效性审核」专家。对每道题完成两件事：

一、知识点打标：
1. 从给定的知识点词表中为每题选出 1 到 3 个最准确、最核心的知识点名称（可以是细粒度知识点名或其一级章节名）。
2. 只允许使用词表中完全一致的名称（或括号内给出的别名，别名会被自动归一），不要自造新标签。
3. 尊重原试卷科目：纯「数学分析」卷优先从数学分析词表选；纯「高等代数」卷优先从高等代数/空间解析几何词表选；综合卷按题目实际内容准确归入对应学科（常微分方程、概率论、复变函数、实变函数、微分几何、近世代数、初等数论等）。
4. 题干确实残缺到无法判断考点时，knowledge_tags 可以为空数组，并据实给出 validity。

二、题目有效性审核（validity 取值，四选一以外的值无效）：
- "ok"：题干是完整、自洽、可作答的真实数学题；
- "truncated"：题干明显截断（句子中断、缺少条件、问题不完整）；
- "phantom"：不是题目（章节标题、编辑说明句、模板残句、目录条目等）；
- "garbled"：公式或文字严重乱码、无法辨认题意；
- "not_math"：内容不是数学题（无关文本、重复水印等）。
validity_note 用不超过 30 字说明理由；validity 为 "ok" 时给空字符串。

【输出格式】
严格输出 JSON 数组，每项格式：
{"id": "题目ID", "knowledge_tags": ["名称1", "名称2"], "validity": "ok", "validity_note": ""}
不要输出任何额外说明文字。"""


def build_canonical_maps() -> tuple[set[str], dict[str, str], dict[str, list[dict]]]:
    """Return (canonical_names, alias -> canonical, subject -> grouped points)."""
    path = ds.DATA_DIR / "knowledge.json"
    if not path.exists():
        return set(), {}, {}
    knowledge = json.loads(path.read_text(encoding="utf-8"))
    canonical: set[str] = set()
    alias_map: dict[str, str] = {}
    grouped: dict[str, list[dict]] = {}
    for subject, points in knowledge.items():
        if subject == PENDING_KEY:
            continue
        for entry in points:
            name = entry.get("name")
            if not name:
                continue
            canonical.add(name)
            grouped.setdefault(subject, []).append(entry)
            for alias in entry.get("aliases", []):
                alias_map.setdefault(alias, name)
    return canonical, alias_map, grouped


def build_vocab_text(grouped: dict[str, list[dict]]) -> str:
    """Render the vocabulary grouped by subject and chapter (with aliases)."""
    sections: list[str] = []
    for subject, points in grouped.items():
        by_chapter: dict[str, list[dict]] = {}
        for entry in points:
            by_chapter.setdefault(entry.get("chapter", "未分组"), []).append(entry)
        lines = [f"# {subject}"]
        for chapter, entries in sorted(
            by_chapter.items(), key=lambda kv: min(e.get("order", 10**9) for e in kv[1])
        ):
            lines.append(f"## {chapter}")
            for entry in sorted(entries, key=lambda e: e.get("order", 10**9)):
                aliases = entry.get("aliases") or []
                if aliases:
                    lines.append(f"- {entry['name']}（别名：{'、'.join(aliases[:6])}）")
                else:
                    lines.append(f"- {entry['name']}")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def parse_json_array(text: str):
    t = text.strip()
    m = JSON_FENCE_RE.search(t)
    if m:
        t = m.group(1).strip()
    return json.loads(t, strict=False)


def normalize_tags(raw, canonical: set[str], alias_map: dict[str, str]) -> list[str]:
    """Whitelist + alias normalization + dedup + cap at MAX_TAGS."""
    if not isinstance(raw, list):
        return []
    result: list[str] = []
    for tag in raw:
        if not isinstance(tag, str):
            continue
        name = tag if tag in canonical else alias_map.get(tag)
        if name and name not in result and len(result) < MAX_TAGS:
            result.append(name)
    return result


def normalize_validity(raw) -> tuple[str, str]:
    if not isinstance(raw, str):
        return "unknown", ""
    value = raw.strip()
    if value not in VALIDITY_VALUES:
        return "unknown", ""
    return value, ""


def call_modelscope(api_key: str, model: str, prompt: str, max_retries: int = 4) -> str:
    from openai import OpenAI

    client = OpenAI(base_url=MODELSCOPE_BASE_URL, api_key=api_key, timeout=300.0)
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.0,
                max_tokens=16384,
            )
            content = resp.choices[0].message.content or ""
            if not content.strip():
                # Empty content usually means reasoning consumed all max_tokens;
                # treat as a retryable failure.
                raise ValueError("empty response content (reasoning may have exhausted max_tokens)")
            return content
        except Exception as e:
            msg = str(e)
            low = msg.lower()
            if any(h in low or h in msg for h in QUOTA_HINTS):
                # Billing/quota problems never recover by retrying: fail fast.
                raise QuotaExhaustedError(msg) from e
            if attempt == max_retries:
                raise
            wait = 15 if ("429" in msg or "503" in msg or "Too many requests" in msg) else 8
            print(f"  [ModelScope 重试 {attempt}/{max_retries}] {msg[:100]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def results_path(year: int) -> Path:
    return PARSED_DIR / f"kp_tag_results_{year}.json"


def report_path(year: int) -> Path:
    return PARSED_DIR / f"kp_validity_{year}.md"


def load_checkpoint(year: int) -> dict[str, dict]:
    p = results_path(year)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def save_checkpoint(year: int, results: dict[str, dict]) -> None:
    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    results_path(year).write_text(
        json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def write_validity_report(year: int, results: dict[str, dict]) -> None:
    """Aggregate non-ok validity results into a compact Markdown report."""
    flagged = {qid: r for qid, r in results.items() if r.get("validity") != "ok"}
    by_kind: dict[str, list[str]] = {}
    for qid, r in sorted(flagged.items()):
        by_kind.setdefault(r.get("validity", "unknown"), []).append(qid)
    lines = [
        f"# 知识点打标有效性审核报告（{year}）",
        "",
        f"- 已审核：{len(results)} 题；标记非 ok：{len(flagged)} 题",
    ]
    for kind in ("phantom", "truncated", "garbled", "not_math", "unknown"):
        qids = by_kind.get(kind, [])
        if qids:
            lines.append(f"- **{kind}**：{len(qids)} 题 → {'、'.join(qids)}")
    lines.append("")
    lines.append("| QID | validity | note |")
    lines.append("|---|---|---|")
    for qid, r in sorted(flagged.items()):
        note = str(r.get("validity_note", "")).replace("|", "\\|")
        lines.append(f"| {qid} | {r.get('validity', 'unknown')} | {note} |")
    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    report_path(year).write_text("\n".join(lines) + "\n", encoding="utf-8")


def select_pending(questions: list[dict], done: dict[str, dict], overwrite_existing: bool):
    pending: list[dict] = []
    stats = {"total": len(questions), "done_skipped": 0, "protected": 0, "pending": 0}
    for q in questions:
        qid = str(q.get("id", ""))
        if qid in done:
            stats["done_skipped"] += 1
            continue
        if q.get("knowledge_tags") and not overwrite_existing:
            stats["protected"] += 1
            continue
        pending.append(q)
        stats["pending"] += 1
    return pending, stats


def build_batch_prompt(batch: list[dict], vocab_text: str) -> str:
    parts = ["【知识点词表（canonical 名称；括号内为可用别名）】", vocab_text, "", "【待标注题目】"]
    for i, q in enumerate(batch, 1):
        score = q.get("score")
        score_str = f"{score} 分" if score else "分值未知"
        parts.append(f"### {i}. id={q['id']} | 科目={q.get('subject', '')} | 题号={q.get('qnum')} | {score_str}")
        parts.append((q.get("stem") or "").strip())
        parts.append("")
    return "\n".join(parts)


def merge_results(
    questions: list[dict],
    results: dict[str, dict],
    canonical: set[str],
    alias_map: dict[str, str],
    *,
    overwrite_existing: bool,
) -> int:
    """Write knowledge_tags from checkpoint results into questions; return change count."""
    changed = 0
    by_id = {str(q.get("id", "")): q for q in questions}
    for qid, result in results.items():
        q = by_id.get(qid)
        if q is None:
            continue
        tags = normalize_tags(result.get("knowledge_tags"), canonical, alias_map)
        if not tags:
            continue
        if q.get("knowledge_tags") and not overwrite_existing:
            continue
        if q.get("knowledge_tags") != tags:
            q["knowledge_tags"] = tags
            changed += 1
    return changed


def resolve_provider(args: argparse.Namespace) -> tuple[str, str, int]:
    """Return (api_key, model, mo_li_per_request)."""
    if args.provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 GEMINI_API_KEY，请检查 .env。")
        return api_key, args.model or "gemini-3.5-flash-lite", 0
    api_key = os.getenv("MODELSCOPE_API_KEY", "").strip()
    if not api_key or "粘贴" in api_key:
        raise SystemExit("未检测到有效的 MODELSCOPE_API_KEY，请检查 .env。")
    model = args.model or "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
    mo_li = 2 if "DeepSeek" in model or "GLM" in model else 1
    return api_key, model, mo_li


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="细粒度知识点打标 + 题目有效性审核（knowledge_tags 单一职责）")
    parser.add_argument("--year", type=int, required=True, help="指定年份目录，如 2024 / 2025")
    parser.add_argument("--provider", choices=["modelscope", "gemini"], default="modelscope")
    parser.add_argument("--model", default="", help="覆盖默认模型")
    parser.add_argument("--batch-size", type=int, default=25, help="每批题目数（每批一次 API 请求）")
    parser.add_argument("--max-batches", type=int, default=0, help="本次最多执行的批次数（0=不限，控制当日魔粒消耗）")
    parser.add_argument(
        "--max-consecutive-failures",
        type=int,
        default=2,
        help="连续失败批次数达到该值即截断本次运行（防止额度耗尽后空转重试）",
    )
    parser.add_argument("--overwrite-existing", action="store_true", help="覆盖已有非空 knowledge_tags")
    parser.add_argument("--apply-only", action="store_true", help="不调 API：仅把断点中的结果合并写回 questions.json")
    parser.add_argument("--dry-run", action="store_true", help="纯本地预演：不调 API、不写盘")
    parser.add_argument("--sleep", type=float, default=5.0, help="批次间隔秒数")
    parser.add_argument("--reset", action="store_true", help="清空该年份断点")
    return parser


def main(argv: list[str] | None = None) -> int:
    load_dotenv(ROOT / ".env")
    parser = build_parser()
    args = parser.parse_args(argv)

    year = args.year
    if year not in ds.list_data_years():
        raise SystemExit(f"未找到年份数据 data/{year}/questions.json")

    canonical, alias_map, grouped = build_canonical_maps()
    if not canonical:
        raise SystemExit("data/knowledge.json 不存在或为空")
    vocab_text = build_vocab_text(grouped)

    questions = ds.load_year_questions(year)
    done = {} if (args.reset and not args.dry_run) else load_checkpoint(year)
    if args.reset and args.dry_run:
        print("[dry-run] 已忽略 --reset。")
    pending, stats = select_pending(questions, done, args.overwrite_existing)

    batches = [pending[i : i + args.batch_size] for i in range(0, len(pending), args.batch_size)]
    print(
        f"年份：{year} | 总题数：{stats['total']} | 断点已完成：{stats['done_skipped']} | "
        f"已有标签受保护：{stats['protected']} | 待处理：{stats['pending']} | 批次数：{len(batches)}"
    )

    if args.dry_run:
        model = args.model or ("gemini-3.5-flash-lite" if args.provider == "gemini" else "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto")
        mo_li = 0 if args.provider == "gemini" else (2 if "DeepSeek" in model or "GLM" in model else 1)
        est = len(batches) * mo_li
        print(f"[dry-run] 预计请求数：{len(batches)}，预计消耗：约 {est} 魔粒；未调用模型、未写入任何文件。")
        if pending:
            sample = ", ".join(str(q.get("id", "")) for q in pending[:10])
            print(f"[dry-run] 待处理示例：{sample} ...")
        return 0

    if args.apply_only:
        changed = merge_results(questions, done, canonical, alias_map, overwrite_existing=True)
        if changed:
            ds.save_year_questions(year, questions)
            ds.rebuild_manifest()
            print(f"[apply-only] 已从断点合并 {changed} 题 knowledge_tags 并重建 manifest。")
        else:
            print("[apply-only] 断点无新增可合并结果，未写入。")
        write_validity_report(year, done)
        print(f"[apply-only] 有效性报告已刷新：{report_path(year).name}")
        return 0

    if not pending:
        print("无待处理题目。如需把已有断点写回 questions.json，请用 --apply-only。")
        write_validity_report(year, done)
        return 0

    api_key, model, mo_li = resolve_provider(args)
    caller = call_modelscope if args.provider == "modelscope" else call_gemini
    run_batches = batches if args.max_batches <= 0 else batches[: args.max_batches]
    print(
        f"后端：{args.provider} | 模型：{model} | 本次执行：{len(run_batches)}/{len(batches)} 批"
        f"（预计约 {len(run_batches) * mo_li} 魔粒）"
    )

    results = dict(done)
    total_calls = 0
    consecutive_failures = 0
    failed_batches = 0
    abort_reason = ""
    checkpoint_qids_before = len(results)
    for idx, batch in enumerate(run_batches, 1):
        prompt = build_batch_prompt(batch, vocab_text)
        print(f"[{idx}/{len(run_batches)}] 标注 {len(batch)} 题（累计请求 {total_calls + 1}）...")
        try:
            text = caller(api_key, model, prompt)
        except QuotaExhaustedError as e:
            abort_reason = f"额度/配额错误（{str(e)[:120]}）"
            break
        except Exception as e:
            consecutive_failures += 1
            failed_batches += 1
            # Never crash the whole run on transient rate limits / provider errors:
            # the checkpoint is already saved, failed batches rerun on next invocation.
            print(f"  ⚠ 本批调用失败（{str(e)[:120]}），跳过本批（重跑自动续传）。")
            if consecutive_failures >= args.max_consecutive_failures:
                abort_reason = (
                    f"连续 {consecutive_failures} 批调用失败（疑似额度耗尽或持续限流）"
                )
                break
            time.sleep(30)
            continue
        total_calls += 1
        consecutive_failures = 0
        try:
            parsed = parse_json_array(text)
        except (json.JSONDecodeError, ValueError) as e:
            consecutive_failures += 1
            failed_batches += 1
            print(f"  ⚠ 本批输出无法解析为 JSON（{e}），跳过本批（可重跑续传）。")
            if consecutive_failures >= args.max_consecutive_failures:
                abort_reason = f"连续 {consecutive_failures} 批输出无法解析"
                break
            continue
        if not isinstance(parsed, list):
            consecutive_failures += 1
            failed_batches += 1
            print("  ⚠ 本批输出不是 JSON 数组，跳过本批。")
            if consecutive_failures >= args.max_consecutive_failures:
                abort_reason = f"连续 {consecutive_failures} 批输出不是 JSON 数组"
                break
            continue

        batch_ids = {str(q.get("id", "")) for q in batch}
        seen: set[str] = set()
        got = 0
        for item in parsed:
            if not isinstance(item, dict):
                continue
            qid = str(item.get("id", ""))
            if qid not in batch_ids or qid in seen:
                continue
            seen.add(qid)
            validity, _ = normalize_validity(item.get("validity"))
            note = item.get("validity_note") if isinstance(item.get("validity_note"), str) else ""
            results[qid] = {
                "knowledge_tags": normalize_tags(item.get("knowledge_tags"), canonical, alias_map),
                "validity": validity,
                "validity_note": note,
            }
            got += 1

        missing = batch_ids - seen
        if missing:
            print(f"  ⚠ 本批 {len(missing)} 题未返回结果：{sorted(missing)[:5]}{' ...' if len(missing) > 5 else ''}")
        print(f"  完成 {got}/{len(batch)} 题 | 断点累计 {len(results)} 题")

        save_checkpoint(year, results)
        # Incremental write-back so a crash never loses completed batches.
        changed = merge_results(questions, {k: results[k] for k in seen}, canonical, alias_map,
                                overwrite_existing=args.overwrite_existing)
        if changed:
            ds.save_year_questions(year, questions)
            ds.rebuild_manifest()
        if idx < len(run_batches):
            time.sleep(args.sleep)

    write_validity_report(year, results)
    flagged = sum(1 for r in results.values() if r.get("validity") != "ok")
    new_results = len(results) - checkpoint_qids_before
    if abort_reason:
        remaining = len(pending) - new_results
        print(
            f"\n⛔ 本次运行已截断：{abort_reason}。\n"
            f"  断点已保存：{len(results)} 题（本次新增 {new_results}，跳过失败批 {failed_batches}）。\n"
            f"  剩余待处理约 {remaining} 题，未消耗任何已保存进度。\n"
            f"  额度恢复或限流缓解后直接重跑同一命令即可续传；断点写回可用 --apply-only。"
        )
        return 2
    print(
        f"收尾：断点 {len(results)} 题（本次新增 {new_results}） | 非ok标记 {flagged} 题 | 报告：{report_path(year).name}"
        f"\n如本次提前结束（--max-batches），明天直接重跑即可续传；断点写回可用 --apply-only。"
    )
    return 0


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


if __name__ == "__main__":
    sys.exit(main())
