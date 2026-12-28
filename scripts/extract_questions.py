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
from lint_papers import RECALL_NOTE_RE  # noqa: E402

CN_NUM_MAP = {
    "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
    "十一": 11, "十二": 12, "十三": 13, "十四": 14, "十五": 15,
}

SECTION_TYPE_RE = re.compile(
    r"填空题?|选择题?|判断题?|计算题?|证明题?|解答题?|综合题?|论述题?|简答题?|概念题?|应用题?|问答题?|大题|小题|选做题|必做题|求极限|求积分|求导"
)

SECTION_SUBJECT_MAP = {
    "数学分析": "数学分析",
    "高等代数": "高等代数",
    "常微分方程": "常微分方程",
    "抽象代数": "近世代数",
    "近世代数": "近世代数",
    "概率论": "概率论",
    "复变函数": "其他",
    "实变函数": "其他",
    "微分几何": "其他",
}

H2_RE = re.compile(r"^##\s+(.+?)\s*$")
H2_CN_RE = re.compile(r"^##\s*([一二三四五六七八九十]+)[、\.\s]+(.*)$")
CN_START_RE = re.compile(r"^([一二三四五六七八九十]+)[、\.]\s*(.*)$")
ARABIC_START_RE = re.compile(r"^(\d+)[、\.]\s*(.*)$")
SCORE_PAREN_RE = re.compile(r"[（(\[]\s*(\d+)\s*分\s*[）)\]]")
SCORE_EACH_RE = re.compile(r"每(?:小)?题\s*(\d+)\s*分")

# (regex, weight) rules for zero-cost Chinese/LaTeX initial tagging
RULES: dict[str, dict[str, list[tuple[str, int]]]] = {
    "数学分析": {
        "数列极限": [
            (r"数列", 4),
            (r"\\lim_\{?\s*n\s*\\to\s*\\?infty", 4),
            (r"\\lim_\{?\s*n\s*\\to\s*\+\\infty", 4),
            (r"\\limsup|\\liminf|上极限|下极限", 4),
            (r"Stolz|施托尔茨|单调有界|Cauchy\s*收敛|柯西收敛|柯西列|子列|聚点|确界|Bolzano|Weierstrass|致密性|压缩映射|不动点", 3),
            (r"x_\{?n\+1\}?|a_\{?n\+1\}?|x_n\s*=|a_n\s*=", 2),
            (r"n\s*\\to\s*\\infty", 2),
            (r"区间套|有限覆盖", 2),
        ],
        "函数极限与连续": [
            (r"\\lim_\{?\s*x\s*\\to|函数极限|左右极限|单侧极限", 4),
            (r"连续|间断点?|第一类间断|第二类间断|跳跃间断|可去间断", 3),
            (r"等价无穷小|高阶无穷小|同阶无穷小|无穷大量|无穷小量", 3),
            (r"介值定理|零点定理|有界性定理|最值定理", 3),
            (r"洛必达|L'H|L'Hospital|Taylor|泰勒展开|麦克劳林|Maclaurin|佩亚诺|Peano", 2),
            (r"Lipschitz|利普希茨|李普希茨|Holder|赫尔德", 2),
            (r"\\varepsilon-\\delta|ε-δ|\\epsilon-\\delta", 2),
            (r"\\lim\b", 1),
        ],
        "一致连续": [
            (r"一致连续", 8),
            (r"uniformly\s+continuous", 8),
            (r"Cantor\s*定理|康托定理", 4),
        ],
        "微分中值定理与导数应用": [
            (r"中值定理|罗尔|Rolle|拉格朗日|Lagrange|柯西中值|Cauchy中值", 5),
            (r"泰勒公式|Taylor\s*公式|泰勒中值|拉格朗日余项", 4),
            (r"凸函数|凹函数|凹凸性|拐点|Jensen|琴生", 4),
            (r"单调性|极值|最大值|最小值|最值|渐近线|曲率", 3),
            (r"可导|导数|微分|f'\(|f''\(|f\^\{\(\d+\)\}|f\^\{\(n\)\}|莱布尼茨公式|Leibniz|高阶导数|切线|法线", 3),
            (r"不等式|证明.*\\ge|证明.*\\le|证明.*>|证明.*<", 1),
            (r"Darboux|达布定理|费马定理|Fermat", 4),
        ],
        "不定积分与定积分": [
            (r"不定积分", 5),
            (r"定积分|牛顿-莱布尼茨|Newton-Leibniz|变限积分|积分上限|变上限积分", 4),
            (r"Riemann\s*积分|黎曼积分|黎曼可积|可积性|达布和|Darboux\s*和|上和|下和|振幅", 5),
            (r"积分中值|分部积分|换元积分|有理函数积分", 4),
            (r"\\int_\{[^}]*\}\^\{[^}]*\}", 3),
            (r"\\int\b", 2),
            (r"弧长|旋转体|体积|面积|平均值|Wallis|华里士", 2),
        ],
        "反常积分": [
            (r"反常积分|广义积分|瑕积分|无穷积分|主值", 6),
            (r"\\int_\{[^}]*\}\^\{?\+?\\infty\}?|\\int_\{-\\infty\}", 5),
            (r"\\Gamma\s*\(|Gamma\s*函数|伽马函数|Euler|Beta\s*函数|B\s*\(", 4),
            (r"Dirichlet|狄利克雷判别|Abel|阿贝尔判别", 2),
            (r"绝对收敛|条件收敛", 2),
            (r"收敛性|敛散性", 1),
        ],
        "数项级数": [
            (r"数项级数|正项级数|交错级数|常数项级数|无穷级数", 6),
            (r"\\sum_\{?\s*[nk]\s*=\s*\d+\s*\}?\^\{?\\infty\}?", 5),
            (r"比较判别|比值判别|根值判别|D'Alembert|达朗贝尔|Cauchy判别|积分判别|Raabe|拉贝|Kummer|库默尔", 4),
            (r"Leibniz\s*判别|莱布尼茨判别|交错", 4),
            (r"绝对收敛|条件收敛|重排|Riemann\s*重排|级数.*收敛|收敛.*级数|敛散性", 3),
            (r"\\sum\b", 1),
        ],
        "函数项级数与一致收敛": [
            (r"一致收敛", 8),
            (r"函数项级数|函数列|幂级数|收敛半径|收敛域|阿贝尔定理|Abel定理", 5),
            (r"Weierstrass\s*M|M\s*判别法|优级数|Dini|狄尼|Arzela|Ascoli|阿尔泽拉", 5),
            (r"逐项求导|逐项积分|和函数|展开成幂级数|幂级数展开", 4),
            (r"\\sum_\{?\s*n\s*=.*?x\^", 4),
            (r"等度连续|一致有界", 4),
        ],
        "傅里叶级数": [
            (r"Fourier|傅里叶|傅立叶", 8),
            (r"三角级数|正弦级数|余弦级数|Parseval|帕塞瓦尔|Bessel\s*不等式|贝塞尔不等式|Riemann-Lebesgue|黎曼-勒贝格", 5),
            (r"周期.*展开|偶延拓|奇延拓", 4),
        ],
        "多元函数微分": [
            (r"偏导数?|全微分|方向导数|梯度|散度|旋度|\\nabla|\\partial", 5),
            (r"隐函数|隐函数存在定理|反函数定理|Jacobi|雅可比|Jacobian", 5),
            (r"多元函数|二元函数|三元函数|f\(x,\s*y\)|f\(x,y,z\)", 4),
            (r"条件极值|拉格朗日乘数|Lagrange\s*乘数|Hessian|海森|黑塞|鞍点", 5),
            (r"切平面|法线|切线|可微性?|Schwarz|混合偏导", 3),
        ],
        "重积分与含参变量积分": [
            (r"二重积分|三重积分|重积分|\\iint|\\iiint", 6),
            (r"含参变量|参变量积分|含参积分|积分号下求导|累次积分", 6),
            (r"极坐标|柱坐标|球坐标|交换积分次序|积分区域", 4),
            (r"Dirichlet\s*积分|Frullani|弗鲁拉尼|欧拉积分|B\s*\([^,]+,\s*[^)]+\)", 3),
            (r"\\int\\int|\\int_\{D\}|\\int_\{V\}|\\int_\{\\Omega\}", 5),
        ],
        "曲线与曲面积分": [
            (r"曲线积分|曲面积分|第一类曲线|第二类曲线|第一类曲面|第二类曲面|\\oint", 6),
            (r"Green|格林公式|Gauss|高斯公式|Stokes|斯托克斯公式|散度定理", 6),
            (r"通量|环流量|路径无关|保守场|势函数|全微分方程", 4),
            (r"\\int_\{?[L\\Gamma\\Sigma S]\}?.*?d[sxyzS]", 4),
            (r"曲面|切平面|法向量|外侧|上侧", 2),
        ],
    },
    "高等代数": {
        "多项式": [
            (r"多项式|首一多项式|本原多项式|互素|最大公因式|最小公倍式", 6),
            (r"不可约|可约|重根|重因式|艾森斯坦|Eisenstein|Gauss\s*引理|高斯引理", 5),
            (r"整除|余式|带余除法|综合除法|辗转相除", 4),
            (r"f\(x\)|g\(x\)|p\(x\)|F\[x\]|\\mathbb\{[QRZC]\}\[x\]|K\[x\]|P\[x\]", 4),
            (r"代数基本定理|韦达定理|Vieta|根与系数|实系数.*根|复系数.*根", 4),
        ],
        "行列式": [
            (r"行列式|\\det\b|\\begin\{vmatrix\}|\|A\||\|B\||\|xI|余子式|代数余子式", 6),
            (r"范德蒙德?|Vandermonde|Laplace\s*展开|拉普拉斯展开|Cramer|克拉默|克莱姆", 5),
            (r"逆序数|对换|排列|按行展开|按列展开", 4),
            (r"递推.*行列式|计算.*行列式|n\s*阶行列式", 5),
        ],
        "矩阵": [
            (r"矩阵|可逆|伴随矩阵|逆矩阵|分块矩阵|初等矩阵|初等变换|等价标准形", 5),
            (r"秩|r\(A\)|\\text\{rank\}|\\operatorname\{rank\}|\\mathrm\{rank\}", 5),
            (r"幂等|幂零|对合|反对称矩阵|对称矩阵|正交矩阵|酉矩阵|厄米特|Hermite|正规矩阵|循环矩阵", 4),
            (r"矩阵方程|Sylvester|西尔维斯特|Frobenius|弗罗贝尼乌斯|迹|\\text\{tr\}|tr\(A\)", 4),
            (r"M_n|M_\{n\}|A\^T|A\^\{-1\}|A\^\*|A\^H|AB-BA", 4),
            (r"\\begin\{pmatrix\}|\\begin\{bmatrix\}", 2),
        ],
        "线性方程组与向量空间": [
            (r"线性方程组|齐次线性方程组|非齐次线性方程组|基础解系|解空间|通解|特解", 6),
            (r"向量组|线性相关|线性无关|极大无关组|等价向量组", 5),
            (r"向量空间|线性空间|子空间|基|维数|过渡矩阵|坐标变换|直和|\\oplus", 5),
            (r"维数公式|生成子空间|覆盖|扩充", 4),
            (r"\\dim\b|\\text\{span\}|L\(", 3),
        ],
        "线性变换": [
            (r"线性变换|线性映射|核空间|像空间|值域|\\ker\b|\\text\{Im\}|\\mathrm\{Im\}|Im\s*\(", 6),
            (r"不变子空间|最小不变子空间|循环子空间", 5),
            (r"同构|自同构|满射|单射|双射|表示矩阵|变换.*矩阵", 4),
            (r"投影变换|镜像|反射|对偶空间|商空间", 4),
            (r"\\mathcal\{A\}|\\sigma|\\tau|\\varphi|\\mathscr\{A\}", 3),
        ],
        "特征值与对角化": [
            (r"特征值|特征向量|特征多项式|特征子空间", 6),
            (r"对角化|相似|相似对角|可对角化|同时对角化", 6),
            (r"Hamilton-Cayley|Cayley-Hamilton|凯莱-哈密顿|哈密顿-凯莱|零化多项式", 5),
            (r"谱|谱半径|代数重数|几何重数|Gershgorin|盖尔圆", 4),
            (r"\\lambda I-A|\\lambda E-A|f_A\(\\lambda\)", 4),
        ],
        "Jordan标准型与λ-矩阵": [
            (r"Jordan|若当|若尔当|约当", 8),
            (r"\\lambda-矩阵|\\lambda\s*矩阵|不变因子|初等因子|行列式因子|Smith|史密斯", 7),
            (r"最小多项式|极小多项式|m_A", 5),
            (r"有理标准形|有理标准型|Frobenius\s*标准|相抵|等价.*\\lambda", 5),
        ],
        "二次型": [
            (r"二次型|合同|标准形|规范形|惯性指数|正惯性|负惯性|符号差|Sylvester\s*惯性", 7),
            (r"正定|半正定|负定|半负定|不定|顺序主子式|赫尔维茨|Hurwitz|主子式", 6),
            (r"双线性函数|对称双线性|反对称双线性|度量矩阵|Cholesky|乔列斯基", 5),
            (r"x\^TAx|x\^T A x|f\(x_1,\s*x_2", 5),
        ],
        "欧氏空间与酉空间": [
            (r"欧氏空间|欧几里得|酉空间|内积|正交基|标准正交基|Gram-Schmidt|施密特正交", 7),
            (r"正交补|正交投影|正交变换|酉变换|对称变换|反对称变换|自伴|厄米特变换|正规变换", 6),
            (r"Gram|格拉姆|Cauchy-Schwarz|柯西-施瓦茨|最小二乘|奇异值|SVD|极分解", 5),
            (r"\\langle.*,.*\\rangle|\(\\alpha,\s*\\beta\)|\\\|\w+\\\|", 3),
        ],
        "解析几何与综合": [
            (r"解析几何|二次曲面|椭球面|双曲面|抛物面|直纹面|母线", 7),
            (r"平面方程|直线方程|空间直线|空间平面|异面直线|公垂线|夹角|距离", 5),
            (r"坐标变换|移轴|转轴|圆锥曲线|椭圆|双曲线|抛物线", 5),
        ],
    },
    "其他科目": {
        "常微分方程": [
            (r"常微分方程|微分方程组|微分方程|ODE|初值问题|边值问题", 6),
            (r"y''|y'|\\frac\{dy\}\{dx\}|\\frac\{d\^2y\}\{dx\^2\}|\\ddot|\\dot", 5),
            (r"Wronski|朗斯基|可分离变量|伯努利方程|Bernoulli|一阶线性微分|欧拉方程|恰当方程|积分因子", 5),
            (r"常数变易|稳定性|Liapunov|李雅普诺夫|相平面|奇解|包络|通解.*y", 5),
        ],
        "近世代数": [
            (r"子群|正规子群|商群|循环群|置换群|对称群|交错群|交换群|阿贝尔群|Abel群|群同态|群同构|Sylow|西罗|Lagrange\s*定理|群作用|轨道|稳定子", 6),
            (r"子环|理想|商环|素理想|极大理想|整环|除环|欧氏环|主理想|唯一分解|环同态|环同构|多项式环", 6),
            (r"扩域|分裂域|有限域|伽罗瓦|Galois|域扩张|域同构|代数元|超越元|特征为\s*p", 6),
            (r"近世代数|抽象代数|群论|环论|域论", 8),
        ],
        "概率论": [
            (r"概率论|随机变量|分布函数|概率密度|数学期望|方差|协方差|相关系数", 6),
            (r"正态分布|二项分布|泊松分布|指数分布|均匀分布|大数定律|中心极限定理|特征函数|条件概率|贝叶斯|Bayes", 6),
        ],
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
    """Distinguish '一、填空题（每小题5分，共20分）' from a standalone question '一、证明：...'."""
    s = label_rest.strip()
    if not s:
        return True
    if "$" in s or "```" in s:
        return False
    if SCORE_EACH_RE.search(s):
        return True
    # Strip trailing parenthetical notes like (共40分)
    s_clean = re.sub(r"[（(\[][^）)\]]*[）)\]]", "", s).strip(" .、:：")
    if len(s_clean) <= 14 and SECTION_TYPE_RE.search(s_clean):
        return True
    return False


def extract_score(text: str, default_score: int | None) -> int | None:
    first_chunk = text.splitlines()[0] if text.splitlines() else text
    m = SCORE_PAREN_RE.search(first_chunk)
    if m:
        return int(m.group(1))
    # Also check end of short question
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
    """
    Split a markdown paper body into single-question chunks while preserving
    ```math / ``` fenced blocks and $$ ... $$ display math blocks intact.
    """
    questions: list[dict] = []
    cur_lines: list[str] = []
    cur_qnum: str | None = None
    cur_section_cn: str | None = None
    cur_section_score: int | None = None
    cur_section_subject: str | None = None
    cur_is_arabic = False
    in_fence = False
    in_display = False
    seen_arabic_in_section = False

    def flush() -> None:
        nonlocal cur_lines, cur_qnum, cur_is_arabic
        stem = "\n".join(cur_lines).strip()
        if stem and not re.match(r"^#+\s*", stem):
            # Ignore pure metadata notes / separators
            if not re.match(r"^[-*_]{3,}$", stem) and not re.match(
                r"^[（(]\s*注[\.、:：].*[）)]$", stem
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
        cur_is_arabic = False

    for line in body_lines:
        stripped = line.strip()

        # Track fenced code blocks (including ```math)
        if stripped.startswith("```"):
            if in_fence:
                in_fence = False
            else:
                in_fence = True
            if cur_lines or cur_qnum is not None:
                cur_lines.append(line)
            continue

        if in_fence:
            if cur_lines or cur_qnum is not None:
                cur_lines.append(line)
            continue

        # Track $$ display math blocks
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

        # Ignore top-level H1
        if re.match(r"^#\s+", stripped):
            continue

        # Ignore standalone horizontal rule
        if re.match(r"^[-*_]{3,}$", stripped):
            continue

        # Handle H2 headings
        m_h2 = H2_RE.match(stripped)
        if m_h2:
            h2_text = m_h2.group(1).strip()
            # Note heading like "## (注. ...)"
            if re.match(r"^[（(]\s*注[\.、:：]", h2_text):
                continue

            # Subject heading like "## 常微分方程"
            subj_hint = detect_section_subject(h2_text)
            if subj_hint is not None:
                flush()
                cur_section_subject = subj_hint
                cur_section_cn = None
                cur_section_score = None
                seen_arabic_in_section = False
                continue

            # Numbered H2 like "## 一、填空题" or "## 一、计算题" or "## 一、证明..."
            m_h2_cn = H2_CN_RE.match(stripped)
            if m_h2_cn:
                flush()
                cn_num, rest = m_h2_cn.group(1), m_h2_cn.group(2)
                m_each = SCORE_EACH_RE.search(rest)
                cur_section_score = int(m_each.group(1)) if m_each else None
                cur_section_cn = cn_num
                seen_arabic_in_section = False
                if not is_section_header(rest):
                    cur_qnum = cn_num
                    cur_lines.append(f"{cn_num}、{rest}".strip())
                continue

            # Other H2: flush and treat as section marker
            flush()
            continue

        # Handle Chinese-numbered line start (e.g., "一、填空题" or "一、计算...")
        m_cn = CN_START_RE.match(stripped)
        if m_cn:
            cn_num, rest = m_cn.group(1), m_cn.group(2)
            # Only treat as a new major boundary if it's a section header OR we haven't started arabic questions inside it
            if is_section_header(rest):
                flush()
                cur_section_cn = cn_num
                m_each = SCORE_EACH_RE.search(rest)
                cur_section_score = int(m_each.group(1)) if m_each else None
                seen_arabic_in_section = False
                continue
            else:
                flush()
                cur_section_cn = cn_num
                cur_section_score = None
                seen_arabic_in_section = False
                cur_qnum = cn_num
                cur_lines.append(line)
                continue

        # Handle Arabic-numbered question start (e.g., "1. ...", "2、...")
        m_ar = ARABIC_START_RE.match(stripped)
        if m_ar:
            num_str = m_ar.group(1)
            # Heuristic: avoid splitting on small decimal/year lines like "2026."
            if int(num_str) <= 60:
                flush()
                seen_arabic_in_section = True
                cur_is_arabic = True
                if cur_section_cn:
                    cur_qnum = f"{cur_section_cn}-{num_str}"
                else:
                    cur_qnum = num_str
                cur_lines.append(line)
                continue

        # Regular content line
        if cur_lines or cur_qnum is not None:
            cur_lines.append(line)
        elif stripped:
            # Unnumbered leading question line (e.g. right after a section header)
            cur_lines.append(line)

    flush()

    # Post-pass: if a paper had Chinese-numbered questions merged with nothing else, fine.
    # Drop tiny stray header-only fragments like "填空题" or "注：..."
    cleaned: list[dict] = []
    for q in questions:
        s = q["stem"].strip()
        if len(s) < 6 and "$" not in s:
            continue
        if re.match(r"^(?:注|说明|提示|备注)[：:\.、]", s) and len(s) < 80 and "$" not in s:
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

    # Strong hint from explicit H2 subject section
    if section_subject and section_subject in valid_topics.get("其他科目", set()):
        scores[section_subject] += 10

    # Score candidate topic groups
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
            total = 0
            for pat, weight in patterns:
                if re.search(pat, stem, re.IGNORECASE):
                    total += weight
            if total > 0:
                # Avoid cross-subject noise unless strongly hit
                if grp == "其他科目" and total < 6:
                    continue
                scores[topic] += total

    if not scores:
        return ["待分类"]

    # Pick top 1-2 topics (add 2nd/3rd only if score >= 5 and >= 60% of top score)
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
            incomplete = bool(RECALL_NOTE_RE.search(stem))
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
                    "verified": False,
                }
            )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(all_questions, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Stats (NO question stems printed!)
    total = len(all_questions)
    unclassified = sum(1 for q in all_questions if q["topics"] == ["待分类"])
    classified = total - unclassified
    incomplete_cnt = sum(1 for q in all_questions if q["incomplete"])

    topic_counts: Counter[str] = Counter()
    by_subj_topic: dict[str, Counter[str]] = defaultdict(Counter)
    for q in all_questions:
        for t in q["topics"]:
            topic_counts[t] += 1
            by_subj_topic[q["subject"]][t] += 1

    print(f"扫描试卷数：{len(files)}")
    print(f"总题数：{total}")
    print(f"已关键词命中：{classified} ({classified / total * 100:.1f}%)" if total else "已关键词命中：0")
    print(f"待分类：{unclassified} ({unclassified / total * 100:.1f}%)" if total else "待分类：0")
    print(f"回忆不全（incomplete=true）：{incomplete_cnt}")
    print("")
    print("各科目 × 考点题数分布（一题可属多个考点）：")
    for subj in sorted(by_subj_topic):
        print(f"  [{subj}]")
        for topic, cnt in by_subj_topic[subj].most_common():
            print(f"    - {topic}: {cnt}")
    print(f"\n已保存到：{OUT_PATH}")


if __name__ == "__main__":
    main()
