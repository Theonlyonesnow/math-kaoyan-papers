"""Generate Wiki 2.0 article bodies one page per model request.

Default execution is a read-only dry-run. API credentials are loaded only when
--write is provided. AUTO-QUESTIONS blocks are copied byte-for-byte.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

WIKI_DIR = ROOT / "wiki"
KNOWLEDGE_PATH = ds.KNOWLEDGE_PATH
CHECKPOINT_PATH = ROOT / "_parsed" / "wiki_gen_done.json"
AUTO_START = "<!-- AUTO-QUESTIONS-START -->"
AUTO_END = "<!-- AUTO-QUESTIONS-END -->"
REQUIRED_SECTIONS = [
    "## 大纲定位",
    "## 核心定义与适用条件",
    "## 二级结论与常用推论",
    "## 适用边界与反例",
    "## 高频例题与套路",
]
FORBIDDEN_TEX = re.compile(r"\\(?:operatorname|rank|displaylimits|oiint)\b")
FORBIDDEN_DELIMITERS = re.compile(r"\\\(|\\\)|\\\[|\\\]")
STATUS_RE = re.compile(r"状态：`([^`]+)`")
DEFAULT_MODELS = {
    "modelscope": "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto",
    "gemini": "gemini-3.8-flash",
    "custom": "deepseek-ai/DeepSeek-V4.1-Flash-1214:auto",
}

SYSTEM_PROMPT = """你是 ZiiMath 考研数学 Wiki 编写助手。只输出 Markdown 正文，不要 JSON、代码围栏或额外说明。
正文必须且只需包含以下五个二级标题，顺序不可变：
## 大纲定位
## 核心定义与适用条件
## 二级结论与常用推论
## 适用边界与反例
## 高频例题与套路

数学内容必须严谨：逐条说明定理的假设，区分必要与充分条件；不确定处明确标为待核，不得编造结论或引用。
高频例题与套路优先给 1–2 个精炼原型例题和解题决策步骤，或点名提供的真题 QID 说明考法；不得照搬整题长题干或完整参考解答。
只使用 `$...$` 行内公式与独立成段的 `$$...$$` 展示公式。严禁 `\\operatorname`、`\\rank`、`\\displaylimits`、`\\oiint` 以及 `\\(...\\)`、`\\[...\\]` 定界符；使用 `\\mathrm`、普通文字或合适的标准符号代替。
旧版正文（若提供）作为参考材料：保留其中确认无误的定义、定理和例子，纠正明显问题后按五段结构重排，不要无理由丢弃有效内容。"""


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def page_status(text: str) -> str:
    match = STATUS_RE.search(text.split(AUTO_START, 1)[0])
    return match.group(1).strip() if match else "未标记"


def parse_only(values: list[str] | None) -> set[str]:
    result: set[str] = set()
    for value in values or []:
        result.update(part.strip() for part in value.split(",") if part.strip())
    return result


def is_manual_verified(status: str) -> bool:
    return "已人工核验" in status or "已核验" in status


def is_wiki2_draft(status: str) -> bool:
    compact = re.sub(r"\s+", "", status)
    return "Wiki2.0" in compact and "AI初稿" in compact


def is_old_ai_draft(status: str) -> bool:
    compact = re.sub(r"\s+", "", status)
    return "AI初稿" in compact and not is_wiki2_draft(status)


def entry_lookup(knowledge: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    result: dict[tuple[str, str], dict[str, Any]] = {}
    for subject, entries in knowledge.items():
        if subject == "pending_knowledge" or not isinstance(entries, list):
            continue
        for entry in entries:
            if isinstance(entry, dict) and entry.get("name"):
                result[(subject, str(entry["name"]).strip())] = entry
    return result


def select_pages(args: argparse.Namespace, knowledge: dict[str, Any], checkpoint: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, int], list[str]]:
    entries = entry_lookup(knowledge)
    records = checkpoint.get("records", {})
    only = parse_only(args.only)
    counts = {"skeleton": 0, "legacy": 0, "wiki2": 0, "manual": 0, "other": 0}
    selected: list[dict[str, Any]] = []
    invalid_only: list[str] = []
    recognized_only: set[str] = set()

    for path in sorted(WIKI_DIR.glob("*/*.md")):
        if path.name.lower() == "readme.md":
            continue
        subject, name = path.parent.name, path.stem
        if args.subject and subject != args.subject:
            continue
        entry = entries.get((subject, name))
        if not entry:
            counts["other"] += 1
            continue
        if only and name not in only:
            continue
        if only:
            recognized_only.add(name)
        text = path.read_text(encoding="utf-8")
        status = page_status(text)
        if is_manual_verified(status):
            counts["manual"] += 1
            continue
        record = records.get(path.relative_to(ROOT).as_posix(), {})
        was_skeleton = status == "大纲骨架" or (args.force and is_wiki2_draft(status) and record.get("scope") == "skeleton")
        was_legacy = is_old_ai_draft(status) or (args.force and is_wiki2_draft(status) and record.get("scope") == "legacy")
        was_v2 = is_wiki2_draft(status)
        if was_skeleton:
            counts["skeleton"] += 1
        if was_legacy:
            counts["legacy"] += 1
        if was_v2:
            counts["wiki2"] += 1
        eligible = (
            args.scope == "skeleton" and was_skeleton
            or args.scope == "legacy" and was_legacy
            or args.scope == "all" and (was_skeleton or was_legacy or (args.force and was_v2))
        )
        if not eligible:
            continue
        if was_v2 and not args.force:
            continue
        selected.append({"path": path, "subject": subject, "name": name, "entry": entry, "text": text, "status": status})
    if only:
        invalid_only = sorted(only - recognized_only)
    selected.sort(key=lambda item: (item["subject"], int(item["entry"].get("order", 10**9)), item["name"]))
    return selected[: args.limit] if args.limit is not None else selected, counts, invalid_only


def representative_questions(target: str, questions: list[dict[str, Any]], sol_map: dict[str, dict[str, Any]], limit: int = 5) -> list[dict[str, str]]:
    candidates: list[tuple[dict[str, Any], str]] = []
    for question in questions:
        solution = sol_map.get(question.get("id", ""))
        if not solution:
            continue
        briefs = []
        for kp in solution.get("knowledge_points") or []:
            if isinstance(kp, dict) and kp.get("name") == target and str(kp.get("brief", "")).strip():
                brief = str(kp["brief"]).strip()
                if brief not in briefs:
                    briefs.append(brief)
        if briefs:
            candidates.append((question, "；".join(briefs)))
    candidates.sort(key=lambda pair: (bool(pair[0].get("incomplete")), -int(pair[0].get("year", 0)), str(pair[0].get("school", "")), str(pair[0].get("id", ""))))
    chosen: list[tuple[dict[str, Any], str]] = []
    schools: set[str] = set()
    for question, brief in candidates:
        school = str(question.get("school", ""))
        if school not in schools:
            chosen.append((question, brief))
            schools.add(school)
        if len(chosen) >= limit:
            break
    if len(chosen) < limit:
        chosen_ids = {question.get("id") for question, _ in chosen}
        for question, brief in candidates:
            if question.get("id") in chosen_ids:
                continue
            chosen.append((question, brief))
            chosen_ids.add(question.get("id"))
            if len(chosen) >= limit:
                break
    result = []
    for question, brief in chosen[:limit]:
        stem = re.sub(r"\s+", " ", str(question.get("stem", "")).strip())
        if len(stem) > 520:
            stem = stem[:517].rstrip() + "…"
        result.append({
            "qid": str(question.get("id", "")),
            "year": str(question.get("year", "")),
            "school": str(question.get("school", "")),
            "stem_summary": stem,
            "usage_brief": brief,
        })
    return result


def build_prompt(page: dict[str, Any], refs: list[dict[str, str]]) -> str:
    entry = page["entry"]
    body = page["text"].split(AUTO_START, 1)[0].strip()
    header_lines: list[str] = []
    if body:
        body_lines = body.splitlines()
        if body_lines:
            header_lines.append(body_lines[0])
        index = 1
        while index < len(body_lines) and not body_lines[index].strip():
            index += 1
        while index < len(body_lines) and body_lines[index].startswith(">"):
            header_lines.append(body_lines[index])
            index += 1
    header = "\n".join(header_lines)
    old_reference = ""
    if page["scope_kind"] == "legacy":
        old_reference = body
    questions_text = json.dumps(refs, ensure_ascii=False, indent=2) if refs else "（暂无可用代表题）"
    return (
        f"请为 Wiki 条目「{page['name']}」撰写五段式正文。\n\n"
        f"所属 subject：{page['subject']}\n"
        f"所属 chapter：{entry.get('chapter', '待整理')}\n"
        f"标准词条：{entry['name']}\n"
        f"syllabus_points：{json.dumps(entry.get('syllabus_points', []), ensure_ascii=False)}\n"
        f"aliases：{json.dumps(entry.get('aliases', []), ensure_ascii=False)}\n\n"
        f"头部格式参考（正文输出不需要重复标题和引用块）：\n{header}\n\n"
        f"代表性真题（最多 5 条，供考法参考；不得照抄长题）：\n{questions_text}\n\n"
        + (f"旧版页面正文（吸收其中正确内容后重排，不要遗漏有效定理与要点）：\n{old_reference}\n\n" if old_reference else "")
        + "请只输出五个必需二级标题及其正文，按 SYSTEM 约束排版公式。高频例题部分写 1–2 个精炼原型例题/决策步骤，或引用上面的 QID。"
    )


def validate_body(body: str) -> list[str]:
    errors = [f"缺少标题：{heading}" for heading in REQUIRED_SECTIONS if heading not in body]
    if FORBIDDEN_TEX.search(body):
        errors.append("含禁用 LaTeX 宏")
    if FORBIDDEN_DELIMITERS.search(body):
        errors.append("含禁用 \\( \\) 或 \\[ \\] 定界符")
    if re.search(r"```\s*math\b", body, re.I):
        errors.append("含 fenced math；请使用独立 $$...$$")
    in_fence = False
    display_marks = 0
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            display_marks += line.count("$$")
    if display_marks % 2:
        errors.append("$$ 展示公式定界符数量为奇数")
    return errors


def strip_outer_fence(text: str) -> str:
    value = text.strip()
    match = re.fullmatch(r"```(?:markdown|md)?\s*\n([\s\S]*?)\n```", value, re.I)
    return match.group(1).strip() if match else value


def compose_page(page: dict[str, Any], body: str) -> str:
    entry = page["entry"]
    aliases = entry.get("aliases", [])
    alias_line = f"> 常见别名：{' / '.join(aliases)}\n" if aliases else ""
    preamble = (
        f"# {page['name']}\n\n"
        f"> 所属科目：{page['subject']} · 章节：{entry.get('chapter', '待整理')} · 状态：`AI 初稿（Wiki 2.0）`\n"
        f"{alias_line}\n"
    )
    new_pre = preamble + body.strip() + "\n\n"
    text = page["text"]
    start = text.find(AUTO_START)
    end = text.find(AUTO_END, start + len(AUTO_START)) if start >= 0 else -1
    if start < 0 or end < 0:
        raise ValueError("页面缺少完整 AUTO-QUESTIONS 边界")
    end += len(AUTO_END)
    return new_pre + text[start:end] + text[end:]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def call_provider(provider: str, model: str, api_key: str, prompt: str) -> str:
    import solve_questions as solver

    if provider in {"modelscope", "custom"}:
        solver.SYSTEM_PROMPT = SYSTEM_PROMPT
        text, _finish_reason = solver.call_modelscope(api_key, model, prompt)
        return text
    text, _finish_reason = solver.call_gemini(api_key, model, f"{SYSTEM_PROMPT}\n\n{prompt}")
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description="按 Wiki 2.0 五段式模板生成知识点讲解页")
    parser.add_argument("--scope", choices=["skeleton", "legacy", "all"], default="skeleton")
    parser.add_argument("--subject", default="", help="精确筛选学科 key")
    parser.add_argument("--only", nargs="+", help="精确指定知识点名，可传多个或逗号分隔")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--provider", choices=["modelscope", "gemini", "custom"], default="modelscope")
    parser.add_argument("--model", default="", help="覆盖当前 provider 默认模型")
    parser.add_argument("--force", action="store_true", help="允许重写未人工核验的 Wiki 2.0 AI 初稿")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="write", action="store_false", help="只读预览，不读取 .env、不调用 API（默认）")
    mode.add_argument("--write", dest="write", action="store_true", help="调用 API 并写入页面")
    parser.set_defaults(write=False)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit 必须大于等于 0")

    knowledge = read_json(KNOWLEDGE_PATH)
    checkpoint = read_json(CHECKPOINT_PATH) if CHECKPOINT_PATH.exists() else {"records": {}, "errors": {}}
    selected, counts, invalid_only = select_pages(args, knowledge, checkpoint)
    print(f"页面状态扫描：大纲骨架 {counts['skeleton']}，旧版 AI 初稿 {counts['legacy']}，Wiki 2.0 AI 初稿 {counts['wiki2']}，人工核验跳过 {counts['manual']}")
    print(f"scope={args.scope} | 本次匹配 {len(selected)} 篇" + (f"（limit={args.limit}）" if args.limit is not None else ""))
    if invalid_only:
        print("未匹配名称：" + "、".join(invalid_only[:20]))
    if selected:
        questions, sol_map = ds.load_all_questions_and_solutions()
        selected[0]["scope_kind"] = "legacy" if is_old_ai_draft(selected[0]["status"]) or (is_wiki2_draft(selected[0]["status"]) and checkpoint.get("records", {}).get(selected[0]["path"].relative_to(ROOT).as_posix(), {}).get("scope") == "legacy") else "skeleton"
        refs = representative_questions(selected[0]["name"], questions, sol_map)
        prompt = build_prompt(selected[0], refs)
        print("\n单篇请求完整脱敏 Prompt 预览（未读取 .env、未联网）：\n")
        print(f"[SYSTEM]\n{SYSTEM_PROMPT}\n\n[USER]\n{prompt}")
    else:
        questions, sol_map = [], {}
    if not args.write:
        print("\ndry-run 完成：没有 API 调用或页面写入。")
        return

    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    if args.provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
    else:
        api_key = (os.getenv("CUSTOM_API_KEY") or os.getenv("MODELSCOPE_API_KEY") or "").strip()
    if not api_key or "粘贴" in api_key:
        raise SystemExit("未检测到有效 API key；未写页面。")
    if args.provider == "custom" and not os.getenv("CUSTOM_BASE_URL", "").strip():
        raise SystemExit("custom provider 需要 .env 中的 CUSTOM_BASE_URL；未写页面。")
    model = args.model or DEFAULT_MODELS[args.provider]
    records = checkpoint.setdefault("records", {})
    errors = checkpoint.setdefault("errors", {})

    for index, page in enumerate(selected, 1):
        relative = page["path"].relative_to(ROOT).as_posix()
        current_hash = sha(page["text"])
        previous = records.get(relative, {})
        if not args.force and is_wiki2_draft(page["status"]):
            print(f"跳过已存在 Wiki 2.0 初稿：{relative}")
            continue
        if not args.force and previous.get("output_sha256") == current_hash:
            print(f"跳过 checkpoint 已完成页面：{relative}")
            continue
        page["scope_kind"] = "legacy" if is_old_ai_draft(page["status"]) or (is_wiki2_draft(page["status"]) and previous.get("scope") == "legacy") else "skeleton"
        refs = representative_questions(page["name"], questions, sol_map)
        prompt = build_prompt(page, refs)
        succeeded = False
        last_error = ""
        for attempt in range(3):
            try:
                raw = call_provider(args.provider, model, api_key, prompt)
                body = strip_outer_fence(raw)
                format_errors = validate_body(body)
                if format_errors:
                    raise ValueError("；".join(format_errors))
                new_text = compose_page(page, body)
                # Defensive invariant: preserve the existing automatic backlink block exactly.
                start = page["text"].find(AUTO_START)
                end = page["text"].find(AUTO_END, start) + len(AUTO_END)
                new_start = new_text.find(AUTO_START)
                new_end = new_text.find(AUTO_END, new_start) + len(AUTO_END)
                if page["text"][start:end] != new_text[new_start:new_end]:
                    raise ValueError("AUTO-QUESTIONS 区块发生变化")
                page["path"].write_text(new_text, encoding="utf-8")
                records[relative] = {
                    "scope": page["scope_kind"],
                    "status": "AI 初稿（Wiki 2.0）",
                    "model": model,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "input_sha256": current_hash,
                    "output_sha256": sha(new_text),
                }
                errors.pop(relative, None)
                write_json(CHECKPOINT_PATH, checkpoint)
                print(f"[{index}/{len(selected)}] 完成：{relative}")
                succeeded = True
                break
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                print(f"[{index}/{len(selected)}] 尝试 {attempt + 1}/3 未通过：{relative}（{last_error[:180]}）")
        if not succeeded:
            errors[relative] = {"scope": page["scope_kind"], "error": last_error, "updated_at": datetime.now(timezone.utc).isoformat()}
            write_json(CHECKPOINT_PATH, checkpoint)
            print(f"跳过失败页面，稍后可续跑：{relative}")


if __name__ == "__main__":
    main()
