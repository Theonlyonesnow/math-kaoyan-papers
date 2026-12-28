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
TAX_PATH = ROOT / "data" / "taxonomy.json"
Q_PATH = ROOT / "data" / "questions.json"
DONE_PATH = ROOT / "_parsed" / "retag_done.json"
CHANGES_PATH = ROOT / "_parsed" / "retag_changes.md"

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
   - 综合卷（如 `分析与代数`、`高等代数与解析几何`、`高等代数与概率论`、`线性代数与常微分方程`）请准确归入对应科目考点（如 `常微分方程`、`概率论`、`复变函数`、`实变函数`、`微分几何`、`近世代数（抽象代数）`）。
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


def call_gemini(client: genai.Client, model: str, prompt: str, max_retries: int = 4) -> str:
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
            print(f"  [重试 {attempt}/{max_retries}] {msg[:100]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def main() -> None:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or "粘贴" in api_key:
        raise SystemExit("未检测到有效的 GEMINI_API_KEY，请检查 .env。")

    parser = argparse.ArgumentParser(description="全量 AI 语义重新精校分类")
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--batch-size", type=int, default=25)
    parser.add_argument("--sleep", type=float, default=5.0)
    parser.add_argument("--reset", action="store_true", help="清空断点从头重标")
    args = parser.parse_args()

    tax = json.loads(TAX_PATH.read_text(encoding="utf-8"))
    valid_tags = flatten_taxonomy(tax)
    qs = json.loads(Q_PATH.read_text(encoding="utf-8"))

    # 同步 v2 整卷里新增的 [回忆不全] / [题目缺失] 标签到 incomplete 字段
    inc_synced = 0
    for q in qs:
        stem = q.get("stem", "")
        if any(tag in stem for tag in ("[回忆不全]", "[题目缺失]")):
            if not q.get("incomplete"):
                q["incomplete"] = True
                inc_synced += 1
    if inc_synced:
        print(f"已从 v2 标记同步 {inc_synced} 道 incomplete=true 题目。")

    DONE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if args.reset and DONE_PATH.exists():
        DONE_PATH.unlink()
    if args.reset and CHANGES_PATH.exists():
        CHANGES_PATH.unlink()

    done: set[str] = set()
    if DONE_PATH.exists():
        done = set(json.loads(DONE_PATH.read_text(encoding="utf-8")))

    pending = [q for q in qs if q["id"] not in done]
    print(f"总题数：{len(qs)} | 已精标：{len(done)} | 待精标：{len(pending)} | 模型：{args.model}")
    if not pending:
        print("全部已完成！")
        return

    if not CHANGES_PATH.exists():
        CHANGES_PATH.write_text(
            "# 全量考点重标改动对照表\n\n"
            "| 题目 ID | 试卷科目 | 旧标签 | 新标签 | 题干摘要 |\n"
            "| :--- | :--- | :--- | :--- | :--- |\n",
            encoding="utf-8",
        )

    id_to_q = {q["id"]: q for q in qs}
    tax_str = json.dumps(tax, ensure_ascii=False, indent=2)
    client = genai.Client(api_key=api_key)

    batches = [pending[i : i + args.batch_size] for i in range(0, len(pending), args.batch_size)]
    changed_total = 0

    for idx, batch in enumerate(batches, 1):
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
        raw = call_gemini(client, args.model, prompt)
        try:
            parsed = parse_json_array(raw)
        except Exception as e:
            print(f"  [警告] JSON 解析失败（跳过本批，稍后重跑可补）: {e}")
            continue

        change_lines = []
        batch_ok = 0
        for row in parsed:
            if not isinstance(row, dict):
                continue
            qid = row.get("id")
            if qid not in id_to_q:
                continue
            new_tags = []
            for t in row.get("topics", []):
                if t in valid_tags and t not in new_tags:
                    new_tags.append(t)
            if not new_tags:
                continue
            q = id_to_q[qid]
            old_tags = q.get("topics", [])
            if set(old_tags) != set(new_tags):
                changed_total += 1
                snip = q.get("stem", "").replace("\n", " ").replace("|", "\\|")[:45]
                change_lines.append(
                    f"| `{qid}` | {q.get('subject','')} | {'、'.join(old_tags)} | {'、'.join(new_tags)} | {snip} |"
                )
            q["topics"] = new_tags
            done.add(qid)
            batch_ok += 1

        if change_lines:
            with CHANGES_PATH.open("a", encoding="utf-8") as f:
                f.write("\n".join(change_lines) + "\n")

        Q_PATH.write_text(json.dumps(qs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        DONE_PATH.write_text(json.dumps(sorted(done), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  完成 {batch_ok}/{len(batch)} 题 | 本批改动 {len(change_lines)} 题（累计改动 {changed_total}）")

        if idx < len(batches):
            time.sleep(args.sleep)

    print(f"\n全部完成！累计修正 {changed_total} 道题的标签。")
    print(f"改动对照表：{CHANGES_PATH}")
    print("请接着运行：.\\.venv\\Scripts\\python.exe scripts/build_topic_pages.py")


if __name__ == "__main__":
    main()