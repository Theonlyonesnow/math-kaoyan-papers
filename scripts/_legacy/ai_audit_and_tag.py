from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
QUESTIONS_PATH = ROOT / "data" / "questions.json"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
AUDIT_REPORT = ROOT / "_parsed" / "ai_audit_report.md"
AUDIT_DONE = ROOT / "_parsed" / "ai_audit_done.json"

JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.I)


def extract_json(text: str):
    text = text.strip()
    m = JSON_FENCE_RE.search(text)
    if m:
        text = m.group(1).strip()
    return json.loads(text)


def call_gemini(
    client: genai.Client,
    model: str,
    prompt: str,
    system_instruction: str,
    json_mode: bool = False,
    max_retries: int = 3,
) -> str:
    cfg = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.1,
        response_mime_type="application/json" if json_mode else "text/plain",
    )
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=prompt,
                config=cfg,
            )
            return resp.text or ""
        except Exception as e:
            msg = str(e)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "quota" in msg.lower():
                wait = 25 * (2 ** (attempt - 1))
                print(f"  [限速 429] 第 {attempt}/{max_retries} 次重试，等待 {wait}s...")
                if attempt == max_retries:
                    raise RuntimeError(
                        "触发免费层限速或每日额度已用完，进度已保存，明天重跑可断点续传。"
                    ) from e
                time.sleep(wait)
            else:
                if attempt == max_retries:
                    raise
                print(f"  [请求异常] {msg[:120]}，5s 后重试 ({attempt}/{max_retries})...")
                time.sleep(5)
    raise RuntimeError("Unreachable")


def flatten_taxonomy(tax: dict) -> tuple[dict[str, list[str]], set[str]]:
    by_subj: dict[str, list[str]] = {}
    all_tags: set[str] = set()
    for subj, tags in tax.items():
        if isinstance(tags, list):
            by_subj[subj] = tags
            all_tags.update(tags)
        elif isinstance(tags, dict):
            sub_list = list(tags.keys())
            by_subj[subj] = sub_list
            all_tags.update(sub_list)
    return by_subj, all_tags


def mode_tag(client: genai.Client, args: argparse.Namespace) -> None:
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    by_subj, all_tags = flatten_taxonomy(tax)
    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))

    targets = [
        q for q in questions if q.get("topics") == ["待分类"] or "待分类" in q.get("topics", [])
    ]
    if args.limit > 0:
        targets = targets[: args.limit]

    print(f"共找到 {len(targets)} 道待分类题目（总题数 {len(questions)}）")
    if not targets:
        return

    sys_inst = (
        "你是数学系考研真题分类助手。只允许从给定的标准考点列表中选择 1 到 3 个最贴合的标签，"
        "严格输出 JSON 数组，每项格式为 {\"id\": \"...\", \"topics\": [\"...\", ...]}，不要输出任何额外解释。"
    )
    allowed_desc = json.dumps(by_subj, ensure_ascii=False, indent=2)

    batches = [
        targets[i : i + args.batch_size]
        for i in range(0, len(targets), args.batch_size)
    ]
    id_to_q = {q["id"]: q for q in questions}
    updated_total = 0

    for idx, batch in enumerate(batches, 1):
        items = [
            {
                "id": q["id"],
                "subject": q.get("subject", ""),
                "stem": q.get("stem", "")[:800],
            }
            for q in batch
        ]
        prompt = (
            f"标准考点表：\n{allowed_desc}\n\n"
            f"请为以下题目分类（必须只用标准考点表里的确切名称）：\n"
            f"{json.dumps(items, ensure_ascii=False)}"
        )
        print(f"[{idx}/{len(batches)}] 正在分类 {len(batch)} 题...")
        if args.dry_run:
            continue

        raw = call_gemini(client, args.model, prompt, sys_inst, json_mode=True)
        parsed = extract_json(raw)
        if not isinstance(parsed, list):
            print("  [警告] 返回非列表 JSON，跳过本批")
            continue

        batch_updated = 0
        for row in parsed:
            qid = row.get("id")
            tags = [t for t in row.get("topics", []) if t in all_tags]
            if qid in id_to_q and tags:
                id_to_q[qid]["topics"] = tags
                batch_updated += 1
        updated_total += batch_updated

        # 每批断点保存
        QUESTIONS_PATH.write_text(
            json.dumps(questions, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"  已更新 {batch_updated}/{len(batch)} 题（累计 {updated_total}）")

        if idx < len(batches):
            time.sleep(args.sleep)

    print(f"\n分类完成，累计更新 {updated_total} 题。如需同步网页，记得运行: python scripts/build_topic_pages.py")


def mode_audit(client: genai.Client, args: argparse.Namespace) -> None:
    files = sorted(
        p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md"
    )
    if args.files:
        keys = [k.strip() for k in args.files.split(",") if k.strip()]
        files = [p for p in files if any(k in p.as_posix() for k in keys)]

    AUDIT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    done: set[str] = set()
    if AUDIT_DONE.exists() and not args.files:
        done = set(json.loads(AUDIT_DONE.read_text(encoding="utf-8")))

    pending = [p for p in files if p.relative_to(ROOT).as_posix() not in done]
    if args.limit > 0:
        pending = pending[: args.limit]

    print(f"待精校文件数：{len(pending)}（本次过滤匹配 {len(files)} 份）")
    if not pending:
        return

    if not AUDIT_REPORT.exists():
        AUDIT_REPORT.write_text(
            "# AI OCR 精校建议报告\n\n"
            "> 本报告仅列出可疑错误，**不会直接修改原 `.md` 文件**；请对照原 PDF 确认后再改。\n\n",
            encoding="utf-8",
        )

    sys_inst = (
        "你是极其严谨的数学系考研试卷校对专家。请逐题排查这份由 MinerU OCR 转换的 Markdown 试卷，"
        "重点找出：1) 丢 \\to 或符号错（如 x \\infty、r \\to 0^+、f(x)-\\infty）；"
        "2) 中文被误识为乱码 LaTeX（如 \\mathcal{A}\\bar{A}...）；"
        "3) 字母/下标/数字/矩阵明显错误；4) 题号粘连或误标标题；"
        "5) 串入其他科目整份试卷；6) 明显残缺/回忆不全的题目。"
        "不要重新解答题目，只输出 JSON 数组，每项格式："
        "{\"qnum\": \"题号\", \"original\": \"原文关键片段\", \"suggestion\": \"建议修正\", \"reason\": \"简短原因\"}。"
        "如果没有明显错误，输出 []。"
    )

    for idx, p in enumerate(pending, 1):
        rel = p.relative_to(ROOT).as_posix()
        content = p.read_text(encoding="utf-8")
        print(f"[{idx}/{len(pending)}] 正在精校：{rel}（{len(content)} 字符）...")
        if args.dry_run:
            continue

        prompt = f"文件路径：{rel}\n\n```markdown\n{content}\n```"
        raw = call_gemini(client, args.model, prompt, sys_inst, json_mode=True)
        try:
            issues = extract_json(raw)
        except Exception:
            print(f"  [警告] JSON 解析失败，原始内容已跳过")
            issues = []

        lines = [f"## `{rel}`（发现 {len(issues)} 处可疑）", ""]
        if issues:
            lines.append("| 题号 | 原文片段 | 建议修正 | 原因 |")
            lines.append("| :--- | :--- | :--- | :--- |")
            for it in issues:
                q = str(it.get("qnum", "")).replace("|", "\\|").replace("\n", " ")
                o = str(it.get("original", "")).replace("|", "\\|").replace("\n", " ")
                s = str(it.get("suggestion", "")).replace("|", "\\|").replace("\n", " ")
                r = str(it.get("reason", "")).replace("|", "\\|").replace("\n", " ")
                lines.append(f"| {q} | {o} | {s} | {r} |")
        else:
            lines.append("未发现明显 OCR / 语义问题。")
        lines.append("")

        with AUDIT_REPORT.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        if not args.files:
            done.add(rel)
            AUDIT_DONE.write_text(
                json.dumps(sorted(done), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        print(f"  发现 {len(issues)} 处可疑，已追加至 {AUDIT_REPORT}")

        if idx < len(pending):
            time.sleep(args.sleep)


def main() -> None:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or "这里填" in api_key or "粘贴" in api_key:
        raise SystemExit("未在 .env 中检测到有效的 GEMINI_API_KEY，请先填写后再运行。")

    parser = argparse.ArgumentParser(description="使用免费 Gemini API 进行精校与补标")
    parser.add_argument("--mode", choices=["tag", "audit"], required=True)
    parser.add_argument("--model", default="gemini-3.8-flash", help="例如 gemini-3.8-flash / gemini-3.5-flash-lite / gemini-4-hydrogen")
    parser.add_argument("--files", default="", help="audit 模式下按关键词过滤文件，逗号分隔")
    parser.add_argument("--batch-size", type=int, default=20)
    parser.add_argument("--sleep", type=float, default=13.0, help="请求间隔秒数，避免免费层 5 RPM 限速")
    parser.add_argument("--limit", type=int, default=0, help="限制处理数量，0 表示不限")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    client = genai.Client(api_key=api_key)
    if args.mode == "tag":
        mode_tag(client, args)
    else:
        mode_audit(client, args)


if __name__ == "__main__":
    main()