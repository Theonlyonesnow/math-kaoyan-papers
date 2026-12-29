"""Template script: generate AI solutions and knowledge_points for data/questions.json.

NOTE: Ready to use when you want to generate solutions. Do NOT run blindly across
all 1500+ questions—always test with `--topic 一致连续 --limit 5` first!
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = ROOT / "data" / "questions.json"
KNOWLEDGE_PATH = ROOT / "data" / "knowledge.json"
MODELSCOPE_BASE_URL = "https://api-inference.modelscope.cn/v1"
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.I)

SYSTEM_PROMPT = """你是数学系考研解题专家。请给出严谨、完整、步骤清晰的参考解答，并提取本题涉及的核心知识点（1～4 个）。

【LaTeX 格式要求】
- 行内公式用 `$...$`（内侧无空格，中文与 `$` 留空格）
- 单行块公式用 `$$...$$`，多行公式/矩阵/cases 用 ```` ```math ````
- 禁用 `\\operatorname`、`\\rank`、`\\displaylimits`、`\\oiint`

【严格 JSON 输出格式】
只输出一个合法 JSON 对象，不要包含任何额外文字：
{
  "solution": "完整参考解答（Markdown + LaTeX）",
  "knowledge_points": [
    {"name": "知识点标准名", "brief": "一句话说明该知识点在本题中的用法"}
  ],
  "difficulty": 3
}
其中 difficulty 为 1~5 的整数。"""


def build_alias_map(knowledge: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Return (alias_or_name -> canonical_name, canonical_name -> subject)."""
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
    """Normalize names via aliases; log unseen names to pending_knowledge."""
    pending_names = {p["name"] for p in pending_list}
    normalized: list[dict] = []
    for item in raw_kps:
        if not isinstance(item, dict):
            continue
        raw_name = str(item.get("name", "")).strip()
        brief = str(item.get("brief", "")).strip()
        if not raw_name:
            continue
        canon = alias_to_canon.get(raw_name.lower())
        if canon:
            normalized.append({"name": canon, "brief": brief})
        else:
            normalized.append({"name": raw_name, "brief": brief})
            if raw_name not in pending_names:
                pending_list.append(
                    {"name": raw_name, "subject": subject, "first_seen_in": qid, "brief": brief}
                )
                pending_names.add(raw_name)
    return normalized


def parse_json_obj(text: str) -> dict:
    t = text.strip()
    m = JSON_FENCE_RE.search(t)
    if m:
        t = m.group(1).strip()
    return json.loads(t, strict=False)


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
                temperature=0.2,
                max_tokens=8192,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            msg = str(e)
            if attempt == max_retries:
                raise
            wait = 12 if ("429" in msg or "503" in msg or "Too many requests" in msg) else 5
            print(f"  [ModelScope 重试 {attempt}/{max_retries}] {msg[:80]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def call_gemini(api_key: str, model: str, prompt: str, max_retries: int = 4) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.2,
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
            print(f"  [Gemini 重试 {attempt}/{max_retries}] {msg[:80]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description="为单题生成 AI 参考解答并提取关联知识点（模板脚本）")
    parser.add_argument("--provider", choices=["modelscope", "gemini"], default="modelscope")
    parser.add_argument("--model", default="", help="覆盖默认模型")
    parser.add_argument("--topic", default="", help="仅处理包含该考点的题目，如 一致连续")
    parser.add_argument("--school", default="", help="仅处理指定学校的题目")
    parser.add_argument("--limit", type=int, default=5, help="本次最多处理题数（默认 5，防误刷额度）")
    parser.add_argument("--sleep", type=float, default=3.0)
    parser.add_argument("--overwrite", action="store_true", help="重新生成已有解答的题目")
    args = parser.parse_args()

    if args.provider == "modelscope":
        api_key = os.getenv("MODELSCOPE_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 MODELSCOPE_API_KEY，请检查 .env。")
        model = args.model or "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
    else:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("未检测到有效的 GEMINI_API_KEY，请检查 .env。")
        model = args.model or "gemini-3.5-flash-lite"

    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    knowledge = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    alias_to_canon, _ = build_alias_map(knowledge)
    pending_knowledge: list[dict] = knowledge.setdefault("pending_knowledge", [])
    canon_list = sorted({v for v in alias_to_canon.values()})

    candidates = []
    for q in questions:
        if q.get("incomplete"):
            continue
        if q.get("ai_solution") and not args.overwrite:
            continue
        if args.topic and args.topic not in (q.get("topics") or []):
            continue
        if args.school and args.school not in q.get("school", ""):
            continue
        candidates.append(q)

    if args.limit > 0:
        candidates = candidates[: args.limit]

    print(f"后端：{args.provider} | 模型：{model} | 本次待解答：{len(candidates)} 题（已自动跳过 incomplete 题）")
    if not candidates:
        return

    for idx, q in enumerate(candidates, 1):
        qid = q["id"]
        print(f"[{idx}/{len(candidates)}] 解答 {qid} ({q.get('subject')} · {','.join(q.get('topics', []))})...")
        prompt = (
            f"已知标准知识点词表（请优先复用）：{json.dumps(canon_list, ensure_ascii=False)}\n\n"
            f"科目：{q.get('subject')}\n学校：{q.get('school')}\n题干：\n{q.get('stem')}"
        )
        raw = (
            call_modelscope(api_key, model, prompt)
            if args.provider == "modelscope"
            else call_gemini(api_key, model, prompt)
        )
        try:
            obj = parse_json_obj(raw)
        except Exception as exc:
            print(f"  [警告] JSON 解析失败，跳过本题：{exc}")
            continue

        sol = str(obj.get("solution", "")).strip()
        if not sol:
            print("  [警告] 返回 solution 为空，跳过本题")
            continue

        kps = normalize_knowledge_points(
            obj.get("knowledge_points") or [],
            alias_to_canon,
            pending_knowledge,
            qid,
            q.get("subject", ""),
        )
        q["ai_solution"] = sol
        q["knowledge_points"] = kps
        q["difficulty"] = obj.get("difficulty")

        # Checkpoint write after each question
        QUESTIONS_PATH.write_text(json.dumps(questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        KNOWLEDGE_PATH.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  完成！提取知识点：{[k['name'] for k in kps]}")

        if idx < len(candidates):
            time.sleep(args.sleep)

    print("处理完毕！请接着运行：.\\.venv\\Scripts\\python.exe scripts/build_pages.py")


if __name__ == "__main__":
    main()
