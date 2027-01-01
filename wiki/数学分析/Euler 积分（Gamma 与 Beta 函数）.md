# Euler 积分（Gamma 与 Beta 函数）

> 所属科目：数学分析 · 章节：含参变量积分 · 状态：`AI 初稿（Wiki 2.0）`
> 常见别名：Gamma 函数与 Beta 函数 / Beta 函数与 Gamma 函数 / 余元公式

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

- 所属章节：含参变量积分
- 先修知识：含参变量反常积分及其一致收敛、Gamma/Beta 型反常积分的敛散性、分部积分、二重积分变量代换（极坐标）。
- 本条目解决的问题：掌握 Gamma 函数与 Beta 函数的定义、收敛域、递推关系、相互转化公式及余元公式，并会用它们计算反常积分、三角积分与含参积分。

- **定位**：Gamma 函数与 Beta 函数是含参变量积分的两个标准模型，也是把阶乘、反常积分、三角幂积分与概率分布统一起来的工具。
- **常见考法**：
  - 把给定积分化为 Beta 或 Gamma 积分后求值（[2026 复旦大学·第2题](/filter?id=2026-AD-FDU-02)：化为 Beta 积分并利用 $\Gamma(\frac14)\Gamma(\frac34)=\sqrt2\pi$ 计算）；
  - 利用 $\Gamma$ 函数计算 Gaussian 积分与 $\int_0^{+\infty}x^{s-1}e^{-ax}\,\mathrm{d}x$；
  - 利用余元公式求 $\Gamma$ 函数在对称点的值。

## 核心定义与适用条件

### Gamma 函数

对 $s>0$ 定义

$$
\Gamma(s)=\int_0^{+\infty}x^{s-1}e^{-x}\,\mathrm{d}x .
$$

收敛性：在 $x=0$ 附近，$x^{s-1}e^{-x}\sim x^{s-1}$，由 $\int_0^1 x^{p}\,\mathrm{d}x$ 收敛条件知需 $s>0$；在 $x\to+\infty$ 时 $e^{-x}$ 衰减快于任意幂，对一切 $s$ 收敛。故上述积分的收敛域恰为 $s>0$。进一步，对任意 $0<\delta<M$，在 $s\in[\delta,M]$ 上可用 $x^{\delta-1}$（$0<x\le1$）与 $x^{M-1}e^{-x/2}$（$x\ge1$）分段控制，因此积分在 $(0,+\infty)$ 上内闭一致收敛，从而 $\Gamma$ 在 $(0,+\infty)$ 上连续，且可逐次在积分号下求导：

$$
\begin{aligned}
& \Gamma^{(n)}(s)=\int_0^{+\infty}x^{s-1}(\ln x)^n e^{-x}\,\mathrm{d}x, \\
& s>0,\ n=0,1,2,\dots
\end{aligned}
$$

### 递推关系

对 $s>0$ 分部积分，

$$
\Gamma(s+1)=\int_0^{+\infty}x^{s}e^{-x}\,\mathrm{d}x
=\Big[-x^s e^{-x}\Big]_0^{+\infty}+s\int_0^{+\infty}x^{s-1}e^{-x}\,\mathrm{d}x
=s\Gamma(s).
$$

又 $\Gamma(1)=\int_0^{+\infty}e^{-x}\,\mathrm{d}x=1$，故对正整数 $n$ 有 $\Gamma(n+1)=n!$；$\Gamma(\frac12)=\int_0^{+\infty}x^{-1/2}e^{-x}\,\mathrm{d}x$（令 $x=t^2$）$=2\int_0^{+\infty}e^{-t^2}\,\mathrm{d}t=\sqrt\pi$。递推式 $\Gamma(s+1)=s\Gamma(s)$ 由解析延拓可延拓到 $s\neq0,-1,-2,\dots$，并在非正整数处有简单极点；在初等范围内主要讨论 $s>0$。

### Beta 函数

对 $p>0$、$q>0$ 定义

$$
B(p,q)=\int_0^1 x^{p-1}(1-x)^{q-1}\,\mathrm{d}x .
$$

收敛性：在 $x\to0^+$ 需 $p>0$，在 $x\to1^-$ 需 $q>0$；故收敛域为 $p>0,q>0$。在 $x=1-t$ 下积分不变，因此

$$
B(p,q)=B(q,p).
$$

常用等价形式（换元可得）：

$$
B(p,q)=\int_0^{+\infty}\frac{u^{p-1}}{(1+u)^{p+q}}\,\mathrm{d}u
=2\int_0^{\pi/2}\sin^{2p-1}\theta\cos^{2q-1}\theta\,\mathrm{d}\theta
\qquad(p,q>0).
$$

其中第二个等号由 $x=\frac{u}{1+u}$ 得到，第三个等号由 $x=\sin^2\theta$ 得到。

### Gamma 与 Beta 的关系

对 $p>0$、$q>0$，

$$
B(p,q)=\frac{\Gamma(p)\Gamma(q)}{\Gamma(p+q)} .
$$

证明思路：由非负性可用二重积分与变量代换（Tonelli 型）：

$$
\Gamma(p)\Gamma(q)=\int_0^{+\infty}\!\!\int_0^{+\infty}x^{p-1}y^{q-1}e^{-(x+y)}\,\mathrm{d}x\,\mathrm{d}y .
$$

令 $x=uv$、$y=u(1-v)$（$u>0$，$0<v<1$），雅可比行列式的绝对值为 $u$，于是

$$
\Gamma(p)\Gamma(q)=\int_0^{+\infty}u^{p+q-1}e^{-u}\,\mathrm{d}u\int_0^1 v^{p-1}(1-v)^{q-1}\,\mathrm{d}v
=\Gamma(p+q)B(p,q).
$$

### 余元公式

对 $0<s<1$，

$$
\Gamma(s)\Gamma(1-s)=\frac{\pi}{\sin(\pi s)} .
$$

特别地，$s=\frac12$ 给出 $\Gamma(\frac12)^2=\pi$（与 $\Gamma(\frac12)=\sqrt\pi$ 一致）；$s=\frac14$ 给出 $\Gamma(\frac14)\Gamma(\frac34)=\frac{\pi}{\sin(\pi/4)}=\sqrt2\,\pi$。余元公式的证明通常借助 $\frac{1}{\Gamma(s)}$ 的无穷乘积或复分析中的留数，考研中多作为已知结论使用。

### 倍元公式

Legendre 倍元公式：对 $s>0$，

$$
\Gamma(s)\Gamma\Bigl(s+\frac12\Bigr)=2^{1-2s}\sqrt{\pi}\,\Gamma(2s).
$$

取 $s=\frac12$ 得 $\Gamma(\frac12)\Gamma(1)=\sqrt\pi$；取 $s=\frac14$ 得 $\Gamma(\frac14)\Gamma(\frac34)=2^{1/2}\sqrt\pi\,\Gamma(\frac12)=\sqrt2\pi$，与余元公式一致。

### 常用积分化归

对 $a>0,b>0$，

$$
\int_0^{+\infty}x^{a-1}e^{-bx}\,\mathrm{d}x=\frac{\Gamma(a)}{b^{a}},\qquad
\int_0^{+\infty}e^{-bx^2}\,\mathrm{d}x=\frac{\sqrt\pi}{2\sqrt b},\qquad
\int_0^{+\infty}x^{a-1}e^{-bx^m}\,\mathrm{d}x=\frac{1}{m}b^{-a/m}\Gamma\Bigl(\frac{a}{m}\Bigr)\quad(a,m,b>0).
$$

第一式由 $t=bx$ 换元；第二式令 $t=bx^2$ 可化为 $\Gamma(\frac12)$；第三式令 $t=bx^m$ 即得。Beta 型常用：

$$
\int_0^1 x^{p-1}(1-x)^{q-1}\,\mathrm{d}x=B(p,q),\qquad
\int_0^{\pi/2}\sin^m\theta\cos^n\theta\,\mathrm{d}\theta
=\frac{1}{2}B\Bigl(\frac{m+1}{2},\frac{n+1}{2}\Bigr)\quad(m,n>-1).
$$

## 二级结论与常用推论

1. **特殊值与阶乘关系**：

$$
\Gamma(1)=1,\quad \Gamma(2)=1,\quad \Gamma(n+1)=n!,\quad
\Gamma\Bigl(\frac12\Bigr)=\sqrt\pi,\quad
\Gamma\Bigl(\frac32\Bigr)=\frac{\sqrt\pi}{2},\quad
\Gamma\Bigl(\frac52\Bigr)=\frac{3\sqrt\pi}{4}.
$$

$\Gamma(s)>0$ 对一切 $s>0$ 成立（被积函数恒正）。

2. **递推与 Beta 递推**：$\Gamma(s+1)=s\Gamma(s)$；$B(p+1,q)=\frac{p}{p+q}B(p,q)$，$B(p,q+1)=\frac{q}{p+q}B(p,q)$；当 $p,q$ 为正整数时 $B(p,q)=\frac{(p-1)!(q-1)!}{(p+q-1)!}$。这些公式可把含参数积分逐步降到特殊值。
3. **对称性与余元公式推论**：$B(p,q)=B(q,p)$；$B(\frac12,\frac12)=\pi$；$B(\frac14,\frac34)=\Gamma(\frac14)\Gamma(\frac34)=\sqrt2\pi$（因为 $\Gamma(1)=1$）。余元公式还可写成

$$
\Gamma\Bigl(\frac12+s\Bigr)\Gamma\Bigl(\frac12-s\Bigr)=\frac{\pi}{\cos(\pi s)}\quad(|s|<\tfrac12).
$$

4. **三角函数幂积分（Wallis 型）**：

$$
\int_0^{\pi/2}\sin^m\theta\cos^n\theta\,\mathrm{d}\theta
=\frac{\Gamma\bigl(\frac{m+1}{2}\bigr)\Gamma\bigl(\frac{n+1}{2}\bigr)}
{2\Gamma\bigl(\frac{m+n+2}{2}\bigr)}\qquad(m,n>-1).
$$

特别地 $\int_0^{\pi/2}\sin^m\theta\,\mathrm{d}\theta=\int_0^{\pi/2}\cos^m\theta\,\mathrm{d}\theta=\frac{\sqrt\pi\,\Gamma(\frac{m+1}{2})}{2\Gamma(\frac{m+2}{2})}$；对非负整数 $m$，这与 Wallis 公式一致（如 $m=2m'$ 为偶数时得 $\frac{(2m'-1)!!}{(2m')!!}\cdot\frac{\pi}{2}$）。

5. **Gaussian 型积分**：

$$
\int_0^{+\infty}e^{-x^2}\,\mathrm{d}x=\frac{\sqrt\pi}{2},\qquad
\int_{-\infty}^{+\infty}e^{-x^2}\,\mathrm{d}x=\sqrt\pi,\qquad
\int_0^{+\infty}x^{2n}e^{-x^2}\,\mathrm{d}x=\frac{(2n-1)!!}{2^{n+1}}\sqrt\pi .
$$

最后一式由 $\int_0^\infty x^{2n}e^{-x^2}dx=\frac12\Gamma(n+\frac12)$ 得到。更一般地 $\int_{-\infty}^{+\infty}e^{-ax^2+bx}\,\mathrm{d}x=\sqrt{\frac{\pi}{a}}\,e^{b^2/(4a)}$（$a>0$，配方后用 $\int e^{-x^2}$）。

6. **含指数衰减的 Fourier/Laplace 型积分**：

$$
\int_0^{+\infty}x^{s-1}e^{-ax}\cos(bx)\,\mathrm{d}x
=\frac{\Gamma(s)}{(a^2+b^2)^{s/2}}\cos\Bigl(s\arctan\frac{b}{a}\Bigr)\quad(a>0,\ s>0),
$$

虚部对应 $\sin$；可由 $\int_0^\infty x^{s-1}e^{-(a-ib)x}dx=\Gamma(s)(a-ib)^{-s}$ 取实虚部并选取 $a-ib$ 的辐角得到。特例 $s=1$：$\int_0^\infty e^{-ax}\cos bx\,dx=\frac{a}{a^2+b^2}$，$\int_0^\infty e^{-ax}\sin bx\,dx=\frac{b}{a^2+b^2}$。

7. **对数积分与 Gamma 导数**：

$$
\psi(s)=\frac{\Gamma'(s)}{\Gamma(s)}
=\frac{1}{\Gamma(s)}\int_0^{+\infty}x^{s-1}(\ln x)e^{-x}\,\mathrm{d}x,\qquad
\psi(1)=-\gamma,\quad \Gamma'(1)=-\gamma,
$$

其中 $\gamma$ 为 Euler 常数；$\Gamma''(1)=\gamma^2+\frac{\pi^2}{6}$。这些结论用于估计与计算含 $\ln x$ 的积分（如 $\int_0^{\infty}e^{-x}\ln x\,\mathrm{d}x=-\gamma$）。

8. **Beta 函数的其他形式**：

$$
\int_0^{\pi/2}\sin^{2p-1}\theta\cos^{2q-1}\theta\,\mathrm{d}\theta=\frac12 B(p,q);
\qquad
\int_0^{+\infty}\frac{x^{p-1}}{(1+x)^{p+q}}\,\mathrm{d}x=B(p,q);
$$

以及 $\int_0^1 \frac{x^{p-1}(1-x)^{q-1}}{(x+a)^{p+q}}\,\mathrm{d}x$ 等可通过线性分式换元化为 Beta 函数。遇到根式 $\sqrt{x(1-x)}$、$\sqrt{a^2-x^2}$ 时，先试三角换元化为 $\sin^m\theta\cos^n\theta$ 型。

9. **一致收敛与解析性**：$\Gamma(s)$ 与 $B(p,q)$ 在各自定义域内有内闭一致收敛的含参积分表示，故可逐次求导、可交换积分与求导次序；证明 $\Gamma$ 的光滑性正是《含参变量广义积分一致收敛》中 Weierstrass 判别法的典型应用。
10. **应用场景提示**：求 $\int_0^\infty x^{s-1}e^{-ax}dx$ 型用 Gamma；求 $\int_0^1$ 或 $\int_0^{\pi/2}$ 的幂乘积积分用 Beta；遇到 $\Gamma(\frac14),\Gamma(\frac34),\Gamma(\frac13),\Gamma(\frac23)$ 的乘积优先检查余元公式/倍元公式；遇到 $\int_0^\infty e^{-x^2}dx$ 及其多项式倍先化为 $\Gamma(\frac12)$ 或 $\Gamma(n+\frac12)$。

## 适用边界与反例

### 反例 1：收敛域非负不可用

Gamma 积分的收敛域是 $s>0$，不能在 $s\le0$ 处直接写定义积分。$s=0$ 时被积函数为 $x^{-1}e^{-x}$，$\int_0^1 x^{-1}\,\mathrm{d}x$ 发散；$s<0$ 时 $x^{s-1}$ 在 $0$ 附近更严重发散。故 $\Gamma(0)$、$\Gamma(-1)$ 不由上述反常积分定义，而是 $\Gamma$ 在非正整数处的极点；不能把 $\Gamma(s+1)=s\Gamma(s)$ 当作在 $s=0$ 处的等式（否则会得到 $\Gamma(1)=0\cdot\Gamma(0)$ 之类的无意义式）。
### 反例 2：Beta 双条件缺一不可

Beta 积分需要 $p>0$ 且 $q>0$ 两个条件，缺一不可。如 $B(-1/2,1)$ 的积分 $\int_0^1 x^{-3/2}(1-x)^{0}\,dx$ 在 $0$ 附近发散；$B(1,-1/2)$ 在 $1$ 附近发散。即使 $p+q>0$ 也不够，必须分别保证两端收敛。
### 反例 3：系数 1/2 勿混淆

把 $\Gamma(\frac12)$ 与 $\int_0^\infty e^{-x^2}dx$ 混淆：$\Gamma(\frac12)=\sqrt\pi$，而 $\int_0^{+\infty}e^{-x^2}\,\mathrm{d}x=\frac{\sqrt\pi}{2}=\frac12\Gamma(\frac12)$；漏掉因子 $\frac12$（把积分区间当成整个 $\mathbb{R}$）是常见错误。$\int_{-\infty}^{+\infty}e^{-x^2}dx=\sqrt\pi$ 才是全实轴上的值。
### 反例 4：关系式方向勿颠倒

Beta 与 Gamma 关系式方向颠倒的检验：正确为 $B(p,q)=\frac{\Gamma(p)\Gamma(q)}{\Gamma(p+q)}$；若写成 $\frac{\Gamma(p+q)}{\Gamma(p)\Gamma(q)}$，可取 $p=q=1$ 检验：$B(1,1)=1$，而 $\frac{\Gamma(2)}{\Gamma(1)\Gamma(1)}=1$ 碰巧也成立，但取 $p=q=\frac12$：$B(\frac12,\frac12)=\pi$，正确公式给出 $\frac{\pi}{\Gamma(1)}=\pi$，错误公式给出 $\frac{1}{\pi}$，立即可辨。
### 反例 5：换元漏雅可比

Beta 积分换元时漏掉积分限或雅可比：例如将 $\int_0^1 x^{p-1}(1-x)^{q-1}dx$ 化为 $\int_0^\infty\frac{u^{p-1}}{(1+u)^{p+q}}du$ 时用 $x=\frac{u}{1+u}$，$dx=\frac{du}{(1+u)^2}$ 且 $1-x=\frac{1}{1+u}$，代入得 $u^{p-1}(1+u)^{-(p+q)}$，不要漏掉 $(1+u)^{-2}$ 与 $1-x$ 的因子。三角换元 $x=\sin^2\theta$ 时 $dx=2\sin\theta\cos\theta\,d\theta$，故 $B(p,q)=2\int_0^{\pi/2}\sin^{2p-1}\theta\cos^{2q-1}\theta\,d\theta$，系数 $2$ 不可丢。
### 反例 6：余元公式限非整数

余元公式的适用范围是 $0<s<1$（或 $s$ 非整数时的解析延拓），不能随意代入整数。$s=1$ 时右端 $\pi/\sin\pi$ 无意义（$\Gamma(0)$ 为极点），说明公式在整数处失效；不能写 $\Gamma(1)\Gamma(0)=\pi/0$ 之类的式子。$s=\frac12$ 处 $\Gamma(\frac12)^2=\pi$ 是合法特例。
### 反例 7：倍元公式系数

倍元公式系数写错的检验：正确为 $\Gamma(s)\Gamma(s+\frac12)=2^{1-2s}\sqrt\pi\,\Gamma(2s)$；检验 $s=\frac12$：左端 $\Gamma(\frac12)\Gamma(1)=\sqrt\pi$，右端 $2^{0}\sqrt\pi\,\Gamma(1)=\sqrt\pi$，一致；若写成 $2^{2s-1}$ 则 $s=\frac12$ 仍一致，但 $s=1$ 时：左端 $\Gamma(1)\Gamma(\frac32)=\frac{\sqrt\pi}{2}$，右端正确 $2^{-1}\sqrt\pi\Gamma(2)=\frac{\sqrt\pi}{2}$，错误 $2^{1}\sqrt\pi\Gamma(2)=\sqrt\pi\neq\frac{\sqrt\pi}{2}$，可据此检验。
### 反例 8：漏掉 b^(−a)

$\int_0^\infty x^{a-1}e^{-bx}dx=\Gamma(a)/b^a$ 漏掉 $b^{-a}$：$b>0$ 时令 $t=bx$ 得 $dx=dt/b$，$x^{a-1}=(t/b)^{a-1}$，乘积多出 $b^{-a}$；可用 $a=1$ 检验：$\int_0^\infty e^{-bx}dx=1/b$，若漏掉 $b$ 会得到 $1$。另外该式要求 $a>0,b>0$，$b\le0$ 时积分发散。
### 反例 9：非仅依赖 p+q

Beta 函数关于 $p,q$ 对称，但不是只依赖 $p+q$：$B(p,q)=B(q,p)$，但 $B(p,q)$ 与 $p,q$ 的具体分配有关；例如 $B(\frac14,\frac34)=\sqrt2\pi$，而 $B(\frac12,\frac12)=\pi$，两者 $p+q$ 都为 $1$ 但值不同，说明不能把 $B(p,q)$ 写成 $p+q$ 的函数。
### 反例 10：指数对应勿写错

形式替换 $\sin^m\theta\cos^n\theta$ 的指数对应写错：公式中是 $p=\frac{m+1}{2}$、$q=\frac{n+1}{2}$，前面还有 $\frac12$；例如 $\int_0^{\pi/2}\cos^2\theta\,d\theta$ 对应 $m=0,n=2$，得 $\frac12B(\frac12,\frac32)=\frac12\cdot\frac{\sqrt\pi\cdot\frac{\sqrt\pi}{2}}{\Gamma(2)}=\frac{\pi}{4}$，与直接积分 $\frac{\pi}{4}$ 相符。若忘掉 $\frac12$ 会得到 $\frac{\pi}{2}$。

## 高频例题与套路

### 原型一：三角幂积分化 Beta

计算

$$
I=\int_0^{\pi/2}\sin^3\theta\cos^2\theta\,\mathrm{d}\theta .
$$

取 $m=3,n=2$，即 $p=\frac{m+1}{2}=2$、$q=\frac{n+1}{2}=\frac32$，由公式

$$
I=\frac12 B\Bigl(2,\frac32\Bigr)
=\frac12\cdot\frac{\Gamma(2)\Gamma(\frac32)}{\Gamma(\frac72)} .
$$

$\Gamma(2)=1$，$\Gamma(\frac32)=\frac{\sqrt\pi}{2}$，$\Gamma(\frac72)=\frac52\cdot\frac32\cdot\frac12\sqrt\pi=\frac{15\sqrt\pi}{8}$，故

$$
I=\frac12\cdot\frac{\sqrt\pi/2}{15\sqrt\pi/8}=\frac12\cdot\frac{4}{15}=\frac{2}{15}.
$$

也可直接用 $u=\cos\theta$ 验证：$\int_0^1(1-u^2)u^2\,du=\frac13-\frac15=\frac2{15}$。决策信号：被积式为 $\sin^m\theta\cos^n\theta$（$m,n>-1$）时直接套 Beta 公式；若 $m,n$ 为非负整数也可用凑微分验证，但含 $\sqrt{\sin\theta}$ 等非整数幂时只能用 Beta/Gamma。

### 原型二：余元公式求值

化为 Beta 积分并用余元公式求值（[2026 复旦大学·第2题](/filter?id=2026-AD-FDU-02) 型）。计算

$$
J=\int_0^1 x^{-3/4}(1-x)^{-1/4}\,\mathrm{d}x .
$$

这是 $B(\frac14,\frac34)$，由 Gamma–Beta 关系

$$
J=\frac{\Gamma(\frac14)\Gamma(\frac34)}{\Gamma(1)}
=\Gamma\Bigl(\frac14\Bigr)\Gamma\Bigl(\frac34\Bigr).
$$

由余元公式（$s=\frac14$）

$$
\Gamma\Bigl(\frac14\Bigr)\Gamma\Bigl(\frac34\Bigr)
=\frac{\pi}{\sin(\pi/4)}=\sqrt2\,\pi,
$$

故 $J=\sqrt2\,\pi$。决策信号：积分限为 $[0,1]$ 且被积式为 $x^{a-1}(1-x)^{b-1}$ 型（含根式可先换元或直接读出 $a,b$）→ 写 $B(a,b)=\frac{\Gamma(a)\Gamma(b)}{\Gamma(a+b)}$；出现 $\Gamma(\frac14)\Gamma(\frac34)$、$\Gamma(\frac13)\Gamma(\frac23)$ 等互补参数乘积 → 用余元公式 $\Gamma(s)\Gamma(1-s)=\pi/\sin(\pi s)$；出现倍角关系 $\Gamma(s)\Gamma(s+\frac12)$ 或 $\Gamma(2s)$ → 用 Legendre 倍元公式。同类真题思路见 [2026 复旦大学·第2题](/filter?id=2026-AD-FDU-02)。

### 通用步骤

看积分区间与幂次结构 → 若为 $\int_0^{+\infty}x^{s-1}e^{-x}dx$ 直接读作 $\Gamma(s)$；若为 $\int_0^1 x^{p-1}(1-x)^{q-1}dx$ 或可通过换元（$x=\frac{u}{1+u}$、$x=\sin^2\theta$、$x=t^2$ 等）化成该型的积分，整理为 $B(p,q)$ → 用 $B(p,q)=\frac{\Gamma(p)\Gamma(q)}{\Gamma(p+q)}$ 转成 Gamma，并用 $\Gamma(s+1)=s\Gamma(s)$ 降到已知值（$1,\frac12$ 等），互补参数用余元公式 → 若被积函数含 $e^{-ax^2}$ 或 $e^{-bx}$ 的幂，先换元凑成 Gamma 型并核对 $b^{-a}$、$\frac12$ 等系数 → 最后用特殊值（如 $a=b=1$ 或 $\Gamma(\frac12)=\sqrt\pi$）做量纲与数值合理性校验。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 复旦大学 | 2 | 将积分化为 Beta 积分并利用 Gamma 函数求值；用 Gamma(1/4)Gamma(3/4)=sqrt(2)pi 计算最终值 | [查看解析](/filter?id=2026-AD-FDU-02) |

<!-- AUTO-QUESTIONS-END -->
