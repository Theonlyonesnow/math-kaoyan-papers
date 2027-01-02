"""Generate AI solutions and knowledge_points for ZiiMath v3 sharded data store.

Reads/writes:
  data/<year>/questions.json
  data/<year>/solutions/{MA,HA,MIX}.json
  data/manifest.json
  data/knowledge.json
  _parsed/solve_fail_counts.json  (per-provider poison-pill skip tracker)

Never modifies or removes `human_solutions`. Only skips `incomplete` questions,
questions that already have an AI solution (unless `--overwrite`), or poison-pill
questions that failed >= `--max-fails` times on the same provider (unless `--include-skipped`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

ROOT = ds.ROOT
MODELSCOPE_BASE_URL = "https://api-inference.modelscope.cn/v1"
FAIL_TRACKER_PATH = ROOT / "_parsed" / "solve_fail_counts.json"

JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.I)
BLOCK_RE = re.compile(r"===QID:\s*([^\r\n=]+?)\s*===\s*(.*?)===END===", re.DOTALL)
# 同时兼容 ===DIFFICULTY=== 换行写值，以及 ===DIFFICULTY: 3=== 同行写值
SECTION_RE = re.compile(
    r"===\s*(DIFFICULTY|KNOWLEDGE_JSON|SOLUTION)(?:\s*[:：]\s*([^\r\n=]*?))?\s*===\s*"
)
UNESCAPED_LATEX_RE = re.compile(r'(?<!\\)\\(?![\\"\/])')

MODEL_AUTHOR_MAP: dict[str, str] = {
    "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto": "DeepSeek V4.1 Flash",
    "deepseek-ai/DeepSeek-V4.1-Flash-1214": "DeepSeek V4.1 Flash",
    "gemini-3.5-flash-lite": "Gemini 3.5 Flash Lite",
    "gemini-3.8-flash": "Gemini 3.8 Flash",
    "gemini-4-hydrogen": "Gemini 4 Hydrogen",
    "gemini-helium": "Gemini Helium",
    "deepseek-v4.1-flash-1214": "DeepSeek V4.1 Flash",
    "deepseek-flash": "DeepSeek V4.1 Flash",
}

SYSTEM_PROMPT = """你是数学系考研解题专家。请按顺序对每道题目给出严谨、完整、步骤清晰的参考解答，并提取每道题涉及的核心知识点（1～4 个）。

【解答内容结构要求】
每题 `===SOLUTION===` 正文请按以下小节组织：
- `#### 解法一（常规方法）`：给出严谨完整的考研满分步骤；
- `#### 解法二（若有明显不同的思路）`：仅在确实存在不同视角或更巧妙的方法时再写，**没有明显不同思路就不要硬凑，直接省略该小节**；
- `#### 拓展与思考`：精炼 2～4 行，点出同类通用套路、条件弱化后的反例或高阶联系。

【LaTeX 格式要求】
- 行内公式用 `$...$`（内侧无空格，中文与 `$` 留空格）
- 单行或独立块公式用 `$$...$$`，且每个 `$$` 块前后各空一行
- 多行公式/矩阵/cases 用 ```` ```math ````
- 禁用 `\\operatorname`、`\\rank`、`\\displaylimits`、`\\oiint`

【严格分隔符输出格式（禁止包裹在最外层 JSON 或代码块中）】
每道题严格按以下结构依次输出，必须以 `===END===` 结尾：

===QID: 这里原样填入题目的 id===
===DIFFICULTY===
3
===KNOWLEDGE_JSON===
[{"name": "知识点标准名", "brief": "一句话说明该知识点在本题中的用法"}]
===SOLUTION===
#### 解法一（常规方法）
...

#### 拓展与思考
...
===END===

要求：
1. `QID` 必须与输入中给出的 `id` 完全一致，不要增删或臆造；
2. `DIFFICULTY` 单独一行只写 1~5 的整数；
3. `KNOWLEDGE_JSON` 必须是合法的 JSON 数组（注意 LaTeX 反斜杠需双写 `\\\\`）；
4. `SOLUTION` 直接输出 Markdown + LaTeX，无需 JSON 转义；
5. 推导务必精炼直击要点，避免冗长重复的废话。"""


class MagicubesExhaustedError(RuntimeError):
    """Raised when ModelScope daily Magicubes are exhausted (HTTP 409)."""


def friendly_model_name(model_id: str) -> str:
    if model_id in MODEL_AUTHOR_MAP:
        return MODEL_AUTHOR_MAP[model_id]
    short = model_id.split("/")[-1].split(":")[0]
    short = re.sub(r"-\d{4,}$", "", short)
    return short.replace("-", " ").strip() or model_id


def load_fail_counts() -> dict[str, dict[str, int]]:
    if not FAIL_TRACKER_PATH.exists():
        return {}
    try:
        data = json.loads(FAIL_TRACKER_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_fail_counts(data: dict[str, dict[str, int]]) -> None:
    FAIL_TRACKER_PATH.parent.mkdir(parents=True, exist_ok=True)
    FAIL_TRACKER_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def print_stats() -> None:
    manifest = ds.rebuild_manifest()
    grand = manifest["totals"]
    comp = grand["complete"]
    sol = grand["solved"]
    unsol = comp - sol
    pct = (sol / comp * 100) if comp else 0.0

    print("=== ZiiMath v3 解答进度统计 ===")
    print(
        f"总计：已解答 {sol} / 完整 {comp}（{pct:.1f}%）"
        f" | 含人工解答 {grand['human_solved']} | 含 AI 解答 {grand['ai_solved']}"
        f" | 未解答 {unsol} | 回忆不全 {grand['incomplete']} | 全库 {grand['total']}"
    )

    print("\n【按科目】")
    print(f"{'科目':<18} {'已解':>5} {'人工':>5} {'AI':>5} {'完整':>6} {'进度':>7} {'未解':>5} {'残缺':>5}")
    for subj, st in sorted(manifest["subjects"].items(), key=lambda kv: (-kv[1]["complete"], kv[0])):
        c = st["complete"]
        s = st["solved"]
        p = (s / c * 100) if c else 0.0
        print(
            f"{subj:<18} {s:>5} {st['human_solved']:>5} {st['ai_solved']:>5} "
            f"{c:>6} {p:>6.1f}% {c - s:>5} {st['incomplete']:>5}"
        )

    taxonomy: dict[str, list[str]] = {}
    if ds.TAXONOMY_PATH.exists():
        taxonomy = json.loads(ds.TAXONOMY_PATH.read_text(encoding="utf-8"))

    all_qs, _ = ds.load_all_questions_and_solutions()
    by_topic: dict[str, dict[str, int]] = defaultdict(
        lambda: {"solved": 0, "human": 0, "ai": 0, "complete": 0, "inc": 0}
    )
    for q in all_qs:
        for t in q.get("topics") or ["待分类"]:
            if q.get("incomplete"):
                by_topic[t]["inc"] += 1
            else:
                by_topic[t]["complete"] += 1
                if q.get("has_solution"):
                    by_topic[t]["solved"] += 1
            if q.get("has_human_solution"):
                by_topic[t]["human"] += 1
            if q.get("has_ai_solution"):
                by_topic[t]["ai"] += 1

    print("\n【按考点】")
    for cat, topics in taxonomy.items():
        print(f"\n  [{cat}]")
        print(f"  {'考点':<22} {'已解':>5} {'人工':>5} {'AI':>5} {'完整':>6} {'进度':>7} {'未解':>5} {'残缺':>5}")
        for t in topics:
            st = by_topic.get(t)
            if not st or (st["complete"] == 0 and st["inc"] == 0):
                continue
            c = st["complete"]
            s = st["solved"]
            p = (s / c * 100) if c else 0.0
            print(
                f"  {t:<22} {s:>5} {st['human']:>5} {st['ai']:>5} "
                f"{c:>6} {p:>6.1f}% {c - s:>5} {st['inc']:>5}"
            )


def build_alias_map(knowledge: dict) -> tuple[dict[str, str], dict[str, str]]:
    alias_to_canon: dict[str, str] = {}
    canon_to_subj: dict[str, str] = {}
    for subj, entries in knowledge.items():
        if subj == "pending_knowledge" or not isinstance(entries, list):
            continue
        for entry in entries:
            canon = entry["name"].strip()
            canon_to_subj[canon] = subj
            alias_to_canon[canon.lower()] = canon
            for al in entry.get("aliases", []):
                alias_to_canon[al.strip().lower()] = canon
    return alias_to_canon, canon_to_subj


def normalize_knowledge_points(
    raw_kps: list[dict],
    alias_to_canon: dict[str, str],
    pending_list: list[dict],
    qid: str,
    subject: str,
) -> list[dict]:
    pending_names = {p["name"] for p in pending_list}
    normalized: list[dict] = []
    seen_canon: set[str] = set()
    for item in raw_kps:
        if not isinstance(item, dict):
            continue
        raw_name = str(item.get("name", "")).strip()
        brief = str(item.get("brief", "")).strip()
        if not raw_name:
            continue
        canon = alias_to_canon.get(raw_name.lower())
        final_name = canon or raw_name
        if final_name in seen_canon:
            continue
        seen_canon.add(final_name)
        normalized.append({"name": final_name, "brief": brief})
        if not canon and raw_name not in pending_names:
            pending_list.append(
                {"name": raw_name, "subject": subject, "first_seen_in": qid, "brief": brief}
            )
            pending_names.add(raw_name)
    return normalized


def parse_json_array(text: str) -> list[dict]:
    t = text.strip()
    m = JSON_FENCE_RE.search(t)
    if m:
        t = m.group(1).strip()
    if not t:
        return []
    try:
        data = json.loads(t, strict=False)
    except json.JSONDecodeError:
        # 自动修复未双转义的 LaTeX 反斜杠（如 \lim, \to, \alpha, \frac）
        fixed = UNESCAPED_LATEX_RE.sub(r"\\\\", t)
        data = json.loads(fixed, strict=False)
    return data if isinstance(data, list) else []


def parse_difficulty(text: str) -> int | None:
    m = re.search(r"[1-5]", text.strip())
    return int(m.group(0)) if m else None


def parse_batch_output(raw: str) -> list[dict]:
    results: list[dict] = []
    for match in BLOCK_RE.finditer(raw):
        qid = match.group(1).strip().strip("`\"' ")
        body = match.group(2)

        parts = SECTION_RE.split(body)
        sections: dict[str, str] = {}
        # SECTION_RE 有 2 个捕获组，split 后每段步长为 3: (sec_name, inline_val, sec_body)
        for i in range(1, len(parts) - 2, 3):
            sec_name = parts[i].strip()
            inline_val = (parts[i + 1] or "").strip()
            sec_body = (parts[i + 2] or "").strip()
            sections[sec_name] = (
                f"{inline_val}\n{sec_body}".strip() if inline_val else sec_body
            )

        sol = sections.get("SOLUTION", "").strip()
        if not sol:
            print(f"  [警告] {qid} 的 ===SOLUTION=== 为空，跳过该题")
            continue

        raw_kp_str = sections.get("KNOWLEDGE_JSON", "")
        kps: list[dict] = []
        if raw_kp_str:
            try:
                kps = parse_json_array(raw_kp_str)
            except Exception as exc:
                print(f"  [警告] {qid} 的 KNOWLEDGE_JSON 解析失败（保留解答，知识点置空）：{exc}")

        diff = parse_difficulty(sections.get("DIFFICULTY", ""))
        results.append(
            {
                "id": qid,
                "solution": sol,
                "knowledge_points": kps,
                "difficulty": diff,
            }
        )
    return results


def call_modelscope(api_key: str, model: str, prompt: str, max_retries: int = 8) -> tuple[str, str]:
    from openai import OpenAI

    base_url = os.getenv("CUSTOM_BASE_URL", "").strip() or MODELSCOPE_BASE_URL
    client = OpenAI(base_url=base_url, api_key=api_key, timeout=240.0)
    backoff = [15, 25, 40, 60, 60, 60, 60]
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=32768,
            )
            choice = resp.choices[0]
            return choice.message.content or "", choice.finish_reason or ""
        except Exception as e:
            msg = str(e)
            if any(k in msg for k in ("409", "Magicubes are unavailable", "FreeTierOnly", "AllocationQuota", "Free quota exhausted", "insufficient_quota", "Arrearage")):
                raise MagicubesExhaustedError("免费额度已用完，已安全停机。") from e
            if attempt == max_retries:
                raise
            is_rate = "429" in msg or "503" in msg or "Too many requests" in msg
            wait = backoff[min(attempt - 1, len(backoff) - 1)] if is_rate else 8
            print(f"  [ModelScope 重试 {attempt}/{max_retries}] {msg[:80]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def call_gemini(api_key: str, model: str, prompt: str, max_retries: int = 6) -> tuple[str, str]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.2,
        max_output_tokens=16384,
    )
    backoff = [15, 25, 40, 60, 60]
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.models.generate_content(model=model, contents=prompt, config=cfg)
            finish_reason = ""
            if getattr(resp, "candidates", None):
                fr = getattr(resp.candidates[0], "finish_reason", None)
                if fr is not None:
                    fr_str = str(fr).lower()
                    finish_reason = "length" if "max_tokens" in fr_str else fr_str
            return resp.text or "", finish_reason
        except Exception as e:
            msg = str(e)
            if attempt == max_retries:
                raise
            is_rate = "429" in msg or "503" in msg or "RESOURCE_EXHAUSTED" in msg
            wait = backoff[min(attempt - 1, len(backoff) - 1)] if is_rate else 8
            print(f"  [Gemini 重试 {attempt}/{max_retries}] {msg[:80]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def build_batch_prompt(canon_list: list[str], batch: list[dict]) -> str:
    header = (
        f"已知标准知识点词表（请优先复用）：{json.dumps(canon_list, ensure_ascii=False)}\n\n"
        f"下面共有 {len(batch)} 道题，请严格按顺序为每一道题输出完整的分隔符块"
        "（每道题都必须包含 ===QID: ...===、===DIFFICULTY===、===KNOWLEDGE_JSON===、===SOLUTION===、===END===）。\n"
    )
    items: list[str] = []
    for idx, q in enumerate(batch, 1):
        items.append(
            f"\n--- 第 {idx} 题 ---\n"
            f"id: {q['id']}\n"
            f"科目：{q.get('subject')}\n"
            f"学校：{q.get('school')}\n"
            f"题干：\n{q.get('stem')}"
        )
    return header + "\n".join(items)


def _qnum_sort_key(q: dict) -> tuple[int, str, str, int, str]:
    raw_qnum = str(q.get("qnum") or "")
    m = re.search(r"(\d+)", raw_qnum)
    num = int(m.group(1)) if m else 9999
    return (
        -int(q.get("year") or 0),
        str(q.get("school_code") or q.get("school") or ""),
        str(q.get("subject_code") or q.get("subject") or ""),
        num,
        str(q.get("id") or ""),
    )


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description="批量为单题生成 AI 参考解答并写入 v3 分片结构")
    parser.add_argument("--provider", choices=["modelscope", "gemini"], default="modelscope")
    parser.add_argument("--model", default="", help="覆盖默认模型")
    parser.add_argument("--topic", default="", help="仅处理包含该考点的题目，如 一致连续")
    parser.add_argument("--school", default="", help="仅处理指定学校（支持中文名或英文代码）")
    parser.add_argument("--year", type=int, default=0, help="仅处理指定年份")
    parser.add_argument("--limit", type=int, default=4, help="本次最多处理题数（默认 4，0 表示不限）")
    parser.add_argument("--batch-size", type=int, default=4, help="单次请求打包题数（默认 4）")
    parser.add_argument("--sleep", type=float, default=4.0, help="批次间等待秒数")
    parser.add_argument("--max-fails", type=int, default=2, help="同 provider 连续失败达此次数后自动跳过（默认 2）")
    parser.add_argument("--include-skipped", action="store_true", help="忽略失败跳过表，强制重试毒丸题")
    parser.add_argument("--reset-fails", action="store_true", help="清空当前 provider 的失败记录")
    parser.add_argument("--overwrite", action="store_true", help="覆盖同模型 AI 解答（绝不修改人工解答）")
    parser.add_argument("--stats", action="store_true", help="仅打印解答进度统计（不调用 API）")
    args = parser.parse_args()

    if args.stats:
        print_stats()
        return

    batch_size = max(1, args.batch_size)

    if args.provider == "modelscope":
        api_key = (os.getenv("CUSTOM_API_KEY") or os.getenv("MODELSCOPE_API_KEY") or "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 CUSTOM_API_KEY / MODELSCOPE_API_KEY，请检查 .env。")
        model = args.model or "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
    else:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 GEMINI_API_KEY，请检查 .env。")
        model = args.model or "gemini-3.8-flash"

    fail_all = load_fail_counts()
    if args.reset_fails:
        fail_all[args.provider] = {}
        save_fail_counts(fail_all)
        print(f"已清空 {args.provider} 的失败跳过记录。")
    prov_fails: dict[str, int] = fail_all.setdefault(args.provider, {})

    knowledge = json.loads(ds.KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    alias_to_canon, _ = build_alias_map(knowledge)
    pending_knowledge: list[dict] = knowledge.setdefault("pending_knowledge", [])
    canon_list = sorted({v for v in alias_to_canon.values()})

    years = [args.year] if args.year else ds.list_data_years()
    year_questions: dict[int, list[dict]] = {}
    year_packs: dict[int, dict[str, dict[str, dict]]] = {}
    touched_shards: dict[int, set[str]] = defaultdict(set)
    candidates: list[dict] = []
    skipped_poison = 0

    school_filter = args.school.strip().lower()
    for y in years:
        qs = ds.load_year_questions(y)
        packs = ds.load_year_solutions(y)
        year_questions[y] = qs
        year_packs[y] = packs
        for q in qs:
            if q.get("incomplete"):
                continue
            if args.topic and args.topic not in (q.get("topics") or []):
                continue
            if school_filter:
                if (
                    school_filter not in str(q.get("school", "")).lower()
                    and school_filter != str(q.get("school_code", "")).lower()
                ):
                    continue
            _, entry = ds.find_solution_shard(q, packs)
            ai_list = (entry or {}).get("ai_solutions") or []
            if ai_list and not args.overwrite:
                continue
            if not args.include_skipped and prov_fails.get(q["id"], 0) >= args.max_fails:
                skipped_poison += 1
                continue
            candidates.append(q)

    candidates.sort(key=_qnum_sort_key)

    if args.limit > 0:
        candidates = candidates[: args.limit]

    batches = [candidates[i : i + batch_size] for i in range(0, len(candidates), batch_size)]
    print(
        f"后端：{args.provider} | 模型：{model} | 待解答：{len(candidates)} 题 | "
        f"批大小：{batch_size} | 共 {len(batches)} 批"
        + (f"（已自动绕过 {skipped_poison} 道 {args.provider} 屡次截断的毒丸题）" if skipped_poison else "")
    )
    if not candidates:
        return

    author = friendly_model_name(model)
    total_saved = 0
    stop_reason = ""

    for b_idx, batch in enumerate(batches, 1):
        batch_map = {q["id"]: q for q in batch}
        print(f"\n[批次 {b_idx}/{len(batches)}] 打包 {len(batch)} 题：{', '.join(batch_map.keys())}")
        prompt = build_batch_prompt(canon_list, batch)

        try:
            raw, finish_reason = (
                call_modelscope(api_key, model, prompt)
                if args.provider == "modelscope"
                else call_gemini(api_key, model, prompt)
            )
        except MagicubesExhaustedError:
            stop_reason = "魔粒已用完，已安全停机"
            break
        except Exception as exc:
            stop_reason = f"接口持续异常（{str(exc)[:100]}），已安全停机"
            break

        if finish_reason == "length":
            print(
                "  [警告] 触发 finish_reason=length（输出被截断），"
                "将尽量保存已完成 ===END=== 的题目，其余记录失败次数以便自动绕过！"
            )

        parsed = parse_batch_output(raw)
        saved_ids: list[str] = []
        touched_years: set[int] = set()
        now_iso = datetime.now().astimezone().isoformat(timespec="seconds")

        for item in parsed:
            qid = item["id"]
            if qid not in batch_map:
                print(f"  [警告] 返回了未知/非本批 QID：{qid}，忽略")
                continue
            q = batch_map[qid]
            y = int(q["year"])
            packs = year_packs[y]
            shard_id, located_entry = ds.find_solution_shard(q, packs)
            kps = normalize_knowledge_points(
                item["knowledge_points"],
                alias_to_canon,
                pending_knowledge,
                qid,
                q.get("subject", ""),
            )

            existing = located_entry or {
                "human_solutions": [],
                "ai_solutions": [],
                "knowledge_points": [],
                "difficulty": None,
            }
            human_sols = existing.get("human_solutions") or []
            ai_sols = list(existing.get("ai_solutions") or [])
            new_ai_obj = {
                "model": model,
                "author": author,
                "solved_at": now_iso,
                "verified": False,
                "content": item["solution"],
            }
            if args.overwrite:
                replaced = False
                for idx_a, old_a in enumerate(ai_sols):
                    if old_a.get("model") == model:
                        ai_sols[idx_a] = new_ai_obj
                        replaced = True
                        break
                if not replaced:
                    ai_sols.append(new_ai_obj)
            else:
                ai_sols.append(new_ai_obj)

            existing["human_solutions"] = human_sols
            existing["ai_solutions"] = ai_sols
            existing["knowledge_points"] = kps or existing.get("knowledge_points") or []
            if item["difficulty"] is not None:
                existing["difficulty"] = item["difficulty"]
            if not shard_id:
                shard_id = ds.assign_solution_shard(
                    q, packs, year_questions[y], existing
                )
            else:
                q["solution_shard"] = shard_id
            pack_map = packs.setdefault(shard_id, {})
            pack_map[qid] = existing

            q["has_human_solution"] = bool(human_sols)
            q["has_ai_solution"] = bool(ai_sols)
            q["has_solution"] = bool(human_sols or ai_sols)
            q["verified"] = ds.entry_is_verified(existing)
            q["difficulty"] = existing.get("difficulty")

            prov_fails.pop(qid, None)
            touched_years.add(y)
            touched_shards[y].add(shard_id)
            saved_ids.append(qid)
            print(f"  ✓ {qid} | 难度 {item['difficulty']} | 知识点：{[k['name'] for k in kps]}")

        if saved_ids:
            for y in touched_years:
                ds.save_year_solutions(
                    y, year_packs[y], changed_shards=touched_shards[y]
                )
                ds.save_year_questions(y, year_questions[y])
            ds.KNOWLEDGE_PATH.write_text(
                json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            ds.rebuild_manifest()
            total_saved += len(saved_ids)

        missing_ids = [qid for qid in batch_map if qid not in saved_ids]
        if missing_ids:
            for mid in missing_ids:
                prov_fails[mid] = prov_fails.get(mid, 0) + 1
            save_fail_counts(fail_all)
            print(f"  [提示] 本批未完成 {len(missing_ids)} 题（已记失败次数）：{missing_ids}")
        elif saved_ids:
            save_fail_counts(fail_all)

        if b_idx < len(batches):
            time.sleep(args.sleep)

    prefix = f"{stop_reason}！" if stop_reason else "处理完毕！"
    print(
        f"\n{prefix}本次共保存 {total_saved}/{len(candidates)} 题。"
        "请接着运行：.\\.venv\\Scripts\\python.exe scripts/pipeline/build_pages.py"
    )


if __name__ == "__main__":
    main()
