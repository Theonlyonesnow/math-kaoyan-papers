"""试产批修订规格（13 漏标 + 5 疑似误标复核），2027-01-02 用户逐题批准。

被 apply_origin_revisions.py 消费。所有 find/new 字符串必须与 data/2026 与
papers/2026 中的现行文本逐字一致（含空格与换行）；引擎对每个 find 断言
"恰好出现一次"，失败即跳过该题并列入人工处理清单。

ops 规则：
- "ops"       同时应用于 questions.json 的 stem 与对应 papers/*.md 文本（find 不含题号前缀）。
- "paper_only" 仅应用于 papers 文本（题号处插 **[AI 修订]** / **[AI 生成替代题]** 标注、
               题干末尾追加说明 blockquote），按列表顺序执行。
- "sol_ops"   应用于 solutions/<shard>.json 中该题 ai_solutions[0].content；
               op="span" 时从 start（含）到 end（含）整段替换；end=null 表示到文末。
- "sol_full_new" 整体替换 ai_solutions[0].content（配合 entry_overrides）。
- action="keep" 仅做通用剥离（[疑似有误] 等标注 + [AI 校对说明] blockquote），见引擎。
"""

YEAR = 2026

NOTE_LINK = "（[查看原记录](/archived/2026#{qid_lower})）"


def _note(text: str, qid: str) -> str:
    kind = "AI 修订说明"
    return f"> **[{kind}]** {text}（[查看原记录](/archived/2026#{qid.lower()})）"


QUESTIONS = [
    # ---------- 修订 11 题 ----------
    {
        "id": "2026-MA-HHU-15",
        "action": "revise",
        "shard": "MA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题 (2) 方程左端 $I'(y)$ 漏写因子 $y$，经换元求导验算订正为 $yI'(y)-\\alpha I(y)+\\arctan y=0$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "$$\nI'(y)-\\alpha I(y)+\\arctan y=0.\n$$",
                "new": "$$\nyI'(y)-\\alpha I(y)+\\arctan y=0.\n$$",
            }
        ],
        "paper_only": [
            {"find": "15. 设 $\\alpha>0$。", "new": "15. **[AI 修订]** 设 $\\alpha>0$。"},
            {
                "find": "$$\nyI'(y)-\\alpha I(y)+\\arctan y=0.\n$$",
                "new": "$$\nyI'(y)-\\alpha I(y)+\\arctan y=0.\n$$\n\n"
                + _note("原题 (2) 方程左端 $I'(y)$ 漏写因子 $y$，经换元求导验算订正为 $yI'(y)-\\alpha I(y)+\\arctan y=0$。", "2026-MA-HHU-15"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "需要指出：按题面所写方程",
                "end": "在通常的命题表述中，原题此处应是漏写了因子 $y$。",
                "new": "",
            }
        ],
    },
    {
        "id": "2026-MA-SYSU-13",
        "action": "revise",
        "shard": "MA-04",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题缺少 $f$ 取值落在 $\\tan$ 同一单调分支的条件（跨渐近线可构造不连续反例），补写最小充分条件 $-\\frac{\\pi}{2}<f(x)<\\frac{\\pi}{2}$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "设 $f(x)$ 在 $(0,1)$ 上有定义，$f(x)\\tan x$ 单调递增",
                "new": "设 $f(x)$ 在 $(0,1)$ 上有定义，$-\\frac{\\pi}{2}<f(x)<\\frac{\\pi}{2}$，$f(x)\\tan x$ 单调递增",
            }
        ],
        "paper_only": [
            {
                "find": "13. （15 分）设 $f(x)$ 在 $(0,1)$ 上有定义",
                "new": "13. （15 分）**[AI 修订]** 设 $f(x)$ 在 $(0,1)$ 上有定义",
            },
            {
                "find": "$\\tan(f(x))$ 单调递减，证明：$f(x)$ 在 $(0,1)$ 上连续。",
                "new": "$\\tan(f(x))$ 单调递减，证明：$f(x)$ 在 $(0,1)$ 上连续。\n\n"
                + _note("原题缺少 $f$ 取值落在 $\\tan$ 同一单调分支的条件（跨渐近线可构造不连续反例），补写最小充分条件 $-\\frac{\\pi}{2}<f(x)<\\frac{\\pi}{2}$。", "2026-MA-SYSU-13"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先指出：",
                "end": "在此补充条件下证明如下。",
                "new": "由题设 $-\\frac{\\pi}{2}<f(x)<\\frac{\\pi}{2}$，$f$ 的取值始终位于 $\\tan$ 的同一单调分支 $\\left(-\\frac{\\pi}{2},\\frac{\\pi}{2}\\right)$ 内。",
            },
            {
                "op": "span",
                "start": "#### 拓展与思考",
                "end": None,
                "new": "#### 拓展与思考\n\n条件 $-\\frac{\\pi}{2}<f(x)<\\frac{\\pi}{2}$ 可放宽为 $f$ 的取值落在 $\\tan$ 的任意同一单调分支 $\\left(k\\pi-\\frac{\\pi}{2},\\,k\\pi+\\frac{\\pi}{2}\\right)$（$k\\in\\mathbb Z$）内，证明完全相同。若不补充该条件，结论可以不成立——反例可跨渐近线跳跃。令\n\n```math\nf(x)=\n\\begin{cases}\n\\dfrac32-\\dfrac{x}{20},&0<x\\le \\dfrac12,\\\\[4pt]\n2-\\dfrac{x}{20},&\\dfrac12<x<1.\n\\end{cases}\n```\n\n则当 $0<x\\le \\frac12$ 时 $f(x)\\in(1.4,1.5]$，当 $\\frac12<x<1$ 时 $f(x)\\in(1.95,1.975)$，故 $f$ 在 $x=\\frac12$ 处不连续。在 $(0,\\frac12]$ 与 $(\\frac12,1)$ 上分别考察：\n\n- $\\tan x>0$ 且 $\\tan x$ 递增，而 $f$ 仅缓慢递减，故 $(f(x)\\tan x)'=f'(x)\\tan x+f(x)\\sec^2x>0$，乘积递增；\n- 左段 $f$ 位于 $(0,\\pi/2)$，右段 $f$ 位于 $(\\pi/2,\\pi)$，且 $f$ 递减，故两段内 $\\tan(f(x))$ 均递减；\n- 跨越 $x=\\frac12$ 时，$\\tan(f(x))$ 由正数跳为负数，整体仍递减，而 $f(x)\\tan x$ 由约 $0.806$ 跳增至约 $1.079$，整体仍递增。\n\n故该 $f$ 满足两个单调性条件却不连续。本质是：单调函数只可能发生跳跃间断，乘积 $f(x)\\tan x$ 递增会排除同一正切分支内的向下跳跃；而 $f$ 跨越渐近线向上跳跃时 $\\tan(f)$ 恰由正变负，两个单调性可同时满足，这正是原题条件不足之处。",
            },
        ],
    },
    {
        "id": "2026-HA-UESTC-08",
        "action": "generate",
        "shard": "HA-10",
        "origin": {
            "status": "ai_generated",
            "verified": False,
            "note": "原题数据按字面不可解（$\\det A=-12c^2+16c-80$ 恒不为零，不存在满足条件的 $c$），按同考点同难度重构数据与答案（$c=3$，通解 $(3,1,0)^{\\mathrm T}+t(-2,-1,1)^{\\mathrm T}$），非原卷真题。",
        },
        "ops": [
            {
                "find": "已知 $\\beta=(2,1,7)^{\\mathrm{T}}$ 可表示为 $\\alpha_1=(1,-2,4c)^{\\mathrm{T}}$，$\\alpha_2=(2,c,10)^{\\mathrm{T}}$，$\\alpha_3=(3,2,0)^{\\mathrm{T}}$ 的两种不同系数的线性组合。\n\n(1) 求 $c$ 的值。\n\n(2) 求方程组\n\n```math\n\\begin{cases}\nx_1+x_2+x_3=6 \\\\\nc x_1+2x_2-x_3=5 \\\\\n3x_1+5x_2+(12-c)x_3=7\n\\end{cases}\n```\n\n的通解。",
                "new": "已知 $\\beta=(3,7,3)^{\\mathrm{T}}$ 可表示为 $\\alpha_1=(1,2,0)^{\\mathrm{T}}$，$\\alpha_2=(0,1,3)^{\\mathrm{T}}$，$\\alpha_3=(2,5,c)^{\\mathrm{T}}$ 的两种不同系数的线性组合。\n\n(1) 求 $c$ 的值。\n\n(2) 求方程组\n\n```math\n\\begin{cases}\nx_1+2x_3=3 \\\\\n2x_1+x_2+5x_3=7 \\\\\n3x_2+cx_3=3\n\\end{cases}\n```\n\n的通解。",
            }
        ],
        "paper_only": [
            {
                "find": "8. 已知 $\\beta=(3,7,3)^{\\mathrm{T}}$",
                "new": "8. **[AI 生成替代题]** 已知 $\\beta=(3,7,3)^{\\mathrm{T}}$",
            },
            {
                "find": "3x_2+cx_3=3\n\\end{cases}\n```\n\n的通解。",
                "new": "3x_2+cx_3=3\n\\end{cases}\n```\n\n的通解。\n\n> **[AI 生成说明]** 原题数据按字面不可解（$\\det A=-12c^2+16c-80$ 恒不为零，不存在满足条件的 $c$），按同考点同难度重构，非原卷真题。（[查看原记录](/archived/2026#2026-ha-uestc-08)）",
            },
        ],
        "sol_full_new": r"""#### 参考解答

(1) 设 $A=(\alpha_1,\alpha_2,\alpha_3)$。$\beta$ 有两组不同系数的表示，等价于线性方程组 $Ax=\beta$ 至少有两个解，因而

$$
\mathrm{rank}A=\mathrm{rank}(A,\beta)<3,
$$

特别必须有 $\det A=0$。计算

```math
\det A
=\begin{vmatrix}
1 & 0 & 2\\
2 & 1 & 5\\
0 & 3 & c
\end{vmatrix}
=1\cdot(c-15)+2\cdot 6=c-3,
```

故 $c=3$。此时

```math
A=\begin{pmatrix}
1 & 0 & 2\\
2 & 1 & 5\\
0 & 3 & 3
\end{pmatrix}
```

的二阶子式 $\begin{vmatrix}1&0\\2&1\end{vmatrix}=1\ne0$，故 $\mathrm{rank}A=2$；又 $\beta=3\alpha_1+\alpha_2+0\cdot\alpha_3$，故 $\beta$ 可被表出且 $\mathrm{rank}(A,\beta)=\mathrm{rank}A=2$，$Ax=\beta$ 有无穷多解，即 $\beta$ 确可由 $\alpha_1,\alpha_2,\alpha_3$ 用两种不同系数线性表示，$c=3$ 合题意。

(2) 将 $c=3$ 代入，方程组为

```math
\begin{cases}
x_1+2x_3=3\\
2x_1+x_2+5x_3=7\\
3x_2+3x_3=3
\end{cases}
```

由第一个方程 $x_1=3-2x_3$，第三个方程 $x_2=1-x_3$，代入第二个方程：

$$
2(3-2x_3)+(1-x_3)+5x_3=7,
$$

恒成立，故 $x_3$ 为自由未知量。取 $x_3=0$ 得特解 $x^*=(3,1,0)^{\mathrm T}$；导出组的基础解系为

$$
\xi=(-2,-1,1)^{\mathrm T}.
$$

故通解为

$$
\boxed{\,x=(3,1,0)^{\mathrm T}+t(-2,-1,1)^{\mathrm T},\quad t\in\mathbb R\,}.
$$

#### 拓展与思考

本题的核心是"表示系数不唯一 $\iff$ 齐次方程组有非零解 $\iff$ $\mathrm{rank}A<3$"，把表示问题化为秩与方程组问题；判别参数时先由 $\det A=0$ 定参，再回头验证 $\mathrm{rank}(A,\beta)=\mathrm{rank}A$，两步缺一不可。原卷回忆的数据按字面不可解（$\det A=-12c^2+16c-80$ 恒不为零），此处按同考点同难度重构，原题干与旧解答见归档记录。""",
        "entry_overrides": {"difficulty": 3},
    },
    {
        "id": "2026-HA-UESTC-11",
        "action": "revise",
        "shard": "HA-10",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题 (2) 不等式按题设数据（$8+7-6=9>\\mathrm{rank}B=7$）不成立，按常见原意订正为 Sylvester 秩不等式 $\\mathrm{rank}(AB)\\ge\\mathrm{rank}A+\\mathrm{rank}B-12$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "(2) 证明：$\\mathrm{rank}(AB)\\ge \\mathrm{rank}(A)+\\mathrm{rank}(B)-\\mathrm{rank}(A+B)$。",
                "new": "(2) 证明：$\\mathrm{rank}(AB)\\ge \\mathrm{rank}(A)+\\mathrm{rank}(B)-12$。",
            }
        ],
        "paper_only": [
            {
                "find": "11. 令 $A,B$ 为 $12$ 阶矩阵",
                "new": "11. **[AI 修订]** 令 $A,B$ 为 $12$ 阶矩阵",
            },
            {
                "find": "(2) 证明：$\\mathrm{rank}(AB)\\ge \\mathrm{rank}(A)+\\mathrm{rank}(B)-12$。",
                "new": "(2) 证明：$\\mathrm{rank}(AB)\\ge \\mathrm{rank}(A)+\\mathrm{rank}(B)-12$。\n\n"
                + _note("原题 (2) 不等式按题设数据（$8+7-6=9>\\mathrm{rank}B=7$）不成立，按常见原意订正为 Sylvester 秩不等式 $\\mathrm{rank}(AB)\\ge\\mathrm{rank}A+\\mathrm{rank}B-12$。", "2026-HA-UESTC-11"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "**(2) 关于题面结论的说明。**",
                "end": "疑有笔误。",
                "new": "**(2)** 目标不等式（Sylvester 秩不等式，$n=12$）：\n\n$$\n\\mathrm{rank}(AB)\\ge \\mathrm{rank}A+\\mathrm{rank}B-12.\n$$\n\n",
            },
            {
                "op": "span",
                "start": "若原意是常见的 Sylvester 秩不等式",
                "end": "则其证明为：",
                "new": "证明：",
            },
            {
                "op": "find",
                "find": "\\mathrm{rank}(AB)\\ge \\mathrm{rank}B-(n-\\mathrm{rank}A)\n=\\mathrm{rank}A+\\mathrm{rank}B-n.",
                "new": "\\mathrm{rank}(AB)\\ge \\mathrm{rank}B-(12-\\mathrm{rank}A)\n=\\mathrm{rank}A+\\mathrm{rank}B-12.",
            },
            {
                "op": "find",
                "find": "代入本题数据得 $\\mathrm{rank}(AB)\\ge 3$。",
                "new": "代入本题数据得 $\\mathrm{rank}(AB)\\ge 8+7-12=3$。",
            },
            {
                "op": "find",
                "find": "涉及 $A+B$ 时并不能得到题面所写的乘积秩下界。",
                "new": "涉及 $A+B$ 时并不能得到更强的乘积秩下界。",
            },
        ],
    },
    {
        "id": "2026-HA-XDU-02",
        "action": "revise",
        "shard": "HA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题结论“线性无关”不成立（$n=2$ 常数多项式即反例），订正为“线性相关”（推断修订）。",
        },
        "ops": [
            {
                "find": "$f_1(x), f_2(x), \\cdots, f_n(x)$ 在 $\\mathbb{R}$ 上线性无关。",
                "new": "$f_1(x), f_2(x), \\cdots, f_n(x)$ 在 $\\mathbb{R}$ 上线性相关。",
            }
        ],
        "paper_only": [
            {
                "find": "2. （15 分）已知 $n(n \\ge 2)$ 个实系数多项式",
                "new": "2. （15 分）**[AI 修订]** 已知 $n(n \\ge 2)$ 个实系数多项式",
            },
            {
                "find": "$f_1(x), f_2(x), \\cdots, f_n(x)$ 在 $\\mathbb{R}$ 上线性相关。",
                "new": "$f_1(x), f_2(x), \\cdots, f_n(x)$ 在 $\\mathbb{R}$ 上线性相关。\n\n"
                + _note("原题结论“线性无关”不成立（$n=2$ 常数多项式即反例），订正为“线性相关”。", "2026-HA-XDU-02"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先指出题面结论有误：",
                "end": "下面证明修正后的结论。",
                "new": "证明：",
            }
        ],
    },
    {
        "id": "2026-MA-SHU-04",
        "action": "keep",
        "shard": "MA-01",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：被积函数含 $zf(x,y)$ 并非循环定义错误，而是“积分号内含待求函数”的不动点型题，良定义且已完整解出（$f=(x-y)^2+\\frac{22\\pi}{5(2\\pi-3)}$），题干按原卷回忆保留。",
        },
    },
    {
        "id": "2026-MA-CUG-06",
        "action": "revise",
        "shard": "MA-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题结论恒等式不成立（$a=b=c=1$ 反例），订正为 $u_x^2+u_y^2+u_z^2=2(xu_x+yu_y+zu_z)$（推断修订）。",
        },
        "ops": [
            {
                "find": "$$\n(u_x+u_y+u_z)^2=xu_x+yu_y+zu_z.\n$$",
                "new": "$$\nu_x^2+u_y^2+u_z^2=2(xu_x+yu_y+zu_z).\n$$",
            }
        ],
        "paper_only": [
            {
                "find": "6. 已知函数 $u=u(x,y,z)$ 满足",
                "new": "6. **[AI 修订]** 已知函数 $u=u(x,y,z)$ 满足",
            },
            {
                "find": "$$\nu_x^2+u_y^2+u_z^2=2(xu_x+yu_y+zu_z).\n$$",
                "new": "$$\nu_x^2+u_y^2+u_z^2=2(xu_x+yu_y+zu_z).\n$$\n\n"
                + _note("原题结论恒等式不成立（$a=b=c=1$ 反例），订正为 $u_x^2+u_y^2+u_z^2=2(xu_x+yu_y+zu_z)$。", "2026-MA-CUG-06"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先说明：题面所给等式按字面并不恒成立。",
                "end": "下面证明这一修正命题；同时给出原题各偏导数的完整计算。",
                "new": "证明：",
            }
        ],
    },
    {
        "id": "2026-MA-UCAS-08",
        "action": "revise",
        "shard": "MA-03",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题递推式缺 $\\cos a$ 项且缺非齐次项（$a=\\pi/2,\\ n=2$ 反例验算），订正为 $F_n=2\\cos a\\,F_{n-1}-F_{n-2}+\\frac{2\\sin a}{n-1}\\ (n\\ge2)$（推断修订）。",
        },
        "ops": [
            {
                "find": "$$\nF_n=\\frac{2\\sin a}{n-1}F_{n-1}-F_{n-2}.\n$$",
                "new": "$$\nF_n=2\\cos a\\,F_{n-1}-F_{n-2}+\\frac{2\\sin a}{n-1}\\qquad(n\\ge2).\n$$",
            }
        ],
        "paper_only": [
            {
                "find": "8. 已知 $F_n=\\int_{a}^{\\pi}",
                "new": "8. **[AI 修订]** 已知 $F_n=\\int_{a}^{\\pi}",
            },
            {
                "find": "$$\nF_n=2\\cos a\\,F_{n-1}-F_{n-2}+\\frac{2\\sin a}{n-1}\\qquad(n\\ge2).\n$$",
                "new": "$$\nF_n=2\\cos a\\,F_{n-1}-F_{n-2}+\\frac{2\\sin a}{n-1}\\qquad(n\\ge2).\n$$\n\n"
                + _note("原题递推式缺 $\\cos a$ 项且缺非齐次项（$a=\\pi/2,\\ n=2$ 反例验算），订正为 $F_n=2\\cos a\\,F_{n-1}-F_{n-2}+\\frac{2\\sin a}{n-1}$。", "2026-MA-UCAS-08"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先指出：",
                "end": "下面证明修正后的公式。",
                "new": "证明：",
            }
        ],
    },
    {
        "id": "2026-MA-UCAS-09",
        "action": "revise",
        "shard": "MA-03",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题右端积分限 $\\int_0^1$ 只覆盖半球（$f\\equiv1$ 时 $4\\pi\\ne2\\pi$），订正为 $\\int_{-1}^1$（推断修订）。",
        },
        "ops": [
            {
                "find": "=2\\pi\\int_0^1 f(u\\sqrt{m^2+n^2+p^2})\\,\\mathrm{d}u.",
                "new": "=2\\pi\\int_{-1}^1 f(u\\sqrt{m^2+n^2+p^2})\\,\\mathrm{d}u.",
            }
        ],
        "paper_only": [
            {"find": "9. 证明：", "new": "9. **[AI 修订]** 证明："},
            {
                "find": "其中 $D:\\theta\\in[0,\\pi],\\ \\varphi\\in[0,2\\pi]$。",
                "new": "其中 $D:\\theta\\in[0,\\pi],\\ \\varphi\\in[0,2\\pi]$。\n\n"
                + _note("原题右端积分限 $\\int_0^1$ 只覆盖半球（$f\\equiv1$ 时 $4\\pi\\ne2\\pi$），订正为 $\\int_{-1}^1$。", "2026-MA-UCAS-09"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先指出：",
                "end": "下面证明该修正公式。",
                "new": "证明：",
            }
        ],
    },
    {
        "id": "2026-MA-ZJUT-01",
        "action": "revise",
        "shard": "MA-13",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题 $f(x)=1/\\sqrt{1+x}$ 在 $(1,2)$ 上一致连续、命题不成立；按疑似原意（$x\\to1^+$ 处无界）修订为 $f(x)=1/\\sqrt{x-1}$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "$$\nf(x) = \\frac{1}{\\sqrt{1+x}}\n$$",
                "new": "$$\nf(x) = \\frac{1}{\\sqrt{x-1}}\n$$",
            }
        ],
        "paper_only": [
            {
                "find": "1. （15 分）用定义证明：",
                "new": "1. （15 分）**[AI 修订]** 用定义证明：",
            },
            {
                "find": "$$\nf(x) = \\frac{1}{\\sqrt{x-1}}\n$$",
                "new": "$$\nf(x) = \\frac{1}{\\sqrt{x-1}}\n$$\n\n"
                + _note("原题 $f(x)=1/\\sqrt{1+x}$ 在 $(1,2)$ 上一致连续、命题不成立；按疑似原意（$x\\to1^+$ 处无界）修订为 $f(x)=1/\\sqrt{x-1}$。", "2026-MA-ZJUT-01"),
            },
        ],
        "sol_full_new": r"""#### 参考解答

用定义证明：$f(x)=\dfrac{1}{\sqrt{x-1}}$ 在 $(1,2)$ 上不一致连续。

取
$$x_n=1+\frac1{n^2},\qquad y_n=1+\frac4{n^2}.$$
当 $n\ge3$ 时，$x_n,y_n\in(1,2)$，且
$$|x_n-y_n|=\frac3{n^2}\to0.$$
但
$$f(x_n)=n,\qquad f(y_n)=\frac n2,$$
从而 $\left|f(x_n)-f(y_n)\right|=\frac n2\to\infty$.
于是存在 $\varepsilon_0=1$，对任意 $\delta>0$，可取充分大的 $n$ 使 $|x_n-y_n|<\delta$，而
$$\left|f(x_n)-f(y_n)\right|\ge1.$$
故 $f$ 在 $(1,2)$ 上不一致连续。

#### 拓展与思考

一致连续关注的是函数在区间端点附近是否“变陡”；闭区间上的连续函数必有界且一致连续。开区间上不一致连续的典型来源是端点为奇点，如 $1/\sqrt{x-1}$ 在 $x\to1^{+}$ 处无界。原回忆函数 $1/\sqrt{1+x}$ 在 $(1,2)$ 上导数有界，必为 Lipschitz 连续，更是一致连续：对任意 $x,y\in(1,2)$，

$$
\left|f(x)-f(y)\right|
=\frac{|x-y|}{\sqrt{1+x}\sqrt{1+y}\left(\sqrt{1+x}+\sqrt{1+y}\right)}
<\frac{|x-y|}{4\sqrt2},
$$

取 $\delta=4\sqrt2\,\varepsilon$ 即按定义验证其一致连续——这正是原题按字面不能成立、需按疑似原意修订的原因。""",
    },
    {
        "id": "2026-MA-ZJUT-04",
        "action": "revise",
        "shard": "MA-13",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题泛指数 $n$ 时被积函数无初等原函数；正整数 $n$ 中仅 $n=1,2$ 有初等原函数（$n=1$ 平凡），按考试原意定 $n=2$（推断修订）。",
        },
        "ops": [
            {
                "find": "$$\n\\int \\frac{1}{(1 + x^{n})^{n} \\sqrt{1 + x^{n}}} \\, dx.\n$$",
                "new": "$$\n\\int \\frac{1}{(1 + x^{2})^{2} \\sqrt{1 + x^{2}}} \\, dx.\n$$",
            }
        ],
        "paper_only": [
            {"find": "4. （20 分）", "new": "4. （20 分）**[AI 修订]**"},
            {
                "find": "$$\n\\int \\frac{1}{(1 + x^{2})^{2} \\sqrt{1 + x^{2}}} \\, dx.\n$$",
                "new": "$$\n\\int \\frac{1}{(1 + x^{2})^{2} \\sqrt{1 + x^{2}}} \\, dx.\n$$\n\n"
                + _note("原题泛指数 $n$ 时被积函数无初等原函数；正整数 $n$ 中仅 $n=1,2$ 有初等原函数（$n=1$ 平凡），按考试原意定 $n=2$。", "2026-MA-ZJUT-04"),
            },
        ],
        "sol_ops": [
            {
                "op": "find",
                "find": "题面指数记作 $n$；由 Chebyshev 可积判别，对一般正整数 $n$，该积分不是初等积分。本题实际对应 $n=2$，即",
                "new": "按考试原意取 $n=2$：",
            },
            {
                "op": "find",
                "find": "一般地，$\\int (1+x^{n})^{-n-1/2}dx$ 对任意正整数 $n$ 并非初等积分；按 Chebyshev 判别，只有 $n=2$ 等极少数情形可初等表示。",
                "new": "一般地，$\\int (1+x^{n})^{-n-1/2}dx$ 在正整数 $n$ 中仅 $n=1,2$ 有初等原函数（$n=1$ 平凡：$\\int(1+x)^{-3/2}dx=-2(1+x)^{-1/2}+C$；$n=2$ 由 Chebyshev 判别可积），按考试原意本题取 $n=2$。",
            },
        ],
    },
    {
        "id": "2026-MA-NWU-06",
        "action": "revise",
        "shard": "MA-15",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原卷回忆含两个积分版本（两版同答 $\\frac{32\\pi}{3}$），按版本一整理题干，版本二对照移入解答拓展（推断整理）。",
        },
        "ops": [
            {
                "find": "另一个版本为\n\n$$\n\\iint_S yz\\,\\mathrm{d}y\\mathrm{d}z+(x^2+z^2)y\\,\\mathrm{d}z\\mathrm{d}x+xy\\,\\mathrm{d}x\\mathrm{d}y.\n$$\n\n",
                "new": "",
            }
        ],
        "paper_only": [
            {
                "find": "6. （15 分）求第二型曲面积分",
                "new": "6. （15 分）**[AI 修订]** 求第二型曲面积分",
            },
            {
                "find": "其中 $S:4-y=x^2+z^2\\ (y\\ge 0)$ 的右侧。",
                "new": "其中 $S:4-y=x^2+z^2\\ (y\\ge 0)$ 的右侧。\n\n"
                + _note("原卷回忆含两个积分版本（两版同答 $\\frac{32\\pi}{3}$），按版本一整理题干。", "2026-MA-NWU-06"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "若采用题目第二个版本",
                "end": "因此两个版本结果相同：",
                "new": "",
            },
            {
                "op": "find",
                "find": "$$\n\\boxed{I=\\frac{32\\pi}{3}}.\n$$",
                "new": "$$\n\\boxed{I=\\frac{32\\pi}{3}}.\n$$\n\n注：原卷回忆中另有版本二（首项 $yz$、末项 $xy$），与版本一同答 $\\frac{32\\pi}{3}$（其中 $4xyz$ 项关于 $x$、$z$ 为奇函数，积分不计）。",
            },
        ],
    },
    {
        "id": "2026-AG-BNU-07-03",
        "action": "revise",
        "shard": "MIX-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题点 $(1,1)$ 不在所给曲线上（$F(1,1)=-6\\ne0$），按“曲线过该点”将常数项订正为 $3$，切线 $x+2y-3=0$（推断修订）。",
        },
        "ops": [
            {
                "find": "$3x^2+4xy+5y^2-7x-8y-3=0$ 在点 $(1,1)$ 的切线方程为",
                "new": "$3x^2+4xy+5y^2-7x-8y+3=0$ 在点 $(1,1)$ 的切线方程为",
            }
        ],
        "paper_only": [
            {
                "find": "(3) 平面曲线 $3x^2+4xy+5y^2",
                "new": "(3) **[AI 修订]** 平面曲线 $3x^2+4xy+5y^2",
            },
            {
                "find": "平面曲线 $3x^2+4xy+5y^2-7x-8y+3=0$ 在点 $(1,1)$ 的切线方程为 $\\underline{\\qquad}$。",
                "new": "平面曲线 $3x^2+4xy+5y^2-7x-8y+3=0$ 在点 $(1,1)$ 的切线方程为 $\\underline{\\qquad}$。\n\n"
                + _note("原题点 $(1,1)$ 不在所给曲线上（$F(1,1)=-6\\ne0$），按“曲线过该点”将常数项订正为 $3$。", "2026-AG-BNU-07-03"),
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "记\n\\[\nF(x,y)=3x^2+4xy+5y^2-7x-8y-3.\n\\]\n首先检验题设点是否在曲线上：\n\\[\nF(1,1)=3+4+5-7-8-3=-6\\neq0.\n\\]\n因此严格按原题所给方程，点 $(1,1)$ 不在曲线上，曲线在该点处的切线不存在。\n\n若题目的本意是“曲线过点 $(1,1)$ 处的切线”，则曲线方程中的常数项应为 $+3$，此时 $F(1,1)=0$。求偏导：",
                "end": "此时 $F(1,1)=0$。求偏导：",
                "new": "记\n\\[\nF(x,y)=3x^2+4xy+5y^2-7x-8y+3.\n\\]\n在 $(1,1)$ 处 $F(1,1)=3+4+5-7-8+3=0$，点在曲线上。求偏导：",
            },
            {
                "op": "span",
                "start": "按命题常见意图，应填：",
                "end": "切线不存在。",
                "new": "故所求切线为：",
            },
        ],
    },
    # ---------- 误标恢复 keep 5 题 ----------
    {
        "id": "2026-HA-BIT-01",
        "action": "keep",
        "shard": "HA-03",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：非对角元取值分布不影响秩（$2026\\equiv3\\pmod{2023}$，$|A|\\equiv|I+3J|=6079\\equiv10\\not\\equiv0$，恒可逆），原校对疑虑不成立，题干按原卷回忆保留。",
        },
        "sol_ops": [
            {"op": "span", "start": "注：题目所附", "end": "秩恒为 $2026$。", "new": "注："}
        ],
    },
    {
        "id": "2026-MA-CCNU-07",
        "action": "keep",
        "shard": "MA-06",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：一致收敛加逐项界推出一致有界，条件充分、无须 $\\{M_n\\}$ 有界，原校对疑虑不成立，题干按原卷回忆保留。",
        },
    },
    {
        "id": "2026-MA-NWPU-10",
        "action": "keep",
        "shard": "MA-15",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：统一导数界推出实解析，无限有界集有聚点推出幂级数恒零，无需补充解析性条件，题干按原卷回忆保留。",
        },
    },
    {
        "id": "2026-MA-SWJTU-11",
        "action": "keep",
        "shard": "MA-15",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：两个回忆版本均成立（版本二用导函数的达布介值性反证），无需 $f'$ 连续条件，题干（含两版本段）按原卷回忆保留。",
        },
    },
    {
        "id": "2026-MA-JNU-19",
        "action": "keep",
        "shard": "MA-11",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：Kummer 判别仅需 $b_n>0$，令 $c_n=1/b_n$ 裂项即证，无需 $\\sum b_n$ 收敛等附加条件，题干按原卷回忆保留。",
        },
    },
]
