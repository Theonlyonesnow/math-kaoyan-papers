"""2026 第一档 · 批 D 修订规格（17 题 ai_revised；6 道移交第二档题不硬编 spec）。

2027-01-02 用户 6 项裁决后定稿：HA-SWJTU-05 认可 4×4 矩阵 3 处 OCR 字符重建
（推断修订，非逐字原卷；按实数域求解）；MA-FJNU-12 第 (2) 问右端改为
(1/12)∫(f')²；MA-CHD-07 接受双修订；AD-FDU-24 题干补“无边曲面”。
本批落库即宣告 2026 第一档清零。
"""

YEAR = 2026

QUESTIONS = [
    {'id': '2026-HA-ECNU-07',
     'action': 'revise',
     'shard': 'HA-04',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '题干已引入 $m$ 维子空间 $U$ 且要求“用 $n,m,r$ 表示”，字面条件 $f(V)\\subset W$ 使 $U$ 未使用；据用户裁决订正为 $f(U)\\subset '
                        'W$，答案 $\\dim T=\\dim\\mathrm{Hom}(U,W)+\\dim\\mathrm{Hom}(V/U,V)=mr+(n-m)n$（推断修订，非逐字原卷）。'},
     'ops': [{'find': '7. **[疑似有误]** 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 $f(V)\\subset W$ 的 '
                      '$V$ 的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）',
              'new': '7. 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 $f(U)\\subset W$ 的 $V$ '
                     '的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）'},
             {'find': '> **[AI 校对说明]** 题干引入了 $m$ 维子空间 $U$，但条件写为 $f(V)\\subset W$，$U$ 未被使用；结合“用 $n,m,r$ 表示”，原题条件很可能是 '
                      '$f(U)\\subset W$。此处按原题保留 $f(V)\\subset W$，请人工核对。',
              'new': ''}],
     'paper_only': [{'find': '7. 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 $f(U)\\subset W$ 的 $V$ '
                             '的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）',
                     'new': '7. **[AI 修订]** 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 '
                            '$f(U)\\subset W$ 的 $V$ 的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）'},
                    {'find': '7. **[AI 修订]** 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 '
                             '$f(U)\\subset W$ 的 $V$ 的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）',
                     'new': '7. **[AI 修订]** 设 $V$ 是 $n$ 维线性空间，$U,W$ 分别是 $V$ 的 $m$ 维和 $r$ 维线性子空间，设 $T$ 是所有满足 '
                            '$f(U)\\subset W$ 的 $V$ 的线性变换所构成的线性空间，则 $\\dim T=$ ______。（用 $n,m,r$ 表示）\n'
                            '\n'
                            '> **[AI 修订说明]** 条件由 $f(V)\\subset W$ 订正为 $f(U)\\subset W$（题干已引入 $m$ 维子空间 $U$ 且要求用 $n,m,r$ '
                            '表示）；答案 $mr+(n-m)n$，阶段 2「拓展与思考」中的推导升为主体。（[查看原记录](/archived/2026#2026-ha-ecnu-07)）'}],
     'sol_full_new': '#### 参考解答\n'
                     '\n'
                     '设 $T=\\{f\\in\\mathrm{Hom}(V,V):f(U)\\subset W\\}$。\n'
                     '\n'
                     '先任取 $f|_U\\in\\mathrm{Hom}(U,W)$，共有 $mr$ 个自由度；再将定义延拓到 $V$ 的补空间（即 $V/U$，维数 $n-m$），补空间上的像只须落在 $V$ '
                     '中，共有 $(n-m)n$ 个自由度。故\n'
                     '\n'
                     '$$\n'
                     '\\dim T=\\dim\\mathrm{Hom}(U,W)+\\dim\\mathrm{Hom}(V/U,V)\n'
                     '=mr+(n-m)n.\n'
                     '$$\n'
                     '\n'
                     '#### 拓展与思考\n'
                     '\n'
                     '若原题条件为 $f(V)\\subset W$，则 $T\\cong\\mathrm{Hom}(V,W)$，$\\dim T=nr$；两种答案当 $m=n$ 时一致，均为 $nr$。\n'},
    {'id': '2026-HA-SUSTECH-09',
     'action': 'revise',
     'shard': 'HA-06',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '题干仅称 $M$ 为方阵集合且其中元素可逆，未说明对乘法封闭及相似变换矩阵 $P,P^{-1}$ 属于 $M$；据用户裁决明确 $M$ '
                        '为同阶全体可逆方阵组成的集合，证明现成（推断修订，非逐字原卷）。'},
     'ops': [{'find': '9. **[疑似有误]** 设 $M$ 是方阵集合，对任意 $A \\in M$，$A$ 可逆，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq '
                      '0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y \\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。',
              'new': '9. 设 $M$ 是同阶全体可逆方阵组成的集合，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq 0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y '
                     '\\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。'},
             {'find': '> **[AI 校对说明]** 题干中 $M$ 是方阵集合疑为全体可逆方阵的集合，且未说明 $M$ 对乘法封闭；否则 $f(AB)$ 以及相似变换中 $P$ 是否属于 $M$ 不明确。',
              'new': ''}],
     'paper_only': [{'find': '9. 设 $M$ 是同阶全体可逆方阵组成的集合，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq '
                             '0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y \\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。',
                     'new': '9. **[AI 修订]** 设 $M$ 是同阶全体可逆方阵组成的集合，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq '
                            '0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y \\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。'},
                    {'find': '9. **[AI 修订]** 设 $M$ 是同阶全体可逆方阵组成的集合，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq '
                             '0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y \\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。',
                     'new': '9. **[AI 修订]** 设 $M$ 是同阶全体可逆方阵组成的集合，映射 $f: M \\to \\mathbb{R}$ 满足 $f(A) \\neq '
                            '0$，$f(AB)=f(A)f(B)$，证明：对任意 $X, Y \\in M$，$X, Y$ 相似则 $f(X)=f(Y)$。\n'
                            '\n'
                            '> **[AI 修订说明]** 把 $M$ 明确为同阶全体可逆方阵组成的集合（保证乘法、求逆封闭并含相似变换矩阵 $P,P^{-1}$），使 $f(AB)$ '
                            '与相似变换有定义。（[查看原记录](/archived/2026#2026-ha-sustech-09)）'}],
     'sol_ops': [{'find': '按题意作自然修正：设 $M$ 为同阶全体可逆方阵组成的集合（或至少对乘法与求逆封闭且包含单位阵 $I$，并包含相似变换所需的矩阵 $P,P^{-1}$）。在此理解下证明如下。\n\n',
                  'new': ''},
                 {'find': '若题面中的 $M$ 不包含单位阵、不对乘法封闭，或相似变换中的 $P$ 不属于 $M$，则 $f(AB)$ 与 $f(P^{-1}XP)$ 均可能无定义，命题需作上述补充才成立。\n\n',
                  'new': ''}]},
    {'id': '2026-HA-SUDA-06',
     'action': 'revise',
     'shard': 'HA-11',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '第 (2) 问恒等式涉及 $k$ 个矩阵 $A_1,\\dots,A_k$ 与 $k$ 项平方和，原文却写“任意实数 $x_1,\\dots,x_n$”；订正为 '
                        '$x_1,\\dots,x_k$，解答现成。'},
     'ops': [{'find': '6. （20 分） **[疑似有误]** 解答如下问题：', 'new': '6. （20 分） 解答如下问题：'},
             {'find': '> **[AI 校对说明]** 第 (2) 问中“对于任意实数 $x_1,x_2,\\cdots,x_n$” 的变量个数为 $n$，而矩阵 $A_1,A_2,\\cdots,A_k$ '
                      '及右端平方和均为 $k$ 项，二者不一致，疑似原题应为“任意实数 $x_1,x_2,\\cdots,x_k$”。此处保留原文，未作改动。',
              'new': ''},
             {'find': '任意实数 $x_1,x_2,\\cdots,x_n$', 'new': '任意实数 $x_1,x_2,\\cdots,x_k$'}],
     'paper_only': [{'find': '6. （20 分） 解答如下问题：', 'new': '6. （20 分） **[AI 修订]** 解答如下问题：'},
                    {'find': '成立，证明： $k=1$。',
                     'new': '成立，证明： $k=1$。\n'
                            '\n'
                            '> **[AI 修订说明]** 第 (2) 问任意实数 $x_1,\\dots,x_n$ 订正为 $x_1,\\dots,x_k$，与 $k$ 个矩阵及右端 $k$ '
                            '项平方和一致。（[查看原记录](/archived/2026#2026-ha-suda-06)）'}],
     'sol_ops': [{'find': '(2) 题中恒等式右端为 $k$ 项，故对任意实数 $x_1,\\cdots,x_k$ 成立。展开并比较二次项系数：', 'new': '(2) 展开并比较二次项系数：'}]},
    {'id': '2026-HA-SWJTU-05',
     'action': 'revise',
     'shard': 'HA-12',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '题干矩阵仅出现 $a,b,c,e$，所问却为 $a,b,c,d,\\varepsilon,e$ 的关系；据用户裁决按 3 处 OCR 字符还原为第 2 行末 $d$、第 4 行第 2 列 '
                        '$d$、第 4 行第 3 列 $\\varepsilon$（推断修订，非逐字原卷）。题干未显式限定数域，沿用解答按实数域求解（实数域下 '
                        '$a=b=c=d=e=\\varepsilon=0$；关系 $a^2+c^2=0,b^2+d^2=0,e+\\varepsilon=0,\\varepsilon=ab+cd$ '
                        '在复数域亦成立）。'},
     'ops': [{'find': '5. **[疑似有误]** 以矩阵', 'new': '5. 以矩阵'},
             {'find': '> **[AI 校对说明]** 题干矩阵中只出现 $a,b,c,e$，未见 $d$ 与 $\\varepsilon$，而问题要求 $a,b,c,d,\\varepsilon,e$ '
                      '的关系，疑似原题抄录或 OCR 有误；请核对原题。',
              'new': ''},
             {'find': '    0 & 1 & c & 0 \\\\', 'new': '    0 & 1 & c & d \\\\'},
             {'find': '    b & a & e & 0', 'new': '    b & d & \\varepsilon & 0'}],
     'paper_only': [{'find': '5. 以矩阵', 'new': '5. **[AI 修订]** 以矩阵'},
                    {'find': '    为系数阵的方程组，若以 $x_3,x_4$ 为自由未知量，求 $a,b,c,d,\\varepsilon,e$ 满足的关系。',
                     'new': '    为系数阵的方程组，若以 $x_3,x_4$ 为自由未知量，求 $a,b,c,d,\\varepsilon,e$ 满足的关系。\n'
                            '\n'
                            '> **[AI 修订说明]** 4×4 系数矩阵 3 处 OCR 字符还原（第 2 行末与第 4 行第 2 列补为 $d$、第 4 行第 3 列补为 '
                            '$\\varepsilon$），使所问 6 '
                            '个参数全部出现（推断修订，非逐字原卷；按实数域求解）。（[查看原记录](/archived/2026#2026-ha-swjtu-05)）'}],
     'sol_full_new': '#### 参考解答\n'
                     '\n'
                     '记所给矩阵的四个列向量为\n'
                     '\n'
                     '```math\n'
                     'C_1=\\begin{pmatrix}1\\\\0\\\\a\\\\b\\end{pmatrix},\\quad\n'
                     'C_2=\\begin{pmatrix}0\\\\1\\\\c\\\\d\\end{pmatrix},\\quad\n'
                     'C_3=\\begin{pmatrix}a\\\\c\\\\0\\\\\\varepsilon\\end{pmatrix},\\quad\n'
                     'C_4=\\begin{pmatrix}b\\\\d\\\\-e\\\\0\\end{pmatrix}.\n'
                     '```\n'
                     '\n'
                     '若以 $x_3,x_4$ 为自由未知量，则系数矩阵的秩为 $2$，且主变量对应的前两列 $C_1,C_2$ 线性无关，因此必有\n'
                     '$$C_3\\in \\mathrm{span}\\{C_1,C_2\\},\\qquad C_4\\in \\mathrm{span}\\{C_1,C_2\\}.$$\n'
                     '\n'
                     '比较前两个分量，得\n'
                     '$$C_3=aC_1+cC_2,\\qquad C_4=bC_1+dC_2.$$\n'
                     '\n'
                     '由 $C_3=aC_1+cC_2$ 得\n'
                     '$$a^2+c^2=0,\\qquad \\varepsilon=ab+cd.$$\n'
                     '\n'
                     '由 $C_4=bC_1+dC_2$ 得\n'
                     '$$b^2+d^2=0,\\qquad -e=ab+cd.$$\n'
                     '\n'
                     '故 $a,b,c,d,\\varepsilon,e$ 满足的关系为\n'
                     '$$a^2+c^2=0,\\qquad b^2+d^2=0,\\qquad e+\\varepsilon=0,\\qquad \\varepsilon=ab+cd.$$\n'
                     '\n'
                     '在实数域中即 $a=b=c=d=e=\\varepsilon=0$。\n'
                     '\n'
                     '#### 拓展与思考\n'
                     '“以某些未知量为自由未知量”的本质是确定系数矩阵的秩，并要求相应非主元列由主元列线性表示。处理含参数线性方程组时，先确定极大线性无关列组，再比较列向量各分量，是最直接的套路。\n'},
    {'id': '2026-MA-NENU-01-2',
     'action': 'revise',
     'shard': 'MA-01',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '积分下标写作 $L$ 而路径记为 $\\Gamma$，按同一曲线理解并统一记为 $\\Gamma$；解答现成（挖去原点小椭圆，Green 公式得 $\\pi/2$）。'},
     'ops': [{'find': '1. 计算曲线积分 $\\oint_{L}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 $\\Gamma$ 为圆周 '
                      '$(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分） **[疑似有误]**',
              'new': '1. 计算曲线积分 $\\oint_{\\Gamma}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 $\\Gamma$ '
                     '为圆周 $(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分）'},
             {'find': '> **[AI 校对说明]** 积分下标为 $L$，而路径记为 $\\Gamma$，符号不一致；可能原题为同一曲线，建议核对。', 'new': ''}],
     'paper_only': [{'find': '1. 计算曲线积分 $\\oint_{\\Gamma}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 '
                             '$\\Gamma$ 为圆周 $(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分）',
                     'new': '1. **[AI 修订]** 计算曲线积分 '
                            '$\\oint_{\\Gamma}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 $\\Gamma$ 为圆周 '
                            '$(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分）'},
                    {'find': '1. **[AI 修订]** 计算曲线积分 '
                             '$\\oint_{\\Gamma}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 $\\Gamma$ '
                             '为圆周 $(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分）',
                     'new': '1. **[AI 修订]** 计算曲线积分 '
                            '$\\oint_{\\Gamma}\\frac{x\\,\\mathrm{d}y-y\\,\\mathrm{d}x}{16x^{2}+y^{2}}$，其中 $\\Gamma$ 为圆周 '
                            '$(x-2)^{2}+y^{2}=9$，取逆时针方向。（15 分）\n'
                            '\n'
                            '> **[AI 修订说明]** 积分下标 $\\oint_L$ 统一为 $\\oint_\\Gamma$，与后文曲线 $\\Gamma$ '
                            '一致。（[查看原记录](/archived/2026#2026-ma-nenu-01-2)）'}],
     'sol_ops': [{'find': '题中积分下标写作 $L$，而曲线记为 $\\Gamma$，按同一曲线理解。记', 'new': '记'}]},
    {'id': '2026-MA-ECNU-11',
     'action': 'revise',
     'shard': 'MA-05',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '第 (2) 问字面允许 $x_2=x_3$ 时取同一点即平凡；据用户裁决补 $x_2\\ne x_3$，解答正文已给出该更强结论的完整证明。'},
     'ops': [{'find': '11. （16 分）**[疑似有误]** 设 $f(x)$ 在 $[0, \\pi]$ 上为正值连续函数，且',
              'new': '11. （16 分） 设 $f(x)$ 在 $[0, \\pi]$ 上为正值连续函数，且'},
             {'find': '> **[AI 校对说明]** 第 (2) 问按现有表述（$x_{2}, x_{3}$ 允许相同）结论平凡，疑原文应为「至少存在 $x_{2} \\neq x_{3}$（或 $x_{2} < '
                      'x_{3}$）使得 $f(x_{2}) = f(x_{3})$」，此处保留原回忆表述未擅自改动；另原文「在 0, π 上」缺区间括号，已按上下文补为 $[0, \\pi]$，请人工核对。',
              'new': ''},
             {'find': '至少存在 $x_{2}, x_{3}$，使得 $f(x_{2}) = f(x_{3})$',
              'new': '至少存在 $x_{2} \\ne x_{3}$，使得 $f(x_{2}) = f(x_{3})$'}],
     'paper_only': [{'find': '11. （16 分） 设 $f(x)$ 在 $[0, \\pi]$ 上为正值连续函数，且',
                     'new': '11. （16 分） **[AI 修订]** 设 $f(x)$ 在 $[0, \\pi]$ 上为正值连续函数，且'},
                    {'find': '(2) 在 $[0, \\pi]$ 上至少存在 $x_{2} \\ne x_{3}$，使得 $f(x_{2}) = f(x_{3})$。',
                     'new': '(2) 在 $[0, \\pi]$ 上至少存在 $x_{2} \\ne x_{3}$，使得 $f(x_{2}) = f(x_{3})$。\n'
                            '\n'
                            '> **[AI 修订说明]** 第 (2) 问补 $x_2\\ne '
                            'x_3$，使结论非平凡；解答已证更强结论。（[查看原记录](/archived/2026#2026-ma-ecnu-11)）'}],
     'sol_ops': [{'find': '先说明：第 (2) 问若按原题字面允许 $x_2=x_3$，则取 $x_2=x_3$ 即可，结论平凡。下面证明更强的结论：存在两个不同的点 $x_2\\ne x_3$，使得 '
                          '$f(x_2)=f(x_3)$。',
                  'new': '下面证明第 (2) 问：存在两个不同的点 $x_2\\ne x_3$，使得 $f(x_2)=f(x_3)$。'},
                 {'find': '若原题第 (2) 问不要求 $x_2\\ne x_3$，则结论确实平凡，阅读时应按命题意图理解。', 'new': ''}]},
    {'id': '2026-MA-TJU-04',
     'action': 'revise',
     'shard': 'MA-08',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '第 (2) 问 $T^{1+\\varepsilon}(r_n)$ 记号与“$\\varepsilon>0$”量词不完整；订正为 $(T(r_n))^{1+\\varepsilon}$ '
                        '并明确 $\\varepsilon>0$ 任意给定，解答现成（有限时间爆破反证）。'},
     'ops': [{'find': '4. （20 分） **[疑似有误]** 设 $T(r)$ 是定义在 $[r_0,+\\infty)$（$r_0>0$）上的一个单调递增函数，且 $T(r_0)\\ge 1$。证明：',
              'new': '4. （20 分） 设 $T(r)$ 是定义在 $[r_0,+\\infty)$（$r_0>0$）上的一个单调递增函数，且 $T(r_0)\\ge 1$。证明：'},
             {'find': '> **[AI 校对说明]** 第 (2) 问中的 $T^{1+\\varepsilon}(r_n)$ 及量词“$\\varepsilon>0$”表述不够完整（未说明 '
                      '$\\varepsilon$ 是任意还是固定），可能原意为对任意 $\\varepsilon>0$ 或 $(T(r_n))^{1+\\varepsilon}$；此处保留原式，建议人工核对。',
              'new': ''},
             {'find': "T'(r_n)<T^{1+\\varepsilon}(r_n),\\qquad \\varepsilon>0.",
              'new': "T'(r_n)<\\bigl(T(r_n)\\bigr)^{1+\\varepsilon},\\qquad \\text{对任意给定的 }\\varepsilon>0."}],
     'paper_only': [{'find': '4. （20 分） 设 $T(r)$ 是定义在 $[r_0,+\\infty)$（$r_0>0$）上的一个单调递增函数，且 $T(r_0)\\ge 1$。证明：',
                     'new': '4. （20 分） **[AI 修订]** 设 $T(r)$ 是定义在 $[r_0,+\\infty)$（$r_0>0$）上的一个单调递增函数，且 $T(r_0)\\ge '
                            '1$。证明：'},
                    {'find': "T'(r_n)<\\bigl(T(r_n)\\bigr)^{1+\\varepsilon},\\qquad \\text{对任意给定的 }\\varepsilon>0.\n$$",
                     'new': "T'(r_n)<\\bigl(T(r_n)\\bigr)^{1+\\varepsilon},\\qquad \\text{对任意给定的 }\\varepsilon>0.\n"
                            '$$\n'
                            '\n'
                            '> **[AI 修订说明]** 第 (2) 问右端明确为 $(T(r_n))^{1+\\varepsilon}$ 且 $\\varepsilon>0$ '
                            '为任意给定正数。（[查看原记录](/archived/2026#2026-ma-tju-04)）'}],
     'sol_ops': [{'find': '先说明：第 (2) 问右端应理解为 '
                          '$\\bigl(T(r_n)\\bigr)^{1+\\varepsilon}$。通常题意中的“$\\varepsilon>0$”指任意给定正数；若只要求存在某个 '
                          '$\\varepsilon>0$，取 $\\varepsilon=1$ 即可，结论更弱。\n'
                          '\n',
                  'new': ''}]},
    {'id': '2026-MA-TJU-05',
     'action': 'revise',
     'shard': 'MA-08',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '“$\\lvert x\\times y\\rvert$”与“$x,y\\in\\mathbb R$”同数域 $F$ 上的绝对值矛盾，系 OCR/回忆误差；据非阿基米德绝对值标准含义订正为 '
                        '$\\lvert x+y\\rvert\\le\\max\\{\\lvert x\\rvert,\\lvert y\\rvert\\}$（$x,y\\in '
                        'F$），解答现成（推断修订，非逐字原卷）。'},
     'ops': [{'find': '5. （15 分） **[疑似有误]** 设数域 $F$ 上的绝对值 $|\\cdot|$ 满足 $\\lvert x \\times y\\rvert \\le \\max\\lbrace '
                      '\\lvert x\\rvert,\\lvert y\\rvert\\rbrace$，$x,y\\in\\mathbb{R}$，而且 $F$ 关于 $|\\cdot|$ 是完备的。',
              'new': '5. （15 分） 设数域 $F$ 上的绝对值 $|\\cdot|$ 满足 $\\lvert x+y\\rvert \\le \\max\\lbrace \\lvert '
                     'x\\rvert,\\lvert y\\rvert\\rbrace$，$x,y\\in F$，而且 $F$ 关于 $|\\cdot|$ 是完备的。'},
             {'find': '> **[AI 校对说明]** 原题条件中的 $|x \\times y|$ 与“数域 $F$”及 $x,y\\in\\mathbb{R}$ 疑为 '
                      'OCR/回忆误差；非阿基米德绝对值的三角不等式通常写作 $|x+y|\\le \\max\\lbrace |x|,|y|\\rbrace$，且应有 $x,y\\in '
                      'F$。此处保留原式，建议人工核对。',
              'new': ''}],
     'paper_only': [{'find': '5. （15 分） 设数域 $F$ 上的绝对值 $|\\cdot|$ 满足 $\\lvert x+y\\rvert \\le \\max\\lbrace \\lvert '
                             'x\\rvert,\\lvert y\\rvert\\rbrace$，$x,y\\in F$，而且 $F$ 关于 $|\\cdot|$ 是完备的。',
                     'new': '5. （15 分） **[AI 修订]** 设数域 $F$ 上的绝对值 $|\\cdot|$ 满足 $\\lvert x+y\\rvert \\le \\max\\lbrace '
                            '\\lvert x\\rvert,\\lvert y\\rvert\\rbrace$，$x,y\\in F$，而且 $F$ 关于 $|\\cdot|$ 是完备的。'},
                    {'find': '(2) 确定 $\\sum_{n=1}^{\\infty} a_n$ 收敛与 $\\lim_{n\\to\\infty} a_n=0$ 的关系，并证明你的结论。',
                     'new': '(2) 确定 $\\sum_{n=1}^{\\infty} a_n$ 收敛与 $\\lim_{n\\to\\infty} a_n=0$ 的关系，并证明你的结论。\n'
                            '\n'
                            '> **[AI 修订说明]** 非阿基米德绝对值条件由 $\\lvert x\\times y\\rvert\\le\\max\\{\\lvert x\\rvert,\\lvert '
                            'y\\rvert\\}$，$x,y\\in\\mathbb R$ 订正为 $\\lvert x+y\\rvert\\le\\max\\{\\lvert '
                            'x\\rvert,\\lvert y\\rvert\\}$，$x,y\\in '
                            'F$（推断修订，非逐字原卷）。（[查看原记录](/archived/2026#2026-ma-tju-05)）'}],
     'sol_ops': [{'find': '按非阿基米德绝对值的标准含义，题中条件应理解为\n'
                          '$$|x+y|\\le \\max\\{|x|,|y|\\},\\quad x,y\\in F,$$\n'
                          '且 $|xy|=|x||y|$；若按题面字面写成 $|x\\times y|$，当属笔误。以下按标准定义作答。\n'
                          '\n',
                  'new': ''}]},
    {'id': '2026-MA-TYUT-11',
     'action': 'revise',
     'shard': 'MA-10',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '$a_1=1$ 使 $\\ln a_1=0$，首项无定义；据用户裁决将第 (2) 问该级数下限改为 $n=2$，有限项不影响敛散性，解答现成。'},
     'ops': [{'find': '11. **[疑似有误]** 数列 $\\lbrace a_n\\rbrace$ 满足 $a_0=1$，$a_1=1$，$a_n=a_{n-1}+2a_{n-2}$（$n\\ge2$）。',
              'new': '11. 数列 $\\lbrace a_n\\rbrace$ 满足 $a_0=1$，$a_1=1$，$a_n=a_{n-1}+2a_{n-2}$（$n\\ge2$）。'},
             {'find': '> **[AI 校对说明]** 第 (2) 问中 $\\sum_{n=1}^{\\infty}\\frac{1}{\\ln a_n}$ 在 $n=1$ 时 $\\ln '
                      'a_1=0$，该项无定义；原题可能应从 $n=2$ 起求和或排除 $n=1$。此处保留原表述，未作改动。',
              'new': ''},
             {'find': '$\\sum_{n=1}^{\\infty}\\frac{1}{\\ln a_n}$', 'new': '$\\sum_{n=2}^{\\infty}\\frac{1}{\\ln a_n}$'}],
     'paper_only': [{'find': '11. 数列 $\\lbrace a_n\\rbrace$ 满足 $a_0=1$，$a_1=1$，$a_n=a_{n-1}+2a_{n-2}$（$n\\ge2$）。',
                     'new': '11. **[AI 修订]** 数列 $\\lbrace a_n\\rbrace$ 满足 '
                            '$a_0=1$，$a_1=1$，$a_n=a_{n-1}+2a_{n-2}$（$n\\ge2$）。'},
                    {'find': '(3) 若 $\\lim_{n\\to\\infty}\\frac{a_n}{a_{n+1}}$ 存在，求幂级数 $\\sum_{n=1}^{\\infty}a_n x^n$ '
                             '的收敛半径以及收敛区间内的和函数。',
                     'new': '(3) 若 $\\lim_{n\\to\\infty}\\frac{a_n}{a_{n+1}}$ 存在，求幂级数 $\\sum_{n=1}^{\\infty}a_n x^n$ '
                            '的收敛半径以及收敛区间内的和函数。\n'
                            '\n'
                            '> **[AI 修订说明]** 第 (2) 问 $\\sum_{n=1}^{\\infty}\\frac1{\\ln a_n}$ 下限订正为 $n=2$（$a_1=1$ 使 '
                            '$\\ln a_1=0$）。（[查看原记录](/archived/2026#2026-ma-tyut-11)）'}],
     'sol_ops': [{'find': '(2) 原题中 $\\sum_{n=1}^{\\infty}\\frac1{\\ln a_n}$ 在 $n=1$ 处无定义，通常应理解为从 $n=2$ 起求和；有限项不影响敛散性。以下按 '
                          '$n\\ge2$ 讨论。\n'
                          '\n',
                  'new': ''}]},
    {'id': '2026-MA-XTU-04',
     'action': 'revise',
     'shard': 'MA-13',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '曲面方程 $x^2+2y^2+3^2=1$ 即 $x^2+2y^2=-8$ 无实点，系 $3z^2$ 漏识变量 $z$；据用户裁决订正为椭球面 '
                        '$x^2+2y^2+3z^2=1$，解答现成（挖去小球 + 高斯公式，通量 $4\\pi$ 与椭球形状无关；推断修订，非逐字原卷）。'},
     'ops': [{'find': '4. （15 分）**[疑似有误]** 计算曲面积分 $\\iint_\\Sigma '
                      '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                      '$\\Sigma: x^2+2y^2+3^2=1$，取外侧。',
              'new': '4. （15 分） 计算曲面积分 $\\iint_\\Sigma '
                     '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                     '$\\Sigma: x^2+2y^2+3z^2=1$，取外侧。'},
             {'find': '> **[AI 校对说明]** 原题曲面方程写作 $x^2+2y^2+3^2=1$，其中 $3^2$ 疑似 OCR/抄录时丢失变量 $z$；按常见题形可能为 '
                      '$x^2+2y^2+3z^2=1$。此处保留原式，请核实。',
              'new': ''}],
     'paper_only': [{'find': '4. （15 分） 计算曲面积分 $\\iint_\\Sigma '
                             '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                             '$\\Sigma: x^2+2y^2+3z^2=1$，取外侧。',
                     'new': '4. （15 分） **[AI 修订]** 计算曲面积分 $\\iint_\\Sigma '
                            '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                            '$\\Sigma: x^2+2y^2+3z^2=1$，取外侧。'},
                    {'find': '4. （15 分） **[AI 修订]** 计算曲面积分 $\\iint_\\Sigma '
                             '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                             '$\\Sigma: x^2+2y^2+3z^2=1$，取外侧。',
                     'new': '4. （15 分） **[AI 修订]** 计算曲面积分 $\\iint_\\Sigma '
                            '\\frac{x\\,\\mathrm{d}y\\,\\mathrm{d}z+y\\,\\mathrm{d}z\\,\\mathrm{d}x+z\\,\\mathrm{d}x\\,\\mathrm{d}y}{(x^2+y^2+z^2)^{\\frac{3}{2}}}$，其中 '
                            '$\\Sigma: x^2+2y^2+3z^2=1$，取外侧。\n'
                            '\n'
                            '> **[AI 修订说明]** 曲面方程 $x^2+2y^2+3^2=1$ 补回漏识变量 $z$，订正为 '
                            '$x^2+2y^2+3z^2=1$（推断修订，非逐字原卷）。（[查看原记录](/archived/2026#2026-ma-xtu-04)）'}],
     'sol_ops': [{'find': '原题曲面方程写作 $x^2+2y^2+3^2=1$，即 $x^2+2y^2=-8$，无实点，曲面不存在，积分无意义。下面按校对说明，将曲面理解为椭球面\n'
                          '\\[\n'
                          '\\Sigma:\\quad x^2+2y^2+3z^2=1,\n'
                          '\\]\n'
                          '并取外侧。\n'
                          '\n',
                  'new': '椭球面 $\\Sigma:x^2+2y^2+3z^2=1$ 取外侧。\n\n'}]},
    {'id': '2026-MA-FJNU-12',
     'action': 'revise',
     'shard': 'MA-14',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': "第 (2) 问字面 $\\frac1{12}\\left(\\int_0^1|f'|\\right)^2$ 被 $f(x)=x(1-x)$ "
                        "证伪（$\\frac1{36}>\\frac1{48}$）；据用户裁决订正为 $\\frac1{12}\\int_0^1(f'(x))^2\\,\\mathrm dx$，与取等条件 "
                        '$f=Cx(1-x)$ 及解答中的 Cauchy–Schwarz 估计吻合（推断修订，非逐字原卷）。'},
     'ops': [{'find': '12. 已知 $f(x)$ 在 $[0, 1]$ 上可导且 $f(0) = f(1) = 0$，求证：（10 分）**[疑似有误]**',
              'new': '12. 已知 $f(x)$ 在 $[0, 1]$ 上可导且 $f(0) = f(1) = 0$，求证：（10 分）'},
             {'find': '    > **[AI 校对说明]** 第 (2) 问数据疑似有误：取 $f(x) = x(1 - x)$（满足 $f(0) = f(1) = 0$），有 $\\int_{0}^{1} f = '
                      "\\frac{1}{6}$，$\\int_{0}^{1}|f'(x)|dx = \\frac{1}{2}$，此时左端为 $\\frac{1}{36}$，右端为 "
                      '$\\frac{1}{12}\\times\\frac{1}{4} = \\frac{1}{48}$，不等式不成立。结合取等情形（$f(x) = x(1-x)$ 时 '
                      "$\\int_{0}^{1}(f'(x))^{2}dx = \\frac{1}{3}$，恰有 $\\frac{1}{36} = "
                      '\\frac{1}{12}\\times\\frac{1}{3}$），合理猜测原题为 $\\left(\\int_{0}^{1} f(x) dx\\right)^{2} \\leq '
                      "\\frac{1}{12}\\int_{0}^{1}(f'(x))^{2} dx$；此外若保留 $(\\int_{0}^{1}|f'(x)|dx)^{2}$ 的形式，则常数应为 "
                      '$\\frac{1}{4}$。此处保留原回忆表述，供人工核对。',
              'new': ''},
             {'find': "\\frac{1}{12}\\left(\\int_{0}^{1} |f'(x)| dx\\right)^{2}",
              'new': "\\frac{1}{12}\\int_{0}^{1}(f'(x))^{2} dx"}],
     'paper_only': [{'find': '12. 已知 $f(x)$ 在 $[0, 1]$ 上可导且 $f(0) = f(1) = 0$，求证：（10 分）',
                     'new': '12. **[AI 修订]** 已知 $f(x)$ 在 $[0, 1]$ 上可导且 $f(0) = f(1) = 0$，求证：（10 分）'},
                    {'find': '    (2) $\\left(\\int_{0}^{1} f(x) dx\\right)^{2} \\leq '
                             "\\frac{1}{12}\\int_{0}^{1}(f'(x))^{2} dx$，并指出取等条件。（6 分）",
                     'new': '    (2) $\\left(\\int_{0}^{1} f(x) dx\\right)^{2} \\leq '
                            "\\frac{1}{12}\\int_{0}^{1}(f'(x))^{2} dx$，并指出取等条件。（6 分）\n"
                            '\n'
                            "> **[AI 修订说明]** 第 (2) 问右端订正为 $\\frac1{12}\\int_0^1(f'(x))^2\\,\\mathrm dx$（字面 "
                            "$\\frac1{12}(\\int_0^1|f'|)^2$ 被 $f=x(1-x)$ 证伪；取等 "
                            '$f=Cx(1-x)$）。（[查看原记录](/archived/2026#2026-ma-fjnu-12)）'}],
     'sol_ops': [{'op': 'span',
                  'start': '先说明：按原题字面，第 (2) 问中的',
                  'end': '常数应改为 \\(\\frac14\\)。\n\n',
                  'new': '先证明 (1)，再证明 (2) 并说明取等条件。\n\n'},
                 {'op': 'span', 'start': '若坚持原题中的绝对值积分形式', 'end': '且该常数最优。\n\n', 'new': ''}]},
    {'id': '2026-MA-UESTC-15',
     'action': 'revise',
     'shard': 'MA-14',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '第 (2) 问两个积分内的 $f(\\mathbf x)$ 与球心固定点重名，按平均值公式订正为积分变量 $f(\\mathbf y)$，并明确 $B(\\mathbf '
                        'x,r)\\subset\\Omega$；解答现成（散度定理 + 球面平均求导）。'},
     'ops': [{'find': '15. **[疑似有误]** 设 $\\Omega$ 为 $\\mathbb{R}^2$ 上的光滑简单连通区域，$f(\\mathbf{x})\\in C^2(\\Omega)$，若 '
                      '$\\frac{\\partial^2 f}{\\partial x_1^2}+\\frac{\\partial^2 f}{\\partial x_2^2}=0,\\ \\forall '
                      '\\mathbf{x}=(x_1,x_2)\\in\\Omega$，则称 $f$ 为 $\\Omega$ 上的调和函数。',
              'new': '15. 设 $\\Omega$ 为 $\\mathbb{R}^2$ 上的光滑简单连通区域，$f(\\mathbf{x})\\in C^2(\\Omega)$，若 '
                     '$\\frac{\\partial^2 f}{\\partial x_1^2}+\\frac{\\partial^2 f}{\\partial x_2^2}=0,\\ \\forall '
                     '\\mathbf{x}=(x_1,x_2)\\in\\Omega$，则称 $f$ 为 $\\Omega$ 上的调和函数。'},
             {'find': '> **[AI 校对说明]** 第 (2) 问中两个积分内的 $f(\\mathbf{x})$ 疑应为 $f(\\mathbf{y})$（积分变量），否则右端把 $f$ '
                      '在边界与圆盘上的平均值写成了 $f(\\mathbf{x})$ 自身；此处疑似原题抄录有误，已保留原文未作改动。',
              'new': ''},
             {'find': 'f(\\mathbf{x})=\\frac{1}{2\\pi r}\\int_{\\partial '
                      'B(\\mathbf{x},r)}f(\\mathbf{x})\\,\\mathrm{d}s=\\frac{1}{\\pi '
                      'r^2}\\iint_{B(\\mathbf{x},r)}f(\\mathbf{x})\\,\\mathrm{d}\\sigma.',
              'new': 'f(\\mathbf{x})=\\frac{1}{2\\pi r}\\int_{\\partial '
                     'B(\\mathbf{x},r)}f(\\mathbf{y})\\,\\mathrm{d}s=\\frac{1}{\\pi '
                     'r^2}\\iint_{B(\\mathbf{x},r)}f(\\mathbf{y})\\,\\mathrm{d}\\sigma.'},
             {'find': '其中 $B(\\mathbf{x},r)$ 是以 $\\mathbf{x}$ 为圆心、以 $r$ 为半径的闭球。',
              'new': '其中 $B(\\mathbf{x},r)$ 是以 $\\mathbf{x}$ 为圆心、以 $r$ 为半径的闭球，$B(\\mathbf{x},r)\\subset\\Omega$。'}],
     'paper_only': [{'find': '15. 设 $\\Omega$ 为 $\\mathbb{R}^2$ 上的光滑简单连通区域，$f(\\mathbf{x})\\in C^2(\\Omega)$，若 '
                             '$\\frac{\\partial^2 f}{\\partial x_1^2}+\\frac{\\partial^2 f}{\\partial x_2^2}=0,\\ '
                             '\\forall \\mathbf{x}=(x_1,x_2)\\in\\Omega$，则称 $f$ 为 $\\Omega$ 上的调和函数。',
                     'new': '15. **[AI 修订]** 设 $\\Omega$ 为 $\\mathbb{R}^2$ 上的光滑简单连通区域，$f(\\mathbf{x})\\in '
                            'C^2(\\Omega)$，若 $\\frac{\\partial^2 f}{\\partial x_1^2}+\\frac{\\partial^2 f}{\\partial '
                            'x_2^2}=0,\\ \\forall \\mathbf{x}=(x_1,x_2)\\in\\Omega$，则称 $f$ 为 $\\Omega$ 上的调和函数。'},
                    {'find': '其中 $B(\\mathbf{x},r)$ 是以 $\\mathbf{x}$ 为圆心、以 $r$ 为半径的闭球，$B(\\mathbf{x},r)\\subset\\Omega$。',
                     'new': '其中 $B(\\mathbf{x},r)$ 是以 $\\mathbf{x}$ 为圆心、以 $r$ 为半径的闭球，$B(\\mathbf{x},r)\\subset\\Omega$。\n'
                            '\n'
                            '> **[AI 修订说明]** 第 (2) 问平均值公式两个积分内的 $f(\\mathbf x)$ 订正为积分变量 $f(\\mathbf y)$，并补 $B(\\mathbf '
                            'x,r)\\subset\\Omega$。（[查看原记录](/archived/2026#2026-ma-uestc-15)）'}],
     'sol_ops': [{'find': '题面第 (2) 问中两个积分内的 $f(\\mathbf x)$ 按平均值公式应改为 $f(\\mathbf y)$，即积分变量。以下按修正后的通常表述证明：对任意 $\\mathbf '
                          'x\\in\\Omega$ 及任意满足 $\\overline{B(\\mathbf x,r)}\\subset\\Omega$ 的 $r>0$，',
                  'new': '对任意 $\\mathbf x\\in\\Omega$ 及任意满足 $\\overline{B(\\mathbf x,r)}\\subset\\Omega$ 的 $r>0$，'}]},
    {'id': '2026-MA-CHD-07',
     'action': 'revise',
     'shard': 'MA-16',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '据用户裁决作双修订：$g(b)=g(b)$ 订正为 $f(b)=g(b)$，并把“存在相等的最大值”明确为在开区间 $(a,b)$ 内分别取得相等的最大值（否则端点反例 '
                        '$f=1-x^2,g=1-x$ 成立）；解答现成（三零点 + 两次 Rolle），反例保留在「拓展与思考」。'},
     'ops': [{'find': '7. **[疑似有误]** 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ '
                      "内具有二阶导数且存在相等的最大值，$f(a)=g(a)$，$g(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。",
              'new': '7. 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ 内具有二阶导数且在 $(a,b)$ '
                     "内分别取得相等的最大值，$f(a)=g(a)$，$f(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。"},
             {'find': '> **[AI 校对说明]** 题干中 $g(b)=g(b)$ 疑为 $f(b)=g(b)$ 的笔误；按常见题型应为 $f(a)=g(a)$、$f(b)=g(b)$。', 'new': ''}],
     'paper_only': [{'find': '7. 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ 内具有二阶导数且在 $(a,b)$ '
                             "内分别取得相等的最大值，$f(a)=g(a)$，$f(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。",
                     'new': '7. **[AI 修订]** 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ 内具有二阶导数且在 $(a,b)$ '
                            "内分别取得相等的最大值，$f(a)=g(a)$，$f(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。"},
                    {'find': '7. **[AI 修订]** 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ 内具有二阶导数且在 $(a,b)$ '
                             "内分别取得相等的最大值，$f(a)=g(a)$，$f(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。",
                     'new': '7. **[AI 修订]** 设函数 $f(x), g(x)$ 在 $[a,b]$ 上连续，在 $(a,b)$ 内具有二阶导数且在 $(a,b)$ '
                            "内分别取得相等的最大值，$f(a)=g(a)$，$f(b)=g(b)$，证明：存在 $\\xi \\in (a,b)$，使得 $f''(\\xi)=g''(\\xi)$。\n"
                            '\n'
                            '> **[AI 修订说明]** 双修订：$g(b)=g(b)$ → $f(b)=g(b)$，且「存在相等的最大值」明确为「在 $(a,b)$ '
                            '内分别取得相等的最大值」（端点反例见拓展）。（[查看原记录](/archived/2026#2026-ma-chd-07)）'}],
     'sol_ops': [{'find': '说明：按校对，将题干中的笔误 $g(b)=g(b)$ 理解为 $f(b)=g(b)$。同时，本题常规题意中的“存在相等的最大值”应理解为 $f,g$ 在开区间 $(a,b)$ '
                          '内分别取得相等的最大值；否则结论不成立，反例见“拓展与思考”。\n'
                          '\n',
                  'new': ''}]},
    {'id': '2026-MA-CNU-07',
     'action': 'revise',
     'shard': 'MA-17',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '题干 $c=\\frac{f(-\\pi)+f(\\pi)}{\\pi}$ 与待证系数 $(-1)^n c$ 及 $c=\\lim(-1)^{n-1}nb_n$ 不相容（反例 '
                        '$f(x)=x$）；据用户裁决订正为 $c=\\frac{f(\\pi)-f(-\\pi)}{\\pi}$，解答现成（分部积分 + Riemann–Lebesgue 引理）。'},
     'ops': [{'find': "7. （12 分）**[疑似有误]** 设 $f(x)$ 在 $[-\\pi, \\pi]$ 上连续，且导函数 $f'(x)$ 可积和绝对可积，若有",
              'new': "7. （12 分） 设 $f(x)$ 在 $[-\\pi, \\pi]$ 上连续，且导函数 $f'(x)$ 可积和绝对可积，若有"},
             {'find': '> **[AI 校对说明]** 题干给出的 $c = \\frac{f(-\\pi) + f(\\pi)}{\\pi}$ 与待证结论中的 $(-1)^{n} c$ 项以及 $c = '
                      "\\lim_{n \\to \\infty} \\left[ (-1)^{n-1} n b_n \\right]$ 不相容。由分部积分（利用 $f'$ 可积、Riemann–Lebesgue "
                      '引理）可得 $n b_n \\to (-1)^{n} \\frac{f(-\\pi) - f(\\pi)}{\\pi}$，故 $c$ 应为 $\\frac{f(\\pi) - '
                      'f(-\\pi)}{\\pi}$ 方能自洽（此时结论公式与极限式同时成立）。原题疑将“$-$”误记为“$+$”，此处保留原文，未作改动。',
              'new': ''},
             {'find': '$c = \\frac{f(-\\pi) + f(\\pi)}{\\pi}$', 'new': '$c = \\frac{f(\\pi) - f(-\\pi)}{\\pi}$'}],
     'paper_only': [{'find': "7. （12 分） 设 $f(x)$ 在 $[-\\pi, \\pi]$ 上连续，且导函数 $f'(x)$ 可积和绝对可积，若有",
                     'new': "7. （12 分） **[AI 修订]** 设 $f(x)$ 在 $[-\\pi, \\pi]$ 上连续，且导函数 $f'(x)$ 可积和绝对可积，若有"},
                    {'find': '其中 $c = \\frac{f(\\pi) - f(-\\pi)}{\\pi}$，且 $c = \\lim_{n \\to \\infty} \\left[ (-1)^{n-1} '
                             'n b_n \\right]$。',
                     'new': '其中 $c = \\frac{f(\\pi) - f(-\\pi)}{\\pi}$，且 $c = \\lim_{n \\to \\infty} \\left[ (-1)^{n-1} '
                            'n b_n \\right]$。\n'
                            '\n'
                            '> **[AI 修订说明]** $c=\\frac{f(-\\pi)+f(\\pi)}{\\pi}$ 订正为 $c=\\frac{f(\\pi)-f(-\\pi)}{\\pi}$（与 '
                            '$(-1)^n c$ 及极限式自洽）。（[查看原记录](/archived/2026#2026-ma-cnu-07)）'}],
     'sol_full_new': '#### 参考解答\n'
                     '\n'
                     '记\n'
                     '\n'
                     '$$c=\\frac{f(\\pi)-f(-\\pi)}{\\pi}.$$\n'
                     '\n'
                     "因 $f$ 在 $[-\\pi,\\pi]$ 上连续，且 $f'$ 可积与绝对可积，故 $f$ 在 $[-\\pi,\\pi]$ 上绝对连续，Newton–Leibniz "
                     '公式成立，分部积分合法。\n'
                     '\n'
                     '**第一步：计算 $n b_n$。**\n'
                     '\n'
                     '对 $n\\ge1$，\n'
                     '\n'
                     '```math\n'
                     '\\int_{-\\pi}^{\\pi}f(x)\\sin nx\\,\\mathrm{d}x\n'
                     '=\\left[-\\frac{f(x)\\cos nx}{n}\\right]_{-\\pi}^{\\pi}\n'
                     "+\\frac{1}{n}\\int_{-\\pi}^{\\pi}f'(x)\\cos nx\\,\\mathrm{d}x\n"
                     '=-\\frac{(-1)^{n}\\big(f(\\pi)-f(-\\pi)\\big)}{n}\n'
                     "+\\frac1n\\int_{-\\pi}^{\\pi}f'(x)\\cos nx\\,\\mathrm{d}x .\n"
                     '```\n'
                     '\n'
                     '两边乘 $\\dfrac{n}{\\pi}$ 得\n'
                     '\n'
                     "$$n b_n=(-1)^{n-1}c+\\frac1\\pi\\int_{-\\pi}^{\\pi}f'(x)\\cos nx\\,\\mathrm{d}x.$$\n"
                     '\n'
                     "由 $f'\\in L^1[-\\pi,\\pi]$ 的 Riemann–Lebesgue 引理，$\\displaystyle\\int_{-\\pi}^{\\pi}f'(x)\\cos "
                     'nx\\,\\mathrm{d}x\\to0$，于是\n'
                     '\n'
                     '$$\\lim_{n\\to\\infty}\\left[(-1)^{n-1}n b_n\\right]=c=\\frac{f(\\pi)-f(-\\pi)}{\\pi}.$$\n'
                     '\n'
                     "**第二步：求 $f'$ 的傅里叶系数。** 记\n"
                     '\n'
                     "$$A_0=\\frac1\\pi\\int_{-\\pi}^{\\pi}f'(x)\\,\\mathrm{d}x,\\quad\n"
                     "A_n=\\frac1\\pi\\int_{-\\pi}^{\\pi}f'(x)\\cos nx\\,\\mathrm{d}x,\\quad\n"
                     "B_n=\\frac1\\pi\\int_{-\\pi}^{\\pi}f'(x)\\sin nx\\,\\mathrm{d}x .$$\n"
                     '\n'
                     '则\n'
                     '\n'
                     '$$A_0=\\frac{f(\\pi)-f(-\\pi)}{\\pi}=c,$$\n'
                     '\n'
                     '$$A_n=n b_n-(-1)^{n-1}c=n b_n+(-1)^{n}c,$$\n'
                     '\n'
                     '```math\n'
                     'B_n=\\frac1\\pi\\left[f(x)\\sin nx\\right]_{-\\pi}^{\\pi}\n'
                     '-\\frac{n}{\\pi}\\int_{-\\pi}^{\\pi}f(x)\\cos nx\\,\\mathrm{d}x\n'
                     '=0-n a_n=-n a_n .\n'
                     '```\n'
                     '\n'
                     "因此 $f'$ 的傅里叶级数为\n"
                     '\n'
                     '```math\n'
                     "f'(x)\\sim \\frac{c}{2}+\\sum_{n=1}^{\\infty}\n"
                     '\\left[\\left(n b_n+(-1)^{n}c\\right)\\cos nx-n a_n\\sin nx\\right],\n'
                     '\\qquad x\\in[-\\pi,\\pi],\n'
                     '```\n'
                     '\n'
                     '这正是题中要证的结论（其中 $c$ 应取 $c$）。\n'
                     '\n'
                     '#### 拓展与思考\n'
                     '\n'
                     '傅里叶级数"逐项求导"的障碍在于端点：若 $f(\\pi)\\ne f(-\\pi)$，则 $f$ 的周期延拓在 $-\\pi,\\pi$ 处有跳跃，其形式导数含 $\\delta$ '
                     "成分，表现为余弦系数中出现 $(-1)^n c$ 以及常数 $c/2$；只有当 $f(\\pi)=f(-\\pi)$（延拓后连续）时才有通常的形式 $f'\\sim\\sum(n b_n\\cos "
                     "nx-na_n\\sin nx)$。这类问题的一般套路是：先用分部积分把 $f'$ 的系数用 $f$ 的系数与端点值表示，再用 Riemann–Lebesgue "
                     '引理取极限；本题"$\\sim$"只需说明傅里叶系数对应，无需讨论级数收敛性。'},
    {'id': '2026-AD-FDU-24',
     'action': 'revise',
     'shard': 'MIX-01',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '“证明 $K$ 一定非紧”中的 $K$ 为 Gauss 曲率，非紧对象应为曲面 $\\Sigma$；据用户裁决同时补“无边曲面”以排除带边闭圆盘反例，解答现成（外接球切点测地线二阶变分 + '
                        '局部欧氏坐标转移为仿射变换）。'},
     'ops': [{'find': '24. **[疑似有误]** 设 $\\Sigma\\subseteq\\mathbb{R}^3$ 是 Gauss 曲率 $K\\equiv 0$ 的曲面。证明 $K$ 一定非紧，且存在开覆盖 '
                      '$\\Sigma=\\cup_{\\lambda\\in\\Lambda}\\Sigma_{\\lambda}$，使得对于局部坐标变换 '
                      '$\\phi_{\\lambda}:D_{\\lambda}\\to\\Sigma_{\\lambda}\\ (\\lambda\\in\\Lambda)$ 和 '
                      '$\\Sigma_{\\lambda}\\cap\\Sigma_{\\mu}\\neq\\emptyset$，成立',
              'new': '24. 设 $\\Sigma\\subseteq\\mathbb{R}^3$ 是 Gauss 曲率 $K\\equiv 0$ 的无边曲面。证明 $\\Sigma$ 一定非紧，且存在开覆盖 '
                     '$\\Sigma=\\cup_{\\lambda\\in\\Lambda}\\Sigma_{\\lambda}$，使得对于局部坐标变换 '
                     '$\\phi_{\\lambda}:D_{\\lambda}\\to\\Sigma_{\\lambda}\\ (\\lambda\\in\\Lambda)$ 和 '
                     '$\\Sigma_{\\lambda}\\cap\\Sigma_{\\mu}\\neq\\emptyset$，成立'},
             {'find': '> **[AI 校对说明]** 原题“证明 $K$ 一定非紧”中的 $K$ 为 Gauss 曲率，疑为曲面 $\\Sigma$ 的笔误；此处保留原文，建议人工核对是否应为“证明 '
                      '$\\Sigma$ 一定非紧”。后半句局部坐标条件表述较简省，亦请复核。',
              'new': ''}],
     'paper_only': [{'find': '24. 设 $\\Sigma\\subseteq\\mathbb{R}^3$ 是 Gauss 曲率 $K\\equiv 0$ 的无边曲面。证明 $\\Sigma$ '
                             '一定非紧，且存在开覆盖 $\\Sigma=\\cup_{\\lambda\\in\\Lambda}\\Sigma_{\\lambda}$，使得对于局部坐标变换 '
                             '$\\phi_{\\lambda}:D_{\\lambda}\\to\\Sigma_{\\lambda}\\ (\\lambda\\in\\Lambda)$ 和 '
                             '$\\Sigma_{\\lambda}\\cap\\Sigma_{\\mu}\\neq\\emptyset$，成立',
                     'new': '24. **[AI 修订]** 设 $\\Sigma\\subseteq\\mathbb{R}^3$ 是 Gauss 曲率 $K\\equiv 0$ 的无边曲面。证明 '
                            '$\\Sigma$ 一定非紧，且存在开覆盖 $\\Sigma=\\cup_{\\lambda\\in\\Lambda}\\Sigma_{\\lambda}$，使得对于局部坐标变换 '
                            '$\\phi_{\\lambda}:D_{\\lambda}\\to\\Sigma_{\\lambda}\\ (\\lambda\\in\\Lambda)$ 和 '
                            '$\\Sigma_{\\lambda}\\cap\\Sigma_{\\mu}\\neq\\emptyset$，成立'},
                    {'find': '是仿射变换（即线性变换和平移的复合）。',
                     'new': '是仿射变换（即线性变换和平移的复合）。\n'
                            '\n'
                            '> **[AI 修订说明]** 「$K$ 一定非紧」订正为「$\\Sigma$ '
                            '一定非紧」，并在题干补「无边曲面」（避免带边闭圆盘反例）。（[查看原记录](/archived/2026#2026-ad-fdu-24)）'}],
     'sol_ops': [{'find': '题干中“证明 $K$ 一定非紧”显然应为“证明 $\\Sigma$ '
                          '一定非紧”。以下按通常“曲面”指无边曲面的理解作答；若允许带边，则命题不真，例如平面闭圆盘即为紧致、$K\\equiv0$ 的带边曲面。\n'
                          '\n',
                  'new': ''}]},
    {'id': '2026-AG-JLU-02',
     'action': 'revise',
     'shard': 'MIX-03',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '$\\#(A)$ 系 $\\mathrm{rank}(A)$ 的 OCR/排版误识；幂等矩阵满足 '
                        '$\\mathrm{tr}(A)=\\mathrm{rank}(A)$，解答现成（$V=\\mathrm{Im}A\\oplus\\ker A$）。'},
     'ops': [{'find': '2. **[疑似有误]** 设 $A$ 为 $n$ 阶幂等矩阵，即 $A^2=A$。证明：', 'new': '2. 设 $A$ 为 $n$ 阶幂等矩阵，即 $A^2=A$。证明：'},
             {'find': '> **[AI 校对说明]** 第 (2) 问中的 $\\#(A)$ 疑似为矩阵的秩 $\\mathrm{rank}(A)$ 的 OCR/排版误识；幂等矩阵满足 '
                      '$\\mathrm{tr}(A)=\\mathrm{rank}(A)$，此处保留原文待核。',
              'new': ''},
             {'find': '$\\mathrm{tr}(A)=\\#(A)$', 'new': '$\\mathrm{tr}(A)=\\mathrm{rank}(A)$'}],
     'paper_only': [{'find': '2. 设 $A$ 为 $n$ 阶幂等矩阵，即 $A^2=A$。证明：',
                     'new': '2. **[AI 修订]** 设 $A$ 为 $n$ 阶幂等矩阵，即 $A^2=A$。证明：'},
                    {'find': '(2) $\\mathrm{tr}(A)=\\mathrm{rank}(A)$。',
                     'new': '(2) $\\mathrm{tr}(A)=\\mathrm{rank}(A)$。\n'
                            '\n'
                            '> **[AI 修订说明]** $\\mathrm{tr}(A)=\\#(A)$ 订正为 $\\mathrm{tr}(A)=\\mathrm{rank}(A)$（$\\#(A)$ '
                            '为秩的 OCR 误识）。（[查看原记录](/archived/2026#2026-ag-jlu-02)）'}],
     'sol_ops': [{'find': '以下按校对说明，将题中的 $\\#(A)$ 理解为 $\\mathrm{rank}(A)$。\n\n', 'new': ''}]},
    {'id': '2026-LO-SDU-04-2',
     'action': 'revise',
     'shard': 'MIX-03',
     'origin': {'status': 'ai_revised',
                'verified': False,
                'note': '“$\\varphi(x)$ 则 $\\varphi$”系 OCR 重复/语序错乱；删除多余的 $\\varphi(x)$，解答现成（齐次方程无非零全实轴有界解 ⇒ 有界解唯一 ⇒ '
                        '$T$-周期）。'},
     'ops': [{'find': "4. **[疑似有误]** 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，$\\varphi(x)$ "
                      '则 $\\varphi$ 也是周期为 $T$ 的连续函数。',
              'new': "4. 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，则 $\\varphi$ 也是周期为 $T$ "
                     '的连续函数。'},
             {'find': '> **[AI 校对说明]** 题干中 $\\varphi(x)$ 则 $\\varphi$ 一段疑似 OCR 重复或语序错乱，可能原意为“则 $\\varphi(x)$ 也是周期为 $T$ '
                      '的连续函数”。此处保留原文，未作改动。',
              'new': ''}],
     'paper_only': [{'find': "4. 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，则 $\\varphi$ "
                             '也是周期为 $T$ 的连续函数。',
                     'new': "4. **[AI 修订]** 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，则 "
                            '$\\varphi$ 也是周期为 $T$ 的连续函数。'},
                    {'find': "4. **[AI 修订]** 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，则 "
                             '$\\varphi$ 也是周期为 $T$ 的连续函数。',
                     'new': "4. **[AI 修订]** 已知 $y'' - y' - 2y = f(x)$ 的有界解为 $\\varphi(x)$，证明：若 $f$ 是周期为 $T$ 的连续函数，则 "
                            '$\\varphi$ 也是周期为 $T$ 的连续函数。\n'
                            '\n'
                            '> **[AI 修订说明]** 删除「$\\varphi(x)$ 则 $\\varphi$」中的 OCR 重复片段，使结论通顺为「则 $\\varphi$ 也是周期为 $T$ '
                            '的连续函数」。（[查看原记录](/archived/2026#2026-lo-sdu-04-2)）'}]},
]
