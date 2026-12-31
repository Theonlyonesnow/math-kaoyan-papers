# Stolz 定理

> 所属科目：数学分析 · 状态：`AI 初稿（Wiki 2.0）`

> 常见别名：施托尔茨公式 / 施托尔茨定理 / Stolz-Cesàro 定理 / Stolz公式

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

Stolz 定理是数列版的 L'Hospital 法则：在分母严格单调趋于 $+\infty$（或分子分母同时趋于 $0$ 且分母严格单调）时，若差分之比 $\frac{x_n-x_{n-1}}{y_n-y_{n-1}}$ 有极限，则原比值 $\frac{x_n}{y_n}$ 有同一极限。它把“求商的极限”化为“求增量的极限”，是处理和式型数列、级数部分和、隐式递推渐近分析、算术平均与几何平均极限的核心工具。考研常见考法：判断 $\frac{\sum a_k}{b_n}$ 型极限；对取倒数后的数列应用 Stolz 求 $n x_n$ 或 $x_n$ 的渐近阶；证明 Cesàro 均值定理；结合 Taylor 展开求差分极限；处理 $0/0$ 型递推数列。使用条件是分母严格单调且趋于 $+\infty$（或严格单调趋于 $0$），且差分分母不为零；Stolz 是充分条件，逆命题不成立，分母不单调时不能直接套用。

## 核心定义与适用条件

**Stolz 定理（$\frac{*}{\infty}$ 型）**：设实数列 $\{x_n\},\{y_n\}$ 满足
1. 存在 $N_0$，当 $n\ge N_0$ 时 $y_n$ 严格单调递增，且 $\lim_{n\to\infty}y_n=+\infty$；
2. 差分比极限存在：

$$
\lim_{n\to\infty}\frac{x_n-x_{n-1}}{y_n-y_{n-1}}=L,
$$

其中 $L$ 为有限数或 $+\infty$、$-\infty$（$n$ 充分大时分母 $y_n-y_{n-1}>0$），则

$$
\lim_{n\to\infty}\frac{x_n}{y_n}=L.
$$

若 $y_n$ 严格单调递减趋于 $-\infty$，可对 $-y_n$ 使用或整体提取负号；核心是分母的差分不变号且分母绝对值趋于无穷。

**Stolz 定理（$\frac{0}{0}$ 型）**：设
1. $\lim_{n\to\infty}x_n=\lim_{n\to\infty}y_n=0$；
2. 存在 $N_0$，当 $n\ge N_0$ 时 $y_n$ 严格单调，且 $y_n\ne0$（从某项起）；
3. 差分比极限存在且为有限数：

$$
\lim_{n\to\infty}\frac{x_n-x_{n-1}}{y_n-y_{n-1}}=L,
$$

则

$$
\lim_{n\to\infty}\frac{x_n}{y_n}=L.
$$

这里 $y_n$ 严格单调趋于 $0$ 保证差分 $y_n-y_{n-1}$ 不变号、不为零，且尾部差的绝对值之和恰好控制 $|y_n|$。若 $L=\pm\infty$，需要额外注意符号与 $y_n$ 的方向，考试中通常只在有限 $L$ 下使用 $0/0$ 型；遇到发散到无穷的差分比时，优先检查是否可直接用 $\frac{*}{\infty}$ 型或作倒数变换。

**证明要点（$\frac{*}{\infty}$ 型，$L$ 有限）**：记 $\Delta x_k=x_k-x_{k-1}$、$\Delta y_k=y_k-y_{k-1}>0$，并令 $d_k=\Delta x_k-L\Delta y_k$。由差分比趋于 $L$，对任意 $\varepsilon>0$，当 $k$ 充分大时 $|d_k|\le\varepsilon\Delta y_k$。对 $n>N$，

$$
x_n=x_N+L(y_n-y_N)+\sum_{k=N+1}^n d_k.
$$

两边除以 $y_n$，利用 $y_n\to+\infty$ 得 $x_N/y_n\to0$、$L y_N/y_n\to0$，而

$$
\left|\frac1{y_n}\sum_{k=N+1}^n d_k\right|
\le \varepsilon\frac{y_n-y_N}{y_n}\le\varepsilon.
$$

故 $x_n/y_n\to L$。对 $L=\pm\infty$，由 $\Delta x_k/\Delta y_k\to+\infty$ 可取任意 $M>0$，当 $k$ 充分大时 $\Delta x_k\ge M\Delta y_k$，于是 $x_n/y_n\ge M$（忽略有限项），令 $M\to\infty$ 即得结论。

**证明要点（$\frac{0}{0}$ 型，$L$ 有限）**：仍令 $d_k=\Delta x_k-L\Delta y_k$。由于 $y_n$ 严格单调趋于 $0$，$\sum|\Delta y_k|<+\infty$，从而 $\sum|d_k|<+\infty$。把 $x_n\to0$、$y_n\to0$ 代入

$$
x_n=L y_n+\left(x_N-Ly_N+\sum_{k=N+1}^n d_k\right),
$$

令 $n\to\infty$ 可见括号内极限为 $0$，并且尾部估计给出

$$
|x_n-Ly_n|=\left|\sum_{k=n+1}^{\infty}d_k\right|
\le \varepsilon\sum_{k=n+1}^{\infty}|\Delta y_k|=\varepsilon|y_n|,
$$

故 $x_n/y_n\to L$。直观上，Stolz 定理是把差分看作“增量”，把原比值看作以 $\Delta y_k$ 为权的加权平均；分母单调趋于无穷时，旧项的权重被稀释，平均极限等于增量极限。

**与 L'Hospital 法则的关系**：把 $n$ 换成连续变量 $x$，$\frac{x_n-x_{n-1}}{y_n-y_{n-1}}$ 对应 $\frac{x'(t)}{y'(t)}$，Stolz 定理就是离散版 L'Hospital 法则。两者都要求分母单调趋于零或无穷、差分（导数）比极限存在；同样都是充分条件，逆命题不成立。

## 二级结论与常用推论

- **Cesàro 均值定理（算术平均）**：若 $\lim_{n\to\infty}a_n=A$（有限或 $\pm\infty$），则

$$
\lim_{n\to\infty}\frac{a_1+a_2+\cdots+a_n}{n}=A.
$$

证明：令 $x_n=\sum_{k=1}^n a_k$、$y_n=n$，则 $\Delta x_n/\Delta y_n=a_n\to A$，由 $\frac{*}{\infty}$ 型 Stolz 得 $x_n/y_n\to A$。推广地，若 $a_n\to A$，$b_n$ 严格递增趋于 $+\infty$，则

$$
\lim_{n\to\infty}\frac{\sum_{k=1}^n a_k(b_k-b_{k-1})}{b_n}=A
$$

（取 $x_n=\sum a_k\Delta b_k$，$y_n=b_n$ 即可）；这是带权平均的 Stolz 形式，也是分部求和估计的离散类比。

- **几何平均与根值判别**：若 $a_n>0$ 且 $a_n\to A>0$，则

$$
\lim_{n\to\infty}\sqrt[n]{a_1a_2\cdots a_n}=A.
$$

证明：取对数，$\frac1n\sum_{k=1}^n\ln a_k\to\ln A$，再用算术平均结论（或 Cauchy 均值定理）。更一般地，若 $a_n>0$ 且 $\lim_{n\to\infty}\frac{a_{n+1}}{a_n}=L>0$，则 $\lim_{n\to\infty}\sqrt[n]{a_n}=L$：令 $x_n=\ln a_n$、$y_n=n$，差分比 $\ln(a_n/a_{n-1})\to\ln L$，由 Stolz 得 $\frac1n\ln a_n\to\ln L$。这就是级数的比值判别法强于根值判别法的一个原因；逆命题不成立（见反例）。

- **级数部分和与通项**：若级数 $\sum a_n$ 的部分和 $S_n=\sum_{k=1}^n a_k$ 满足 $S_n\to+\infty$ 或分母 $b_n\uparrow+\infty$，则

$$
\lim_{n\to\infty}\frac{a_1+\cdots+a_n}{b_n}
=\lim_{n\to\infty}\frac{a_n}{b_n-b_{n-1}}
$$

（若右端极限存在）。例如 $\sum_{k=1}^n k^p$ 与 $n^{p+1}$ 的比值：差分比为 $\frac{n^p}{n^{p+1}-(n-1)^{p+1}}\to\frac1{p+1}$，故和为 $\frac{n^{p+1}}{p+1}(1+o(1))$。注意这只给出主项系数；要得到更高阶渐近，需要更精细的展开或对余项再次使用 Stolz。

- **隐式递推的渐近分析**：若迭代 $x_{n+1}=f(x_n)$ 满足 $x_n\to0$（或 $x_n\to+\infty$），要确定 $x_n$ 的阶，常构造 $y_n=1/x_n^\alpha$ 或 $y_n=\ln x_n$ 等，使

$$
y_n-y_{n-1}\to c,
$$

再由 Stolz 得 $y_n/n\to c$，从而 $x_n\sim (cn)^{-1/\alpha}$。例如 $x_{n+1}=x_n-x_n^2$（$x_1\in(0,1)$）：先由单调有界得 $x_n\downarrow0$，令 $u_n=1/x_n$，则

$$
u_{n+1}-u_n=\frac1{x_n-x_n^2}-\frac1{x_n}
=\frac1{1-x_n}\to1,
$$

由 $\frac{*}{\infty}$ 型 Stolz 得 $u_n/n\to1$，故 $n x_n\to1$。对 $x_{n+1}=\sin x_n$（$x_1\in(0,\pi)$），同理 $x_n\downarrow0$，且

$$
\frac1{x_{n+1}^2}-\frac1{x_n^2}\to\frac13,
$$

由 Stolz 得 $\frac1{n x_n^2}\to\frac13$，即 $x_n\sim\sqrt{\frac3n}$。这类问题的关键是先证明收敛到 $0$ 或无穷，再选取合适的倒数/对数变换使差分极限存在。

- **求极限的常用变形**：
  - 分式 $\frac{x_n}{y_n}$ 直接求不便时，尝试把 $x_n$ 写成部分和、$y_n$ 写成 $n$、$n\ln n$、$n^p$ 等标准增长序列；
  - 含 $n!$、$\ln n!$、$a^n$ 的比值，可先取对数把乘除化为加减，再用 Stolz；
  - 含根式或幂指型的数列，先取对数化为 $\frac{\ln x_n}{n}$ 或 $\frac{\ln x_n}{\ln y_n}$；
  - 递推数列先做 Taylor 展开，确定 $x_{n+1}-x_n$ 的主项，再对倒数序列用 Stolz。

- **上下极限形式**：在 $\frac{*}{\infty}$ 型条件下，有

$$
\liminf_{n\to\infty}\frac{x_n-x_{n-1}}{y_n-y_{n-1}}
\le \liminf_{n\to\infty}\frac{x_n}{y_n}
\le \limsup_{n\to\infty}\frac{x_n}{y_n}
\le \limsup_{n\to\infty}\frac{x_n-x_{n-1}}{y_n-y_{n-1}}.
$$

因此当差分比的上、下极限相等时，原比值极限存在且相等；当差分比振荡时，该不等式仍可用于估计原比值的上下极限，但不能直接断言原比值极限不存在（可能原比值有极限而差分比无极限）。

- **与分部求和/Abel 变换的联系**：把 $x_n$ 写成 $\sum \Delta x_k$，Stolz 的证明本质上是把 $\frac{x_n}{y_n}$ 写成增量 $\Delta x_k$ 关于权重 $\Delta y_k$ 的加权平均，再用 $y_n\to\infty$ 稀释初始项。这一观点与数项级数中的 Abel 分部求和、积分中的第二积分中值定理相通；在估值时，若差分比不一致趋于极限，可用上、下极限或分组求和代替。

## 适用边界与反例

1. **逆命题不成立：原比值有极限但差分比无极限（最小反例）**：取

$$
x_n=(-1)^n,\qquad y_n=n.
$$

则 $x_n/y_n\to0$，但

$$
\frac{x_n-x_{n-1}}{y_n-y_{n-1}}
=\frac{(-1)^n-(-1)^{n-1}}{1}
=2(-1)^n,
$$

极限不存在。因此不能由 $\lim x_n/y_n$ 存在反推差分比存在；Stolz 是充分条件，不是充要条件。类似地，$x_n=n+\sin n$、$y_n=n$ 有 $x_n/y_n\to1$，但差分比 $1+\sin n-\sin(n-1)$ 振荡无极限。

2. **分母不严格单调时结论可能失效（最小反例）**：从 $n=4$ 起按 $k\ge2$ 定义

$$
y_{2k}=2k+k^2,\quad y_{2k+1}=2k+1,\qquad
x_{2k}=k,\quad x_{2k+1}=k
$$

（有限个初始项任意补充）。则 $y_n\to+\infty$，但 $y_n$ 不单调：例如 $y_4=8,y_5=5,y_6=15,y_7=7,\dots$。差分比为：在 $2k\to2k+1$ 与 $2k+2\to2k+3$ 处 $\Delta x=0$，故比值为 $0$；在 $2k+1\to2k+2$ 处 $\Delta x=1$，且

$$
\frac{\Delta x}{\Delta y}
=\frac{1}{(2k+2+(k+1)^2)-(2k+1)}
=\frac{1}{1+(k+1)^2}\to0.
$$

故差分比趋于 $0$。但原比值满足

$$
\frac{x_{2k+1}}{y_{2k+1}}=\frac{k}{2k+1}\to\frac12,\qquad
\frac{x_{2k}}{y_{2k}}=\frac{k}{2k+k^2}\to0,
$$

极限不存在。该例说明“分母趋于 $+\infty$”本身不足以保证 Stolz 成立，严格单调性（从而差分同号、总变差等于 $y_n-y_N$）是关键；没有单调性时，正负大增量会相互抵消，差分比的极限无法控制原比值。

3. **$\frac{0}{0}$ 型遗漏 $x_n\to0$（最小反例）**：取 $x_n=1$、$y_n=1/n$。则 $y_n\to0$ 且严格递减，差分比

$$
\frac{x_n-x_{n-1}}{y_n-y_{n-1}}=0\to0,
$$

但 $x_n/y_n=n\to+\infty$。若忽略“分子也趋于 $0$”这一条件，套用 Stolz 会得到错误极限 $0$。因此 $0/0$ 型必须同时验证 $x_n\to0$、$y_n\to0$ 与 $y_n$ 严格单调且不为零。

4. **$\frac{0}{0}$ 型遗漏 $y_n\to0$（最小反例）**：取 $x_n=1/n\to0$、$y_n=1+1/n\to1$。$y_n$ 严格递减但极限不为 $0$，且

$$
\frac{x_n-x_{n-1}}{y_n-y_{n-1}}=1\to1,
$$

而 $x_n/y_n=\frac{1/n}{1+1/n}\to0\ne1$。这说明只有分子趋于零、分母单调还不够，必须分母也趋于零；若 $y_n\to c\ne0$，应由 $x_n\to0$ 直接得比值趋于 $0$，根本不属于 $0/0$ 型。

5. **$\frac{*}{\infty}$ 型遗漏 $y_n\to+\infty$（最小反例）**：取 $x_n=1/n$、$y_n=1-1/n\to1$。则 $y_n$ 严格递增，差分比 $\Delta x/\Delta y=1$，但 $x_n/y_n\to0\ne1$。这里 $y_n$ 有界，分母没有被“稀释”到无穷，差分比无法决定原比值；Stolz 的 $\frac{*}{\infty}$ 型必须要求 $y_n\to+\infty$（或 $-\infty$，此时先变号）。

6. **分母差分出现零导致商式无定义（技术边界）**：例如 $y_n=n+\sin(n\pi/2)$ 在 $n=1,2$ 时 $y_1=2=y_2$，$\Delta y_2=0$，差分比在 $n=2$ 处无定义。即使从某项起 $y_n$ 严格单调趋于无穷，也要保证差分分母不为零；通常定理只要求从某个 $N_0$ 起成立，有限个分母为零的项可以忽略，但在书写时必须说明“$n$ 充分大时”。若 $y_n$ 不单调而频繁出现 $\Delta y_n=0$，则不能套用 Stolz。

7. **把 Cesàro 均值定理的逆命题误用（边界反例）**：$a_n=(-1)^n$ 的算术平均趋于 $0$，但 $a_n$ 本身不收敛。因此“算术平均有极限”不能反推“原数列有极限”；Cesàro 均值是平均化后可能收敛，原数列可以振荡。类似地，根值 $\sqrt[n]{a_n}\to L$ 也不能反推比值 $a_{n+1}/a_n\to L$（如 $a_n=2^{n+(-1)^n}>0$，根值趋于 $2$，但比值在 $8$ 与 $1/2$ 之间振荡）。

8. **差分比趋于 $+\infty$ 时忽略符号与分母方向（边界错误）**：在 $\frac{*}{\infty}$ 型中若 $\Delta x/\Delta y\to+\infty$，结论是 $x_n/y_n\to+\infty$；若 $y_n$ 实际严格递减趋于 $-\infty$ 而未变号，则 $\Delta y<0$，同样写 $\Delta x/\Delta y\to+\infty$ 会导致 $x_n/y_n$ 的符号判断相反。稳妥做法是先把分母化为严格递增趋于 $+\infty$（必要时令 $y_n\mapsto -y_n$），再写差分比，避免符号错误。

## 高频例题与套路

**原型一：和式或部分和型 $\frac{*}{\infty}$ 极限**

遇到 $\frac{a_1+\cdots+a_n}{b_n}$ 且 $b_n\uparrow+\infty$，令 $x_n=\sum_{k=1}^n a_k$，则 $\Delta x_n=a_n$，直接对 $\frac{x_n}{b_n}$ 用 Stolz，把问题化为 $\frac{a_n}{b_n-b_{n-1}}$ 的极限。若 $a_n$ 是 $k^p$、$q^k$、$\ln k$ 等，差分后可用等价无穷小或 Taylor 展开；若分母是 $n^{p+1}$、$n!$、$n^n$ 等，差分常出现可约因子。求幂和渐近时得到主项系数后，如需更高阶可再对余项用一次 Stolz；若差分比振荡，应改用上下极限或分组估计。[2026 中国科学院大学·第1题](/filter?id=2026-MA-UCAS-01)（阶乘和与 $n!$ 的比值用 Stolz）、[2026 浙江大学·第3题](/filter?id=2026-MA-ZJU-03)（相邻差分之比求 $x_n/\ln n$）、[2026 江南大学·第6题](/filter?id=2026-MA-JNU-06)（幂和部分和的增长阶）与 [2026 山东大学·第4题](/filter?id=2026-MA-SDU-04)（部分和主阶与单项阶的关系）属于此模板。

**原型二：递推数列、取倒数与渐近阶**

对 $x_{n+1}=f(x_n)$ 型数列，先证 $x_n\to0$ 或 $\to+\infty$。要证 $n x_n\to c$，取 $u_n=1/x_n$、$y_n=n$，计算

$$
u_{n+1}-u_n=\frac1{f(x_n)}-\frac1{x_n}
$$

并 Taylor 展开至首项，若极限为 $c$，则由 Stolz 得 $u_n/n\to c$。要证 $x_n\sim C/\sqrt n$，取 $u_n=1/x_n^2$，计算 $u_{n+1}-u_n$ 的极限；更一般地，要证 $x_n\sim Cn^{-1/\alpha}$，取 $u_n=x_n^{-\alpha}$。对形如 $x_{n+1}=x_n-x_n^p+\cdots$ 的迭代，先算 $\frac1{x_{n+1}^{p-1}}-\frac1{x_n^{p-1}}$ 的极限；对含 $\sin x_n$、$e^{x_n}-1$ 的迭代，先用 $f(x)=x+\cdots$ 的 Taylor 展开确定差分主项。[2026 上海交通大学·第4题](/filter?id=2026-MA-SJTU-04)（由 $1/x_{n+1}-1/x_n$ 的极限推出 $x_n$ 与 $1/n$ 的比值）、[2026 中国科学技术大学·第2题](/filter?id=2026-MA-USTC-02)（$1/x_n^2$ 的增量平均化求 $n x_n^2$）、[2026 华中科技大学·第7题](/filter?id=2026-MA-HUST-07)（倒数平方差分极限得渐近阶）、[2026 江南大学·第12题](/filter?id=2026-MA-JNU-12)（$1/x_n^2$ 差商极限确定收敛速度）与 [2026 福建师范大学·第6题](/filter?id=2026-MA-FJNU-06)（相邻倒数差趋于常数推出 $n x_n$ 极限）属于此模板。

**原型三：对数化、算术平均与根值**

处理 $n!$、$a^n$、乘积 $\prod a_k$ 时，先取对数把乘除化为加减：$\ln x_n/n$ 或 $\frac{\ln x_n}{\ln n}$ 型可用 Stolz；若 $a_n\to A>0$，则几何平均 $\sqrt[n]{a_1\cdots a_n}\to A$；若 $a_n\to A$ 可求和，则算术平均趋于 $A$。判断级数的根值判别时，由比值极限 $a_{n+1}/a_n\to L$ 取对数后用 Stolz 得 $a_n^{1/n}\to L$。注意这些结论都要求相应极限存在；平均有极限不反推原数列有极限，根值有极限不反推比值有极限。[2026 北京邮电大学·第8题](/filter?id=2026-MA-BUPT-08)（对数序列与序号序列的商）、[2026 吉林大学·第2题](/filter?id=2026-MA-JLU-02)（取对数后用 Stolz）、[2026 湖南大学·第8题](/filter?id=2026-MA-HNU-08)（收敛数列算术平均极限）、[2026 西北大学·第1题](/filter?id=2026-MA-NWU-01)（算术平均是 Stolz 特例）与 [2026 华中师范大学·第2题](/filter?id=2026-MA-CCNU-02)（证明差分极限推出商极限）属于此模板。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **15** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 上海交通大学 | 4 | 利用 $1/x_{n+1}-1/x_n$ 的极限推出 $\frac{1}{x_n}$ 与 $n$ 的比值极限 | [查看解析](/filter?id=2026-MA-SJTU-04) |
| 2026 | 中国科学技术大学 | 一-2 | 将 $1/x_n^2$ 的增量平均化，求得 $n x_n^2$ 的极限。 | [查看解析](/filter?id=2026-MA-USTC-02) |
| 2026 | 中国科学院大学 | 1 | 对阶乘和与分母 n! 的比值使用 Stolz 定理求极限 | [查看解析](/filter?id=2026-MA-UCAS-01) |
| 2026 | 北京邮电大学 | 8 | 对对数序列与序号序列应用 Stolz 定理求商的极限 | [查看解析](/filter?id=2026-MA-BUPT-08) |
| 2026 | 华中师范大学 | 2 | 第 (1) 题即 Stolz 定理的证明，第 (2) 题用其由差分极限推出商的极限 | [查看解析](/filter?id=2026-MA-CCNU-02) |
| 2026 | 华中科技大学 | 7 | 由倒数平方的差分极限得到数列的渐近阶。 | [查看解析](/filter?id=2026-MA-HUST-07) |
| 2026 | 吉林大学 | 一-2 | 对取对数后的数列使用 Stolz 定理求极限。 | [查看解析](/filter?id=2026-MA-JLU-02) |
| 2026 | 山东大学 | 4 | 考察部分和主阶与单项阶的关系，说明一般只能得到低一阶的结论。 | [查看解析](/filter?id=2026-MA-SDU-04) |
| 2026 | 江南大学 | 二-6 | 可用差分或增长阶估计处理分式极限，本质是确定幂和部分和的增长阶 | [查看解析](/filter?id=2026-MA-JNU-06) |
| 2026 | 江南大学 | 三-12 | 对 $1/x_n^2$ 的差商求极限，确定收敛速度。 | [查看解析](/filter?id=2026-MA-JNU-12) |
| 2026 | 浙江大学 | 一-3 | 由相邻差分之比求 x_n 与 ln n 之比的极限。 | [查看解析](/filter?id=2026-MA-ZJU-03) |
| 2026 | 湖南大学 | 8 | 利用收敛数列的算术平均极限等于原极限求第一问中的极限。 | [查看解析](/filter?id=2026-MA-HNU-08) |
| 2026 | 福建师范大学 | 6 | 由相邻倒数差趋于常数推出 n x_n 的极限 | [查看解析](/filter?id=2026-MA-FJNU-06) |
| 2026 | 西北大学 | 1 | 算术平均极限是 Stolz 定理的直接特例，用来理解第 (1)(2) 问。 | [查看解析](/filter?id=2026-MA-NWU-01) |
| 2026 | 西北大学 | 3 | 第 (1) 问证明差分极限推出商极限，第 (2) 问对倒数数列应用该结论。 | [查看解析](/filter?id=2026-MA-NWU-03) |

<!-- AUTO-QUESTIONS-END -->
