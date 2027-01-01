# 测度与 Lebesgue 积分

> 所属科目：实变函数 · 章节：测度与 Lebesgue 积分 · 状态：`AI 初稿（Wiki 2.0）`
> 常见别名：Lebesgue 可测函数 / Fubini-Tonelli 定理 / 平移不变性与线性变量替换

## 大纲定位

- **定位**：本节是实变函数的基础：先建立测度与可测空间，再定义 Lebesgue 可测函数与 Lebesgue 积分，最后讨论积分极限定理和重积分交换次序。它是后续 $L^p$ 空间、绝对连续函数、Radon–Nikodym 定理及概率论的基础。
- **常见考法**：
  1. 判断由分段定义、极限或复合得到的函数是否 Lebesgue 可测；
  2. 在几乎处处意义下修改函数、取代表元是否合法；
  3. 使用单调收敛、Fatou 引理、控制收敛定理交换极限与积分；
  4. 使用 Tonelli–Fubini 定理交换积分次序，并用平移不变性或线性变量替换化简内层积分。
- **核心区分**：非负可测函数的积分可取 $[0,\infty]$ 值，允许自由使用 Tonelli；一般变号或复值函数必须先验证绝对可积性，才能对积分次序使用 Fubini。

## 核心定义与适用条件

设 $(X,\Sigma)$ 为可测空间。映射 $\mu:\Sigma\to[0,\infty]$ 称为测度，若
$$\mu(\varnothing)=0,\qquad
\mu\Bigl(\bigcup_{k=1}^{\infty}E_k\Bigr)=\sum_{k=1}^{\infty}\mu(E_k)$$
对两两不交的 $E_k\in\Sigma$ 成立，且不恒为 $\infty$。若 $\mu$ 为有限测度或可数个有限测度集合的并，则称 $\mu$ 为 $\sigma$-有限。若每个满足 $\mu(N)=0$ 的集合 $N$ 的任意子集都属于 $\Sigma$，则称测度空间完备。

Lebesgue 测度 $m$ 是 $\mathbb{R}^n$ 上 Borel $\sigma$-代数上满足平移不变性和区间体积规范的唯一 $\sigma$-有限测度，其完备化得到 Lebesgue $\sigma$-代数与 Lebesgue 测度。Lebesgue 测度完备且 $\sigma$-有限，这是几乎处处论证、可测函数修改和 Fubini–Tonelli 定理的标准背景。

设 $(X,\Sigma,\mu)$ 为测度空间。广实值函数 $f:X\to[-\infty,\infty]$ 称为可测，若对任意 $a\in\mathbb{R}$，

$$\{x:f(x)>a\}\in\Sigma.$$

等价地，所有 Borel 集的原像可测；对实值函数也可只验证有理数 $a$。复值或向量值函数可测指其实部、虚部或各坐标可测。连续函数、简单函数、可测函数的逐点极限、可测函数的和与积仍可测；若 $\varphi$ 连续，则 $\varphi\circ f$ 可测。

测度空间完备时，若 $f$ 可测，$g=f$ 几乎处处成立，则 $g$ 仍可测；若 $\sigma$-代数不完备，此结论不成立。每个有限 a.e. 的 Lebesgue 可测函数都存在 Borel 可测函数与其几乎处处相等。

非负可测函数 $f$ 的积分定义为简单函数积分的上确界：
$$\int_X f\,\mathrm{d}\mu
=\sup\left\{\int_X s\,\mathrm{d}\mu:
0\le s\le f,\ s\ \text{为简单可测函数}\right\}.$$
对一般可测函数，写 $f=f^+-f^-$；若

$$\int_X |f|\,\mathrm{d}\mu<\infty,$$

则称 $f\in L^1(\mu)$，并定义
$$\int_X f\,\mathrm{d}\mu
=\int_X f^+\,\mathrm{d}\mu-\int_X f^-\,\mathrm{d}\mu.$$
积分对零测集上的修改不变。$f\in L^1(\mu)$ 蕴含 $|f|<\infty$ a.e.；反之有限 a.e. 不蕴含 $L^1$。非负可测函数可被递增简单函数列逐点逼近，这是积分性质与收敛定理的基础。

Tonelli 定理：设 $(X,\Sigma,\mu)$、$(Y,\mathcal{T},\nu)$ 为 $\sigma$-有限测度空间，$f:X\times Y\to[0,\infty]$ 关于乘积 $\sigma$-代数可测，则
$$\int_{X\times Y}f\,\mathrm{d}(\mu\times\nu)
=\int_X\left(\int_Y f(x,y)\,\mathrm{d}\nu(y)\right)\mathrm{d}\mu(x)
=\int_Y\left(\int_X f(x,y)\,\mathrm{d}\mu(x)\right)\mathrm{d}\nu(y),$$
各量均取值于 $[0,\infty]$，允许为 $+\infty$。使用乘积测度的完备化时，截面可测性只须对几乎处处的参数成立。

Fubini 定理：在同样的 $\sigma$-有限假设下，若 $f$ 关于乘积测度可测且

$$f\in L^1(\mu\times\nu),$$

则对 $\mu$-a.e. $x$，$y\mapsto f(x,y)$ 属于 $L^1(\nu)$；对 $\nu$-a.e. $y$，$x\mapsto f(x,y)$ 属于 $L^1(\mu)$；并且
$$\int_{X\times Y}f\,\mathrm{d}(\mu\times\nu)
=\int_X\left(\int_Y f(x,y)\,\mathrm{d}\nu(y)\right)\mathrm{d}\mu(x)
=\int_Y\left(\int_X f(x,y)\,\mathrm{d}\mu(x)\right)\mathrm{d}\nu(y),$$
两个累次积分均为有限值。实际判定时，常先对 $|f|$ 使用 Tonelli：若某个累次绝对积分有限，则 $f\in L^1$，随后才能对 $f$ 使用 Fubini。

Lebesgue 测度的仿射变换公式：设 $T\in GL(n,\mathbb{R})$，$b\in\mathbb{R}^n$。对非负 Lebesgue 可测函数 $f$ 或 $f\in L^1(\mathbb{R}^n)$，
$$\int_{\mathbb{R}^n}f(x+b)\,\mathrm{d}x
=\int_{\mathbb{R}^n}f(x)\,\mathrm{d}x,$$
$$\int_{\mathbb{R}^n}f(Tx+b)\,\mathrm{d}x
=|\det T|^{-1}\int_{\mathbb{R}^n}f(y)\,\mathrm{d}y.$$
等价地，
$$\int_{\mathbb{R}^n}f(Tx)\,|\det T|\,\mathrm{d}x
=\int_{\mathbb{R}^n}f(y)\,\mathrm{d}y.$$
该公式来自 Lebesgue 测度在可逆线性变换下的伸缩规律；对一般测度不能无条件使用。

## 二级结论与常用推论

以下收敛定理均在完备的 Lebesgue 测度空间中使用；逐点条件可改为几乎处处成立。

1. 单调收敛定理：若 $0\le f_1\le f_2\le\cdots$ 且 $f_n\to f$ a.e.，则

$$\int_X f_n\,\mathrm{d}\mu\uparrow \int_X f\,\mathrm{d}\mu.$$

不要求 $f_n\in L^1$，两端都允许为 $+\infty$。

2. Fatou 引理：若 $f_n\ge0$ 可测，则
$$\int_X\liminf_{n\to\infty}f_n\,\mathrm{d}\mu
\le \liminf_{n\to\infty}\int_X f_n\,\mathrm{d}\mu.$$
只给不等式，一般不给等号。反向 Fatou：若 $f_n\le g$ 且 $g\in L^1$，则
$$\limsup_{n\to\infty}\int_X f_n\,\mathrm{d}\mu
\le \int_X\limsup_{n\to\infty}f_n\,\mathrm{d}\mu,$$
使用前应保证各积分有定义。

3. 控制收敛定理：若 $f_n$ 可测，$f_n\to f$ a.e.，且存在 $g\in L^1$ 使

$$|f_n|\le g\quad\text{a.e.}\quad(\forall n),$$

则 $f\in L^1$，并且
$$\lim_{n\to\infty}\int_X f_n\,\mathrm{d}\mu
=\int_X f\,\mathrm{d}\mu,\qquad
\lim_{n\to\infty}\int_X|f_n-f|\,\mathrm{d}\mu=0.$$
最后一个结论是 $L^1$ 范数收敛；仅有点态收敛或积分收敛不够。

4. 有界收敛定理：若 $\mu(X)<\infty$，$|f_n|\le M$ 且 $f_n\to f$ a.e.，则可用常数 $g=M$ 作为控制函数，故积分与极限可交换。这里有限测度条件不可省略。

5. 积分与参数极限：若 $|F(x,t)|\le g(x)$、$g\in L^1$，且 $F(x,t)\to F(x,t_0)$ a.e.，则
$$\lim_{t\to t_0}\int_X F(x,t)\,\mathrm{d}\mu(x)
=\int_X F(x,t_0)\,\mathrm{d}\mu(x).$$
这是控制收敛定理对参数族的直接应用。

6. 由 $f\in L^1$ 得 Chebyshev 型估计

$$m\{|f|>a\}\le \frac1a\int_{\mathbb{R}^n}|f|\,\mathrm{d}x,\qquad a>0,$$

并且 $f$ 有限 a.e.、可积函数可被简单函数在 $L^1$ 中逼近。

7. Tonelli–Fubini 判定法：对可测的 $f$，若 $f\ge0$，可直接使用 Tonelli，积分可为 $+\infty$；若 $f$ 变号或复值，先计算

$$\int_X\left(\int_Y |f(x,y)|\,\mathrm{d}\nu(y)\right)\mathrm{d}\mu(x).$$

若该值有限，则 $f\in L^1(\mu\times\nu)$，于是可使用 Fubini；若该值为 $+\infty$，则不能仅凭两个累次积分有限就交换次序。

8. 乘积型函数的可积性：若 $f\in L^1(X,\mu)$、$g\in L^1(Y,\nu)$，则
$$(x,y)\mapsto f(x)g(y)\in L^1(\mu\times\nu),\qquad
\int_{X\times Y}f(x)g(y)\,\mathrm{d}(\mu\times\nu)
=\left(\int_Xf\,\mathrm{d}\mu\right)\left(\int_Yg\,\mathrm{d}\nu\right).$$
因此卷积满足
$$\|f*g\|_{L^1(\mathbb{R}^n)}
\le \|f\|_{L^1}\|g\|_{L^1},$$
其可测性与几乎处处存在性由 Tonelli 定理保证。

9. 平移与线性变换的常用形式：固定 $x$ 时，
$$\int_{\mathbb{R}}g(x+y)\,\mathrm{d}y
=\int_{\mathbb{R}}g(z)\,\mathrm{d}z;$$
更一般地，
$$\int_{\mathbb{R}^n}|g(x+Ay)|\,\mathrm{d}y
=|\det A|^{-1}\|g\|_{L^1}\quad(A\in GL(n,\mathbb{R})).$$
这是处理 $g(x+y)$、$g(x-y)$、伸缩变量和卷积时最常用的化简。

10. 输出可测性的常用流程：若 $f,g$ 为 Lebesgue 可测，先分别取 Borel 可测代表 $\tilde f,\tilde g$，使 $f=\tilde f$ a.e.、$g=\tilde g$ a.e.；再用连续映射 $(x,y)\mapsto (x,x+y)$ 证明 $\tilde f(x)\tilde g(x+y)$ 为 Borel 可测；最后证明由代表元替换产生的差异集是 $\mathbb{R}^2$ 中的零测集。零测集 $N$ 的平移逆像满足

$$\{(x,y):x+y\in N\}\ \text{为平面零测集},$$

可由 Tonelli 定理对截面积分得到。

## 适用边界与反例

### 反例 1：完备性不可省

几乎处处相等保持可测性需要完备性。若在 Borel $\sigma$-代数上取 Lebesgue 测度的不完备版本，取 Cantor 零测集 $C$ 的非 Borel 子集 $N$，令 $f\equiv0$、$g=\mathbf{1}_N$。则 $f=g$ a.e.，但 $g$ 不是 Borel 可测。Lebesgue 测度完备，故此类修改在 Lebesgue 可测函数类中合法；在仅验证 Borel 可测性时必须说明代表元。

### 反例 2：a.e. 收敛不足

“几乎处处收敛”本身不保证积分收敛。例如在 $(0,1)$ 上取

$$f_n=n\,\mathbf{1}_{(0,1/n)}.$$

则 $f_n\to0$ a.e.，但 $\int_0^1 f_n\,\mathrm{d}x=1$。该列不存在可积控制函数；有限测度上的逐点有界也不够，若测度无限，常数界不一定属于 $L^1$。这是控制收敛条件不可省略的反例。

### 反例 3：逐点有界不足

单调性不可用逐点有界代替。例如在 $\mathbb{R}$ 上取 $f_n=\mathbf{1}_{(n,n+1)}$，则 $f_n\to0$ 且每点至多属于有限个区间，但 $\int f_n=1$，故极限与积分不能交换；该列既不单调增到 $0$，也没有可积控制函数。

### 反例 4：Fatou 严格不等

Fatou 引理只给下界，不能推出等号。对 $f_n=n\mathbf{1}_{(0,1/n)}$，有

$$\int\liminf f_n=0<1=\liminf\int f_n.$$

若要用上界控制，需要反向 Fatou 的支配条件 $f_n\le g\in L^1$。

### 反例 5：Fubini 经典反例

Tonelli 的非负性不可省略。经典反例是在 $(0,1)^2$ 上取

$$f(x,y)=\frac{x^2-y^2}{(x^2+y^2)^2}.$$

直接计算两个累次积分可得相反的有限值，而 $\int_{(0,1)^2}|f|=\infty$，故 $f\notin L^1$，Fubini 定理不适用。这说明“两个累次积分都存在且有限”仍不足以保证可交换；必须先验证绝对可积性。

### 反例 6：∞−∞ 不合法

非负情形 Tonelli 允许积分为 $+\infty$，但不能据此把 $+\infty-\infty$ 当作合法运算。对变号函数应先拆分正负部或先检验 $\int|f|<\infty$。通常约定 $L^1$ 才是一般积分的标准定义域；仅“积分存在”而未说明绝对可积时，应明确是广义非负积分还是有限积分。

### 反例 7：变换公式非普适

平移不变性与带 $|\det T|$ 的线性替换不是任意测度的普遍性质。计数测度在双射平移下也平移不变，但不满足带 $|\det T|$ 的 Lebesgue 缩放公式；一般测度必须检查其变换规律。对非线性映射 $\varphi$，Jacobi 公式需 $\varphi$ 为局部微分同胚并使用 $|\det D\varphi|$，不能直接套用线性公式。

### 反例 8：可测性层级

关于 $g(x+y)$ 的可测性：若只考虑 $\mathbb{R}^2$ 上的 Borel 乘积 $\sigma$-代数，而 $g$ 仅为 Lebesgue 可测，则 $g(x+y)$ 未必是 Borel 可测；但在 Lebesgue 完备乘积测度下可通过取 Borel 代表并去掉平面零测差异集得到 Lebesgue 可测。证明中应区分“Borel 可测代表”和“Lebesgue 可测函数”。

## 高频例题与套路

### 原型一：二元复合可积性

对应真题 [2026 复旦大学·第13题](/filter?id=2026-AD-FDU-13)。已知 $f,g\in L^1(\mathbb{R})$，研究 $F(x,y)=f(x)g(x+y)$ 在 $\mathbb{R}^2$ 上的 Lebesgue 可测性与可积性。标准决策步骤为：

1. 取 Borel 可测代表 $\tilde f=f$ a.e.、$\tilde g=g$ a.e.，写 $N_f=\{f\ne\tilde f\}$、$N_g=\{g\ne\tilde g\}$，二者为零测集。
2. 证明代表元乘积 $\tilde F(x,y)=\tilde f(x)\tilde g(x+y)$ 为 Borel 可测；函数 $F$ 与 $\tilde F$ 的差异包含于

$$(N_f\times\mathbb{R})\cup\{(x,y):x+y\in N_g\}.$$

前者是平面零测集；后者对每个固定 $x$ 的垂直截面为零测集，由 Tonelli 定理也为平面零测集。因此 $F$ 为 Lebesgue 可测。

3. 对非负函数 $|F|$ 使用 Tonelli，并固定 $x$ 对内层做平移替换 $z=x+y$：
$$\int_{\mathbb{R}^2}|F(x,y)|\,\mathrm{d}x\mathrm{d}y
=\int_{\mathbb{R}}|f(x)|\left(\int_{\mathbb{R}}|g(x+y)|\,\mathrm{d}y\right)\mathrm{d}x
=\|f\|_{L^1}\|g\|_{L^1}<\infty.$$
4. 因而 $F\in L^1(\mathbb{R}^2)$；若再计算积分，因已绝对可积可使用 Fubini，得
$$\int_{\mathbb{R}^2}F(x,y)\,\mathrm{d}x\mathrm{d}y
=\int_{\mathbb{R}}f(x)\left(\int_{\mathbb{R}}g(x+y)\,\mathrm{d}y\right)\mathrm{d}x
=\left(\int_{\mathbb{R}}f\right)\left(\int_{\mathbb{R}}g\right).$$
当 $f,g\ge0$ 时，该值等于 $\|f\|_{L^1}\|g\|_{L^1}$。此类题的关键是“先取代表元处理可测性，再用 Tonelli 处理绝对可积性，最后才用 Fubini 计算积分”。

### 原型二：极限与积分交换

判断何时可交换 $\lim$ 与 $\int$。给定可测函数列 $f_n$，按以下顺序决策：

1. 若 $f_n\ge0$ 且单调递增，直接用单调收敛定理；
2. 若已知极限函数且能找到与 $n$ 无关的 $g\in L^1$ 满足 $|f_n|\le g$ a.e.，用控制收敛定理，并可进一步断言 $\|f_n-f\|_{L^1}\to0$；
3. 若在有限测度集上 $|f_n|\le M$，可用有界收敛定理；
4. 若只有非负性，先用 Fatou 引理给出上下界信息；
5. 若上述条件均不满足，应主动构造如 $n\mathbf{1}_{(0,1/n)}$ 的反例，或改为验证等度可积性等更强条件，不能仅凭逐点收敛断言积分收敛。

### 原型三：Fubini 判定流程

判断重积分能否交换次序。对给定 $f$，先检查可测性；若 $f\ge0$ 直接 Tonelli；若 $f$ 变号，先对 $|f|$ 做 Tonelli，若某个累次绝对积分有限则用 Fubini，若为 $+\infty$ 则停止交换，并考虑反例 $f(x,y)=(x^2-y^2)/(x^2+y^2)^2$。这一“先绝对值、后交换”的流程是 Fubini–Tonelli 题目的标准套路。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 复旦大学 | 13 | 将可测函数换成几乎处处相等的 Borel 可测代表，利用零测集在线性变换下的性质判定二元复合可测。；对非负可测函数交换积分次序，从而证明乘积型二元函数的绝对可积性。；内层积分通过变量替换化为 g 的 L1 范数，得到积分等于两函数 L1 范数之积。 | [查看解析](/filter?id=2026-AD-FDU-13) |

<!-- AUTO-QUESTIONS-END -->
