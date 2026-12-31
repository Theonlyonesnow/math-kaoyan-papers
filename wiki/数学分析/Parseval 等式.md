# Parseval 等式

> 所属科目：数学分析 · 状态：`AI 初稿（Wiki 2.0）`

> 常见别名：帕塞瓦尔等式 / Bessel 不等式 / 贝塞尔不等式 / Riemann-Lebesgue 引理

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

Parseval 等式（封闭性方程）把周期函数的平方积分（能量）与 Fourier 系数的平方和精确等同起来，是 $L^2$ 空间中勾股定理在三角函数正交基下的表现形式；Bessel 不等式是它在不完备正交系中的“不等式版本”，Riemann-Lebesgue 引理则断言 Fourier 系数必然趋于零。考研常见考法：用 Parseval 等式求 $\sum 1/n^2$、$\sum 1/n^4$、$\sum 1/(2k+1)^2$ 等数项级数和；证明 Wirtinger/Poincaré 型积分不等式；由已知连续或可积函数反推系数平方和的收敛性；用 Riemann-Lebesgue 引理求高频振荡积分极限；判断一个三角级数能否成为某个 Riemann 可积函数的 Fourier 级数。使用前提是 $f$ 为 $2\pi$ 周期且在 $[-\pi,\pi]$ 上 Riemann 可积（或更一般地 $f\in L^2$）；Parseval 等式的结论是 $L^2$ 收敛意义下的能量恒等式，不保证 Fourier 级数逐点收敛、一致收敛或绝对收敛。

## 核心定义与适用条件

设 $f$ 是以 $2\pi$ 为周期的实值函数，在 $[-\pi,\pi]$ 上 Riemann 可积（等价地 $f^2$ 可积；更一般地，只需 $f\in L^2[-\pi,\pi]$）。其 Fourier 系数定义为

$$
a_n=\frac1\pi\int_{-\pi}^{\pi}f(x)\cos nx\,dx\quad(n=0,1,2,\dots),\qquad
b_n=\frac1\pi\int_{-\pi}^{\pi}f(x)\sin nx\,dx\quad(n=1,2,\dots).
$$

对应的 Fourier 级数（形式地）记作

$$
f(x)\sim \frac{a_0}{2}+\sum_{n=1}^{\infty}\big(a_n\cos nx+b_n\sin nx\big).
$$

这里常数项写成 $a_0/2$ 是为了让公式统一；$a_0=\frac1\pi\int f$，不是 $\frac1{2\pi}\int f$。不同教材可能把 $a_0$ 定义为 $\frac1{2\pi}\int f$ 或把常数项写成 $a_0$，使用 Parseval 等式前必须先核对 $a_0$ 的定义，否则系数 $1/2$ 会差两倍。

**正交性**：三角函数系

$$
\left\{\frac1{\sqrt{2\pi}},\ \frac{\cos nx}{\sqrt{\pi}},\ \frac{\sin nx}{\sqrt{\pi}}\ (n\ge1)\right\}
$$

在 $L^2[-\pi,\pi]$ 中是标准正交系，即

$$
\int_{-\pi}^{\pi}\cos mx\cos nx\,dx=\pi\delta_{mn},\quad
\int_{-\pi}^{\pi}\sin mx\sin nx\,dx=\pi\delta_{mn}\quad(m,n\ge1),
$$

$$
\int_{-\pi}^{\pi}\cos mx\sin nx\,dx=0,\qquad
\int_{-\pi}^{\pi}1^2\,dx=2\pi.
$$

**Bessel 不等式**：对任意正整数 $N$，有

$$
\frac{a_0^2}{2}+\sum_{n=1}^{N}\big(a_n^2+b_n^2\big)
\le \frac1\pi\int_{-\pi}^{\pi}f^2(x)\,dx.
$$

令 $N\to\infty$ 得

$$
\frac{a_0^2}{2}+\sum_{n=1}^{\infty}\big(a_n^2+b_n^2\big)
\le \frac1\pi\int_{-\pi}^{\pi}f^2(x)\,dx.
$$

证明：设 $S_N(x)=\frac{a_0}{2}+\sum_{n=1}^N(a_n\cos nx+b_n\sin nx)$。由正交性，

$$
\int_{-\pi}^{\pi}fS_N
=\pi\left(\frac{a_0^2}{2}+\sum_{n=1}^{N}(a_n^2+b_n^2)\right),
$$

且 $\int_{-\pi}^{\pi}S_N^2=\pi\left(\frac{a_0^2}{2}+\sum_{n=1}^{N}(a_n^2+b_n^2)\right)$。于是

$$
\int_{-\pi}^{\pi}(f-S_N)^2
=\int_{-\pi}^{\pi}f^2-\pi\left(\frac{a_0^2}{2}+\sum_{n=1}^{N}(a_n^2+b_n^2)\right)\ge0,
$$

移项即得 Bessel 不等式。这也说明 $S_N$ 是 $f$ 在三角多项式空间中的最佳 $L^2$ 逼近，误差由尾部系数平方和给出。

**Parseval 等式**：若 $f$ 是 $2\pi$ 周期且在 $[-\pi,\pi]$ 上 Riemann 可积（或 $f\in L^2$），则 Bessel 不等式取等号：

$$
\frac{a_0^2}{2}+\sum_{n=1}^{\infty}\big(a_n^2+b_n^2\big)
=\frac1\pi\int_{-\pi}^{\pi}f^2(x)\,dx.
$$

等价地，

$$
\int_{-\pi}^{\pi}f^2(x)\,dx
=\pi\left(\frac{a_0^2}{2}+\sum_{n=1}^{\infty}(a_n^2+b_n^2)\right).
$$

同时，部分和 $S_N$ 在 $L^2$ 意义下收敛于 $f$，即

$$
\lim_{N\to\infty}\int_{-\pi}^{\pi}|f(x)-S_N(x)|^2\,dx=0.
$$

这个等式的本质是三角函数系在 $L^2[-\pi,\pi]$ 中**完备**：不存在非零的 $L^2$ 函数与所有 $\cos nx,\sin nx$ 正交。对一般的标准正交系，只有 Bessel 不等式；只有当该正交系完备时，Bessel 不等式才对所有 $f$ 取等号并称为 Parseval 等式。

**一般周期与复形式**：若 $f$ 的周期为 $2l$，在 $[-l,l]$ 上平方可积，则

$$
a_n=\frac1l\int_{-l}^{l}f(x)\cos\frac{n\pi x}{l}\,dx,\quad
b_n=\frac1l\int_{-l}^{l}f(x)\sin\frac{n\pi x}{l}\,dx,
$$

$$
\frac{a_0^2}{2}+\sum_{n=1}^{\infty}(a_n^2+b_n^2)
=\frac1l\int_{-l}^{l}f^2(x)\,dx.
$$

复形式下，令

$$
c_n=\frac1{2\pi}\int_{-\pi}^{\pi}f(x)e^{-inx}\,dx\quad(n\in\mathbb Z),
$$

则 $f(x)\sim\sum_{n\in\mathbb Z}c_ne^{inx}$，Parseval 等式为

$$
\sum_{n\in\mathbb Z}|c_n|^2=\frac1{2\pi}\int_{-\pi}^{\pi}|f(x)|^2\,dx.
$$

对实值 $f$，有 $c_0=a_0/2$、$c_n=(a_n-ib_n)/2$、$c_{-n}=\overline{c_n}$（$n\ge1$），两种形式相差因子 $2$，但本质相同。

**Riemann-Lebesgue 引理**：若 $f$ 在 $[a,b]$ 上可积（绝对可积即可），则

$$
\lim_{\lambda\to+\infty}\int_a^b f(x)\sin(\lambda x)\,dx=0,\qquad
\lim_{\lambda\to+\infty}\int_a^b f(x)\cos(\lambda x)\,dx=0.
$$

特别地，Fourier 系数满足 $\lim_{n\to\infty}a_n=\lim_{n\to\infty}b_n=0$。对 $f\in L^2$，这直接由 Bessel 不等式推出（因为 $\sum(a_n^2+b_n^2)<\infty$，通项趋于零）；对一般 $L^1$ 函数，用阶梯函数/连续函数在 $L^1$ 中逼近，再对分段常数函数计算积分即可。该引理说明“高频振荡与可积函数的内积趋于零”，但只是系数衰减的必要条件，不能保证 Fourier 级数逐点收敛或一致收敛。

## 二级结论与常用推论

- **经典级数求和（$f(x)=x$）**：在 $(-\pi,\pi)$ 上取 $f(x)=x$，周期延拓后有

$$
a_0=0,\qquad a_n=0,\qquad b_n=\frac{2(-1)^{n+1}}{n}.
$$

代入 Parseval 等式：

$$
\sum_{n=1}^{\infty}\frac{4}{n^2}
=\frac1\pi\int_{-\pi}^{\pi}x^2\,dx=\frac{2\pi^2}{3},
$$

故

$$
\sum_{n=1}^{\infty}\frac1{n^2}=\frac{\pi^2}{6}.
$$

由此立刻得到奇数倒数平方和

$$
\sum_{k=0}^{\infty}\frac1{(2k+1)^2}
=\frac{\pi^2}{6}-\frac14\cdot\frac{\pi^2}{6}
=\frac{\pi^2}{8}.
$$

- **经典级数求和（$f(x)=x^2$）**：在 $[-\pi,\pi]$ 上取 $f(x)=x^2$，则

$$
a_0=\frac{2\pi^2}{3},\qquad a_n=\frac{4(-1)^n}{n^2},\qquad b_n=0.
$$

Parseval 等式给出

$$
\frac12\left(\frac{2\pi^2}{3}\right)^2+\sum_{n=1}^{\infty}\frac{16}{n^4}
=\frac1\pi\int_{-\pi}^{\pi}x^4\,dx=\frac{2\pi^4}{5},
$$

即

$$
\frac{2\pi^4}{9}+16\sum_{n=1}^{\infty}\frac1{n^4}=\frac{2\pi^4}{5}
\quad\Longrightarrow\quad
\sum_{n=1}^{\infty}\frac1{n^4}=\frac{\pi^4}{90}.
$$

同理取 $f(x)=|x|$ 可得 $\sum_{k=0}^{\infty}\frac1{(2k+1)^4}=\frac{\pi^4}{96}$；把偶数项分离后可与上式互校。选取分段线性/多项式函数并调整端点值，是求 $\sum n^{-2k}$ 类级数的标准方法。

- **$L^2$ 误差公式**：对 $f\in L^2$ 及部分和 $S_N$，有

$$
\int_{-\pi}^{\pi}|f(x)-S_N(x)|^2\,dx
=\int_{-\pi}^{\pi}f^2(x)\,dx
-\pi\left(\frac{a_0^2}{2}+\sum_{n=1}^{N}(a_n^2+b_n^2)\right)
=\pi\sum_{n=N+1}^{\infty}(a_n^2+b_n^2),
$$

最后一步用了 Parseval 等式。因此“Parseval 等式成立”与“$S_N$ 在 $L^2$ 中收敛于 $f$”等价，误差恰好是系数平方和的尾部。该公式常用于估计 $L^2$ 逼近阶或证明系数平方和收敛。

- **Wirtinger 不等式**：设 $f\in C^1$ 且以 $2\pi$ 为周期，$\int_{-\pi}^{\pi}f(x)\,dx=0$（即 $a_0=0$），则

$$
\int_{-\pi}^{\pi}f^2(x)\,dx\le \int_{-\pi}^{\pi}[f'(x)]^2\,dx,
$$

等号成立当且仅当 $f(x)=A\cos x+B\sin x$（只含 $n=1$ 频率）。证明：设 $f$ 的系数为 $a_n,b_n$，分部积分得

$$
a_n(f')=n b_n,\qquad b_n(f')=-n a_n\quad(n\ge1),
$$

故

$$
\frac1\pi\int_{-\pi}^{\pi}[f']^2
=\sum_{n=1}^{\infty}n^2(a_n^2+b_n^2)
\ge\sum_{n=1}^{\infty}(a_n^2+b_n^2)
=\frac1\pi\int_{-\pi}^{\pi}f^2,
$$

因为 $n^2\ge1$。这是 Parseval 等式与系数关系联合使用的典型；更一般地，若 $f$ 只含 $n\ge k$ 的频率，则 $\int f^2\le k^{-2}\int(f')^2$，即 Poincaré 型不等式。

- **系数衰减与函数光滑性**：若 $f\in C^r$ 且 $2\pi$ 周期，则反复分部积分得 $a_n,b_n=O(n^{-r})$；若 $f$ 有 $r$ 阶导数且 $f^{(r)}\in L^2$，则 $\sum n^{2r}(a_n^2+b_n^2)<\infty$。反过来，若 $\sum |n|^{2r}(a_n^2+b_n^2)<\infty$，则 Fourier 级数在适当意义下具有 $r$ 阶光滑性。Parseval 等式是这些“Sobolev 型”结论的出发点。

- **Riemann-Lebesgue 的推论：振荡平均**：对 $f$ 在 $[a,b]$ 上可积，有

$$
\lim_{n\to\infty}\int_a^b f(x)\sin(nx)\,dx=0,\qquad
\lim_{n\to\infty}\int_a^b f(x)\cos(nx)\,dx=0.
$$

更精细地，对 $f$ 在 $[a,b]$ 上 Riemann 可积，

$$
\lim_{n\to\infty}\int_a^b f(x)|\sin nx|\,dx=\frac2\pi\int_a^b f(x)\,dx,
$$

因为 $|\sin nx|$ 在每个周期内的平均趋于 $2/\pi$，可用阶梯函数逼近或分段积分证明。这类结论常用于求含 $|\sin nx|$、$\sin^2 nx$ 的积分极限，注意不要只对 $f$ 求极限而漏掉振荡因子的平均值。

- **正交系的完备性**：Parseval 等式对全体 $f\in L^2$ 成立，当且仅当正交系完备。三角函数系在 $L^2[-\pi,\pi]$ 中完备；Legendre 多项式在 $L^2[-1,1]$ 中完备；但“只取偶数次 Legendre 多项式”或“只取 $\sin nx$”都不是 $L^2[-\pi,\pi]$ 的完备系。判断一个正交系是否完备，可看是否存在非零函数与所有基函数正交；若存在，则对该函数 Parseval 只能取严格不等号。

- **Parseval 与逐点/一致/绝对收敛的区别**：Parseval 等式只控制 $L^2$ 范数，即平方平均误差；它不保证 Fourier 级数在每一点收敛于 $f$，不保证一致收敛，也不保证绝对收敛。绝对收敛要求 $\sum(|a_n|+|b_n|)<\infty$，这比 $\sum(a_n^2+b_n^2)<\infty$ 强；一致收敛在连续周期函数据 Dirichlet 条件下可由绝对一致收敛（如系数 $O(n^{-1-\alpha})$）推出，但 Parseval 本身不够。

## 适用边界与反例

1. **遗漏常数项的 $1/2$ 或右端 $1/\pi$（最小反例）**：取 $f(x)\equiv1$。则 $a_0=\frac1\pi\int_{-\pi}^{\pi}1\,dx=2$，$a_n=b_n=0$（$n\ge1$）。正确 Parseval 等式为

$$
\frac{a_0^2}{2}=\frac{2^2}{2}=2,\qquad
\frac1\pi\int_{-\pi}^{\pi}1^2\,dx=\frac{2\pi}{\pi}=2.
$$

若把常数项写成 $a_0^2$ 而漏掉 $1/2$，会得到 $4=2$ 的矛盾；若把右端写成 $\frac1{2\pi}\int f^2$，会得到 $2=1$。因此必须按所选 $a_0$ 定义配套使用公式。

2. **对不完备正交系直接写 Parseval 等式（最小反例）**：取 $f(x)=\cos x$，只使用正交系 $\{1,\sin x,\sin2x,\dots\}$（故意漏掉 $\cos nx$）。则 $f$ 与 $1$ 及所有 $\sin nx$ 的内积都为 $0$，故这些“系数”全为零，Bessel 不等式给出 $0\le\frac1\pi\int\cos^2x\,dx=1$，严格不等于。只有把 $\cos x$ 这个基函数补回完备系，Parseval 才取等号。这说明 Parseval 不是“任意正交系都成立的恒等式”，而是“完备正交系下的封闭性方程”；对不完备系只能写 $\le$。

3. **Riemann-Lebesgue 系数趋于零不保证逐点收敛（最小反例）**：取 $f(x)=x$ 在 $(-\pi,\pi)$ 上，周期延拓并把跳跃点 $x=\pi$ 处的值改定义为 $f(\pi)=1$（而 $f(-\pi)=-1$ 按周期性视为同一点）。其 Fourier 系数为 $a_n=0$、$b_n=2(-1)^{n+1}/n\to0$，满足 Riemann-Lebesgue 引理；但 Fourier 级数在 $x=\pi$ 处收敛到左右极限的平均值 $\frac{\pi+(-\pi)}2=0$，不等于改定义后的 $f(\pi)=1$。因此 $a_n,b_n\to0$ 只是系数衰减的必要条件，不能推出级数在该点收敛于函数值；对连续周期函数，甚至存在 Fourier 级数在某点发散的例子（du Bois-Reymond 定理），说明仅有系数趋于零远不足以保证逐点收敛。

4. **Riemann-Lebesgue 不保证一致收敛（边界反例）**：仍取 $f(x)=x$ 在 $(-\pi,\pi)$ 上并作 $2\pi$ 周期延拓（在 $\pm\pi$ 处有跳跃，取 $f(\pi)=0$）。其 Fourier 级数的部分和是连续函数，若一致收敛则极限函数必连续；但 $f$ 在 $\pm\pi$ 处作为周期函数不连续（左极限 $\pi$、右极限 $-\pi$），故 Fourier 级数不可能一致收敛。Parseval 等式仍然成立（$f\in L^2$），这正说明 Parseval 只控制 $L^2$ 意义下的平方平均误差，不能升级为一致收敛。

5. **$f\in L^1$ 但 $f\notin L^2$ 时 Parseval 不适用（最小反例）**：取 $f(x)=|x|^{-3/4}$ 在 $[-\pi,\pi]$ 上（在 $0$ 处值任意定义），作 $2\pi$ 周期延拓。因为 $\int_0^\pi x^{-3/4}\,dx<\infty$，故 $f\in L^1$；但 $\int_0^\pi (x^{-3/4})^2\,dx=\int_0^\pi x^{-3/2}\,dx=+\infty$，故 $f\notin L^2$。由标准振荡积分估计，其余弦系数满足 $a_n\sim c\,n^{-1/4}$（$n\to\infty$），于是 $\sum a_n^2\sim c^2\sum n^{-1/2}=+\infty$，Parseval 等式的右端和左端都为无穷，不能作为有限等式使用。该例说明“绝对可积”只保证 Fourier 系数存在且趋于零，不保证系数平方和收敛；Parseval 的核心前提是 $f\in L^2$（对闭区间上的有界 Riemann 可积函数自动满足）。

6. **Parseval 等式不推出 Fourier 级数绝对收敛（最小反例）**：取

$$
f(x)=-\ln\left(2\sin\frac x2\right)\quad(0<x<2\pi),
$$

并作 $2\pi$ 周期延拓。其 Fourier 级数为

$$
f(x)\sim\sum_{n=1}^{\infty}\frac{\cos nx}{n},
$$

即 $a_0=0$、$a_n=1/n$、$b_n=0$。由于对数平方可积，$f\in L^2$，Parseval 等式成立：

$$
\sum_{n=1}^{\infty}\frac1{n^2}=\frac{\pi^2}{6}
=\frac1\pi\int_{-\pi}^{\pi}f^2(x)\,dx
$$

（按周期延拓理解积分）。但 $\sum_{n=1}^{\infty}|a_n|=\sum1/n$ 发散，故 Fourier 级数不是绝对收敛；在 $x=0$ 处级数为 $\sum1/n=+\infty$ 而 $f$ 趋于 $+\infty$，也说明逐点收敛性需要额外条件。因此“平方可和”只是系数平方可和，不能推出系数绝对可和或级数绝对/一致收敛。

7. **周期与归一化因子用错（边界反例）**：对周期为 $2l$ 的函数 $f\equiv1$，有 $a_0=\frac1l\int_{-l}^{l}1\,dx=2$，正确 Parseval 为 $\frac{a_0^2}{2}=2=\frac1l\int_{-l}^{l}1\,dx$。若仍套用 $2\pi$ 情形的右端 $\frac1\pi\int f^2$，会得到 $\frac{2l}{\pi}$，与左端 $2$ 不等（除非 $l=\pi$）。因此换周期时必须同步更换系数定义与右端因子：把 $l$ 与 $\pi$ 混用是常见计算错误。

8. **把“正交多项式系的一部分”当作完备系（最小反例）**：在 $L^2[-1,1]$ 中，所有偶次 Legendre 多项式 $\{P_{2k}\}$ 两两正交但张成的闭子空间只含偶函数。取奇函数 $f(x)=x$，它与所有 $P_{2k}$ 正交，故对应系数全为零，Bessel 给出 $0\le\int_{-1}^1x^2\,dx=\frac23$，严格不等。若误用 Parseval 写 $0=\frac23$ 就会矛盾。这说明“正交”不等于“完备”；在讨论 Parseval 等式前必须说明正交系在哪个函数空间中是完备的。

## 高频例题与套路

**原型一：用 Parseval 等式求数项级数和**

遇到 $\sum 1/n^2$、$\sum 1/n^4$、$\sum 1/(2k+1)^2$、$\sum 1/(2k+1)^4$ 或交错型 $\sum (-1)^n/n^2$ 等，先选择一个在 $[-\pi,\pi]$ 上简单、平方可积的周期函数（常取 $f(x)=x$、$x^2$、$|x|$、分段线性函数或锯齿波），求出其 Fourier 系数，再写 Parseval 等式。关键是先确定系数是否全为余弦或全为正弦、常数项 $a_0$ 是否为零，并把目标级数凑成 $\sum(a_n^2+b_n^2)$ 的倍数；交错级数可通过选取在区间上带符号或平移的函数（或先求非交错级数再组合）得到。若目标是 $\sum_{n\ \text{odd}}1/n^{2k}$，可从 $\sum1/n^{2k}$ 减去偶数项得到；也可直接取 $f(x)=|x|$ 等偶函数使偶数系数为零。[2026 东华大学·第3题](/filter?id=2026-MA-DHU-03)（由 $\sum1/n^2=\pi^2/6$ 得积分值）、[2026 中国矿业大学·第8题](/filter?id=2026-MA-CUMT-08)（Parseval 把平方积分与系数平方和联系）、[2026 中山大学·第12题](/filter?id=2026-MA-SYSU-12)、[2026 天津大学·第3题](/filter?id=2026-MA-TIJU-03)（由系数平方和求奇数倒数平方和）、[2026 浙江工业大学·第7题](/filter?id=2026-MA-ZJUT-07)（系数平方和求 $\sum1/n^4$）与 [2026 湘潭大学·第8题](/filter?id=2026-MA-XTU-08) 属于此模板。

**原型二：系数平方和、能量恒等式与积分不等式**

遇到“证明 $f$ 的 Fourier 系数平方和收敛”“用系数平方和表示 $\int f^2$”或 Wirtinger/Poincaré 型不等式，先写出 Parseval 等式（或 Bessel 不等式）与 $L^2$ 误差公式，再检查 $f$ 是否满足 $L^2$、是否 $a_0=0$、是否具有周期性。若 $f$ 连续可微且 $2\pi$ 周期，利用 $a_n(f')=nb_n$、$b_n(f')=-na_n$ 把 $\int(f')^2$ 写成 $\sum n^2(a_n^2+b_n^2)$，与 $\int f^2$ 比较即得不等式；等号条件是只保留 $n=1$ 的频率（$A\cos x+B\sin x$）。若题目给出一个三角级数，问它能否是某个 Riemann 可积函数的 Fourier 级数，可利用 Parseval/Bessel：系数必须平方可和；若系数平方和发散（如 $\sum1/(\ln n)^2$），便不能是 $L^2$（从而不能是有界 Riemann 可积）函数的 Fourier 级数。[2026 厦门大学·第8题](/filter?id=2026-MA-XMU-08)（连续平方可积推出系数平方和收敛）、[2026 大连理工大学·第8题](/filter?id=2026-MA-DLUT-08)（高频余弦积分趋于零）、[2026 电子科技大学·第13题](/filter?id=2026-MA-UESTC-13)（系数平方和有限与 $\sum1/(\ln n)^2$ 发散矛盾）、[2026 华中科技大学·第4题](/filter?id=2026-MA-HUST-04)（用函数平方积分表示系数平方和）与 [2026 东北师范大学·第4题](/filter?id=2026-AG-NENU-04)（标准正交基下内积等于坐标乘积和）属于此模板。

**原型三：Riemann-Lebesgue 引理求振荡积分极限与一般周期归一化**

求 $\lim_{n\to\infty}\int_a^b f(x)\sin nx\,dx$、$\lim_{n\to\infty}\int_a^b f(x)\cos nx\,dx$ 时，若 $f$ 在 $[a,b]$ 上可积，由 Riemann-Lebesgue 引理直接得极限为 $0$；若被积式含 $f(x)\sin^2 nx$ 或 $f(x)|\sin nx|$，先拆成 $\frac12 f(x)(1-\cos2nx)$ 或利用 $|\sin nx|$ 的周期平均，把振荡部分用 Riemann-Lebesgue 消去，剩余主项为 $\frac12\int f$ 或 $\frac2\pi\int f$。处理周期为 $2l$ 或复指数形式时，先按 $2l$ 的系数定义归一化，或统一化为 $c_n$ 的 $\ell^2$ 范数，再代入 Parseval；检查常数项、$1/\pi$ 与 $1/l$ 的因子是否匹配。[2026 大连理工大学·第8题](/filter?id=2026-MA-DLUT-08) 与 [2026 厦门大学·第8题](/filter?id=2026-MA-XMU-08) 可用于练习高频积分与系数平方和两类计算。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **11** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 东北师范大学 | 4 | 在标准正交基下，内积等于两向量对应坐标乘积之和 | [查看解析](/filter?id=2026-AG-NENU-04) |
| 2026 | 东华大学 | 一-3 | 利用 \sum_{n=1}^{\infty}1/n^2=\pi^2/6 得到积分值 | [查看解析](/filter?id=2026-MA-DHU-03) |
| 2026 | 中国矿业大学 | 二-8 | 利用傅里叶级数的 Parseval 等式把函数的平方积分与傅里叶系数平方和联系起来。 | [查看解析](/filter?id=2026-MA-CUMT-08) |
| 2026 | 中山大学 | 一-12 | 用于给出 $\sum_{k=0}^{\infty}1/(2k+1)^2=\pi^2/8$ 的经典求和依据 | [查看解析](/filter?id=2026-MA-SYSU-12) |
| 2026 | 华中科技大学 | 4 | 用函数平方的积分表示傅里叶系数平方和。 | [查看解析](/filter?id=2026-MA-HUST-04) |
| 2026 | 厦门大学 | 8 | 由 f 连续平方可积推出 Fourier 系数的平方和收敛 | [查看解析](/filter?id=2026-MA-XMU-08) |
| 2026 | 大连理工大学 | 一-8 | 高频余弦积分趋于零是求极限的核心依据 | [查看解析](/filter?id=2026-MA-DLUT-08) |
| 2026 | 天津大学 | 3 | 由傅里叶系数的平方和求奇数倒数平方和。 | [查看解析](/filter?id=2026-MA-TIJU-03) |
| 2026 | 浙江工业大学 | 7 | 利用傅里叶系数平方和求 ∑1/n^4 | [查看解析](/filter?id=2026-MA-ZJUT-07) |
| 2026 | 湘潭大学 | 8 | 配合傅里叶级数得到奇数倒数平方和 $\pi^2/8$ | [查看解析](/filter?id=2026-MA-XTU-08) |
| 2026 | 电子科技大学 | 三-13 | 若该级数是某 Riemann 可积函数的 Fourier 级数，则系数平方和应有限，与 ∑1/(ln n)^2 发散矛盾 | [查看解析](/filter?id=2026-MA-UESTC-13) |

<!-- AUTO-QUESTIONS-END -->
