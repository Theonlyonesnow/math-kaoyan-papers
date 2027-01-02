"""第一档 · 批 A 修订规格（MA-07 / HA-02 / HA-09 / MA-12，24 题）。

2027-01-02 用户 8 项裁决后定稿：JNU-02 经核题干确限定 2 阶 → 补 `=O`；
JNU-08 按字面平凡 → 移交第二档（不在本 spec）；OUC-08(3) 改问向为
"存在**非零**幂零矩阵 A 与方阵 B 使 A=B²"；RUC-02 keep（分值矛盾记 note）；
NUAA-07 的 (2) 原 `≤` 方向亦不成立，一并订正为 `≥` 并补 0≤f(x)<1。
SUSTECH-04 / HHU-08 / RUC-02 为 keep，剥离标注与校对说明。
"""

YEAR = 2026


def _note(text: str, qid: str) -> str:
    return f"> **[AI 修订说明]** {text}（[查看原记录](/archived/2026#{qid.lower()})）"


QUESTIONS = [
    # ================= MA-07（8 题） =================
    {
        "id": "2026-MA-NJUST-02",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题 (2) 按字面极限不存在（左右极限 $\\pm\\infty$），按疑似原意修订为 $\\frac1{\\sin x}-\\frac1{e^{x}-1}$，极限为 $\\frac12$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "(2) **[疑似有误]** $\\lim_{x\\to0}\\left(\\frac{1}{\\sin x}-\\frac{\\sin x}{e^{x}-1}\\right)$。",
                "new": "(2) $\\lim_{x\\to0}\\left(\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}\\right)$。",
            }
        ],
        "paper_only": [
            {"find": "2. 求极限：", "new": "2. **[AI 修订]** 求极限："},
            {
                "find": "(2) $\\lim_{x\\to0}\\left(\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}\\right)$。",
                "new": "(2) $\\lim_{x\\to0}\\left(\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}\\right)$。\n\n"
                + _note("原题 (2) 按字面极限不存在（左右极限 $\\pm\\infty$），按疑似原意修订为 $\\frac1{\\sin x}-\\frac1{e^{x}-1}$，极限为 $\\frac12$。", "2026-MA-NJUST-02"),
            },
            {
                "find": "> **[AI 校对说明]** 第 (2) 小题原标注“可能有误”。按所给式子，当 $x\\to0$ 时 $\\frac{1}{\\sin x}-\\frac{\\sin x}{e^{x}-1}$ 含 $\\frac{1}{x}$ 项，极限不是有限值；疑原式应为 $\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}$ 等形式。此处保留原式。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "**(2)** 按题面原式",
                "end": "但这不是题面原式。",
                "new": """**(2)** 通分：
$$
\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}
=\\frac{e^{x}-1-\\sin x}{\\sin x\\,(e^{x}-1)}.
$$
当 $x\\to0$ 时，$e^{x}-1=x+\\frac{x^2}{2}+O(x^3)$，$\\sin x=x+O(x^3)$，故
$$
e^{x}-1-\\sin x=\\frac{x^2}{2}+O(x^3),
\\qquad
\\sin x\\,(e^{x}-1)=x^2+O(x^4).
$$
于是
$$
\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}
=\\frac{\\frac{x^2}{2}+O(x^3)}{x^2+O(x^4)}
\\longrightarrow\\frac12,
$$
即
$$
\\boxed{\\,\\lim_{x\\to0}\\left(\\frac{1}{\\sin x}-\\frac{1}{e^{x}-1}\\right)=\\frac12\\,}.
$$""",
            },
            {
                "op": "find",
                "find": "若主部为 $1/x$，则双侧极限必不存在，而左右极限可能异号无穷。",
                "new": "若主部为 $1/x$，则双侧极限必不存在，而左右极限可能异号无穷。原回忆式 $\\frac1{\\sin x}-\\frac{\\sin x}{e^x-1}$ 通分后分子主部为 $x$，正是主部 $1/x$ 的情形。",
            },
        ],
    },
    {
        "id": "2026-MA-NJUST-05",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题未界定 $x+\\frac1n$ 的取值范围，补写“$f$ 在包含 $I$ 的开区间上有连续导数”（推断修订）。",
        },
        "ops": [
            {"find": "5. **[疑似有误]** 设 $f(x)$", "new": "5. 设 $f(x)$"},
            {
                "find": "设 $f(x)$ 在 $I$ 上有连续的导数，记 $F_n(x)=n f\\left(x+\\frac{1}{n}\\right)-n f(x)$。",
                "new": "设 $f(x)$ 在包含 $I$ 的开区间上有连续的导数，记 $F_n(x)=n f\\left(x+\\frac{1}{n}\\right)-n f(x)$。",
            }
        ],
        "paper_only": [
            {"find": "5. **[疑似有误]** 设 $f(x)$", "new": "5. **[AI 修订]** 设 $f(x)$"},
            {
                "find": "(2) 若 $I$ 为有界开区间， $\\lbrace F_n(x)\\rbrace$ 是否一致收敛？给出理由。",
                "new": "(2) 若 $I$ 为有界开区间， $\\lbrace F_n(x)\\rbrace$ 是否一致收敛？给出理由。\n\n"
                + _note("原题未界定 $x+\\frac1n$ 的取值范围，补写“$f$ 在包含 $I$ 的开区间上有连续导数”。", "2026-MA-NJUST-05"),
            },
            {
                "find": "> **[AI 校对说明]** 当 $I$ 为有界闭区间时，对接近右端点的 $x$， $x+\\frac{1}{n}$ 可能超出 $I$，从而 $F_n(x)$ 未必有定义；且一致收敛性需明确收敛对象与定义域。原题如此，未作改动。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "先指出原题的字面问题：", "end": "或只在使 $x+\\frac1n\\in I$ 的定义域上讨论。", "new": ""},
            {"op": "find", "find": "(1) 若 $I=[a,b]$ 且补足上述定义条件，则", "new": "(1) 若 $I=[a,b]$，则"},
        ],
    },
    {
        "id": "2026-MA-NKU-01",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "题干参数 $a$ 与 $\\alpha$ 混用，统一为 $a$（推断修订）。",
        },
        "ops": [
            {"find": "1. **[疑似有误]** 设常数 $a>0$，计算积分", "new": "1. 设常数 $a>0$，计算积分"},
            {"find": "x^{\\alpha+1}", "new": "x^{a+1}"},
        ],
        "paper_only": [
            {"find": "1. 设常数 $a>0$", "new": "1. **[AI 修订]** 设常数 $a>0$"},
            {
                "find": "$$\n\\int_{1}^{+\\infty} \\frac{\\cos(\\ln x)}{x^{a+1}} \\,\\mathrm{d}x\n$$",
                "new": "$$\n\\int_{1}^{+\\infty} \\frac{\\cos(\\ln x)}{x^{a+1}} \\,\\mathrm{d}x\n$$\n\n"
                + _note("题干参数 $a$ 与 $\\alpha$ 混用，统一为 $a$。", "2026-MA-NKU-01"),
            },
            {
                "find": "> **[AI 校对说明]** 题干给出 $a>0$，被积函数中却出现 $\\alpha$，两者疑似为同一参数；请核对应为 $a$ 还是 $\\alpha$（或分母指数是否应为 $a+1$）。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "find",
                "find": "题中给出 $a>0$，而积分中写的是 $\\alpha$，应视为同一参数；以下将其统一记为 $a$（若保留 $\\alpha$ 且 $\\alpha>0$，把结果中的 $a$ 换成 $\\alpha$ 即可）。",
                "new": "",
            }
        ],
    },
    {
        "id": "2026-MA-NUAA-07",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "(1) 结论不等号方向相反（$f=g=x$ 反例），订正为 $(b-a)\\int fg\\ge\\int f\\int g$，条件补“对任意 $x,y$”；(2) 原 $\\le$ 方向亦不成立（$f=\\frac{x}{2-x}$ 反例）且缺取值范围，订正为 $\\ge$ 并补 $0\\le f(x)<1$（推断修订）。",
        },
        "ops": [
            {"find": "在 $[a,b]$ 上连续。**[疑似有误]**", "new": "在 $[a,b]$ 上连续。"},
            {
                "find": "(1) 若 $\\left[ f(x) - f(y) \\right]\\left[ g(x) - g(y) \\right] \\ge 0$，证明：",
                "new": "(1) 若对任意 $x,y\\in[a,b]$，$\\left[ f(x) - f(y) \\right]\\left[ g(x) - g(y) \\right] \\ge 0$，证明：",
            },
            {
                "find": "$$\n\\int_a^b f(x)\\,\\mathrm{d}x \\int_a^b g(x)\\,\\mathrm{d}x \\ge (b-a)\\int_a^b f(x)g(x)\\,\\mathrm{d}x.\n$$",
                "new": "$$\n(b-a)\\int_a^b f(x)g(x)\\,\\mathrm{d}x \\ge \\int_a^b f(x)\\,\\mathrm{d}x \\int_a^b g(x)\\,\\mathrm{d}x.\n$$",
            },
            {
                "find": "(2) $\\int_0^1 \\frac{f(x)}{1-f(x)}\\,\\mathrm{d}x \\le \\frac{\\int_0^1 f(x)\\,\\mathrm{d}x}{\\int_0^1 [1-f(x)]\\,\\mathrm{d}x}$。",
                "new": "(2) 若 $0\\le f(x)<1$，$\\int_0^1 \\frac{f(x)}{1-f(x)}\\,\\mathrm{d}x \\ge \\frac{\\int_0^1 f(x)\\,\\mathrm{d}x}{\\int_0^1 [1-f(x)]\\,\\mathrm{d}x}$。",
            },
        ],
        "paper_only": [
            {"find": "7. 设 $f(x)$，$g(x)$ 在 $[a,b]$ 上连续。", "new": "7. **[AI 修订]** 设 $f(x)$，$g(x)$ 在 $[a,b]$ 上连续。"},
            {
                "find": "(2) 若 $0\\le f(x)<1$，$\\int_0^1 \\frac{f(x)}{1-f(x)}\\,\\mathrm{d}x \\ge \\frac{\\int_0^1 f(x)\\,\\mathrm{d}x}{\\int_0^1 [1-f(x)]\\,\\mathrm{d}x}$。",
                "new": "(2) 若 $0\\le f(x)<1$，$\\int_0^1 \\frac{f(x)}{1-f(x)}\\,\\mathrm{d}x \\ge \\frac{\\int_0^1 f(x)\\,\\mathrm{d}x}{\\int_0^1 [1-f(x)]\\,\\mathrm{d}x}$。\n\n"
                + _note("(1) 结论不等号方向相反（$f=g=x$ 反例），订正为切比雪夫方向；条件补“对任意 $x,y$”。(2) 原 $\\le$ 方向亦不成立（$f=\\frac{x}{2-x}$ 反例）且缺取值范围，订正为 $\\ge$ 并补 $0\\le f(x)<1$。", "2026-MA-NUAA-07"),
            },
            {
                "find": "> **[AI 校对说明]** 第 (1) 问的不等式条件宜理解为对任意 $x,y \\in [a,b]$ 成立；第 (2) 问原题未给出 $f(x)$ 的取值范围（如 $0 \\le f(x) < 1$），且积分号内微分符号按排版惯例补为 $\\mathrm{d}x$，请核对原题。",
                "new": "",
            },
        ],
        "sol_full_new": r"""#### 参考解答

**(1)** 考虑二重积分
$$
D=\int_a^b\int_a^b [f(x)-f(y)][g(x)-g(y)]\,\mathrm dx\,\mathrm dy.
$$
由条件（对任意 $x,y\in[a,b]$，$[f(x)-f(y)][g(x)-g(y)]\ge 0$）知 $D\ge 0$。另一方面展开得
$$
\begin{aligned}
D
&=\int_a^b\int_a^b\bigl(f(x)g(x)+f(y)g(y)\\
&\qquad\qquad -f(x)g(y)-f(y)g(x)\bigr)\,\mathrm dx\,\mathrm dy\\
&=2(b-a)\int_a^b f(x)g(x)\,\mathrm dx
-2\int_a^b f(x)\,\mathrm dx\int_a^b g(x)\,\mathrm dx.
\end{aligned}
$$
于是 $D\ge 0$，即
$$
(b-a)\int_a^b f(x)g(x)\,\mathrm dx\ge \int_a^b f(x)\,\mathrm dx\int_a^b g(x)\,\mathrm dx.
$$

**(2)** 设 $0\le f(x)<1$。记
$$
A=\int_0^1 f(x)\,\mathrm dx.
$$
由 $0\le f(x)<1$ 且 $f$ 连续，知 $0\le A<1$，且
$$
\int_0^1[1-f(x)]\,\mathrm dx=1-A>0.
$$
令
$$
\varphi(t)=\frac{t}{1-t},\qquad 0\le t<1.
$$
有
$$
\varphi''(t)=\frac{2}{(1-t)^3}>0,
$$
故 $\varphi$ 为凸函数。由琴生不等式得
$$
\int_0^1\frac{f(x)}{1-f(x)}\,\mathrm dx
=\int_0^1\varphi(f(x))\,\mathrm dx
\ge \varphi\left(\int_0^1 f(x)\,\mathrm dx\right)
=\frac{A}{1-A}.
$$
而
$$
\frac{A}{1-A}
= \frac{\int_0^1 f(x)\,\mathrm dx}
{\int_0^1[1-f(x)]\,\mathrm dx},
$$
故
$$
\int_0^1\frac{f(x)}{1-f(x)}\,\mathrm dx \ge \frac{\int_0^1 f(x)\,\mathrm dx}{\int_0^1[1-f(x)]\,\mathrm dx}.
$$

#### 拓展与思考

按原题方向命题不真：(1) 取 $f=g=x$（$[0,1]$ 上 $\frac14<\frac13$）；(2) 取 $f(x)=\frac{x}{2-x}$（$2\ln2-1\approx0.386>\frac13$）。二重积分法证明切比雪夫型积分不等式的通式是
$$
\int_a^b\int_a^b [f(x)-f(y)][g(x)-g(y)]\,\mathrm dx\,\mathrm dy,
$$
其符号直接对应 $f,g$ 的同向或反向单调性。第 (2) 问是凸函数琴生不等式的典型应用；使用前必须保证 $f$ 的取值使分母为正，即 $0\le f(x)<1$，否则积分可能无意义且不等式方向会改变。""",
    },
    {
        "id": "2026-MA-NUAA-09",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题“(???)”语缺，按解答整理为“讨论 $(0,0)$ 处连续性、偏导数存在性与可微性”（推断修订）。",
        },
        "ops": [
            {"find": "9. **[疑似有误]** 已知", "new": "9. 已知"},
            {
                "find": "求 $f(x,y)$ 偏导存在性、可微性、连续性（???），以及 $f(x,y)$ 在 $(0,0)$ 点沿方向 $\\mathbf{l} = (\\cos\\theta, \\sin\\theta)$ 的方向导数。",
                "new": "讨论 $f(x,y)$ 在 $(0,0)$ 处的连续性、偏导数存在性与可微性，并求 $f(x,y)$ 在 $(0,0)$ 点沿方向 $\\mathbf{l} = (\\cos\\theta, \\sin\\theta)$ 的方向导数。",
            },
        ],
        "paper_only": [
            {"find": "9. 已知", "new": "9. **[AI 修订]** 已知"},
            {
                "find": "并求 $f(x,y)$ 在 $(0,0)$ 点沿方向 $\\mathbf{l} = (\\cos\\theta, \\sin\\theta)$ 的方向导数。",
                "new": "并求 $f(x,y)$ 在 $(0,0)$ 点沿方向 $\\mathbf{l} = (\\cos\\theta, \\sin\\theta)$ 的方向导数。\n\n"
                + _note("原题“(???)”语缺，按解答整理为“讨论 $(0,0)$ 处连续性、偏导数存在性与可微性”。", "2026-MA-NUAA-09"),
            },
            {
                "find": "> **[AI 校对说明]** 原题此处表述为“偏导存在可微性连续性 (???)”，语义不完整；按字面暂整理为“偏导存在性、可微性、连续性”，具体所求请核对原题。",
                "new": "",
            },
        ],
    },
    {
        "id": "2026-MA-NUAA-10",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题末句缺被表示对象，明确为将 $z_{xx}+z_{yy}=0$ 用 $u,v$ 表示；$\\sqrt{u^2+v^2}$ 仅在 $(u,v)\\ne(0,0)$ 处适用（推断修订）。",
        },
        "ops": [
            {"find": "10. **[疑似有误]** $z = z(x,y)$ 存在二阶偏导", "new": "10. $z = z(x,y)$ 存在二阶偏导"},
            {"find": "且 $z_{xx} + z_{yy} = 0$，用 $u,v$ 作自变量表示。", "new": "且 $z_{xx} + z_{yy} = 0$，将该方程用 $u,v$ 作自变量表示。"},
        ],
        "paper_only": [
            {"find": "10. $z = z(x,y)$ 存在二阶偏导", "new": "10. **[AI 修订]** $z = z(x,y)$ 存在二阶偏导"},
            {
                "find": "且 $z_{xx} + z_{yy} = 0$，将该方程用 $u,v$ 作自变量表示。",
                "new": "且 $z_{xx} + z_{yy} = 0$，将该方程用 $u,v$ 作自变量表示。\n\n"
                + _note("原题末句缺被表示对象，明确为将 $z_{xx}+z_{yy}=0$ 用 $u,v$ 表示；换元后 $\\sqrt{u^2+v^2}$ 仅在 $(u,v)\\ne(0,0)$ 处适用。", "2026-MA-NUAA-10"),
            },
            {
                "find": "> **[AI 校对说明]** 原题末句“用 $u,v$ 自变量表示”缺少被表示的对象，通常可能要求将 $z_{xx}+z_{yy}=0$ 用新变量 $u,v$ 表示；此处保留原文，请核对。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "find",
                "find": "故在 \\((x,y)\\ne(0,0)\\) 时",
                "new": "故在 \\((x,y)\\ne(0,0)\\)（即 $(u,v)\\ne(0,0)$）时",
            }
        ],
    },
    {
        "id": "2026-MA-SUSTECH-03",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "$\\Sigma$ 写作球体不等式，第二型曲面积分应针对曲面，订正为球面 $x^2+y^2+z^2=r^2$ 外侧（推断修订）。",
        },
        "ops": [
            {"find": "$\\Sigma: x^2+y^2+z^2 \\le 1$ 外侧：", "new": "$\\Sigma_r: x^2+y^2+z^2 = r^2$ 外侧："},
        ],
        "stem_only": [
            {"find": "3. **\\[疑似有误]** 第二型曲面积分", "new": "3. 第二型曲面积分"},
        ],
        "paper_only": [
            {"find": "3. **[疑似有误]** 第二型曲面积分", "new": "3. **[AI 修订]** 第二型曲面积分"},
            {
                "find": "$$\n\\iint_{\\Sigma} y^2 \\,\\mathrm{d}y\\,\\mathrm{d}z + yz^2 \\,\\mathrm{d}z\\,\\mathrm{d}x + z^2 x \\,\\mathrm{d}x\\,\\mathrm{d}y.\n$$",
                "new": "$$\n\\iint_{\\Sigma} y^2 \\,\\mathrm{d}y\\,\\mathrm{d}z + yz^2 \\,\\mathrm{d}z\\,\\mathrm{d}x + z^2 x \\,\\mathrm{d}x\\,\\mathrm{d}y.\n$$\n\n"
                + _note("$\\Sigma$ 写作球体不等式，第二型曲面积分应针对曲面，订正为球面 $x^2+y^2+z^2=r^2$ 外侧。", "2026-MA-SUSTECH-03"),
            },
            {
                "find": "> **[AI 校对说明]** 题干中 $\\Sigma$ 写作球体不等式 $x^2+y^2+z^2\\le 1$ 且出现 $r>0$，但第二型曲面积分应针对曲面；疑似原题应为球面 $x^2+y^2+z^2=r^2$（或 $x^2+y^2+z^2=1$）取外侧，请核对。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "题干中的第二型曲面积分应针对曲面", "end": "则取 $r=1$。", "new": ""},
            {
                "op": "find",
                "find": "\\iint_{\\Sigma_r}y^2\\,\\mathrm{d}y\\,\\mathrm{d}z+yz^2\\,\\mathrm{d}z\\,\\mathrm{d}x+z^2x\\,\\mathrm{d}x\\,\\mathrm{d}y",
                "new": "\\iint_{\\Sigma}y^2\\,\\mathrm{d}y\\,\\mathrm{d}z+yz^2\\,\\mathrm{d}z\\,\\mathrm{d}x+z^2x\\,\\mathrm{d}x\\,\\mathrm{d}y",
            },
        ],
    },
    {
        "id": "2026-MA-XMU-06",
        "action": "revise",
        "shard": "MA-07",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题被积函数缺求和号（单分量按字面命题不成立，反例 $\\frac{2\\pi}{5}\\ne0$），补 $\\sum_{i=1}^{3}$（推断修订）。",
        },
        "ops": [
            {"find": "6. （20 分）**[疑似有误]** 记", "new": "6. （20 分）记"},
            {
                "find": "\\iiint_{B_r \\setminus B_\\varepsilon} \\frac{x_i \\dfrac{\\partial f}{\\partial x_i}(\\mathbf{x})}{|\\mathbf{x}|^{3}} \\,\\mathrm{d}V",
                "new": "\\iiint_{B_r \\setminus B_\\varepsilon} \\sum_{i=1}^{3}\\frac{x_i \\dfrac{\\partial f}{\\partial x_i}(\\mathbf{x})}{|\\mathbf{x}|^{3}} \\,\\mathrm{d}V",
            },
        ],
        "paper_only": [
            {"find": "6. （20 分）记", "new": "6. （20 分）**[AI 修订]** 记"},
            {
                "find": "= -4\\pi f(\\mathbf{0}).\n$$",
                "new": "= -4\\pi f(\\mathbf{0}).\n$$\n\n"
                + _note("原题被积函数缺求和号（单分量按字面命题不成立），补 $\\sum_{i=1}^{3}$ 与右端 $-4\\pi f(\\mathbf 0)$ 匹配。", "2026-MA-XMU-06"),
            },
            {
                "find": "> **[AI 校对说明]** 积分中只出现了单个分量 $x_i \\dfrac{\\partial f}{\\partial x_i}$，若按此字面计算，极限为 $-\\dfrac{4\\pi}{3} f(\\mathbf{0})$；右端的 $-4\\pi f(\\mathbf{0})$ 对应的是对 $i = 1, 2, 3$ 求和（即 $\\dfrac{\\mathbf{x} \\cdot \\nabla f}{|\\mathbf{x}|^3}$）的情形。回忆版可能遗漏了求和号，此处保留原题面未作改动。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "先指出：按题面所写", "end": "矛盾。", "new": ""},
            {"op": "find", "find": "因此原题应为对 $i=1,2,3$ 求和的修正形式：", "new": ""},
            {"op": "find", "find": "下面证明修正后的结论。", "new": "证明："},
            {
                "op": "find",
                "find": "求和后方向导数核才具有球对称的通量，从而只留下原点函数值。",
                "new": "求和后方向导数核才具有球对称的通量，从而只留下原点函数值。若按原题字面只保留单个分量（不求和），命题不成立：反例取 $r=1$，$f(\\mathbf x)=(|\\mathbf x|^2-1)x_1$，则 $f$ 在 $\\partial B_1$ 上为零、$f(\\mathbf 0)=0$，而 $\\iiint \\frac{x_1\\partial_1 f}{|\\mathbf x|^3}\\,\\mathrm dV=\\frac{2\\pi}{5}\\ne0$。",
            },
        ],
    },
    # ================= MA-12（4 题） =================
    {
        "id": "2026-MA-JSNU-06",
        "action": "revise",
        "shard": "MA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题求导点写作 $x=\\frac{\\pi}{4}$，按参数方程惯例结合 $x=\\cos^4 t$ 应为参数 $t=\\frac{\\pi}{4}$（此时 $x=\\frac14$，$y''=4$）（推断修订）。",
        },
        "ops": [
            {"find": "6. （10 分）**[疑似有误]** 设函数", "new": "6. （10 分）设函数"},
            {"find": "求 $\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{x=\\frac{\\pi}{4}}$。", "new": "求 $\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{t=\\frac{\\pi}{4}}$。"},
        ],
        "paper_only": [
            {"find": "6. （10 分）设函数", "new": "6. （10 分）**[AI 修订]** 设函数"},
            {
                "find": "求 $\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{t=\\frac{\\pi}{4}}$。",
                "new": "求 $\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{t=\\frac{\\pi}{4}}$。\n\n"
                + _note("原题求导点写作 $x=\\frac{\\pi}{4}$，按参数方程惯例结合 $x=\\cos^4 t$ 应为参数 $t=\\frac{\\pi}{4}$（此时 $x=\\frac14$，$y''=4$）。", "2026-MA-JSNU-06"),
            },
            {
                "find": "> **[AI 校对说明]** 参数方程中通常对 $t$ 指定求导点；原题写作 $x=\\frac{\\pi}{4}$，疑似应为 $t=\\frac{\\pi}{4}$，请核实。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "在 $x=\\dfrac{\\pi}{4}$ 处（注意 $0<\\dfrac{\\pi}{4}<1$），",
                "end": "=\\frac{1}{2}\\cdot 8=4.$$",
                "new": """由题意 $t=\\dfrac{\\pi}{4}$，此时
$$x=\\cos^{4}\\frac{\\pi}{4}=\\left(\\frac{\\sqrt{2}}{2}\\right)^{4}=\\frac14,$$
于是
$$\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{t=\\frac{\\pi}{4}}
=\\frac{1}{2}\\left(\\frac14\\right)^{-\\frac{3}{2}}
=\\frac{1}{2}\\cdot 8
=4.$$
故
$$
\\boxed{\\,\\left.\\frac{d^{2}y}{dx^{2}}\\right|_{t=\\frac{\\pi}{4}}=4\\,}.
$$""",
            },
            {
                "op": "find",
                "find": "本题中由 $\\cos^{2}t\\ge0$ 可消参得到单值函数，这是简化计算的关键。",
                "new": "本题中由 $\\cos^{2}t\\ge0$ 可消参得到单值函数，这是简化计算的关键。注：原回忆写作 $x=\\dfrac{\\pi}{4}$；由于 $y$ 已消参为 $x$ 的单值函数且 $\\dfrac{\\pi}{4}\\approx0.785\\in(0,1]$，按 $x$ 值理解也可求值（$y''=\\dfrac12\\left(\\frac{\\pi}{4}\\right)^{-3/2}=\\dfrac{4}{\\pi\\sqrt{\\pi}}$），但按参数方程惯例应指定参数值，故修订为 $t=\\dfrac{\\pi}{4}$（对应 $x=\\dfrac14$）。",
            },
        ],
    },
    {
        "id": "2026-MA-JSNU-09",
        "action": "revise",
        "shard": "MA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题条件不足（$f\\equiv1$ 反例：$4>\\frac43$），补写 $\\int_0^2 f\\,\\mathrm{d}x=0$（推断修订）。",
        },
        "ops": [
            {"find": "9. （10 分）**[疑似有误]** 已知", "new": "9. （10 分）已知"},
            {
                "find": "且满足 $f(0)=f(2)$，证明：",
                "new": "且满足 $f(0)=f(2)$，$\\int_{0}^{2}f(x)\\,\\mathrm{d}x=0$，证明：",
            },
        ],
        "paper_only": [
            {"find": "9. （10 分）已知", "new": "9. （10 分）**[AI 修订]** 已知"},
            {
                "find": "$$\n\\left(\\int_{0}^{2} x f(x)\\,dx\\right)^{2}\\leq \\frac{2}{3}\\int_{0}^{2}(f(x))^{2}\\,dx.\n$$",
                "new": "$$\n\\left(\\int_{0}^{2} x f(x)\\,dx\\right)^{2}\\leq \\frac{2}{3}\\int_{0}^{2}(f(x))^{2}\\,dx.\n$$\n\n"
                + _note("原题条件不足（$f\\equiv1$ 反例：$4>\\frac43$），补写 $\\int_0^2 f\\,\\mathrm{d}x=0$。", "2026-MA-JSNU-09"),
            },
            {
                "find": "> **[AI 校对说明]** 条件 $f(0)=f(2)$ 不足以保证该不等式；例如 $f(x)\\equiv 1$ 时左端为 $4$、右端为 $\\frac{4}{3}$。推测可能遗漏了 $f(0)=f(2)=0$ 或 $\\int_{0}^{2}f(x)\\,dx=0$ 等条件，请核实原题。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "先指出原题条件不足。", "end": "在此修正条件下证明如下。", "new": ""},
            {
                "op": "find",
                "find": "若原题保留 $f(0)=f(2)$，该条件只由 Rolle 定理保证某点导数为零，并不能控制均值，因此不足以推出该积分不等式。",
                "new": "若原题保留 $f(0)=f(2)$，该条件只由 Rolle 定理保证某点导数为零，并不能控制均值，因此不足以推出该积分不等式。反例：$f\\equiv1$ 时左端为 $4$、右端为 $\\frac43$。",
            },
        ],
    },
    {
        "id": "2026-MA-JSNU-15",
        "action": "revise",
        "shard": "MA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "附加条件 $x\\ne k\\pi$ 与幂级数无关，系抄录混入，删去（推断修订）。",
        },
        "ops": [
            {"find": "15. （10 分）**[疑似有误]** 计算幂级数", "new": "15. （10 分）计算幂级数"},
            {
                "find": "$$\n\\sum_{n=1}^{\\infty}(-1)^{n-1} n x^{n+1}\\quad (x\\neq k\\pi,\\ k\\neq 0)\n$$",
                "new": "$$\n\\sum_{n=1}^{\\infty}(-1)^{n-1} n x^{n+1}\n$$",
            },
        ],
        "paper_only": [
            {"find": "15. （10 分）计算幂级数", "new": "15. （10 分）**[AI 修订]** 计算幂级数"},
            {
                "find": "$$\n\\sum_{n=1}^{\\infty}(-1)^{n-1} n x^{n+1}\n$$\n\n的和函数。",
                "new": "$$\n\\sum_{n=1}^{\\infty}(-1)^{n-1} n x^{n+1}\n$$\n\n的和函数。\n\n"
                + _note("附加条件 $x\\ne k\\pi$ 与幂级数无关，系抄录混入，删去。", "2026-MA-JSNU-15"),
            },
            {
                "find": "> **[AI 校对说明]** 所给级数为幂级数，其收敛域应由 $|x|<1$ 等条件刻画；附加条件 $x\\neq k\\pi,\\ k\\neq 0$ 与幂级数无直接关系，疑似抄录时混入其他题目或漏写项，请核实原题。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "find",
                "find": "题中附加条件 $x\\ne k\\pi,\\ k\\ne0$ 与幂级数无关，疑似抄录混入；按幂级数理解，先确定收敛域。",
                "new": "先确定收敛域。",
            }
        ],
    },
    {
        "id": "2026-MA-JXNU-06",
        "action": "revise",
        "shard": "MA-12",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原命题不成立（$x_n=\\sin(\\ln n)$ 反例），补“单调”条件；补单调后相邻差趋于零为自动满足的冗余条件（推断修订）。",
        },
        "ops": [
            {
                "find": "6. **[疑似有误]** 若数列 $\\lbrace x_n\\rbrace$ 有界，且满足 $\\lim_{n\\to\\infty}(x_n-x_{n-1})=0$，则数列 $\\lbrace x_n\\rbrace$ 收敛。",
                "new": "6. 若数列 $\\lbrace x_n\\rbrace$ 单调有界，则数列 $\\lbrace x_n\\rbrace$ 收敛。",
            }
        ],
        "paper_only": [
            {"find": "6. 若数列 $\\lbrace x_n\\rbrace$ 单调有界", "new": "6. **[AI 修订]** 若数列 $\\lbrace x_n\\rbrace$ 单调有界"},
            {
                "find": "则数列 $\\lbrace x_n\\rbrace$ 收敛。",
                "new": "则数列 $\\lbrace x_n\\rbrace$ 收敛。\n\n"
                + _note("原命题不成立（$x_n=\\sin(\\ln n)$ 反例），补“单调”条件；补单调后相邻差趋于零为自动满足的冗余条件。", "2026-MA-JXNU-06"),
            },
            {
                "find": "> **[AI 校对说明]** 原命题不成立：有界且相邻项之差趋于 $0$ 的数列未必收敛，例如 $x_n=\\sin(\\ln n)$（$n\\ge1$）有界且相邻差趋于 $0$，但不收敛；原题可能缺少“单调”等条件，需核对。",
                "new": "",
            },
        ],
        "sol_full_new": r"""#### 参考解答

由单调有界定理，单调有界数列必收敛。设 $\lbrace x_n\rbrace$ 单调递增（递减情形同理），由有界性知 $\lbrace x_n\rbrace$ 有上界，故极限 $\lim_{n\to\infty}x_n$ 存在，即 $\lbrace x_n\rbrace$ 收敛。

#### 拓展与思考

仅有“有界 + 相邻项之差趋于零”推不出收敛。反例：$x_n=\sin(\ln n)$（$n\ge1$）有界（$|x_n|\le1$），且由和差化积与 $|\sin t|\le|t|$ 得
$$|x_n-x_{n-1}|\le\left|\ln\frac{n}{n-1}\right|\to0,$$
但取 $p_k=\left\lfloor e^{2k\pi+\pi/2}\right\rfloor$，$q_k=\left\lfloor e^{2k\pi+3\pi/2}\right\rfloor$，有 $\sin(\ln p_k)\to1$、$\sin(\ln q_k)\to-1$，两个子列极限不同，故 $\{x_n\}$ 不收敛。关键在于：相邻项之差趋于零只控制“步长”，不能控制任意两项间的累积差，而收敛（Cauchy 准则）要求控制任意 $|x_m-x_n|$。补上“单调”后由单调有界定理立得收敛，此时相邻差条件是自动满足的冗余条件。""",
    },
    # ================= HA-02（4 题） =================
    {
        "id": "2026-HA-CUMTB-10",
        "action": "revise",
        "shard": "HA-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题 $f(x)=\\prod(x-a_i)$ 按字面显然可约（$n\\ge2$ 时已写成一次因式乘积），按常见修正题订正为 $F(x)=\\prod(x-a_i)-1$（推断修订，非逐字原卷）。",
        },
        "ops": [
            {"find": "10. **[疑似有误]** 设 $a_1", "new": "10. 设 $a_1"},
            {
                "find": "证明：$f(x)=(x-a_1)(x-a_2)\\cdots(x-a_n)$ 在有理数域上不可约。",
                "new": "证明：$f(x)=(x-a_1)(x-a_2)\\cdots(x-a_n)-1$ 在有理数域上不可约。",
            },
        ],
        "paper_only": [
            {"find": "10. 设 $a_1", "new": "10. **[AI 修订]** 设 $a_1"},
            {
                "find": "证明：$f(x)=(x-a_1)(x-a_2)\\cdots(x-a_n)-1$ 在有理数域上不可约。",
                "new": "证明：$f(x)=(x-a_1)(x-a_2)\\cdots(x-a_n)-1$ 在有理数域上不可约。\n\n"
                + _note("原题 $\\prod(x-a_i)$ 按字面显然可约（$n\\ge2$），按常见修正题订正为 $\\prod(x-a_i)-1$，非逐字原卷。", "2026-HA-CUMTB-10"),
            },
            {
                "find": "> **[AI 校对说明]** 原题结论“在有理数域上不可约”与 $f(x)$ 已写成一次因式乘积的形式相矛盾；疑原题应为 $f(x)+1$ 或其他修正，未擅自改动原题干。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "#### 参考解答（先纠正原题，再给出常见正确修正）", "end": "下面证明该修正命题。", "new": "#### 参考解答"},
            {
                "op": "find",
                "find": "通常还需增加 $n$ 为奇数等条件。",
                "new": "通常还需增加 $n$ 为奇数等条件。另注：原回忆题干 $f(x)=\\prod_{i=1}^n(x-a_i)$ 按字面不成立——$n\\ge2$ 时 $f$ 已写成一次因式乘积、显然可约（如 $a_1=0,a_2=1$ 时 $f=x(x-1)$），仅 $n=1$ 时一次不可约。",
            },
        ],
    },
    {
        "id": "2026-HA-OUC-04",
        "action": "revise",
        "shard": "HA-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "分块尺寸按可解排布写清：$A=\\begin{pmatrix}O_{(n-1)\\times1}&A_1\\\\A_2&O_{1\\times(n-1)}\\end{pmatrix}$，其中 $A_1$ 为 $(n-1)$ 阶对角阵、$A_2=\\frac1n$（推断修订）。",
        },
        "ops": [
            {"find": "4. **[疑似有误]** 已知", "new": "4. 已知"},
            {
                "find": "```math\nA = \\begin{pmatrix}\nO & A_1 \\\\\nA_2 & O\n\\end{pmatrix},",
                "new": "```math\nA = \\begin{pmatrix}\nO_{(n-1)\\times 1} & A_1 \\\\\nA_2 & O_{1\\times (n-1)}\n\\end{pmatrix},",
            },
        ],
        "paper_only": [
            {"find": "4. 已知", "new": "4. **[AI 修订]** 已知"},
            {
                "find": "求 $\\sum_{i=1}^{n}\\sum_{j=1}^{n}A_{ij}$。",
                "new": "求 $\\sum_{i=1}^{n}\\sum_{j=1}^{n}A_{ij}$。\n\n"
                + _note("分块尺寸按可解排布写清：$A_1$ 为 $(n-1)$ 阶对角阵、$A_2=\\frac1n$ 为 1 阶块。", "2026-HA-OUC-04"),
            },
            {
                "find": "> **[AI 校对说明]** 原式分块符号明显误排，已改为分块矩阵；但 $A_1$ 为 $(n-1)$ 阶对角矩阵而 $A_2$ 为标量 $1/n$，分块尺寸及求和上限 $n$ 可能不匹配，请核对 $A_2$ 是否应为同阶矩阵或分块阶数。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "find", "find": "使分块矩阵有意义的尺寸应理解为", "new": "按题设分块尺寸"},
        ],
    },
    {
        "id": "2026-HA-OUC-08",
        "action": "revise",
        "shard": "HA-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原 (3) “不存在 $B$ 使 $A=B^2$” 为假命题（$A=J_3(0)^2\\ne O$ 反例），改问向为“举例说明存在非零幂零矩阵 $A$ 与方阵 $B$ 使 $A=B^2$”（推断修订）。",
        },
        "ops": [
            {"find": "8. 已知 $X$ 是 $n$ 阶方阵", "new": "8. 已知 $X$ 是 $n$ 阶方阵"},
            {
                "find": "(3) **[疑似有误]** 若 $A$ 是幂零矩阵，证明：不存在 $n$ 阶方阵 $B$，使得 $A=B^2$。",
                "new": "(3) 举例说明：存在**非零**幂零矩阵 $A$ 与方阵 $B$，使得 $A=B^2$。",
            },
        ],
        "paper_only": [
            {"find": "8. 已知 $X$ 是 $n$ 阶方阵", "new": "8. **[AI 修订]** 已知 $X$ 是 $n$ 阶方阵"},
            {
                "find": "(3) 举例说明：存在**非零**幂零矩阵 $A$ 与方阵 $B$，使得 $A=B^2$。",
                "new": "(3) 举例说明：存在**非零**幂零矩阵 $A$ 与方阵 $B$，使得 $A=B^2$。\n\n"
                + _note("原 (3) “不存在 $B$ 使 $A=B^2$” 为假命题（$A=J_3(0)^2\\ne O$ 反例），改问向为存在性举例并强调 $A$ 非零。", "2026-HA-OUC-08"),
            },
            {
                "find": "> **[AI 校对说明]** 第 (3) 小问若允许 $A=O$，取 $B=O$ 即满足 $A=B^2$，命题不成立；可能缺少 $A\\neq O$ 或关于 $B$ 的其他条件，请核对原题。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "**(3)** 原题该命题不成立。",
                "end": "通常需额外限制 $A$ 的若尔当块结构才能讨论其是否为某个矩阵的平方。",
                "new": """**(3)** 取
$$
B=\\begin{pmatrix}0&1&0\\\\0&0&1\\\\0&0&0\\end{pmatrix},
\\qquad
A=B^2=\\begin{pmatrix}0&0&1\\\\0&0&0\\\\0&0&0\\end{pmatrix}.
$$
则 $B^3=O$，故 $B$ 是幂零矩阵；$A\\ne O$ 且 $A^2=B^4=O$，故 $A$ 也是非零幂零矩阵，且确有 $A=B^2$。这说明幂零矩阵可以是某个方阵的平方；一般地，判断幂零矩阵能否开平方需考察其若尔当块结构。""",
            }
        ],
    },
    {
        "id": "2026-HA-OUC-09",
        "action": "revise",
        "shard": "HA-02",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题缺“正交变换”条件（一般线性变换反例已证不成立），补写之（推断修订）。",
        },
        "ops": [
            {
                "find": "9. **[疑似有误]** 设 $\\varphi$ 是 $n$ 维欧氏空间 $V$ 上的线性变换",
                "new": "9. 设 $\\varphi$ 是 $n$ 维欧氏空间 $V$ 上的正交变换",
            }
        ],
        "paper_only": [
            {"find": "9. 设 $\\varphi$ 是 $n$ 维欧氏空间 $V$ 上的正交变换", "new": "9. **[AI 修订]** 设 $\\varphi$ 是 $n$ 维欧氏空间 $V$ 上的正交变换"},
            {
                "find": "证明：$U^{\\perp}$ 也是 $\\varphi$ 的不变子空间。",
                "new": "证明：$U^{\\perp}$ 也是 $\\varphi$ 的不变子空间。\n\n"
                + _note("原题缺“正交变换”条件（一般线性变换反例不成立），补写之。", "2026-HA-OUC-09"),
            },
            {
                "find": "> **[AI 校对说明]** 对一般线性变换该结论不成立；若 $\\varphi$ 为正交变换（或自伴变换等）则可由不变性推出 $U^{\\perp}$ 不变，题目可能缺少相应条件，请核对。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "#### 参考解答", "end": "因此原命题一般不成立。", "new": "#### 参考解答"},
            {"op": "find", "find": "下面给出使结论成立的常见修正条件。", "new": "证明："},
            {
                "op": "find",
                "find": "**修正一：若 $\\varphi$ 是自伴变换（在实内积空间中即对称变换）。**",
                "new": "**注：若 $\\varphi$ 为自伴变换（实内积空间中即对称变换），同理可证：**",
            },
            {"op": "find", "find": "**修正二：若 $\\varphi$ 是正交变换。**", "new": ""},
            {
                "op": "find",
                "find": "于是对任意 $y\\in U^{\\perp}$、$x\\in U$，存在 $z\\in U$ 使 $x=\\varphi z$。",
                "new": "即 $\\varphi^{-1}(U)=U$（有限维且 $\\varphi$ 可逆，$\\varphi(U)=U$）。于是对任意 $y\\in U^{\\perp}$、$x\\in U$，存在 $z\\in U$ 使 $x=\\varphi z$。",
            },
            {
                "op": "find",
                "find": "记忆要点是：自伴与正交变换在正交补问题上具有“转置/逆仍在不变子空间内”的性质。",
                "new": "记忆要点是：自伴与正交变换在正交补问题上具有“转置/逆仍在不变子空间内”的性质。对一般线性变换的反例：取 $V=\\mathbb{R}^2$（标准内积），$U=\\mathrm{span}\\{e_1\\}$，$\\varphi e_1=e_1$，$\\varphi e_2=e_1+e_2$，则 $U$ 是 $\\varphi$ 的不变子空间，而 $U^{\\perp}=\\mathrm{span}\\{e_2\\}$ 不是（$\\varphi e_2=e_1+e_2\\notin U^{\\perp}$）。",
            },
        ],
    },
    # ================= HA-09（5 题） =================
    {
        "id": "2026-HA-JNU-02",
        "action": "revise",
        "shard": "HA-09",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "题干限定 2 阶实方阵，按疑似漏写 “$=O$” 的原意补写（$(A+B)^4=(A+2B)^4=(A+3B)^4=O$）（推断修订，非逐字原卷）。",
        },
        "ops": [
            {"find": "2. **[疑似有误]** 设 $A,B$ 为 2 阶实方阵", "new": "2. 设 $A,B$ 为 2 阶实方阵"},
            {
                "find": "$$\n(A+B)^4=(A+2B)^4=(A+3B)^4,\n$$",
                "new": "$$\n(A+B)^4=(A+2B)^4=(A+3B)^4=O,\n$$",
            },
        ],
        "paper_only": [
            {"find": "2. 设 $A,B$ 为 2 阶实方阵", "new": "2. **[AI 修订]** 设 $A,B$ 为 2 阶实方阵"},
            {
                "find": "证明： $AB+BA=0$。",
                "new": "证明： $AB+BA=0$。\n\n"
                + _note("原题三式相等但未写 $=O$，按 2 阶方阵疑似漏写补写（不补时存在反例 $AB+BA=8I\\ne O$）。", "2026-HA-JNU-02"),
            },
        ],
        "sol_full_new": r"""#### 参考解答

记 $M_k=A+kB$（$k=1,2,3$）。由于 $M_k$ 为 2 阶方阵且 $M_k^4=O$，其特征值必全为 $0$，由 Hamilton-Cayley 定理知
$$
M_k^2=O\qquad(k=1,2,3).
$$
展开得
$$
A^2+k(AB+BA)+k^2B^2=O\qquad(k=1,2,3).
$$
这是关于矩阵 $(A^2,\ AB+BA,\ B^2)$ 的 3 阶 Vandermonde 线性方程组，其系数行列式
```math
\begin{vmatrix}
1 & 1 & 1\\
1 & 2 & 4\\
1 & 3 & 9
\end{vmatrix}
=(2-1)(3-1)(3-2)=2\neq 0,
```
故方程组仅有零解，即 $A^2=O$，$AB+BA=O$，$B^2=O$。特别地，
$$
\boxed{\,AB+BA=O\,}.
$$

#### 拓展与思考

若不补 "$=O$"，原命题不成立。反例：取
$$
A=\begin{pmatrix}1&-2\sqrt2\\2\sqrt2&-1\end{pmatrix},
\qquad
B=\begin{pmatrix}0&\sqrt2\\-\sqrt2&0\end{pmatrix},
$$
直接计算得 $(A+kB)^2$ 对 $k=1,2,3$ 分别为 $-I,\ I,\ -I$，故 $(A+kB)^4=I$（三式相等），然而
$$
AB=\begin{pmatrix}4&\sqrt2\\\sqrt2&4\end{pmatrix},
\quad
BA=\begin{pmatrix}4&-\sqrt2\\-\sqrt2&4\end{pmatrix}
\implies AB+BA=8I\ne O.
$$
构造反例的核心思路：让 $M_1^2,M_2^2,M_3^2$ 分别等于 $-I,+I,-I$，平方（4 次幂）后正负号被“抹平”成同一个 $I$，绕过了 $M_k^2$ 恒等的约束。另一常见回忆版本为 $(A+B)^2=(A+2B)^2=(A+3B)^2=C$：同理有 $A^2-C+k(AB+BA)+k^2B^2=O$（$k=1,2,3$），由同一个 Vandermonde 系数矩阵非奇异立得 $AB+BA=O$。做回忆版真题时若遇到“反直觉”的等幂条件，要警惕是否漏掉了 $=O$ 或记错了幂次。""",
    },
    {
        "id": "2026-HA-JNU-07",
        "action": "revise",
        "shard": "HA-09",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题缺“$A$ 实对称正定”条件（结论需 $A_1^{-1}$ 与严格不等式），补写之（推断修订）。",
        },
        "ops": [
            {"find": "7. **[疑似有误]** 设实对称矩阵", "new": "7. 设实对称正定矩阵"},
        ],
        "paper_only": [
            {"find": "7. 设实对称正定矩阵", "new": "7. **[AI 修订]** 设实对称正定矩阵"},
            {
                "find": "(2) 若 $A$ 的非对角线元素都不大于零，即当 $i \\ne j$ 时，$a_{ij} \\le 0$，证明： $A^{-1}$ 的元素都非负。",
                "new": "(2) 若 $A$ 的非对角线元素都不大于零，即当 $i \\ne j$ 时，$a_{ij} \\le 0$，证明： $A^{-1}$ 的元素都非负。\n\n"
                + _note("原题缺“$A$ 实对称正定”条件（结论需 $A_1^{-1}$ 与严格不等式），补写之。", "2026-HA-JNU-07"),
            },
            {
                "find": "> **[AI 校对说明]** 题干未说明 $A$（或 $A_1$）正定或可逆，但 (1) 直接使用 $A_1^{-1}$ 且结论为严格大于 $0$，(2) 使用 $A^{-1}$；原题可能遗漏“$A$ 为正定矩阵”等条件，请核对原卷。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "题干未说明 $A$ 正定", "end": "在此条件下给出完整证明。", "new": ""},
        ],
    },
    {
        "id": "2026-HA-JNU-09",
        "action": "revise",
        "shard": "HA-09",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "$J(0,n)$ 示意矩阵仅画 4 阶，改为 $n$ 阶文字描述（主对角线为 0、超对角线即主对角线上方紧邻斜线为 1）（推断修订）。",
        },
        "ops": [
            {"find": "9. **[疑似有误]** 设 $A$ 为 $n$ 阶复矩阵", "new": "9. 设 $A$ 为 $n$ 阶复矩阵"},
            {
                "find": "$J(0,n)$ 为对角线元素为 $0$ 的 Jordan 块，即\n\n```math\nJ(0,n) = \\begin{pmatrix}\n0 & & & \\\\\n1 & 0 & & \\\\\n& 1 & 0 & \\\\\n& & 1 & 0\n\\end{pmatrix}\n```",
                "new": "$J(0,n)$ 为 $n$ 阶幂零 Jordan 块：主对角线元素为 $0$，超对角线（主对角线上方紧邻斜线）元素为 $1$。",
            },
        ],
        "paper_only": [
            {"find": "9. 设 $A$ 为 $n$ 阶复矩阵", "new": "9. **[AI 修订]** 设 $A$ 为 $n$ 阶复矩阵"},
            {
                "find": "$$\n\\alpha,A\\alpha,A^2\\alpha,\\ldots,A^{n-1}\\alpha\n$$\n\n线性无关。",
                "new": "$$\n\\alpha,A\\alpha,A^2\\alpha,\\ldots,A^{n-1}\\alpha\n$$\n\n线性无关。\n\n"
                + _note("$J(0,n)$ 示意矩阵仅画 4 阶，改为 $n$ 阶文字描述（主对角线 0、超对角线 1）。", "2026-HA-JNU-09"),
            },
            {
                "find": "> **[AI 校对说明]** 题称 $J(0,n)$ 为 $n$ 阶 Jordan 块，但所给矩阵仅画出 4 阶情形，可能为示意或回忆不完整；若 $n\\ne4$，应以标准 $n$ 阶 Jordan 块理解，请核对原卷。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "find", "find": "题中 $J(0,n)$ 应按 $n$ 阶标准幂零 Jordan 块理解，即", "new": ""},
        ],
    },
    {
        "id": "2026-HA-JNU-10",
        "action": "revise",
        "shard": "HA-09",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原题缺“$A$ 正定”条件（结论要求 $\\lambda_i>0$），补写之（推断修订）。",
        },
        "ops": [
            {"find": "10. **[疑似有误]** 设 $A$ 为实对称矩阵，证明", "new": "10. 设 $A$ 为实对称正定矩阵，证明"},
        ],
        "paper_only": [
            {"find": "10. 设 $A$ 为实对称正定矩阵，证明", "new": "10. **[AI 修订]** 设 $A$ 为实对称正定矩阵，证明"},
            {
                "find": "其中 $\\lambda_1 \\ge \\lambda_2 \\ge \\cdots \\ge \\lambda_n>0$。",
                "new": "其中 $\\lambda_1 \\ge \\lambda_2 \\ge \\cdots \\ge \\lambda_n>0$。\n\n"
                + _note("原题缺“$A$ 正定”条件（结论要求 $\\lambda_i>0$），补写之。", "2026-HA-JNU-10"),
            },
            {
                "find": "> **[AI 校对说明]** 题干仅称 $A$ 为实对称矩阵，但结论要求所有 $\\lambda_i>0$，原题可能遗漏“$A$ 为正定矩阵”等条件，请核对。",
                "new": "",
            },
        ],
        "sol_ops": [
            {"op": "span", "start": "题干只给出“$A$ 为实对称矩阵”", "end": "以下在 $A$ 实对称正定的条件下证明。", "new": ""},
        ],
    },
    {
        "id": "2026-HA-JSNU-04",
        "action": "revise",
        "shard": "HA-09",
        "origin": {
            "status": "ai_revised",
            "verified": False,
            "note": "原 3×3 分块阵阶数互不相容且结论与 $C$ 无关，按常见二分块上三角题型 $\\begin{pmatrix}A&D\\\\0&B\\end{pmatrix}$ 修正（推断修订，非逐字原卷）。",
        },
        "ops": [
            {
                "find": "4. （15 分）**[疑似有误]** 设 $A$ 为 $m$ 阶方阵，$B$ 为 $n$ 阶方阵，$C$ 为 $m \\times n$ 阶矩阵，$D$ 为 $n \\times m$ 阶矩阵。证明：矩阵\n\n```math\nM = \\begin{pmatrix}\nA & D & \\\\\n & B & \\\\\n & & C\n\\end{pmatrix}\n```\n\n可逆的充分必要条件是 $A, B$ 均可逆，并在可逆时用 $A, B, C, D$ 及其逆矩阵表示 $M^{-1}$。",
                "new": "4. （15 分）设 $A$ 为 $m$ 阶方阵，$B$ 为 $n$ 阶方阵，$D$ 为 $m \\times n$ 阶矩阵。证明：分块上三角矩阵\n\n```math\nM = \\begin{pmatrix}\nA & D \\\\\n0 & B\n\\end{pmatrix}\n```\n\n可逆的充分必要条件是 $A, B$ 均可逆，并在可逆时用 $A, B, D$ 及其逆矩阵表示 $M^{-1}$。",
            }
        ],
        "paper_only": [
            {"find": "4. （15 分）设 $A$ 为 $m$ 阶方阵", "new": "4. （15 分）**[AI 修订]** 设 $A$ 为 $m$ 阶方阵"},
            {
                "find": "并在可逆时用 $A, B, D$ 及其逆矩阵表示 $M^{-1}$。",
                "new": "并在可逆时用 $A, B, D$ 及其逆矩阵表示 $M^{-1}$。\n\n"
                + _note("原 3×3 分块阵阶数互不相容且结论与 $C$ 无关，按常见二分块上三角题型修正，非逐字原卷；$M^{-1}$ 的四个块依次为 $A^{-1}$、$-A^{-1}DB^{-1}$、$0$、$B^{-1}$。", "2026-HA-JSNU-04"),
            },
            {
                "find": "> **[AI 校对说明]** 题设中各块阶数与该 $3\\times 3$ 分块阵的排布彼此不相容（第 1 行中 $A$ 为 $m$ 阶而 $D$ 为 $n\\times m$，列方向无法对齐），且结论只涉及 $A,B$ 是否可逆、未涉及对角块 $C$，疑为回忆时抄录有误。常见题型为 $2\\times 2$ 分块上三角阵（第 1 行 $A, D$，第 2 行 $0, B$；此时 $D$ 应为 $m\\times n$ 阶）可逆的充要条件及求逆，建议核对原题。",
                "new": "",
            },
        ],
        "sol_ops": [
            {
                "op": "span",
                "start": "先指出：按原题字面",
                "end": "**必要性**：",
                "new": "**必要性**：",
            }
        ],
    },
    # ================= keep（3 题） =================
    {
        "id": "2026-MA-SUSTECH-04",
        "action": "keep",
        "shard": "MA-07",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：结论 $f''(x)=f(x)$ 正确——对 $e^xf(x)$ 用 Rolle 得 $f'+f$ 的 $n+1$ 个零点，再对 $e^{-x}(f'+f)$ 用 Rolle 得 $f''-f=0$ 的 $n$ 个零点，校对说明按常规 Rolle 题型的推测不成立，题干按原卷回忆保留。",
        },
    },
    {
        "id": "2026-HA-HHU-08",
        "action": "keep",
        "shard": "HA-09",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：本题可解（由相似得 $y=6$），过渡矩阵 $P$ 不唯一是特征值 2 几何重数为 2 时特征子空间取基的自由度、并非题面错误；记号 $\\mathcal A/A$ 已区分，题干按原卷回忆保留。",
        },
    },
    {
        "id": "2026-HA-RUC-02",
        "action": "keep",
        "shard": "HA-02",
        "origin": {
            "status": "recall",
            "verified": True,
            "note": "复核为误标：唯一疑点是分值标注矛盾（题首 15 分与两小问各 10 分），属回忆分值差异；数学内容完好、解答完整，题干（含原分值）按原卷回忆保留。",
        },
    },
]
