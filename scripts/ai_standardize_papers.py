from __future__ import annotations

import argparse
import os
import re
import time
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
OUT_DIR = ROOT / "_ai_proofread"
REPORT_PATH = OUT_DIR / "proofread_report.md"
ISSUES_INDEX_PATH = OUT_DIR / "issues_index.md"

MODELSCOPE_BASE_URL = "https://api-inference.modelscope.cn/v1"

# 按强度与稳定性排序的候选池（运行时遇到 409 不支持魔粒会自动拉黑）
FALLBACK_MODELS = [
    "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto",
    "deepseek-ai/DeepSeek-V4.1-Flash-1214",
    "deepseek-ai/DeepSeek-V4.1-Flash-1017:auto",
    "deepseek-ai/DeepSeek-V4-Flash-0731:auto",
]

# 全局记录本轮遇到 409 不支持魔粒的模型，避免重复撞墙
UNSUPPORTED_MODELS: set[str] = set()

SYSTEM_PROMPT = """你是极其严谨的数学系考研真题校对与排版专家。请将用户给出的单份 Markdown 试卷校对并统一为「ZiiMath 统一格式 v2」。

【绝对底线】
1. 绝不捏造或凭空补全缺失数据！绝不删减任何一道真实题目！绝不改动矩阵、行列式、积分限、系数等原本清晰的数值！
2. 明显的纯 OCR/排版错字（如丢 \\to、句号误识为 o、中文误识为 \\mathcal{A}... 或 \\notin \\setminus...、题号粘行、y := : y(x) 等）可以直接修正。
3. 遇到【回忆不全 / 条件明显矛盾 / 疑似原题抄错】的题目：
   - 保留原题干不擅自篡改！
   - 在分值后打上加粗标签：**[回忆不全]** 或 **[疑似有误]**
   - 在该题完全结束（所有公式与子问之后）另起一行加上提示块：
     > **[AI 校对说明]** 简要指出哪里残缺/疑似有误及合理猜测（不覆盖原题）。
4. 遇到【完全没有题干】（如“未知.”、“想不起来了.”）：
   - 保留题号，写：**[题目缺失]** （暂无回忆，欢迎提交 PR 补充）

【统一格式 v2】
1. 保留 YAML Frontmatter，将 `status` 改为 `AI初校待人工复核`（其余 year/subject/school/source 原样保留）。
2. 每份文件仅 1 个一级标题：`# <学校> <年份> 年<科目>`。
3. 若原有“考生回忆版”说明行，统一写为：`> 注：题目整理自考生回忆版，部分表述或数据可能存在误差。`
4. 大题分类标题统一用二级标题 `## 一、计算题（每题 X 分，共 Y 分）`（中文数字 + 全角顿号 + 全角括号）；若原卷没有分大类，**不要硬凑** `##`。
5. 独立题目统一阿拉伯数字 `1. `、`2. `、`3. `，每题间空一行；分值统一全角括号如 `（10 分）`；子问统一 `(1)`、`(2)`。
6. 公式规范（兼容 GitHub 与 VitePress）：
   - 行内公式用 `$...$`（内侧无空格，中文与 `$` 间留 1 空格）
   - 单行块公式用 `$$...$$`（独立成行、前后空行）
   - 含 `\\\\` 的多行矩阵 / 分段函数 `cases` 一律用 ```` ```math ```` 代码块
   - 禁用 `\\operatorname`、`\\rank`、`\\displaylimits`、`\\oiint`（统一用 `\\lim`、`\\mathrm{rank}`、`\\limits`、`\\iint` 等）
   - 集合花括号统一用 `\\lbrace` 和 `\\rbrace`

【输出要求】
只输出最终整理好的完整 Markdown 文档本身，不要在最外层包裹 ```markdown 围栏，不要输出开场白或结束语。"""

BAD_MACROS_RE = re.compile(
    r"\\(operatorname|rank|displaylimits|oiint|tr|diag|span|sgn|adj)(?![a-zA-Z])"
)
CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
MATRIX_RE = re.compile(
    r"\\begin\{(pmatrix|bmatrix|vmatrix|Vmatrix|Bmatrix|matrix)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)
FENCE_RE = re.compile(r"```math\s*\n(.*?)```", re.DOTALL)
DISPLAY_RE = re.compile(r"\$\$(.*?)\$\$", re.DOTALL)
DOLLAR_RE = re.compile(r"(?<!\\)\$")
THINK_RE = re.compile(r"<think>.*?</think>\s*", re.DOTALL | re.I)
ISSUE_TAG_RE = re.compile(r"(\*\*\[(?:回忆不全|疑似有误|题目缺失)\]\*\*|\[(?:回忆不全|疑似有误|题目缺失)\])")


def clean_output(text: str) -> str:
    text = THINK_RE.sub("", text).strip()
    if text.startswith("```markdown") and text.endswith("```"):
        text = text[len("```markdown"):].strip()
        text = text[:-3].strip()
    elif text.startswith("```md") and text.endswith("```"):
        text = text[len("```md"):].strip()
        text = text[:-3].strip()
    return text + "\n"


def inject_model_frontmatter(md: str, actual_model: str) -> str:
    m = re.match(r"^---\n(.*?)\n---\n", md, re.DOTALL)
    if not m:
        return md
    fm = m.group(1)
    fm_lines = [
        ln for ln in fm.splitlines()
        if not ln.startswith(("proofread_model:", "proofread_date:"))
    ]
    fm_lines.append(f"proofread_model: {actual_model}")
    fm_lines.append(f"proofread_date: {date.today().isoformat()}")
    new_fm = "---\n" + "\n".join(fm_lines) + "\n---\n"
    return new_fm + md[m.end():]


def sanity_check(orig: str, new: str) -> list[str]:
    warns: list[str] = []
    ratio = len(new) / max(len(orig), 1)
    if ratio < 0.60:
        warns.append(f"疑似截断(长度比 {ratio:.2f})")
    elif ratio > 2.3:
        warns.append(f"篇幅暴增(长度比 {ratio:.2f})")
    if not new.startswith("---\n"):
        warns.append("缺少 Frontmatter")
    if not re.search(r"^#\s+\S+", new, re.M):
        warns.append("缺少 # H1")
    tail = new.strip()
    if tail.endswith(("\\", "{", "(", "$(")) or tail.endswith("```math"):
        warns.append("结尾疑似截断")
    if CTRL_RE.search(new):
        warns.append("含控制字符")
    if "\ufffd" in new:
        warns.append("含乱码替换符")
    for m in BAD_MACROS_RE.finditer(new):
        warns.append(f"禁用宏 \\{m.group(1)}")
        break
    masked = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), new)
    masked = DISPLAY_RE.sub(lambda m: "\n" * m.group(0).count("\n"), masked)
    in_fm = False
    for idx, ln in enumerate(masked.splitlines(), 1):
        if idx == 1 and ln.strip() == "---":
            in_fm = True
            continue
        if in_fm:
            if ln.strip() == "---":
                in_fm = False
            continue
        if "$$" in ln:
            warns.append(f"L{idx} 孤立 $$")
            break
        if len(DOLLAR_RE.findall(ln)) % 2 == 1:
            warns.append(f"L{idx} 奇数 $")
            break
    for m in MATRIX_RE.finditer(new):
        body = m.group(2)
        if "\\begin{" in body:
            continue
        rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
        if len(rows) >= 2:
            counts = [len(re.findall(r"(?<!\\)&", r)) + 1 for r in rows]
            if len(set(counts)) > 1:
                warns.append(f"矩阵列数不一 {counts}")
                break
    return warns


def call_modelscope(api_key: str, model: str, user_prompt: str, max_retries: int = 6) -> tuple[str, str]:
    from openai import OpenAI

    client = OpenAI(base_url=MODELSCOPE_BASE_URL, api_key=api_key, timeout=240.0)
    candidates = [model] + [m for m in FALLBACK_MODELS if m != model]
    candidates = [c for c in candidates if c not in UNSUPPORTED_MODELS]
    if not candidates:
        raise RuntimeError("所有候选模型均不可用（409 或无额度）。")

    last_err: Exception | None = None
    for cand in candidates:
        for attempt in range(1, max_retries + 1):
            try:
                resp = client.chat.completions.create(
                    model=cand,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.1,
                    max_tokens=16384,
                )
                choice = resp.choices[0]
                finish = getattr(choice, "finish_reason", None)
                content = choice.message.content or ""
                if finish == "length":
                    raise RuntimeError(f"OUTPUT_TRUNCATED (finish_reason=length, len={len(content)})")
                if not content.strip():
                    raise RuntimeError("EMPTY_OUTPUT")
                return content, cand
            except Exception as e:
                last_err = e
                msg = str(e)
                if "409" in msg or "Magicubes are unavailable" in msg:
                    UNSUPPORTED_MODELS.add(cand)
                    print(f"  [{cand}] 409 不支持魔粒，已本轮拉黑并切换下一模型...")
                    break
                if "429" in msg or "503" in msg or "Too many requests" in msg:
                    if attempt < max_retries:
                        print(f"  [{cand}] 繁忙/429，原地等待 12s 后重试 ({attempt}/{max_retries})...")
                        time.sleep(12)
                        continue
                    print(f"  [{cand}] 仍繁忙，切换下一模型...")
                    break
                if "OUTPUT_TRUNCATED" in msg or "EMPTY_OUTPUT" in msg:
                    print(f"  [{cand}] {msg}，切换下一模型重试...")
                    break
                if attempt == max_retries:
                    print(f"  [{cand}] 异常：{msg[:80]}，切换下一模型...")
                    break
                time.sleep(5)
    assert last_err is not None
    raise last_err


def call_gemini(api_key: str, model: str, user_prompt: str, max_retries: int = 3) -> tuple[str, str]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.1,
        max_output_tokens=16384,
    )
    for attempt in range(1, max_retries + 1):
        try:
            resp = client.models.generate_content(model=model, contents=user_prompt, config=cfg)
            return resp.text or "", model
        except Exception as e:
            msg = str(e)
            if attempt == max_retries:
                raise
            wait = 25 * attempt if ("429" in msg or "503" in msg or "RESOURCE_EXHAUSTED" in msg) else 8
            print(f"  [{model}] 重试 {attempt}/{max_retries}：{msg[:80]}，等待 {wait}s...")
            time.sleep(wait)
    raise RuntimeError("Unreachable")


def rebuild_issues_index() -> None:
    md_files = sorted(
        p for p in OUT_DIR.rglob("*.md")
        if p.name not in {"proofread_report.md", "issues_index.md"}
    )
    rows: list[tuple[str, str, str, str, str]] = []
    for p in md_files:
        rel = p.relative_to(OUT_DIR).as_posix()
        txt = p.read_text(encoding="utf-8")
        # 提取实际校对模型
        mm = re.search(r"^proofread_model:\s*(.+)$", txt, re.M)
        model_used = mm.group(1).strip() if mm else "未知"
        lines = txt.splitlines()
        for i, ln in enumerate(lines):
            tm = ISSUE_TAG_RE.search(ln)
            if tm and not ln.lstrip().startswith(">"):
                tag = tm.group(1).replace("**", "")
                snippet = ln.strip().replace("|", "\\|")[:100]
                note = ""
                for nxt in lines[i + 1 : min(i + 15, len(lines))]:
                    if nxt.lstrip().startswith(">") and "AI 校对说明" in nxt:
                        note = nxt.lstrip("> ").strip().replace("|", "\\|")[:140]
                        break
                    if re.match(r"^\d+\.\s", nxt) and nxt != ln:
                        break
                rows.append((rel, tag, model_used, snippet, note))

    out = [
        "# 待核验 / 回忆不全 / 疑似有误 题目总汇",
        "",
        f"> 自动扫描 `_ai_proofread/`（共 {len(md_files)} 份已精校试卷），集中列出 **{len(rows)}** 处需要日后用强模型或人工核对/替换的题目。",
        "",
        "| 试卷 | 标签 | 校对模型 | 题干片段 | AI 校对说明 |",
        "| :--- | :---: | :--- | :--- | :--- |",
    ]
    for rel, tag, m_used, snip, note in rows:
        out.append(f"| `{rel}` | {tag} | `{m_used}` | {snip} | {note} |")

    ISSUES_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    ISSUES_INDEX_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"已汇总 {len(rows)} 处待核验题目 -> {ISSUES_INDEX_PATH}")


def list_modelscope_models(api_key: str) -> None:
    from openai import OpenAI

    client = OpenAI(base_url=MODELSCOPE_BASE_URL, api_key=api_key, timeout=30.0)
    ids = sorted(m.id for m in client.models.list().data)
    print(f"魔搭当前实时可用模型（共 {len(ids)} 个）：")
    for mid in ids:
        print(f"  - {mid}")


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description="ZiiMath 双后端安全精校与统一格式脚本 v2")
    parser.add_argument("--provider", choices=["modelscope", "gemini"], default="modelscope")
    parser.add_argument("--model", default="", help="首选模型 ID")
    parser.add_argument("--list-models", action="store_true")
    parser.add_argument("--rebuild-issues", action="store_true", help="仅重建待核验问题总表（不调 API）")
    parser.add_argument("--pilot", action="store_true", help="仅跑 3 份代表卷")
    parser.add_argument("--files", default="", help="按文件名关键词过滤，逗号分隔")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--sleep", type=float, default=3.0)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if args.rebuild_issues:
        rebuild_issues_index()
        return

    if args.provider == "modelscope":
        api_key = os.getenv("MODELSCOPE_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("请先在 .env 中填写 MODELSCOPE_API_KEY")
        if args.list_models:
            list_modelscope_models(api_key)
            return
        model = args.model or "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto"
    else:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or "粘贴" in api_key:
            raise SystemExit("请先在 .env 中填写 GEMINI_API_KEY")
        model = args.model or "gemini-3.5-flash-lite"

    files = sorted(p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md")
    if args.pilot:
        pilot_keys = ["华中科技大学", "东北大学", "上海财经大学"]
        files = [
            p for p in files
            if any(k in p.name for k in pilot_keys)
            and (("数学分析" in p.as_posix() and ("华中" in p.name or "东北" in p.name))
                 or ("高等代数" in p.as_posix() and "上海财经" in p.name))
        ]
    elif args.files:
        keys = [k.strip() for k in args.files.split(",") if k.strip()]
        files = [p for p in files if any(k in p.as_posix() for k in keys)]

    pending = []
    for p in files:
        dst = OUT_DIR / p.relative_to(PAPERS_DIR)
        if dst.exists() and not args.overwrite:
            continue
        pending.append((p, dst))

    if args.limit > 0:
        pending = pending[: args.limit]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not REPORT_PATH.exists():
        REPORT_PATH.write_text(
            "# AI 精校与统一格式 v2 暂存报告\n\n"
            "> 所有结果暂存于 `_ai_proofread/`，**未修改 `papers/` 原文件**。验收通过后再覆盖。\n\n"
            "| 文件 | 实际模型 | 长度变化 | 质检结果 |\n"
            "| :--- | :--- | :---: | :--- |\n",
            encoding="utf-8",
        )

    print(f"后端：{args.provider} | 首选模型：{model} | 待处理：{len(pending)} 份")
    for idx, (src, dst) in enumerate(pending, 1):
        rel = src.relative_to(PAPERS_DIR).as_posix()
        orig = src.read_text(encoding="utf-8")
        print(f"[{idx}/{len(pending)}] 精校中：{rel}（{len(orig)} 字符）...")
        prompt = f"文件路径：papers/{rel}\n\n```markdown\n{orig}\n```"
        t0 = time.time()
        raw, actual_model = (
            call_modelscope(api_key, model, prompt)
            if args.provider == "modelscope"
            else call_gemini(api_key, model, prompt)
        )
        cleaned = inject_model_frontmatter(clean_output(raw), actual_model)
        warns = sanity_check(orig, cleaned)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(cleaned, encoding="utf-8")

        status = "PASS" if not warns else "WARN: " + "; ".join(warns)
        ratio = len(cleaned) / max(len(orig), 1)
        print(f"  完成 ({time.time() - t0:.1f}s) | 实际模型={actual_model} | 长度比={ratio:.2f} | {status}")
        with REPORT_PATH.open("a", encoding="utf-8") as f:
            f.write(f"| `{rel}` | `{actual_model}` | {len(orig)}→{len(cleaned)} ({ratio:.2f}) | {status} |\n")

        if idx < len(pending):
            time.sleep(args.sleep)

    rebuild_issues_index()
    print(f"\n处理完成！报告：{REPORT_PATH}")


if __name__ == "__main__":
    main()