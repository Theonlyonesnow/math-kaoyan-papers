"""Extract single questions from papers/<year>/ into v3 sharded data/<year>/questions.json.

Design highlights:
- Writes through scripts/core/data_store.py, scoped by required `--year`.
- New questions use v3 fields: id / legacy_id / subject_code / school_code /
  solution_pack / has_solution flags; never writes legacy `ai_solution` or
  `knowledge_points` fields and never pre-creates solution shards.
- Existing questions are merged incrementally and are strictly protected:
  topics, difficulty, solution_shard, solution_pack, legacy_id, has_* flags,
  verified and `incomplete` are never overwritten. Only content fields
  (`stem`, `score`, `qnum`) may be updated; substantive stem changes on a
  question with existing solutions are blocked unless `--update-solved-stems`.
- Papers with identity conflicts (year/subject/school vs existing data) or
  two-way qnum split conflicts are skipped as a whole and reported.
- Unknown subjects/schools are blocking errors (no silent OT fallback);
  `--dry-run` reports them as warnings with zero disk writes.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
for _sub in ("core", "pipeline", "content"):
    _p = str(_SCRIPTS_DIR / _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import data_store as ds  # noqa: E402
from lint_papers import PURE_SECTION_HEADER_RE, RECALL_NOTE_RE, STUB_MISSING_RE  # noqa: E402

SECTION_TYPE_RE = re.compile(
    r"填空题?|选择题?|判断题?|计算题?|证明题?|解答题?|综合题?|论述题?|简答题?|概念题?|应用题?|问答题?|大题|小题|选做题|必做题|求极限|求积分|求导"
)

SECTION_SUBJECT_MAP = {
    "数学分析": "数学分析",
    "高等代数": "高等代数",
    "常微分方程": "常微分方程",
    "抽象代数": "近世代数（抽象代数）",
    "近世代数": "近世代数（抽象代数）",
    "概率论": "概率论",
    "复变函数": "复变函数",
    "实变函数": "实变函数",
    "微分几何": "微分几何",
}

H2_RE = re.compile(r"^##\s+(.+?)\s*$")
H2_CN_RE = re.compile(r"^##\s*([一二三四五六七八九十]+)[、\.\s]+(.*)$")
CN_START_RE = re.compile(r"^([一二三四五六七八九十]+)[、\.]\s*(.*)$")
ARABIC_START_RE = re.compile(r"^(\d+)[、\.]\s*(.*)$")
SUBQ_START_RE = re.compile(r"^[（(]\s*\d+\s*[）)]")
SCORE_PAREN_RE = re.compile(r"[（(\[]\s*(\d+)\s*分\s*[）)\]]")
SCORE_EACH_RE = re.compile(r"每(?:小)?题\s*(\d+)\s*分")
PAPER_NOTE_RE = re.compile(r"^>\s*注[：:]")
AI_NOTE_RE = re.compile(r"^>\s*\*\*\[AI\s*校对说明\]\*\*")

# Lightweight keyword rules for initial fallback tagging (before running tag_questions.py)
RULES: dict[str, dict[str, list[tuple[str, int]]]] = {
    "数学分析": {
        "数列极限": [(r"数列|\\lim_\{?\s*n\s*\\to\s*\\?infty|Stolz|施托尔茨|单调有界|Cauchy\s*列", 4)],
        "函数极限与连续": [(r"\\lim_\{?\s*x\s*\\to|函数极限|连续|间断点|等价无穷小", 4)],
        "一致连续": [(r"一致连续|uniformly\s+continuous", 8)],
        "微分中值定理与导数应用": [(r"中值定理|罗尔|Rolle|拉格朗日|Lagrange|泰勒公式|凸函数|极值|可导|导数", 4)],
        "不定积分与定积分": [(r"不定积分|定积分|变限积分|Riemann\s*积分|黎曼可积|\\int\b", 3)],
        "反常积分": [(r"反常积分|广义积分|瑕积分|无穷积分|\\Gamma\s*\(", 5)],
        "数项级数": [(r"数项级数|正项级数|交错级数|\\sum_\{?\s*[nk]\s*=\s*\d+\s*\}?\^\{?\\infty", 5)],
        "函数项级数与一致收敛": [(r"一致收敛|函数项级数|幂级数|收敛半径|M\s*判别法", 6)],
        "傅里叶级数": [(r"Fourier|傅里叶|三角级数|Parseval", 8)],
        "多元函数微分": [(r"偏导数?|全微分|方向导数|隐函数|Jacobi|条件极值|拉格朗日乘数", 5)],
        "重积分与含参变量积分": [(r"二重积分|三重积分|含参变量|\\iint|\\iiint", 6)],
        "曲线与曲面积分": [(r"曲线积分|曲面积分|Green|格林公式|Gauss|高斯公式|Stokes|斯托克斯|\\oint", 6)],
    },
    "高等代数": {
        "多项式": [(r"多项式|不可约|重根|Eisenstein|整除|余式", 5)],
        "行列式": [(r"行列式|\\det\b|\\begin\{vmatrix\}|范德蒙|Laplace\s*展开", 6)],
        "矩阵": [(r"可逆|伴随矩阵|分块矩阵|初等变换|秩|矩阵方程", 4)],
        "线性方程组与向量空间": [(r"线性方程组|基础解系|线性相关|线性无关|子空间|直和|维数公式", 5)],
        "线性变换": [(r"线性变换|线性映射|核空间|像空间|不变子空间|\\ker\b", 6)],
        "特征值与对角化": [(r"特征值|特征向量|对角化|相似|Hamilton-Cayley|Cayley-Hamilton", 6)],
        "Jordan标准型与λ-矩阵": [(r"Jordan|若当|若尔当|\\lambda-矩阵|不变因子|初等因子|最小多项式", 7)],
        "二次型": [(r"二次型|合同|惯性指数|正定|半正定|双线性函数", 7)],
        "欧氏空间与酉空间": [(r"欧氏空间|酉空间|内积|Gram-Schmidt|正交变换|酉变换|奇异值|SVD", 7)],
    },
    "其他科目": {
        "解析几何": [(r"解析几何|二次曲面|空间直线|平面方程|异面直线|公垂线", 7)],
        "常微分方程": [(r"常微分方程|微分方程|Wronski|可分离变量|伯努利方程", 6)],
        "近世代数（抽象代数）": [(r"子群|正规子群|商群|Sylow|理想|商环|扩域|伽罗瓦|Galois", 6)],
        "概率论": [(r"概率论|随机变量|分布函数|概率密度|数学期望|方差|中心极限定理", 6)],
    },
}


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    lines = text.splitlines()
    meta: dict[str, str] = {}
    if not lines or lines[0].strip() != "---":
        return meta, lines
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return meta, lines
    for ln in lines[1:end_idx]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, lines[end_idx + 1 :]


def _strip_heading_number(text: str) -> str:
    s = text.strip()
    s = re.sub(r"^第\s*[一二三四五六七八九十\d]+\s*[部分卷章节]\s*[、.:：\s]*", "", s)
    s = re.sub(r"^[（(]\s*(?:[一二三四五六七八九十]+|\d+)\s*[）)]\s*[、.:：\s]*", "", s)
    s = re.sub(r"^(?:[一二三四五六七八九十]+|\d+)\s*[、.:：]\s*", "", s)
    return s.strip()


def is_section_header(label_rest: str) -> bool:
    s = label_rest.strip()
    if not s:
        return True
    if "$" in s or "```" in s:
        return False
    if SCORE_EACH_RE.search(s):
        return True
    if detect_section_subject(s) is not None:
        return True
    s_clean = re.sub(r"[（(\[][^）)\]]*[）)\]]", "", s).strip(" .、:：")
    if re.search(r"(?:部分|分卷|科目|试卷)$", s_clean) and not re.search(
        r"设|求|证明|计算|讨论|判断|叙述|试|已知|若|则", s_clean
    ):
        return True
    if len(s_clean) <= 14 and SECTION_TYPE_RE.search(s_clean):
        return True
    return False


def is_topic_section_heading(label_rest: str, next_line: str) -> bool:
    """Detect topic-only `## 五、主题（15 分）` headings followed by `1. ...`.

    Some papers (e.g. NENU) use one section heading per topic and put the real
    questions under Arabic numbering. Such a heading is a section header, not
    a question stem. A score-only heading like `## 二、（15 分）` (DHU) has empty
    cleaned rest and stays a real question.
    """
    s = label_rest.strip()
    if not s or "$" in s or "```" in s:
        return False
    if not ARABIC_START_RE.match(next_line or ""):
        return False
    s_clean = re.sub(r"[（(\[][^）)\]]*[）)\]]", "", s).strip(" .、:：")
    if not s_clean or len(s_clean) > 30:
        return False
    if re.search(r"设|求|证明|计算|讨论|判断|叙述|试|已知|若|则", s_clean):
        return False
    return True


def is_instruction_preamble(line: str) -> bool:
    """Detect standalone section instructions such as XDU's judgment preamble."""
    s = line.strip()
    if not s or "$" in s or "```" in s or len(s) > 80:
        return False
    if re.match(r"^(?:[一二三四五六七八九十]+|\d+)\s*[、.:：]", s):
        return False
    if not re.search(r"理由|反例|说明|判断|正确|错误", s):
        return False
    return s.endswith(("。", ".", "：", ":")) or len(s) <= 30


def extract_score(text: str, default_score: int | None) -> int | None:
    first_chunk = text.splitlines()[0] if text.splitlines() else text
    m = SCORE_PAREN_RE.search(first_chunk)
    if m:
        return int(m.group(1))
    if len(text) < 200:
        m = SCORE_PAREN_RE.search(text)
        if m:
            return int(m.group(1))
    return default_score


def detect_section_subject(heading: str) -> str | None:
    h = _strip_heading_number(heading)
    h = re.sub(r"[（(][^）)]*[）)]\s*$", "", h).strip()
    h = re.sub(r"(?:部分|分卷|科目|试卷)$", "", h).strip()
    for key, val in SECTION_SUBJECT_MAP.items():
        if h == key:
            return val
    return None


def split_paper_into_questions(body_lines: list[str], file_subject: str) -> list[dict]:
    """Split markdown paper body into questions while preserving math fences,
    display math blocks, sub-questions `(1)/(2)`, and `> **[AI 校对说明]**` notes.
    """
    questions: list[dict] = []
    cur_lines: list[str] = []
    cur_qnum: str | None = None
    cur_section_cn: str | None = None
    cur_section_score: int | None = None
    cur_section_subject: str | None = None
    in_fence = False
    in_display = False

    def next_nonempty(idx: int) -> str:
        for j in range(idx + 1, len(body_lines)):
            if body_lines[j].strip():
                return body_lines[j].strip()
        return ""

    def flush() -> None:
        nonlocal cur_lines, cur_qnum
        stem = "\n".join(cur_lines).strip()
        if stem and not re.match(r"^#+\s*", stem):
            if (
                not re.match(r"^[-*_]{3,}$", stem)
                and not PAPER_NOTE_RE.match(stem)
                and not PURE_SECTION_HEADER_RE.match(stem)
                and not STUB_MISSING_RE.match(stem)
            ):
                questions.append(
                    {
                        "qnum": cur_qnum or str(len(questions) + 1),
                        "section": cur_section_cn,
                        "section_score": cur_section_score,
                        "section_subject": cur_section_subject,
                        "stem": stem,
                    }
                )
        cur_lines = []
        cur_qnum = None

    for idx, line in enumerate(body_lines):
        stripped = line.strip()

        if stripped.startswith("```"):
            in_fence = not in_fence
            if cur_lines or cur_qnum is not None:
                cur_lines.append(line)
            continue

        if in_fence:
            if cur_lines or cur_qnum is not None:
                cur_lines.append(line)
            continue

        dollar_pairs = stripped.count("$$")
        if in_display:
            cur_lines.append(line)
            if dollar_pairs % 2 == 1:
                in_display = False
            continue
        elif dollar_pairs == 1:
            in_display = True
            cur_lines.append(line)
            continue

        # Skip paper-level `# H1`, horizontal rules, and `> 注：` lines
        if re.match(r"^#\s+", stripped) or re.match(r"^[-*_]{3,}$", stripped):
            continue
        if PAPER_NOTE_RE.match(stripped):
            continue

        # Keep `> **[AI 校对说明]**` attached to the current question
        if AI_NOTE_RE.match(stripped):
            if cur_lines:
                cur_lines.append(line)
            continue

        # Keep `(1)` / `(2)` sub-questions strictly inside the current question
        if SUBQ_START_RE.match(stripped) and cur_lines:
            cur_lines.append(line)
            continue

        m_h2 = H2_RE.match(stripped)
        if m_h2:
            h2_text = m_h2.group(1).strip()
            if re.match(r"^[（(]\s*注[\.、:：]", h2_text):
                continue

            m_h2_cn = H2_CN_RE.match(stripped)
            subj_hint = detect_section_subject(h2_text)
            if subj_hint is not None:
                flush()
                cur_section_subject = subj_hint
                cur_section_cn = m_h2_cn.group(1) if m_h2_cn else None
                score_text = m_h2_cn.group(2) if m_h2_cn else h2_text
                m_each = SCORE_EACH_RE.search(score_text)
                cur_section_score = int(m_each.group(1)) if m_each else None
                continue

            if m_h2_cn:
                flush()
                cn_num, rest = m_h2_cn.group(1), m_h2_cn.group(2)
                m_each = SCORE_EACH_RE.search(rest)
                cur_section_score = int(m_each.group(1)) if m_each else None
                cur_section_cn = cn_num
                if is_section_header(rest) or is_topic_section_heading(
                    rest, next_nonempty(idx)
                ):
                    continue
                cur_qnum = cn_num
                cur_lines.append(f"{cn_num}、{rest}".strip())
                continue

            flush()
            continue

        m_cn = CN_START_RE.match(stripped)
        if m_cn:
            cn_num, rest = m_cn.group(1), m_cn.group(2)
            if is_section_header(rest):
                flush()
                cur_section_cn = cn_num
                m_each = SCORE_EACH_RE.search(rest)
                cur_section_score = int(m_each.group(1)) if m_each else None
                continue
            flush()
            cur_section_cn = cn_num
            cur_section_score = None
            cur_qnum = cn_num
            cur_lines.append(line)
            continue

        m_ar = ARABIC_START_RE.match(stripped)
        if m_ar and int(m_ar.group(1)) <= 60:
            flush()
            num_str = m_ar.group(1)
            cur_qnum = f"{cur_section_cn}-{num_str}" if cur_section_cn else num_str
            cur_lines.append(line)
            continue

        # Skip a standalone section instruction line (e.g. XDU "正确说明理由，
        # 错误给出反例。") only when it precedes an Arabic-numbered question and
        # no question is currently open.
        if (
            not cur_lines
            and cur_qnum is None
            and ARABIC_START_RE.match(next_nonempty(idx))
            and is_instruction_preamble(stripped)
        ):
            continue

        if cur_lines or cur_qnum is not None:
            cur_lines.append(line)
        elif stripped:
            cur_lines.append(line)

    flush()

    cleaned: list[dict] = []
    for q in questions:
        s = q["stem"].strip()
        if len(s) < 6 and "$" not in s:
            continue
        if PAPER_NOTE_RE.match(s) or PURE_SECTION_HEADER_RE.match(s) or STUB_MISSING_RE.match(s):
            continue
        cleaned.append(q)
    return cleaned


def classify_question(
    stem: str,
    file_subject: str,
    section_subject: str | None,
    valid_topics: dict[str, set[str]],
) -> list[str]:
    scores: Counter[str] = Counter()
    if section_subject and section_subject in valid_topics.get("其他科目", set()):
        scores[section_subject] += 10

    groups_to_check: list[str] = []
    if section_subject in ("数学分析", "高等代数"):
        groups_to_check.append(section_subject)
    elif file_subject in ("数学分析", "高等代数"):
        groups_to_check.append(file_subject)
    else:
        groups_to_check.extend(["数学分析", "高等代数"])
    groups_to_check.append("其他科目")

    for grp in groups_to_check:
        for topic, patterns in RULES.get(grp, {}).items():
            total = sum(w for pat, w in patterns if re.search(pat, stem, re.IGNORECASE))
            if total > 0:
                if grp == "其他科目" and total < 6:
                    continue
                scores[topic] += total

    if not scores:
        return ["待分类"]
    ranked = scores.most_common()
    top_topic, top_score = ranked[0]
    if top_score < 2:
        return ["待分类"]
    selected = [top_topic]
    for topic, sc in ranked[1:3]:
        if sc >= 5 and sc >= top_score * 0.6:
            selected.append(topic)
    return selected


def compute_incomplete(stem: str) -> bool:
    """Canonical incomplete rule for NEW questions only.

    Aligns with lint_papers/data_store semantics: recall-incomplete markers and
    recall-note/stub patterns count as incomplete; `[疑似有误]` alone does NOT.
    """
    return bool(
        "[回忆不全]" in stem
        or "[题目缺失]" in stem
        or RECALL_NOTE_RE.search(stem)
        or STUB_MISSING_RE.match(stem.strip())
    )


def normalize_text(text: str) -> str:
    """Whitespace/newline normalization for substantive stem comparison."""
    return re.sub(r"\s+", " ", str(text or "")).strip()


def normalize_school_key(text: str) -> str:
    return re.sub(r"\s+", "", str(text or "")).casefold()


def build_school_lookup(schools: list[dict]) -> tuple[dict[str, str], dict[str, list[str]]]:
    """Expand name + aliases into normalized key -> code.

    Returns (unique_mapping, conflicts) where conflicts maps an ambiguous
    normalized alias to all codes it points to. Ambiguous aliases are only
    blocking when a paper actually resolves to them.
    """
    owners: dict[str, list[str]] = defaultdict(list)
    for entry in schools:
        code = str(entry.get("code") or "").strip()
        if not code:
            continue
        names = [entry.get("name")] + list(entry.get("aliases") or [])
        for raw in names:
            if not isinstance(raw, str):
                continue
            key = normalize_school_key(raw)
            if not key:
                continue
            if code not in owners[key]:
                owners[key].append(code)
    conflicts = {key: codes for key, codes in sorted(owners.items()) if len(codes) > 1}
    mapping = {key: codes[0] for key, codes in owners.items() if len(codes) == 1}
    return mapping, conflicts


def is_qnum_prefix(short: str, long: str) -> bool:
    """True when `short` is a strict qnum prefix of `long` (e.g. 一-1 vs 一-1-(1))."""
    a, b = str(short or "").strip(), str(long or "").strip()
    if not a or len(b) <= len(a) or not b.startswith(a):
        return False
    return b[len(a)] in "-（(_"


def pretty_issue_list(items: list[str], limit: int = 30) -> str:
    if len(items) <= limit:
        return "\n".join(f"  - {x}" for x in items)
    return "\n".join(f"  - {x}" for x in items[:limit]) + f"\n  ... 另有 {len(items) - limit} 项"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="按年份从 papers/<year>/ 提取题目到 v3 data/<year>/questions.json")
    parser.add_argument("--year", type=int, required=True, help="年份目录，如 2026 / 2027 / 2023")
    parser.add_argument("--dry-run", action="store_true", help="纯本地预演：不写任何文件（未知映射列为阻断警告）")
    parser.add_argument(
        "--update-solved-stems",
        action="store_true",
        help="显式允许覆盖已有解答题目的题干（默认保留旧题干）",
    )
    args = parser.parse_args(argv)
    year = args.year
    root = Path(ds.ROOT)
    papers_dir = root / "papers" / str(year)
    if not papers_dir.is_dir():
        raise SystemExit(f"未找到试卷目录 papers/{year}/，无法提取。")

    taxonomy = json.loads(ds.TAXONOMY_PATH.read_text(encoding="utf-8"))
    valid_topics = {k: set(v) for k, v in taxonomy.items()}
    schools = ds.load_schools()
    if not schools:
        raise SystemExit("未加载到 data/schools.json 映射表，无法解析学校代码。")
    alias_map, alias_conflicts = build_school_lookup(schools)
    if alias_conflicts:
        detail = "；".join(f"{key!r} -> {codes}" for key, codes in alias_conflicts.items())
        print(f"提示：data/schools.json 存在歧义别名（仅在试卷命中时立即报错）：{detail}")

    files = sorted(p for p in papers_dir.rglob("*.md") if p.name.lower() != "readme.md")

    unknown_schools: list[str] = []
    unknown_subjects: list[str] = []
    papers: list[dict] = []

    for f in files:
        raw = f.read_text(encoding="utf-8", errors="replace")
        meta, body_lines = parse_frontmatter(raw)
        rel_path = f.relative_to(root).as_posix()
        meta_year = str(meta.get("year") or year).strip()
        subject = str(meta.get("subject") or f.parent.name).strip()
        school = str(meta.get("school") or f.stem.split("_", 1)[0]).strip()

        paper_blocked = False
        if meta_year != str(year):
            papers.append(
                {
                    "rel_path": rel_path,
                    "identity_conflict": f"frontmatter year={meta_year} 与 --year {year} 不一致",
                }
            )
            continue

        subject_code = ds.SUBJECT_CODES.get(subject)
        if not subject_code:
            unknown_subjects.append(f"{rel_path}（subject={subject!r}）")
            paper_blocked = True
        school_key = normalize_school_key(school)
        if school_key in alias_conflicts:
            raise SystemExit(
                f"学校别名冲突：{rel_path} 的 school={school!r} 同时指向多个学校 "
                f"{alias_conflicts[school_key]}，请先消除 data/schools.json 歧义后再运行。"
            )
        school_code = alias_map.get(school_key)
        if not school_code:
            unknown_schools.append(f"{rel_path}（school={school!r}）")
            paper_blocked = True
        if paper_blocked:
            continue

        chunks = split_paper_into_questions(body_lines, subject)
        normalized_chunks = []
        for ch in chunks:
            stem = ch["stem"]
            normalized_chunks.append(
                {
                    "qnum": ch["qnum"],
                    "stem": stem,
                    "score": extract_score(stem, ch["section_score"]),
                    "topics": classify_question(stem, subject, ch["section_subject"], valid_topics),
                    "incomplete": compute_incomplete(stem),
                }
            )
        papers.append(
            {
                "rel_path": rel_path,
                "year": year,
                "subject": subject,
                "subject_code": subject_code,
                "school": school,
                "school_code": school_code,
                "chunks": normalized_chunks,
            }
        )

    def print_blocking_mappings() -> None:
        if unknown_schools:
            print(f"未知学校警告（{len(unknown_schools)}）：")
            print(pretty_issue_list(unknown_schools))
        if unknown_subjects:
            print(f"未知科目警告（{len(unknown_subjects)}）：")
            print(pretty_issue_list(unknown_subjects))

    if unknown_schools or unknown_subjects:
        print_blocking_mappings()
        if not args.dry_run:
            raise SystemExit(
                "存在未识别学校或科目，已中止且零写入。请先补充 data/schools.json 或 "
                "scripts/core/data_store.py 的 SUBJECT_CODES 后重跑。"
            )

    # ---- load existing year data (read-only) ----
    existing_questions = ds.load_year_questions(year) if (ds.DATA_DIR / str(year) / "questions.json").exists() else []
    packs = ds.load_year_solutions(year)
    solution_qids = {str(qid) for shard in packs.values() for qid in shard}
    existing_by_path: dict[str, list[dict]] = defaultdict(list)
    for q in existing_questions:
        sp = str(q.get("source_path") or "").replace("\\", "/")
        existing_by_path[sp].append(q)

    id_map_path = ds.ID_MAP_PATH
    id_map: dict[str, str] = {}
    if id_map_path.exists():
        loaded = json.loads(id_map_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            id_map = {str(k): str(v) for k, v in loaded.items()}

    occupied_ids = {str(q.get("id", "")) for q in existing_questions}
    occupied_legacy = set(id_map.keys()) | {
        str(q.get("legacy_id")) for q in existing_questions if q.get("legacy_id")
    }
    new_id_map: dict[str, str] = {}

    def allocate_new_identity(
        subject: str, subject_code: str, school: str, school_code: str
    ) -> tuple[str, str]:
        prefix = f"{year}-{subject_code}-{school_code}-"
        n = 1
        while True:
            suffix = f"{n:02d}"
            qid = f"{prefix}{suffix}"
            legacy = f"{year}-{subject}-{school}-{suffix}"
            if qid not in occupied_ids and legacy not in occupied_legacy:
                occupied_ids.add(qid)
                occupied_legacy.add(legacy)
                return qid, legacy
            n += 1

    existing_written_paths = set(existing_by_path.keys())
    seen_rels: set[str] = set()
    new_questions: list[dict] = []

    updated_count = 0
    added_count = 0
    matched_unchanged = 0
    skipped_papers: list[str] = []
    protected_stems: list[str] = []
    preserved_unmatched: list[str] = []
    updated_details: list[str] = []

    for paper in papers:
        rel_path = paper["rel_path"]
        seen_rels.add(rel_path)
        if paper.get("identity_conflict"):
            skipped_papers.append(f"{rel_path}：{paper['identity_conflict']}")
            continue

        old_list = existing_by_path.get(rel_path, [])
        # Identity consistency against existing records of the same source_path.
        identity_diff = None
        for old in old_list:
            old_sc = str(old.get("subject_code") or ds.get_subject_code(str(old.get("subject", ""))))
            old_cc = str(old.get("school_code") or "")
            if old_sc != paper["subject_code"] or old_cc != paper["school_code"]:
                identity_diff = (
                    f"既有记录 subject_code/school_code={old_sc}/{old_cc} "
                    f"与新抽取 {paper['subject_code']}/{paper['school_code']} 不一致"
                )
                break
        if identity_diff:
            skipped_papers.append(f"{rel_path}：{identity_diff}")
            continue

        chunks = paper["chunks"]

        # ---- matching phase (no mutation) ----
        old_by_qnum: dict[str, list[dict]] = defaultdict(list)
        for old in old_list:
            old_by_qnum[str(old.get("qnum", ""))].append(old)

        matched_old_ids: set[str] = set()
        matches: list[tuple[dict, dict]] = []
        unmatched_new: list[dict] = []

        for ch in chunks:
            candidates = [q for q in old_by_qnum.get(str(ch["qnum"]), []) if q["id"] not in matched_old_ids]
            raw_candidates = old_by_qnum.get(str(ch["qnum"]), [])
            if len(raw_candidates) == 1 and len(candidates) == 1:
                matched_old_ids.add(str(candidates[0]["id"]))
                matches.append((candidates[0], ch))
            else:
                unmatched_new.append(ch)

        still_unmatched_new: list[dict] = []
        for ch in unmatched_new:
            norm_stem = normalize_text(ch["stem"])
            stem_candidates = [
                q
                for q in old_list
                if str(q["id"]) not in matched_old_ids and normalize_text(q.get("stem", "")) == norm_stem
            ]
            if len(stem_candidates) == 1:
                matched_old_ids.add(str(stem_candidates[0]["id"]))
                matches.append((stem_candidates[0], ch))
            else:
                still_unmatched_new.append(ch)
        unmatched_new = still_unmatched_new

        old_unmatched = [q for q in old_list if str(q["id"]) not in matched_old_ids]

        # Two-way split-granularity / qnum collision conflict check.
        split_conflict = False
        old_qnum_set = {str(q.get("qnum", "")) for q in old_list}
        for ch in unmatched_new:
            nq = str(ch["qnum"])
            if nq in old_qnum_set:
                split_conflict = True
                break
            for old in old_unmatched:
                oq = str(old.get("qnum", ""))
                if is_qnum_prefix(nq, oq) or is_qnum_prefix(oq, nq):
                    split_conflict = True
                    break
            if split_conflict:
                break

        if split_conflict:
            skipped_papers.append(f"{rel_path}：题号拆分粒度/编号冲突（新旧题目未一一对应）")
            continue

        # ---- apply phase ----
        for old, ch in matches:
            changed_fields: list[str] = []
            new_stem = ch["stem"]
            old_stem = str(old.get("stem", ""))
            if normalize_text(old_stem) != normalize_text(new_stem):
                origin_protected = (
                    old.get("origin_status") in ("ai_revised", "ai_generated")
                    or old.get("origin_verified") is True
                )
                if origin_protected:
                    # P3 防呆：AI 修订/生成/误标恢复题的题干不随重抽覆盖。
                    protected_stems.append(
                        f"{old['id']}（{rel_path}）：origin 保护题"
                        f"（origin_status={old.get('origin_status')!r}, "
                        f"origin_verified={old.get('origin_verified')!r}），"
                        "保留库内修订题干，忽略重抽差异"
                    )
                else:
                    solved = (
                        bool(old.get("has_solution"))
                        or bool(old.get("has_human_solution"))
                        or bool(old.get("has_ai_solution"))
                        or str(old["id"]) in solution_qids
                    )
                    if solved and not args.update_solved_stems:
                        protected_stems.append(
                            f"{old['id']}（{rel_path}）：已有关联解答，题干实质变化默认保留旧题干，"
                            "如需覆盖请显式传 --update-solved-stems"
                        )
                    else:
                        old["stem"] = new_stem
                        changed_fields.append("stem")
            # Whitespace-only differences are intentionally ignored (keep old text).

            if old.get("score") != ch["score"]:
                old["score"] = ch["score"]
                changed_fields.append("score")
            if str(old.get("qnum", "")) != str(ch["qnum"]):
                old["qnum"] = ch["qnum"]
                changed_fields.append("qnum")
            # incomplete / topics / difficulty / solution_shard / ... are never touched.

            if changed_fields:
                updated_count += 1
                updated_details.append(f"{old['id']}（{','.join(changed_fields)}）")
            else:
                matched_unchanged += 1

        for ch in unmatched_new:
            qid, legacy_id = allocate_new_identity(
                paper["subject"], paper["subject_code"], paper["school"], paper["school_code"]
            )
            new_q = {
                "id": qid,
                "legacy_id": legacy_id,
                "year": year,
                "subject": paper["subject"],
                "subject_code": paper["subject_code"],
                "solution_pack": ds.get_solution_pack(paper["subject_code"]),
                "school": paper["school"],
                "school_code": paper["school_code"],
                "source_type": "整卷",
                "source_path": rel_path,
                "qnum": ch["qnum"],
                "score": ch["score"],
                "topics": ch["topics"],
                "stem": ch["stem"],
                "incomplete": ch["incomplete"],
                "has_solution": False,
                "has_human_solution": False,
                "has_ai_solution": False,
                "verified": False,
                "difficulty": None,
            }
            new_questions.append(new_q)
            new_id_map[legacy_id] = qid
            added_count += 1

        for old in old_unmatched:
            preserved_unmatched.append(f"{old['id']}（{rel_path}，qnum={old.get('qnum')}）")

    # Existing questions whose source files are no longer present: preserved untouched.
    for sp in sorted(existing_written_paths - seen_rels):
        for old in existing_by_path.get(sp, []):
            preserved_unmatched.append(f"{old['id']}（{sp}，源文件不存在，qnum={old.get('qnum')}）")

    merged_questions = list(existing_questions) + new_questions

    print(
        f"年份：{year} | 扫描试卷：{len(files)} | 可处理试卷：{len(seen_rels)} | "
        f"新增题数：{added_count} | 更新题数：{updated_count} | 未变化：{matched_unchanged}"
    )
    if updated_details:
        print(f"更新明细（{len(updated_details)}）：")
        print(pretty_issue_list(updated_details))
    if protected_stems:
        print(f"已解题目题干保护冲突（{len(protected_stems)}）：")
        print(pretty_issue_list(protected_stems))
    if skipped_papers:
        print(f"整卷跳过冲突（{len(skipped_papers)}）：")
        print(pretty_issue_list(skipped_papers))
    if preserved_unmatched:
        print(f"未复现既有题保留告警（{len(preserved_unmatched)}）：")
        print(pretty_issue_list(preserved_unmatched))
    if unknown_schools or unknown_subjects:
        print("（dry-run）以上未知学校/科目为阻断警告；正式运行会中止且零写入。")

    if args.dry_run:
        print("[dry-run] 未写入任何文件。")
        return 0

    did_write = False
    if added_count or updated_count:
        ds.save_year_questions(year, merged_questions)
        if new_id_map:
            merged_map = dict(id_map)
            for legacy_key, qid in new_id_map.items():
                if legacy_key in merged_map:
                    if merged_map[legacy_key] != qid:
                        raise SystemExit(f"id_map 键冲突：{legacy_key} 已映射到 {merged_map[legacy_key]}")
                    continue
                merged_map[legacy_key] = qid
            id_map_path.write_text(
                json.dumps(merged_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        ds.rebuild_manifest()
        did_write = True

    if did_write:
        print(f"已写入 data/{year}/questions.json，并重建 data/manifest.json。")
    else:
        print("无新增/更新题目，未写入任何文件。")

    if skipped_papers or protected_stems:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
