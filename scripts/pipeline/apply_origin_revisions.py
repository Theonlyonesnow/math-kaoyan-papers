"""Apply origin revisions from a spec module (P3 主线一步骤 3).

Usage:
  python scripts/pipeline/apply_origin_revisions.py --spec revision_spec_2026_trial            # dry-run（默认，短名自动解析到 scripts/specs/）
  python scripts/pipeline/apply_origin_revisions.py --spec revision_spec_2026_trial --apply    # 正式写库
  python scripts/pipeline/apply_origin_revisions.py --spec scripts/specs/revision_spec_2026_batch_d.py --apply  # 显式路径同样支持

Per question (from spec):
  1. questions.json: 题干替换/剥离（保持纯净，不放方括号标注）+ origin_status /
     origin_note / origin_verified / archive_ref 四字段（keep 题不挂 archive_ref）。
  2. solutions/<shard>.json: ai_solutions[0].content 定点修补或整体替换；
     entry_overrides 可改 difficulty（经 sync_question_flags 同步到 questions.json，
     由 rebuild_manifest 统一落 manifest，避免 difficulty 置空）。
  3. papers/<year>/...: 题干同步替换 + `**[AI 修订]**` / `**[AI 生成替代题]**` 标注
     + `> **[AI 修订说明]** / > **[AI 生成说明]**` blockquote（含 /archived/<year>#<qid_lower>
     查看原记录链接）；keep 题剥离 [疑似有误] 标注与 [AI 校对说明] blockquote。

防呆红线：
  - dry-run 默认，--apply 才写盘；
  - 每个 find 必须在目标文本中恰好出现一次，否则该题整体跳过并列入人工处理清单；
  - papers 保持原文件行尾（CRLF/LF）；严禁触碰非目标题。

批处理收尾检查单（--apply 成功后必跑，缺一不可）：
  1. python scripts/pipeline/build_pages.py        # 更新 archived/ 页 + topics/wiki 同步；
                                                    # 归档有增删时必须跑，否则构建报死链
  2. python scripts/pipeline/lint_papers.py --check-questions   # error=0 warn=0
  3. python -m unittest discover -s scripts/tests  # 全过
  4. KaTeX token 扫描（改动题的题干+解答 0 错误）
  5. PowerShell 大写盘符 cwd 构建（NODE_OPTIONS=--max-old-space-size=8192），
     实测 archived/<year> 无 {year} 残留、#<qid_lower> 锚点抽查命中
  6. knowledge_points 有改动时加跑 sync_knowledge_tags.py --year <year>
  7. 单独 commit；difficulty 若仍手工调过，确认 rebuild_manifest 已自动回存
     （data_store 自 2027-01-02 起派生字段变化必落盘，无需人工自查）
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import re
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402

ROOT = ds.ROOT

MARKER_RE = re.compile(r"\s*\*\*\[(?:疑似有误|回忆不全|题目缺失)\]\*\*")
NOTE_BLOCK_RE = re.compile(r"(?m)^[ \t]*>[^\n]*\[AI 校对说明\][^\n]*(?:\n[ \t]*>[^\n]*)*\n?")


def resolve_spec_path(spec_arg: str) -> Path:
    """Resolve --spec: explicit path first, then short name under scripts/specs/."""
    given = Path(spec_arg)
    if given.exists():
        return given
    name = given.name
    if spec_arg == name and not given.suffix:
        specs_dir = _SCRIPTS_DIR / "specs"
        for suffix in (".py", ".json"):
            cand = specs_dir / f"{name}{suffix}"
            if cand.exists():
                return cand
    raise FileNotFoundError(f"未找到规格文件：{spec_arg}（显式路径或 scripts/specs/<name>.py）")


def load_spec(path: Path) -> dict:
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    spec_mod = importlib.util.spec_from_file_location("revision_spec", path)
    module = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(module)
    return {"year": module.YEAR, "questions": module.QUESTIONS}


def apply_text_ops(text: str, ops: list[dict], qid: str, target: str, errors: list[str]) -> str:
    """Apply find/span ops; every find must occur exactly once. Collects errors."""
    for op in ops:
        kind = op.get("op", "find")
        if kind == "span":
            start, end, new = op["start"], op.get("end"), op["new"]
            i = text.find(start)
            if i < 0:
                errors.append(f"{qid}[{target}] span.start 未找到: {start[:50]!r}")
                continue
            if text.count(start) != 1:
                errors.append(f"{qid}[{target}] span.start 不唯一: {start[:50]!r}")
                continue
            if end is None:
                j = len(text)
            else:
                j = text.find(end, i)
                if j < 0:
                    errors.append(f"{qid}[{target}] span.end 未找到（start 之后）: {end[:50]!r}")
                    continue
                j += len(end)
            text = text[:i] + new + text[j:]
        else:  # find/replace
            find, new = op["find"], op["new"]
            n = text.count(find)
            if n != 1:
                errors.append(f"{qid}[{target}] find 出现 {n} 次（应为 1）: {find[:60]!r}")
                continue
            text = text.replace(find, new)
    return text


def strip_issue_markup(text: str) -> str:
    """keep 题：剥离 [疑似有误] 等题干标注与 [AI 校对说明] blockquote（限题块内调用）。"""
    text = _norm(text)
    lines = text.split("\n")
    out = []
    for ln in lines:
        if MARKER_RE.search(ln):
            ln = MARKER_RE.sub(lambda m: " " if ln[: m.start()].strip() else "", ln)
            ln = re.sub(r"  +", " ", ln).rstrip()
        out.append(ln)
    text = "\n".join(out)
    text = NOTE_BLOCK_RE.sub("", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


BLOCK_BOUNDARY_RE = re.compile(r"^\s*(?:\d{1,2}\.\s|#{1,6}\s)")


def _norm(s: str) -> str:
    """归一化 papers 与 questions.json 之间的 [疑似有误] 转义差异。"""
    return s.replace("\\[", "[").replace("\\]", "]")


def strip_paper_block(paper: str, stem: str) -> str:
    """把通用剥离限定在该题的 papers 题块内，绝不触碰同卷其他题的标注。"""
    lines = paper.split("\n")
    first_line = _norm(stem.strip().splitlines()[0].strip())
    start_idx = next(
        (i for i, ln in enumerate(lines) if _norm(ln.strip()) == first_line), None
    )
    if start_idx is None:
        raise ValueError(f"papers 中未找到题块首行: {first_line[:60]!r}")
    end_idx = next(
        (i for i in range(start_idx + 1, len(lines)) if BLOCK_BOUNDARY_RE.match(lines[i])),
        len(lines),
    )
    block = "\n".join(lines[start_idx:end_idx])
    new_block = strip_issue_markup(block)
    return "\n".join(lines[:start_idx] + [new_block] + lines[end_idx:])


def unified(old: str, new: str, label: str, max_lines: int = 40) -> str:
    diff = list(
        difflib.unified_diff(
            old.splitlines(), new.splitlines(), fromfile=f"{label}(旧)", tofile=f"{label}(新)", lineterm=""
        )
    )
    total = len(diff)
    if total > max_lines:
        diff = diff[:max_lines] + [f"…（diff 截断，共 {total} 行）"]
    return "\n".join(diff)


def process() -> int:
    parser = argparse.ArgumentParser(description="按规格执行 origin 修订写回（questions/solutions/papers 三处同步）")
    parser.add_argument("--spec", required=True, help="规格模块路径（.py 或 .json）")
    parser.add_argument("--apply", action="store_true", help="正式写库（默认 dry-run）")
    args = parser.parse_args()

    spec = load_spec(resolve_spec_path(args.spec))
    year = int(spec["year"])
    questions = ds.load_year_questions(year)
    packs = ds.load_year_solutions(year)
    q_by_id = {q["id"]: q for q in questions}

    changed_shards: set[str] = set()
    # path -> (orig_text, latest_text, is_crlf)：同卷多题时基于内存 latest_text 累积，
    # 避免逐题从磁盘重读导致前序题的 paper 改动被覆盖。
    changed_papers: dict[str, tuple[str, str, bool]] = {}
    changed_questions = False
    done, skipped = [], []

    for item in spec["questions"]:
        qid = item["id"]
        action = item["action"]
        q = q_by_id.get(qid)
        if not q:
            skipped.append(f"{qid}：questions.json 中不存在")
            continue
        errors: list[str] = []
        paper_path = ROOT / str(q["source_path"]).replace("\\", "/")
        key = str(paper_path)
        if key in changed_papers:
            orig_paper, prev_paper, is_crlf = changed_papers[key]
        else:
            paper_raw = paper_path.read_text(encoding="utf-8")
            is_crlf = "\r\n" in paper_raw
            orig_paper = prev_paper = paper_raw.replace("\r\n", "\n")
        paper = prev_paper
        old_stem = q["stem"]

        # --- 题干 ---
        stem = q["stem"]
        if action == "keep":
            new_stem = strip_issue_markup(stem)
            try:
                paper = strip_paper_block(paper, stem)
            except ValueError as e:
                errors.append(f"{qid}: {e}")
        else:
            new_stem = apply_text_ops(stem, item.get("ops", []), qid, "stem", errors)
            paper = apply_text_ops(paper, item.get("ops", []), qid, "paper", errors)
            new_stem = apply_text_ops(new_stem, item.get("stem_only", []), qid, "stem_only", errors)
        if not errors:
            paper = apply_text_ops(paper, item.get("paper_only", []), qid, "paper_only", errors)
        # 统一清理：修订/生成题的题干剥离残留 [AI 校对说明] 块；papers 收敛空行
        # （目标 papers 实测无三连空行，收敛仅影响删除标注后的残留）
        new_stem = NOTE_BLOCK_RE.sub("", new_stem)
        new_stem = re.sub(r"\n{3,}", "\n\n", new_stem).strip()
        paper = re.sub(r"\n{3,}", "\n\n", paper)

        # --- 解答 ---
        shard = item["shard"]
        entry = packs.get(shard, {}).get(qid)
        if entry is None:
            errors.append(f"{qid}: shard {shard} 中无解答条目")
        sol_desc: list[str] = []
        if entry is not None and not errors:
            sol = entry["ai_solutions"][0]
            old_sol = sol["content"]
            if item.get("sol_full_new") is not None:
                sol["content"] = item["sol_full_new"]
                sol_desc.append("解答整体替换")
            elif item.get("sol_ops"):
                sol["content"] = apply_text_ops(old_sol, item["sol_ops"], qid, "sol", errors)
                sol["content"] = re.sub(r"\n{3,}", "\n\n", sol["content"])
                sol_desc.append(f"解答定点修补 {len(item['sol_ops'])} 处")
            for k, v in (item.get("entry_overrides") or {}).items():
                old_v = entry.get(k)
                entry[k] = v
                sol_desc.append(f"entry.{k}: {old_v!r} -> {v!r}")
            changed_shards.add(shard)

        if errors:
            skipped.append(f"{qid}：{'；'.join(errors)}")
            continue

        # --- origin 字段 ---
        origin = item["origin"]
        q["stem"] = new_stem
        q["origin_status"] = origin["status"]
        q["origin_note"] = origin["note"]
        q["origin_verified"] = bool(origin["verified"])
        if origin["status"] == "recall":
            q.pop("archive_ref", None)
        else:
            q["archive_ref"] = f"archive/{year}_raw_issues.json#{qid}"
        changed_questions = True

        changed_papers[key] = (orig_paper, paper, is_crlf)
        done.append((qid, action, new_stem, old_stem, sol_desc))

        # --- dry-run 输出（本题相对前序题的增量 diff） ---
        print(f"\n{'=' * 72}\n[{action.upper()}] {qid}  (shard={shard}, paper={paper_path.name})")
        if new_stem != old_stem:
            print(unified(old_stem, new_stem, "stem"))
        if prev_paper != paper:
            print(unified(prev_paper, paper, f"paper:{paper_path.name}", max_lines=60))
        for d in sol_desc:
            print(f"  解答: {d}")

    print(f"\n{'=' * 72}\n摘要：{len(done)} 题就绪，{len(skipped)} 题跳过")
    if skipped:
        print("跳过（人工处理清单）：")
        for s in skipped:
            print(f"  - {s}")
    print(f"涉及 shard：{sorted(changed_shards)}")
    print(f"涉及 papers：{len(changed_papers)} 个文件")

    if not args.apply:
        print("\n[dry-run] 未写入任何文件。确认 diff 后加 --apply 正式写库。")
        return 0 if not skipped else 2

    if skipped:
        print("\n[apply] 存在跳过题，为安全起见拒绝整体写库；请先处理人工清单或拆分规格。")
        return 2

    # ---- 写库 ----
    ds.save_year_questions(year, questions)
    ds.save_year_solutions(year, packs, changed_shards=changed_shards)
    for path_str, (old, new, is_crlf) in changed_papers.items():
        out = new.replace("\n", "\r\n") if is_crlf else new
        Path(path_str).write_text(out, encoding="utf-8", newline="")
    ds.rebuild_manifest()
    print(f"\n[apply] 已写库：questions.json + {len(changed_shards)} 个 shard + {len(changed_papers)} 个 papers；manifest 已重建。")
    return 0


if __name__ == "__main__":
    sys.exit(process())
