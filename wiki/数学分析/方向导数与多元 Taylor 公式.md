# 方向导数与多元 Taylor 公式

> 所属科目：数学分析 · 章节：多元函数微分学 · 状态：`AI 初稿（Wiki 2.0）`
> 常见别名：方向导数与梯度 / 多元 Taylor 展开 / 多元函数的梯度与法向量 / 方向导数 / 方向导数与可微性 / 多元函数微分学与方向导数

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

- 所属章节：多元函数微分学
- 先修知识：偏导数与全微分、多元函数连续性、一元 Taylor 公式、向量内积与二次型。
- 本条目解决的问题：计算沿给定方向的变化率（方向导数）并理解梯度的几何意义；把一元 Taylor 公式推广到多元函数，为极值判定与近似估计提供统一工具。

本条目承接《偏导数与全微分》，把“沿坐标轴的变化率”扩展为“沿任意方向的变化率”，并给出梯度与等值面法向量的关系；多元 Taylor 公式则是《多元函数无约束极值》中二阶判别法的直接依据。代表性考法见 [2026 上海大学·第10题](/filter?id=2026-MA-SHU-10)（按定义求方向导数）、[2026 南京航空航天大学·第9题](/filter?id=2026-MA-NUAA-09)（任意方向余弦的单侧变化率）、[2026 南方科技大学·第2题](/filter?id=2026-MA-SUSTECH-02)（方向导数与可微性余项）、[2026 中山大学·第6题](/filter?id=2026-MA-SYSU-06)（梯度与单位方向内积）、[2026 中国地质大学（武汉）·第2题](/filter?id=2026-GA-CUG-02)（等值线梯度为法向量）、[2026 西安电子科技大学·第9题](/filter?id=2026-MA-XDU-09)（沿过原点射线方向导数为零与 $xf_x+yf_y=0$）。

## 核心定义与适用条件

设 $f(x,y)$ 在点 $P_0=(x_0,y_0)$ 的某邻域内有定义，$\mathbf{e}=(\cos\alpha,\cos\beta)$ 为单位向量。若单侧极限

$$
D_{\mathbf{e}}f(P_0)=\lim_{t\to 0^+}\frac{f(P_0+t\mathbf{e})-f(P_0)}{t}
$$

存在，则称它为 $f$ 在 $P_0$ 沿方向 $\mathbf{e}$ 的**方向导数**。这里取 $t\to 0^+$，所以 $D_{\mathbf{e}}f$ 与 $D_{-\mathbf{e}}f$ 不一定互为相反数（见反例）。三维情形中 $\mathbf{e}=(\cos\alpha,\cos\beta,\cos\gamma)$，公式相同。若讨论非单位向量 $\mathbf{v}$ 沿射线 $P_0+t\mathbf{v}$ 的变化率，记

$$
D_{\mathbf{v}}^{\mathrm{ray}}f(P_0)=\lim_{t\to 0^+}\frac{f(P_0+t\mathbf{v})-f(P_0)}{t},
$$

在 $f$ 可微时有 $D_{\mathbf{v}}^{\mathrm{ray}}f=\nabla f(P_0)\cdot\mathbf{v}=|\mathbf{v}|\,D_{\mathbf{v}/|\mathbf{v}|}f$；多数教材只对单位向量定义方向导数，解题时应先看题目约定的是哪一种。

### 可微与方向导数

若 $f$ 在 $P_0$ 可微，则 $f$ 在 $P_0$ 沿任意单位方向 $\mathbf{e}$ 的方向导数都存在，且

$$
D_{\mathbf{e}}f(P_0)=\nabla f(P_0)\cdot\mathbf{e}
=f_x(P_0)\cos\alpha+f_y(P_0)\cos\beta
=\frac{\partial f}{\partial x}\cos\alpha+\frac{\partial f}{\partial y}\cos\beta .
$$

这是一个**充分条件**：可微推出方向导数存在且等于梯度与方向的内积；反之，仅方向导数存在（甚至所有方向都存在）不能推出可微，也不能推出连续。若只知某点沿坐标轴方向的方向导数存在，那只是偏导数存在。

### 梯度

称 $\nabla f(P_0)=(f_x(P_0),f_y(P_0))$（三维再加 $f_z$）为 $f$ 在 $P_0$ 的梯度。在 $f$ 可微且 $\nabla f(P_0)\neq\mathbf{0}$ 时：
- 沿 $\mathbf{e}=\frac{\nabla f(P_0)}{|\nabla f(P_0)|}$ 方向方向导数最大，最大值 $|\nabla f(P_0)|$，即梯度方向是函数增长最快的方向；
- 沿 $\mathbf{e}=-\frac{\nabla f(P_0)}{|\nabla f(P_0)|}$ 方向减小最快，方向导数为 $-|\nabla f(P_0)|$；
- 与梯度垂直的方向方向导数为零；
- $D_{\mathbf{e}}f(P_0)=|\nabla f(P_0)|\cos\theta$，其中 $\theta$ 是 $\mathbf{e}$ 与 $\nabla f(P_0)$ 的夹角。

### 梯度与等值面

若曲面 $F(x,y,z)=C$ 在点 $P_0$ 满足 $F$ 可微且 $\nabla F(P_0)\neq\mathbf{0}$，则 $\nabla F(P_0)$ 是该曲面在 $P_0$ 的法向量，切平面为

$$
\nabla F(P_0)\cdot\bigl((x,y,z)-P_0\bigr)=0.
$$

平面曲线 $F(x,y)=C$ 在 $P_0$ 的法向量为 $(F_x,F_y)$，切线方向可取 $(F_y,-F_x)$，切线方程为 $F_x(P_0)(x-x_0)+F_y(P_0)(y-y_0)=0$。若 $F$ 是某二元函数的图形 $z=f(x,y)$，则曲面的法向量可取 $(f_x,f_y,-1)$ 或 $(-f_x,-f_y,1)$；这已在《偏导数与全微分》中出现，此处从梯度角度统一理解。

### 多元 Taylor 公式

设 $P_0=(x_0,y_0)$，$f$ 在包含连接 $P_0$ 与 $P_0+\mathbf{h}$（$\mathbf{h}=(h,k)$）的线段的一个开集内具有直到 $m+1$ 阶的连续偏导数（$C^{m+1}$）。令算子 $\mathbf{h}\cdot\nabla=h\partial_x+k\partial_y$，则存在 $\theta\in(0,1)$，使

$$
f(P_0+\mathbf{h})=\sum_{r=0}^{m}\frac{1}{r!}(\mathbf{h}\cdot\nabla)^r f(P_0)
+\frac{1}{(m+1)!}(\mathbf{h}\cdot\nabla)^{m+1}f(P_0+\theta\mathbf{h}).
$$

这是一阶、二阶及更高阶 Taylor 展开的 Lagrange 余项形式。常用的是 $m=1$ 与 $m=2$：

一阶展开（拉格朗日余项为二阶）：

$$
f(x_0+h,y_0+k)=f(x_0,y_0)+f_x(P_0)h+f_y(P_0)k
+\frac{1}{2}\Bigl[f_{xx}h^2+2f_{xy}hk+f_{yy}k^2\Bigr]_{P_0+\theta(h,k)},
$$

其中 $\theta\in(0,1)$ 可能依赖 $(h,k)$。

二阶展开（Peano 余项形式，要求 $f$ 在 $P_0$ 附近 $C^2$）：

$$
f(P_0+\mathbf{h})=f(P_0)+\nabla f(P_0)\cdot\mathbf{h}
+\frac{1}{2}\mathbf{h}^{\mathrm T}H_f(P_0)\mathbf{h}+o(|\mathbf{h}|^2),
$$

其中

$$
H_f(P_0)=\begin{pmatrix}f_{xx}&f_{xy}\\ f_{xy}&f_{yy}\end{pmatrix}_{P_0}
$$

为 Hessian 矩阵；在 $C^2$ 条件下 $f_{xy}=f_{yx}$，$H_f$ 对称。若 $\nabla f(P_0)=\mathbf{0}$，则

$$
f(P_0+\mathbf{h})-f(P_0)=\frac{1}{2}\mathbf{h}^{\mathrm T}H_f(P_0)\mathbf{h}+o(|\mathbf{h}|^2),
$$

其正负由二次型 $\mathbf{h}^{\mathrm T}H_f(P_0)\mathbf{h}$ 决定，这正是多元极值二阶判别法的来源。

### 极值的必要条件

若 $f$ 在开集内可微，$P_0$ 是 $f$ 的局部极大或极小点，则 $\nabla f(P_0)=\mathbf{0}$。注意这是可微函数在**内点**取得局部极值的必要条件，不是充分条件，也不适用于边界点或不可微点。

## 二级结论与常用推论

1. **可微时方向导数公式**：$D_{\mathbf{e}}f=\nabla f\cdot\mathbf{e}$；若用非单位向量 $\mathbf{v}$，则 $D_{\mathbf{v}/|\mathbf{v}|}f=\frac{\nabla f\cdot\mathbf{v}}{|\mathbf{v}|}$，而射线变化率 $D_{\mathbf{v}}^{\mathrm{ray}}f=\nabla f\cdot\mathbf{v}$。计算前先确认方向向量是否已经单位化。
2. **梯度的最值性质**：$f$ 在 $P_0$ 沿单位方向的导数取值为 $|\nabla f(P_0)|\cos\theta\in[-|\nabla f(P_0)|,|\nabla f(P_0)|]$；最大方向为 $\nabla f(P_0)$，最小方向为 $-\nabla f(P_0)$，零变化方向与梯度垂直。若 $\nabla f(P_0)=\mathbf{0}$，则所有方向的方向导数均为 $0$。
3. **梯度是等值线的法向量**：若 $f$ 可微且 $\nabla f(P_0)\neq\mathbf{0}$，则 $\nabla f(P_0)$ 垂直于过 $P_0$ 的等值线 $f(x,y)=f(P_0)$；沿等值线的切线方向方向导数为零。等价地，方程 $f(x,y)=c$ 在 $P_0$ 附近确定隐函数时，其切线斜率为 $-\frac{f_x(P_0)}{f_y(P_0)}$（$f_y(P_0)\neq0$）。
4. **齐次函数的射线方向导数**：若 $f$ 为 $k$ 次齐次可微函数，则沿射线方向 $\mathbf{v}=(x,y)$ 的射线变化率为 $D_{\mathbf{v}}^{\mathrm{ray}}f(x,y)=\nabla f(x,y)\cdot(x,y)=kf(x,y)$；特别地，$xf_x+yf_y=0$ 等价于函数沿过原点的每条射线方向变化率为零（即在每条射线上为常数，这是 $0$ 次齐次性在可微条件下的体现）。参见 [2026 西安电子科技大学·第9题](/filter?id=2026-MA-XDU-09)。
5. **沿线段化为一元 Taylor**：令 $\varphi(t)=f(P_0+t\mathbf{h})$，$t\in[0,1]$。若 $f$ 充分光滑，则 $\varphi^{(r)}(0)=(\mathbf{h}\cdot\nabla)^r f(P_0)$，多元 Taylor 公式就是一元 Taylor 公式在 $\varphi$ 上的展开；因此所有一元 Taylor 余项估计都可沿线段直接迁移。
6. **方向导数与偏导数的关系**：取 $\mathbf{e}=(1,0)$、$(0,1)$ 得 $D_{\mathbf{e}}f=f_x$、$f_y$（在偏导存在时）；坐标轴方向只是两个特殊方向。偏导存在不能控制其余方向，方向导数存在也不能控制偏导与连续性。
7. **可微的充分判别**：若 $f_x,f_y$ 在 $P_0$ 的某邻域内存在且在 $P_0$ 连续，则 $f$ 在 $P_0$ 可微，从而方向导数公式成立；此时可用公式 $D_{\mathbf{e}}f=\nabla f\cdot\mathbf{e}$ 计算任意方向导数。
8. **Taylor 余项的阶与条件**：$C^m$ 可写 Peano 余项 $o(|\mathbf{h}|^m)$；$C^{m+1}$ 可写 Lagrange 余项，其中的中间点 $P_0+\theta\mathbf{h}$ 依赖 $\mathbf{h}$，$\theta$ 一般不是常数，不能直接把 $\theta$ 取成 $\frac12$ 或 $1$。高阶可微性越弱，可用的余项形式越少。
9. **常用二阶展开与二次型判别**：在驻点处，若 $H_f$ 正定则 $f$ 取严格局部极小，负定则严格局部极大，不定则鞍点，半定则需看更高阶项（见《多元函数无约束极值》）。沿任意方向 $\mathbf{e}$ 的二阶变化率由 $\mathbf{e}^{\mathrm T}H_f(P_0)\mathbf{e}$ 给出。
10. **Peano 余项在极限中的应用**：若 $f$ 在 $P_0$ 附近 $C^2$ 且 $\nabla f(P_0)=\mathbf{0}$，则对任意固定单位方向 $\mathbf{e}$ 有

$$
\lim_{t\to 0}\frac{f(P_0+t\mathbf{e})-f(P_0)}{t^2}
=\frac12\mathbf{e}^{\mathrm T}H_f(P_0)\mathbf{e}.
$$

注意右端依赖方向 $\mathbf{e}$，因此当 $H_f(P_0)$ 不定时二重极限 $\lim_{\mathbf{h}\to\mathbf{0}}\frac{f(P_0+\mathbf{h})-f(P_0)}{|\mathbf{h}|^2}$ 不存在；利用沿固定方向的一元极限可快速求二重极限或判断极值。

## 适用边界与反例

### 反例 1：方向导数全存仍不连续

所有方向的方向导数都存在，但函数可以不连续：令

$$
f(x,y)=\begin{cases}\dfrac{xy^2}{x^2+y^4},&(x,y)\neq(0,0),\\ 0,&(x,y)=(0,0).\end{cases}
$$

对任意单位方向 $\mathbf{e}=(\cos\theta,\sin\theta)$，当 $\cos\theta\neq0$ 时

$$
\frac{f(t\cos\theta,t\sin\theta)}{t}=\frac{t^2\cos\theta\sin^2\theta}{t^2\cos^2\theta+t^4\sin^4\theta}
=\frac{\cos\theta\sin^2\theta}{\cos^2\theta+t^2\sin^4\theta}\to\frac{\sin^2\theta}{\cos\theta};
$$

沿 $\cos\theta=0$ 方向 $f\equiv0$，方向导数也为 $0$。故所有方向的方向导数都存在，但沿曲线 $x=y^2$ 有 $f(y^2,y)=\frac{1}{2}\to\frac12\neq f(0,0)$，函数在原点不连续，更不可微。
### 反例 2：与梯度一致仍不可微

所有方向的方向导数存在且都等于 $\nabla f\cdot\mathbf{e}$，仍不足以推出可微：令

$$
f(x,y)=\begin{cases}\dfrac{x^3y}{x^4+y^2},&(x,y)\neq(0,0),\\ 0,&(x,y)=(0,0).\end{cases}
$$

$f_x(0,0)=f_y(0,0)=0$，故 $\nabla f(0,0)=\mathbf{0}$；对任意方向 $\mathbf{e}=(c,s)$ 有 $D_{\mathbf{e}}f(0,0)=\lim_{t\to0^+}\frac{t c^3 s}{t^2c^4+s^2}$，若 $s\neq0$ 极限为 $0$，若 $s=0$ 也为 $0$，因此所有方向的方向导数均为 $0=\nabla f(0,0)\cdot\mathbf{e}$。但沿抛物线 $y=x^2$ 有 $f(x,x^2)=\frac{x}{2}$，于是当 $x\to0^+$ 时

$$
\frac{f(x,x^2)-f(0,0)}{\sqrt{x^2+x^4}}\to\frac{1}{2}\neq0,
$$

故 $f$ 在原点不可微。这说明“方向导数都存在且与梯度内积一致”仍不能替代可微性；可微性要求余项一致地 $o(|\mathbf{h}|)$。
### 反例 3：不可微勿套公式

不可微时方向导数不必等于梯度与方向的内积：令

$$
f(x,y)=\begin{cases}\dfrac{x^2y}{x^2+y^2},&(x,y)\neq(0,0),\\ 0,&(x,y)=(0,0).\end{cases}
$$

$f_x(0,0)=f_y(0,0)=0$，但沿 $\mathbf{e}=(\cos\theta,\sin\theta)$：

$$
\begin{aligned}
D_{\mathbf{e}}f(0,0) &= \lim_{t\to0^+}\frac{t^3\cos^2\theta\sin\theta}{t^2}/t \\
&= \cos^2\theta\sin\theta,
\end{aligned}
$$

例如 $\theta=\frac{\pi}{4}$ 时 $D_{\mathbf{e}}f(0,0)=\frac{\sqrt2}{4}\neq0=\nabla f(0,0)\cdot\mathbf{e}$。方向导数公式 $D_{\mathbf{e}}f=\nabla f\cdot\mathbf{e}$ 的前提是 $f$ 在该点可微，不是“偏导存在”或“方向导数存在”。
### 反例 4：单侧极限非对称

方向导数取单侧极限，$D_{-\mathbf{e}}f$ 未必等于 $-D_{\mathbf{e}}f$：取 $f(x,y)=\sqrt{x^2+y^2}$，在原点沿任意单位方向 $\mathbf{e}$ 有 $D_{\mathbf{e}}f(0,0)=\lim_{t\to0^+}\frac{t}{t}=1$，于是 $D_{-\mathbf{e}}f(0,0)=1\neq-1=-D_{\mathbf{e}}f(0,0)$。这与“方向导数存在且可微时是齐次线性函数”不同；计算分段函数在尖点处的方向导数必须直接回到定义。
### 反例 5：方向须单位化

取 $f(x,y)=x^2+y^2$，在 $(1,0)$ 处 $\nabla f=(2,0)$。沿单位方向 $\mathbf{e}=(\frac{1}{\sqrt2},\frac{1}{\sqrt2})$ 的方向导数是 $\nabla f\cdot\mathbf{e}=\sqrt2$；若误把向量 $(1,1)$ 直接代入内积得 $\nabla f\cdot(1,1)=2$，结果偏大 $\sqrt2$ 倍。沿非单位向量 $\mathbf{v}=(1,1)$ 的射线变化率才是 $\nabla f\cdot\mathbf{v}=2$，两者不可混淆。
### 反例 6：梯度为零非极值

梯度为零不保证极值，也不保证等值线光滑：$f(x,y)=x^2-y^2$ 在原点 $\nabla f=\mathbf{0}$，但沿 $x$ 轴 $f>0$、沿 $y$ 轴 $f<0$，原点是鞍点而非极值点。再如 $F(x,y)=x^2+y^2$ 的“等值线” $F=0$ 只是原点一个点，$\nabla F(0,0)=\mathbf{0}$，此处不存在光滑切线与法向量；梯度为法向量的结论需要 $\nabla F(P_0)\neq\mathbf{0}$。
### 反例 7：偏导存在非可微

Taylor 公式不能只凭“偏导存在”写出：仍取 $f(x,y)=\frac{x^2y}{x^2+y^2}$（原点补 $0$）。偏导 $f_x(0,0)=f_y(0,0)=0$ 存在，但

$$
\frac{f(h,h)}{\sqrt{h^2+h^2}}=\frac{h/2}{\sqrt2\,|h|}
$$

不趋于 $0$，所以不能写成 $f(h,k)=o(\rho)$，即不存在以 $\nabla f(0,0)=\mathbf{0}$ 为梯度的一阶 Taylor 展开。可微的定义本身就等价于存在一阶 Taylor 展开 $f(P_0+\mathbf{h})=f(P_0)+\nabla f(P_0)\cdot\mathbf{h}+o(|\mathbf{h}|)$。
### 反例 8：θ 依赖方向

Lagrange 余项中的 $\theta$ 依赖 $\mathbf{h}$ 且要求线段落在定义域内：若定义域在 $P_0$ 与 $P_0+\mathbf{h}$ 之间有空洞或不属于定义域，沿该线段的单变量 Taylor 定理就不能直接用；此时应改用 Peano 余项或换展开中心。另外把 $\theta$ 当作固定的 $\frac12$ 代入通常会得到错误的余项估计。
### 反例 9：余项须足够光滑

高阶余项 $o(|\mathbf{h}|^m)$ 需要相应阶的可微性：仅在某点存在直至 $m$ 阶的偏导数，既不能保证 $C^m$，也不能保证 Peano 余项成立；通常需 $f$ 在点附近 $C^m$（或至少 $m$ 阶 Peano 可微）。在 $C^2$ 条件下二阶 Taylor 的 $o(|\mathbf{h}|^2)$ 余项成立，但若只有二阶偏导存在而不可微，则不能使用。

## 高频例题与套路

### 原型一：按定义求方向导数

设 $f(x,y)=\frac{x^2y}{x^2+y^2}$（$(x,y)\neq(0,0)$），$f(0,0)=0$。求沿任意单位方向 $\mathbf{e}=(\cos\theta,\sin\theta)$ 的方向导数。因 $f$ 在原点不可微（梯度为零，不能套用 $\nabla f\cdot\mathbf{e}$），必须回到定义：

$$
D_{\mathbf{e}}f(0,0)=\lim_{t\to0^+}\frac{f(t\cos\theta,t\sin\theta)-0}{t}
=\cos^2\theta\sin\theta .
$$

若题目进一步问“$f$ 在原点是否可微”，则利用该结果与 $\nabla f(0,0)=\mathbf{0}$ 不相等（或直接验余项），即可判定不可微。决策信号：分段点、尖点、绝对值点求方向导数一律先用定义。真题对应 [2026 上海大学·第10题](/filter?id=2026-MA-SHU-10)、[2026 南京航空航天大学·第9题](/filter?id=2026-MA-NUAA-09)、[2026 南方科技大学·第2题](/filter?id=2026-MA-SUSTECH-02)。

### 原型二：梯度定最速方向

设 $f(x,y)=x^2+2y^2$，在 $P_0=(1,1)$ 处 $\nabla f=(2x,4y)\big|_{(1,1)}=(2,4)$。于是：
- 方向导数最大值 $|\nabla f|=\sqrt{2^2+4^2}=2\sqrt5$，在最速增长方向 $\frac{(2,4)}{2\sqrt5}=\frac{(1,2)}{\sqrt5}$ 取得；最速下降方向为 $-\frac{(1,2)}{\sqrt5}$，方向导数 $-2\sqrt5$；
- 沿单位方向 $\mathbf{e}=(\frac35,\frac45)$ 的方向导数为 $\nabla f\cdot\mathbf{e}=\frac{6+16}{5}=\frac{22}{5}$；
- 等值线 $x^2+2y^2=3$（过 $P_0$）在 $P_0$ 的法向量为 $(2,4)$（平行于 $(1,2)$），切线方程为 $2(x-1)+4(y-1)=0$，即 $x+2y=3$。

决策信号：已知可微函数求“最速增长方向/最大方向导数/等值线法向量/切线方程”，先算梯度，再按“单位化、内积、垂直”三步处理。真题对应 [2026 中山大学·第6题](/filter?id=2026-MA-SYSU-06)、[2026 中国地质大学（武汉）·第2题](/filter?id=2026-GA-CUG-02)、[2026 西安电子科技大学·第9题](/filter?id=2026-MA-XDU-09)。

### 原型三：二元 Taylor 展开

设 $f(x,y)=e^{x+y}$，在 $(0,0)$ 处展开到二阶。因为 $f$ 的各阶偏导均为 $e^{x+y}$，且 $(\mathbf{h}\cdot\nabla)^r f=(h+k)^r e^{x+y}$，取 $m=2$ 得

$$
e^{x+y}=1+(x+y)+\frac{1}{2}(x+y)^2+\frac{1}{6}(x+y)^3e^{\theta(x+y)},
\qquad \theta\in(0,1).
$$

并且 $H_f(0,0)=\begin{pmatrix}1&1\\1&1\end{pmatrix}$ 半正定（特征值为 $0,2$），所以仅凭二阶项不能判断原点是否为极值点；事实上 $e^{x+y}$ 在原点梯度为 $(1,1)\neq\mathbf{0}$，本来就不是驻点。决策信号：写 Taylor 前先确认光滑阶数（决定余项形式）；需要定量的余项估计用 Lagrange 形式，需要极限或定性判断用 Peano 形式；涉及极值时紧接着检查 $\nabla f$ 与 $H_f$ 的正定性。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **6** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 上海大学 | 10 | 按定义计算沿过原点的射线方向的变化率。 | [查看解析](/filter?id=2026-MA-SHU-10) |
| 2026 | 中国地质大学（武汉） | 一-2 | 曲线方程看成二元函数等值线，其梯度给出法向量。 | [查看解析](/filter?id=2026-GA-CUG-02) |
| 2026 | 中山大学 | 一-6 | 先求梯度，再与给定单位方向作内积得到方向导数。 | [查看解析](/filter?id=2026-MA-SYSU-06) |
| 2026 | 南京航空航天大学 | 9 | 按方向导数定义计算任意方向 $ (\cos\theta,\sin\theta) $ 上的单侧变化率 | [查看解析](/filter?id=2026-MA-NUAA-09) |
| 2026 | 南方科技大学 | 2 | 计算各方向方向导数，并用余项与距离之比判断可微性。 | [查看解析](/filter?id=2026-MA-SUSTECH-02) |
| 2026 | 西安电子科技大学 | 二-9 | 把方程 xf_x+yf_y=0 解释为沿过原点射线方向导数为零。 | [查看解析](/filter?id=2026-MA-XDU-09) |

<!-- AUTO-QUESTIONS-END -->
