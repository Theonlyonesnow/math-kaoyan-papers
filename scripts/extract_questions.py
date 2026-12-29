"""Extract single questions from papers/ into data/questions.json (v2 clean rules).

Upgrades:
- Skips `> 注：` blockquote lines
- Skips pure section headers and pure `[题目缺失]` stubs
- Syncs `[回忆不全]` / `[疑似有误]` to `incomplete: true` and keeps `> **[AI 校对说明]**`
  attached right after the question stem
- Never splits `(1)` / `(2)` sub-questions under a big question
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
OUT_PATH = ROOT / "data" / "questions.json"

sys.path.insert(0, str(ROOT / "scripts"))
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


def is_section_header(label_rest: str) -> bool:
    s = label_rest.strip()
    if not s:
        return True
    if "$" in s or "```" in s:
        return False
    if SCORE_EACH_RE.search(s):
        return True
    s_clean = re.sub(r"[（(\[][^）)\]]*[）)\]]", "", s).strip(" .、:：")
    if len(s_clean) <= 14 and SECTION_TYPE_RE.search(s_clean):
        return True
    return False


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
    h = heading.replace("部分", "").strip()
    for key, val in SECTION_SUBJECT_MAP.items():
        if h == key or h.startswith(key):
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

    for line in body_lines:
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

            subj_hint = detect_section_subject(h2_text)
            if subj_hint is not None:
                flush()
                cur_section_subject = subj_hint
                cur_section_cn = None
                cur_section_score = None
                continue

            m_h2_cn = H2_CN_RE.match(stripped)
            if m_h2_cn:
                flush()
                cn_num, rest = m_h2_cn.group(1), m_h2_cn.group(2)
                m_each = SCORE_EACH_RE.search(rest)
                cur_section_score = int(m_each.group(1)) if m_each else None
                cur_section_cn = cn_num
                if not is_section_header(rest):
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


def main() -> None:
    taxonomy: dict[str, list[str]] = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    valid_topics = {k: set(v) for k, v in taxonomy.items()}

    files = sorted(p for p in PAPERS_DIR.rglob("*.md") if p.name.lower() != "readme.md")
    all_questions: list[dict] = []

    for f in files:
        raw = f.read_text(encoding="utf-8", errors="replace")
        meta, body_lines = parse_frontmatter(raw)
        year = str(meta.get("year") or f.parent.parent.name)
        subject = meta.get("subject") or f.parent.name
        school = meta.get("school") or f.stem
        rel_path = f.relative_to(ROOT).as_posix()

        chunks = split_paper_into_questions(body_lines, subject)
        for idx, ch in enumerate(chunks, 1):
            stem = ch["stem"]
            score = extract_score(stem, ch["section_score"])
            topics = classify_question(stem, subject, ch["section_subject"], valid_topics)
            incomplete = bool(
                any(tag in stem for tag in ("[回忆不全]", "[疑似有误]", "[题目缺失]"))
                or RECALL_NOTE_RE.search(stem)
            )
            qid = f"{year}-{subject}-{school}-{idx:02d}"
            all_questions.append(
                {
                    "id": qid,
                    "year": int(year) if year.isdigit() else year,
                    "subject": subject,
                    "school": school,
                    "source_type": "整卷",
                    "source_path": rel_path,
                    "qnum": ch["qnum"],
                    "score": score,
                    "topics": topics,
                    "stem": stem,
                    "incomplete": incomplete,
                    "ai_solution": None,
                    "knowledge_points": [],
                    "difficulty": None,
                    "verified": False,
                }
            )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(all_questions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = len(all_questions)
    unclassified = sum(1 for q in all_questions if q["topics"] == ["待分类"])
    incomplete_cnt = sum(1 for q in all_questions if q["incomplete"])
    by_subj: Counter[str] = defaultdict(int)
    for q in all_questions:
        by_subj[q["subject"]] += 1

    print(f"扫描试卷数：{len(files)}")
    print(f"提取总题数：{total}（待分类={unclassified}，incomplete={incomplete_cnt}）")
    print(f"已保存到：{OUT_PATH}")
    print("提示：初提取仅使用关键词规则，请接着运行 scripts/tag_questions.py --only-missing 精标！")


if __name__ == "__main__":
    main()
