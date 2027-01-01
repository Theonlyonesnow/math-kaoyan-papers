# Gauss 与 Stokes 公式

> 所属科目：数学分析 · 状态：`AI 初稿（Wiki 2.0）`

> 常见别名：高斯公式 / 斯托克斯公式 / 散度定理 / 旋度定理 / 通量与散度 / 散度与向量场 / 散度与通量 / 挖奇点法 / 曲面积分的奇点处理 / 拉普拉斯基本解与奇点挖补 / 奇点的挖补法与通量积分 / 补面法与圆锥体积

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

- **定位**：Gauss 公式（散度定理）把闭曲面上的第二型曲面积分（通量）化为所围区域上的三重积分；Stokes 公式（旋度定理）把空间闭曲线上的第二型曲线积分（环量）化为以该曲线为边界的有向曲面上的旋度通量。两者是微积分基本定理在高维的推广，也是 Green 公式的自然延伸，核心是“边界上的积分等于内部微分形式/散度/旋度的积分”。
- **常见考法**：补面封闭后用 Gauss 把曲面积分化为三重积分；对点源场等有奇点的场挖去小球用 Gauss 求通量；用 Stokes 将空间闭曲线积分化成平面盘或简单曲面上的旋度积分；利用 Green 第一、第二恒等式处理调和函数、平均值公式与边值问题唯一性；注意曲面/曲线定向与右手定则。
- **使用条件**：Gauss 要求有界闭区域、边界为分片光滑闭曲面、向量场在区域上具有连续一阶偏导数；Stokes 要求分片光滑有向曲面、边界为与之定向匹配的分片光滑闭曲线、向量场在包含曲面的开区域上 $C^1$。奇点必须排除（挖洞）或改用分段区域，不能直接对含奇点的区域套用公式。

## 核心定义与适用条件

设 $\mathbf F=(P,Q,R)$ 为空间向量场，散度与旋度分别为

$$
\mathrm{div}\,\mathbf F=\frac{\partial P}{\partial x}+\frac{\partial Q}{\partial y}+\frac{\partial R}{\partial z},\qquad
\mathrm{curl}\,\mathbf F=\left(\frac{\partial R}{\partial y}-\frac{\partial Q}{\partial z},\ 
\frac{\partial P}{\partial z}-\frac{\partial R}{\partial x},\ 
\frac{\partial Q}{\partial x}-\frac{\partial P}{\partial y}\right).
$$

1. **Gauss 公式（散度定理）**：设 $\Omega\subset\mathbb R^3$ 是由分片光滑闭曲面 $\Sigma=\partial\Omega$ 围成的有界闭区域，$\Sigma$ 取**外侧**（指向 $\Omega$ 外部；若 $\Omega$ 有内腔，内边界取指向空腔即离开 $\Omega$ 的方向）。若 $\mathbf F=(P,Q,R)$ 在 $\Omega$ 上具有连续一阶偏导数，则

$$
\iint_{\Sigma}P\,dy\,dz+Q\,dz\,dx+R\,dx\,dy
=\iiint_{\Omega}\left(\frac{\partial P}{\partial x}+\frac{\partial Q}{\partial y}+\frac{\partial R}{\partial z}\right)dx\,dy\,dz,
$$

即

$$
\iint_{\Sigma}\mathbf F\cdot\mathbf n\,dS=\iiint_{\Omega}\mathrm{div}\,\mathbf F\,dV,
$$

其中 $\mathbf n$ 为 $\Sigma$ 的单位外法向量。第二型曲面积分的三个分量与投影面积为 $dy\,dz=\cos\alpha\,dS$、$dz\,dx=\cos\beta\,dS$、$dx\,dy=\cos\gamma\,dS$（$(\cos\alpha,\cos\beta,\cos\gamma)$ 为定向单位法向量）。
2. **Stokes 公式（旋度定理）**：设 $\Sigma$ 为分片光滑的有向曲面，其边界 $\Gamma=\partial\Sigma$ 为分片光滑闭曲线（可含多个分支，每个分支定向与 $\Sigma$ 的定向相容），曲面定向（单位法向量 $\mathbf n$）与边界定向满足**右手定则**：右手四指沿 $\Gamma$ 正向弯曲时拇指指向 $\mathbf n$。若 $\mathbf F$ 在包含 $\Sigma$ 的某开区域上有一阶连续偏导数，则

$$
\oint_{\Gamma}P\,dx+Q\,dy+R\,dz
=\iint_{\Sigma}
\begin{vmatrix}
dy\,dz&dz\,dx&dx\,dy\\
\frac{\partial}{\partial x}&\frac{\partial}{\partial y}&\frac{\partial}{\partial z}\\
P&Q&R
\end{vmatrix}
=\iint_{\Sigma}\mathrm{curl}\,\mathbf F\cdot\mathbf n\,dS,
$$

即展开为

$$
\iint_{\Sigma}\Big[(R_y-Q_z)\,dy\,dz+(P_z-R_x)\,dz\,dx+(Q_x-P_y)\,dx\,dy\Big].
$$

Stokes 公式对非闭曲面（有边界）成立；若 $\Sigma$ 为闭曲面，则 $\partial\Sigma=\varnothing$，公式给出闭曲面上旋度通量为 $0$。
3. **Green 公式与平面特例**：在平面区域 $D$（边界 $\partial D$ 取正向，即沿边界前进时区域在左侧）上，取 $\mathbf F=(P,Q,0)$、$\Sigma=D$ 于 $z=0$ 平面，Stokes 公式退化为 Green 公式

$$
\oint_{\partial D}P\,dx+Q\,dy=\iint_D\left(\frac{\partial Q}{\partial x}-\frac{\partial P}{\partial y}\right)dx\,dy.
$$

其通量形式（对平面向量场 $\mathbf F=(P,Q)$，外法向）为 $\oint_{\partial D}(P\,dy-Q\,dx)=\iint_D(P_x+Q_y)\,dx\,dy$。
4. **Green 第一、第二恒等式**：设 $\Omega$ 满足 Gauss 公式条件，$u,v\in C^2(\Omega)\cap C^1(\overline\Omega)$，$\mathbf n$ 为 $\partial\Omega$ 外法向，$\Delta v=v_{xx}+v_{yy}+v_{zz}$，$\frac{\partial v}{\partial n}=\nabla v\cdot\mathbf n$。在 Gauss 公式中取 $\mathbf F=u\nabla v$，得 **Green 第一公式**

$$
\iiint_{\Omega}\big(u\Delta v+\nabla u\cdot\nabla v\big)\,dV
=\iint_{\partial\Omega}u\frac{\partial v}{\partial n}\,dS.
$$

交换 $u,v$ 相减得 **Green 第二公式**

$$
\iiint_{\Omega}\big(u\Delta v-v\Delta u\big)\,dV
=\iint_{\partial\Omega}\left(u\frac{\partial v}{\partial n}-v\frac{\partial u}{\partial n}\right)dS.
$$

取 $u=v$ 得 $\iiint_\Omega(|\nabla u|^2+u\Delta u)\,dV=\iint_{\partial\Omega}u\frac{\partial u}{\partial n}dS$；若 $u$ 调和（$\Delta u=0$）则 $\iiint_\Omega|\nabla u|^2dV=\iint_{\partial\Omega}u\frac{\partial u}{\partial n}dS$。
5. **适用条件与方向**：Gauss 必须有界区域、分片光滑闭边界、外法向、场 $C^1$（在 $\overline\Omega$ 的邻域内具连续偏导）；Stokes 必须有向曲面及诱导边界定向、场 $C^1$（若场在曲面或内部有奇点则不能直接用）。应用前应检查被积场在闭区域/所选曲面上是否处处 $C^1$，若否须先挖去奇点或换不经过奇点的曲面。

## 二级结论与常用推论

- **通量与散度的几何意义**：$\iint_\Sigma\mathbf F\cdot\mathbf n\,dS$ 表示单位时间穿过 $\Sigma$ 的通量；$\mathrm{div}\,\mathbf F$ 表示源密度。Gauss 公式表明闭曲面总通量等于内部源的总和。对封闭曲面 $\Sigma$ 取外侧，$\iint_\Sigma\mathbf F\cdot\mathbf n\,dS$ 与坐标选取无关。
- **体积与质心公式**：在 Gauss 公式中取 $\mathbf F=(x,0,0)$、$(0,y,0)$ 或 $(0,0,z)$，得

$$
V(\Omega)=\iiint_\Omega1\,dV=\iint_{\partial\Omega}x\,dy\,dz=\iint_{\partial\Omega}y\,dz\,dx=\iint_{\partial\Omega}z\,dx\,dy
=\frac13\iint_{\partial\Omega}(x\,dy\,dz+y\,dz\,dx+z\,dx\,dy).
$$

类似取 $\mathbf F=x\mathbf r$ 等可求一阶矩/质心；这是补面/散度定理求体积的标准应用。
- **补面法**：曲面 $\Sigma_0$ 不封闭时，补一块（或若干块）简单曲面 $S$（如平面圆盘、顶盖、底面）使 $\Sigma=\Sigma_0\cup S$ 封闭；对封闭曲面应用 Gauss 公式得 $\iint_{\Sigma_0}+\iint_S=\iiint_\Omega\mathrm{div}\mathbf F\,dV$，故

$$
\iint_{\Sigma_0}=\iiint_{\Omega}\mathrm{div}\,\mathbf F\,dV-\iint_S,
$$

其中补面 $S$ 的法向必须与 $\Sigma_0$ 的原定向共同组成封闭曲面的外法向（若 $S$ 取了相反法向，公式中 $-\iint_S$ 的符号相应变化）。补面法适用于开口曲面（半球面、圆锥侧面、圆柱侧面等）。
- **挖洞法（奇点处理）**：若 $\mathbf F$ 在 $\Omega$ 内一点 $P_0$ 处无定义或无 $C^1$ 连续性，但 $\mathrm{div}\,\mathbf F=0$ 在 $\Omega\setminus\{P_0\}$ 上成立，则在 $\Omega$ 内挖去以 $P_0$ 为中心的小球 $B_\varepsilon(P_0)$（或小盒/小椭球），对区域 $\Omega_\varepsilon=\Omega\setminus\overline{B_\varepsilon}$ 应用 Gauss 公式（其边界为外侧 $\partial\Omega$ 与小球面的内侧，注意小球面定向为指向 $P_0$）：

$$
\begin{aligned}
\iint_{\partial\Omega}\mathbf F\cdot\mathbf n\,dS&-\iint_{S_\varepsilon}\mathbf F\cdot\mathbf n_{\text{外}}\,dS\\
&=\iiint_{\Omega_\varepsilon}\mathrm{div}\,\mathbf F\,dV\\
&=0,
\end{aligned}
$$

故外曲面通量等于小球面（取外法向）通量，且与 $\varepsilon$ 及小球形状无关（只要包围 $P_0$ 且不碰其他奇点）。对点源场

$$
\begin{aligned}
\mathbf F &= \frac{\mathbf r}{r^3}=\frac{(x,y,z)}{(x^2+y^2+z^2)^{3/2}}, \\
r &= \sqrt{x^2+y^2+z^2},
\end{aligned}
$$

在 $\mathbb R^3\setminus\{0\}$ 上 $\mathrm{div}\,\mathbf F=0$，而单位球面外侧通量为

$$
\iint_{|\mathbf r|=\varepsilon}\frac{\mathbf r\cdot\mathbf n}{\varepsilon^3}\,dS
=\iint_{|\mathbf r|=\varepsilon}\frac{\varepsilon}{\varepsilon^3}\,dS
=\frac{1}{\varepsilon^2}\cdot4\pi\varepsilon^2=4\pi.
$$

因此任何包围原点的闭曲面（外侧）通量均为 $4\pi$；不包围原点的闭曲面通量为 $0$。对 $\mathbf F=\frac{\mathbf r}{r^3}$ 的一般倍数 $c$ 通量为 $4\pi c$；对二维类似 $\frac{\mathbf r}{r^2}$ 的环绕原点的闭曲线积分为 $2\pi$。
- **Stokes 公式的曲面无关性**：若 $\Sigma_1,\Sigma_2$ 有相同的边界 $\Gamma$ 且定向相容，$\mathbf F$ 在两者及其间区域 $C^1$，则由 $\mathrm{div}(\mathrm{curl}\mathbf F)=0$ 及 Gauss 公式，$\iint_{\Sigma_1}\mathrm{curl}\mathbf F\cdot\mathbf n\,dS=\iint_{\Sigma_2}\mathrm{curl}\mathbf F\cdot\mathbf n\,dS$；故可选最简单的曲面（平面圆盘、球冠、锥面）计算。若 $\Gamma$ 是空间闭曲线但不共面，可补一张以 $\Gamma$ 为边界的任意分片光滑曲面（若几何上难以显式写出，可用投影或拆分为多个平面曲线段分别处理）；若 $\mathrm{curl}\,\mathbf F=0$ 且区域单连通，则环量为 $0$；若区域有奇点/非单连通，$\mathrm{curl}=0$ 仍可能有非零环量（见反例）。
- **保守场判据**：在单连通区域 $\Omega\subset\mathbb R^3$ 上，$\mathbf F$ 为保守场（存在势函数 $u$ 使 $\nabla u=\mathbf F$）$\iff\mathrm{curl}\,\mathbf F=\mathbf 0$ $\iff$ 对任意闭曲线 $\oint_\Gamma\mathbf F\cdot d\mathbf r=0$（路径无关）；此时 $\int_A^B\mathbf F\cdot d\mathbf r=u(B)-u(A)$。Gauss 公式给出 $\mathrm{div}(\mathrm{curl}\mathbf F)=0$（旋度场无散），$\mathrm{curl}(\nabla u)=\mathbf0$（梯度场无旋），可用于检验计算与简化。
- **与调和函数/边值问题**：Green 第一、第二公式是 Gauss 公式的直接推论。若 $u$ 在 $\Omega$ 调和（$\Delta u=0$）且在 $\partial\Omega$ 上 $u=0$，由 Green 第一公式取 $v=u$ 得 $\iiint_\Omega|\nabla u|^2dV=0$，故 $u\equiv0$；由此可证 Dirichlet 边值问题解的唯一性：若 $u_1,u_2$ 为同一 Dirichlet 问题的解，则 $w=u_1-u_2$ 调和且边界为零，故 $w\equiv0$。平均值公式/基本解 $1/r$ 的奇点处理常结合挖洞法与 Green 第二公式。
- **对称性与投影计算**：Gauss/Stokes 公式计算第二型曲面积分/曲线积分时，可利用区域/曲面的对称性（奇函数积分为零、轮换对称）简化三重积分或二重积分；曲面为球面、锥面、平面时优先化为球坐标、柱坐标或直角坐标下的累次积分。**方向核对**：Gauss 用外法向、Stokes 用右手定则；若题目给内侧/反向曲线，结果整体变号。补面时把补面的法向与所求曲面定向合并成封闭外侧，避免漏减或符号错误。
- **与 Green 公式的推广关系**：平面 Green 公式是 Stokes 公式的特殊情形；Gauss 公式也可视为高维 Green 公式；二维通量形式 $\oint_{\partial D}\mathbf F\cdot\mathbf n\,ds=\iint_D\mathrm{div}\mathbf F\,dA$ 是 Gauss 公式在平面上的对应。解题时可视方便在 Green、Gauss、Stokes 之间转换。

## 适用边界与反例

1. **忽略区域内部奇点导致 Gauss 结果错误（最小反例）**：取点源场

$$
\mathbf F=\frac{(x,y,z)}{(x^2+y^2+z^2)^{3/2}}.
$$

在 $\mathbb R^3\setminus\{0\}$ 上直接计算得 $\mathrm{div}\,\mathbf F=0$。若对包含原点的单位球面 $\Sigma$ 错误地认为“散度为零故通量为零”，会得到 $0$；但实际上

$$
\iint_{\Sigma}\mathbf F\cdot\mathbf n\,dS=4\pi
$$

（在球面 $r=1$ 上 $\mathbf F\cdot\mathbf n=1$，球面积 $4\pi$）。错误原因：$\mathbf F$ 在原点无定义、不是 $C^1$，不能对包含原点的整个单位球体 $\Omega$ 直接应用 Gauss 公式；正确做法是挖去小球再令半径趋于零，或按点源场结论计算。这说明“区域内 $C^1$（无奇点）”是 Gauss 公式不可缺少的前提。

2. **曲面定向取反导致符号错误（最小反例）**：取 $\mathbf F=(x,y,z)$、$\Omega$ 为单位球体（$r\le1$），$\mathrm{div}\,\mathbf F=3$，体积 $4\pi/3$，故外法向通量为 $3\cdot4\pi/3=4\pi$。若题目要求的是**内侧**通量（法向指向球心），则应等于 $-4\pi$；若忘记方向仍写 $4\pi$，结果符号相反。同理在 Stokes 公式中，若曲面法向与曲线方向不满足右手定则（例如取了下法向但曲线仍按原正向），曲面积分结果应整体变号。计算前必须明确并统一所有定向。

3. **Stokes 公式忽略场在曲面上的奇点（最小反例）**：取平面旋涡型场

$$
\mathbf F=\left(\frac{-y}{x^2+y^2},\ \frac{x}{x^2+y^2},\ 0\right)
$$

在 $\mathbb R^2\setminus\{(0,0)\}$ 上 $\mathrm{curl}\,\mathbf F=\mathbf0$（直接计算 $\partial Q/\partial x-\partial P/\partial y=0$ 在除去原点处成立）。取 $\Gamma$ 为单位圆周 $x^2+y^2=1$（逆时针），直接参数化 $x=\cos t,y=\sin t$ 得

$$
\oint_\Gamma P\,dx+Q\,dy=\int_0^{2\pi}(\sin^2t+\cos^2t)\,dt=2\pi\ne0.
$$

若误用 Stokes 公式取平面圆盘 $\Sigma=\{x^2+y^2\le1,z=0\}$，由于 $\mathrm{curl}\,\mathbf F=0$ 会得到环量 $0$，与 $2\pi$ 矛盾。错误原因：$\mathbf F$ 在圆盘中心原点有奇点，不在包含 $\Sigma$ 的开区域上 $C^1$，Stokes 公式不适用；必须在除去原点的小圆环区域使用或直接参数化计算。此例也说明“$\mathrm{curl}\,\mathbf F=0$”只有在单连通且无奇点区域上才推出路径无关/环量为零。

4. **Stokes 公式中 $\Gamma$ 不是所选曲面的完整边界（边界错误）**：若取上半球面 $z=\sqrt{1-x^2-y^2}$ 的全部边界应为赤道圆周 $\Gamma$；若曲线只沿赤道一周，曲面可取上半球面或平面圆盘，二者定向相容时积分相同。但若所选曲面边界包含额外分支（例如带孔的曲面有外边界与内边界），不能只沿其中一条闭曲线使用 Stokes 而忽略其他边界分支；若 $\Gamma$ 不是闭曲线（如半圆周），Stokes 公式不能直接写出，需补线（或先算闭曲线再减去补线积分）。使用前应核对 $\partial\Sigma=\Gamma$（含全部分支及定向）。

5. **Gauss 公式要求区域有界，无界区域不能直接套用（边界示例）**：对无界区域（如球外区域 $r>1$）直接写 $\iint_{\partial\Omega}\mathbf F\cdot\mathbf n\,dS=\iiint_\Omega\mathrm{div}\mathbf F\,dV$ 可能两边都发散或无意义；若 $\mathbf F$ 在无穷远处衰减足够快（如 $\mathbf F=\frac{\mathbf r}{r^3}$），可对截断区域 $1\le r\le R$ 用 Gauss 公式再令 $R\to\infty$，但必须验证无穷远球面通量趋于零（或取极限），不能省略截断步骤。例如取 $\mathbf F=\mathbf r=(x,y,z)$、区域 $r>1$，$\mathrm{div}\mathbf F=3$，无界区域体积分发散，而内球面（区域外法向指向球心）通量有限，直接等式无意义；说明有界性条件不可省。

6. **Green 公式/Stokes 中向量场的分量顺序与旋度公式符号写错（常见错误）**：取 $\mathbf F=(P,Q,R)$，Stokes 的 $dx\,dy$ 分量应为 $Q_x-P_y$，$dy\,dz$ 分量为 $R_y-Q_z$，$dz\,dx$ 分量为 $P_z-R_x$；若把 $dz\,dx$ 项符号写成 $R_x-P_z$ 或把 $dy\,dz$ 与 $dx\,dy$ 次序混淆，会导致结果符号相反。可用简单例子校验：取 $\mathbf F=(-y,x,0)$（逆时针圆周场），$Q_x-P_y=1-(-1)=2$，在单位圆盘上 Stokes 给 $\iint_D2\,dxdy=2\pi$，与直接参数化 $\oint x\,dy-y\,dx=2\pi$ 一致；若符号或分量写错则得到 $-2\pi$ 或 $0$。每次使用前用简单圆周/平面特例校验公式符号。

7. **补面法忘记减去补面通量或方向取错（常见错误）**：例如求上半球面 $z=\sqrt{1-x^2-y^2}$（外侧，即法向斜向上）上 $\mathbf F=(0,0,z)$ 的通量：补底面圆盘 $z=0$ 后，封闭曲面取外侧时底面法向向下（$-z$ 方向），在该底面上 $\mathbf F=(0,0,0)$（$z=0$）积分为 $0$，故上半球面通量等于整个球体 $\iiint_\Omega 1\,dV=2\pi/3$；若取 $\mathbf F=(0,0,1)$ 则底面上 $\mathbf F\cdot\mathbf n=-1$，底面积 $\pi$，补面通量为 $-\pi$，于是上半球面通量 $=\iiint_\Omega 0\,dV-(-\pi)=\pi$，与直接在上半球面 $z$ 分量投影面积为 $\pi$ 一致。若漏掉“减去补面”或底面法向取错，会得到 $0$ 或 $2\pi$ 等错误结果。

8. **散度/旋度存在但场不 $C^1$ 或边界不光滑时不能直接使用**：Gauss/Stokes 定理的标准条件为场在闭区域/曲面邻域上 $C^1$、边界分片光滑；若场仅有界不连续或偏导有可去/跳跃间断，公式可能失效，需要分段处理或验证弱形式条件；若曲面自交或边界不封闭，公式不直接适用。考试中常见的是场含分母奇点（如 $1/r$、$1/(x^2+y^2)$），必须按挖洞法或直接参数化处理，不能默认套用公式。

## 高频例题与套路

**原型一：补面法与挖洞法用 Gauss 公式**

遇到第二型曲面积分（通量）先判断曲面是否封闭：
- 不封闭（半球面、圆锥侧面、圆柱侧面、抛物面片等）就补简单平面使封闭，明确补面与原曲面的定向合并为外侧/内侧，写

$$
\iint_{\Sigma_0}=\pm\iiint_\Omega\mathrm{div}\mathbf F\,dV-\iint_S
$$

（符号按定向确定），再计算三重积分（对称性、球/柱坐标）与补面通量。
- 若被积场在区域内有奇点（如分母 $r^3$、$(x^2+y^2+z^2)^{3/2}$、$1/r$），先挖去以奇点为中心的小球/小盒，在挖洞后的区域用 Gauss，利用无散区域散度为零把外曲面通量转化为小球面通量（点源场常得 $4\pi$ 倍系数，与曲面形状、半径无关）。
- 若不包围奇点，则通量为 $0$。

[2026 上海大学·第4题](/filter?id=2026-MA-SHU-04)（补底面后用 Gauss 化为上半球体三重积分）、[2026 东华大学·第5题](/filter?id=2026-MA-DHU-05)（挖去原点小球后由小球面通量求原积分）、[2026 中南大学·第11题](/filter?id=2026-MA-CSU-11)（闭曲面通量化三重积分并挖小球处理奇性）与 [2026 浙江大学·第4题](/filter?id=2026-MA-ZJU-04)（补顶面圆盘对实心锥体用 Gauss 求侧面通量）属于此模板。

**原型二：Stokes 公式、空间闭曲线积分与 Green 恒等式**

遇到空间闭曲线积分 $\oint_\Gamma P\,dx+Q\,dy+R\,dz$，先确认 $\Gamma$ 为闭曲线，选择以 $\Gamma$ 为边界的简单有向曲面（共面时取平面圆盘；不共面时取球冠/平面片/柱面片），按右手定则确定曲面法向，计算 $\mathrm{curl}\,\mathbf F$ 并作点积或第二型曲面积分。
- 若 $\mathrm{curl}\,\mathbf F$ 为常向量或仅依赖某坐标，尽量选平面区域把曲面积分化为二重积分。
- 若场有奇点使曲面无法避开，改用参数化直接计算或分割区域；若曲线不封闭先补线再减补线积分；若利用 Green 公式（平面闭曲线）直接把 $\oint Pdx+Qdy$ 化为 $\iint_D(Q_x-P_y)dxdy$。
- 涉及调和函数/势函数时用 Green 第一、第二恒等式：取 $\mathbf F=u\nabla v$ 推出散度定理形式，或对 $1/r$ 基本解挖洞取极限得平均值/边值唯一性结论。

[2026 太原理工大学·第5题](/filter?id=2026-MA-TYUT-05)（空间闭曲线化为平面椭圆盘上的旋度通量）、[2026 大连理工大学·第1题](/filter?id=2026-MA-DLUT-01-2)（空间闭曲线积分化为第一卦限球面上的旋度通量）与 [2026 同济大学·第10题](/filter?id=2026-MA-TJU-10)（旋度曲面积分化为边界曲线积分）对应此模板。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **44** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 上海大学 | 4 | 补上底面后用 Gauss 公式把曲面积分化为上半球体上的三重积分 | [查看解析](/filter?id=2026-MA-SHU-04) |
| 2026 | 东华大学 | 一-5 | 在挖去原点小球后的区域使用高斯公式，并由小球面的通量求出原积分 | [查看解析](/filter?id=2026-MA-DHU-05) |
| 2026 | 中南大学 | 一-7 | 将球面内侧的第二型曲面积分化为球体上的三重积分并注意方向符号 | [查看解析](/filter?id=2026-MA-CSU-07) |
| 2026 | 中南大学 | 一-11 | 用 Gauss 公式把闭曲面的通量化为区域上的散度积分，并在奇点外挖去小球处理奇性。 | [查看解析](/filter?id=2026-MA-CSU-11) |
| 2026 | 中国矿业大学 | 三-11 | 利用高斯公式将闭曲面上的第二型曲面积分转化为三重积分。 | [查看解析](/filter?id=2026-MA-CUMT-11) |
| 2026 | 中国矿业大学（北京） | 4 | 补上平面圆盘后用高斯公式把曲面积分化为体积分 | [查看解析](/filter?id=2026-MA-CUMTB-04) |
| 2026 | 中国科学院大学 | 5 | 补上底面后用高斯公式将第二型曲面积分化为三重积分 | [查看解析](/filter?id=2026-MA-UCAS-05) |
| 2026 | 北京交通大学 | 8 | 对除原点外散度为零的向量场应用 Gauss 公式，并挖去小球处理奇点；将原曲面积分识别为向量场 $\mathbf r/\\|\mathbf r\\|^3$ 通过 $S$ 的通量 | [查看解析](/filter?id=2026-MA-BJTU-08) |
| 2026 | 北京工业大学 | 10 | 把第二类曲面积分写成沿球面外法向的通量形式，并处理法向投影与奇点延拓 | [查看解析](/filter?id=2026-MA-BJUT-10) |
| 2026 | 华东师范大学 | 一-6 | 补上两个平面圆盘后用 Gauss 公式把第二型曲面积分化为三重积分。 | [查看解析](/filter?id=2026-MA-ECNU-06) |
| 2026 | 华东师范大学 | 二-13 | 利用高斯公式（散度定理）把三重积分化为封闭曲面上的第二型曲面积分；构造向量场 F=(Q-P0)/r 并计算其散度为 2/r | [查看解析](/filter?id=2026-MA-ECNU-13) |
| 2026 | 华中师范大学 | 1 | 利用高斯公式把封闭曲面上的第二型曲面积分化为球体上的三重积分 | [查看解析](/filter?id=2026-MA-CCNU-01) |
| 2026 | 华南理工大学 | 二-2 | 本题亦可用 Stokes 公式转化为曲面积分作交叉验证 | [查看解析](/filter?id=2026-MA-SCUT-02-2) |
| 2026 | 华南理工大学 | 二-3 | 利用三维 Green 第二公式（Gauss 公式）把含 $1/r$ 奇点的曲面积分化为体积分，并分离奇点处贡献。 | [查看解析](/filter?id=2026-MA-SCUT-03-2) |
| 2026 | 南京师范大学 | 一-9 | 补上底面并挖去原点小半球后使用高斯公式，将曲面积分转化为小半球面通量。 | [查看解析](/filter?id=2026-MA-NNU-09) |
| 2026 | 南京理工大学 | 8 | 在挖去原点后的区域内对无散向量场使用 Gauss 公式。；用小球挖去原点，并利用球面通量确定外部曲面的通量。 | [查看解析](/filter?id=2026-MA-NJUST-08) |
| 2026 | 南京航空航天大学 | 12 | 将封闭曲面的第二型曲面积分化为所围立体的三重积分 | [查看解析](/filter?id=2026-MA-NUAA-12) |
| 2026 | 南方科技大学 | 3 | 用高斯公式把封闭球面的第二型曲面积分化为球体三重积分 | [查看解析](/filter?id=2026-MA-SUSTECH-03) |
| 2026 | 厦门大学 | 6 | 在挖去小球后的球壳区域使用 Green 第一公式处理奇异积分；利用 1/\|x\| 的调和性及球面通量提取原点处的函数值 | [查看解析](/filter?id=2026-MA-XMU-06) |
| 2026 | 同济大学 | 7 | 用散度定理将球面上的法向导数积分化为球内 Laplace 积分 | [查看解析](/filter?id=2026-MA-TJU-07) |
| 2026 | 同济大学 | 10 | 用 Stokes 公式将旋度的曲面积分化为边界曲线积分 | [查看解析](/filter?id=2026-MA-TJU-10) |
| 2026 | 哈尔滨工业大学 | 10 | 把通量型曲面积分转化为散度积分；除原点奇点外散度为零，因此球面外侧通量等于挖去小球的外侧通量。 | [查看解析](/filter?id=2026-MA-HIT-10) |
| 2026 | 四川大学 | 5 | 用 Gauss 公式将曲面通量转化为散度体积分并处理奇点 | [查看解析](/filter?id=2026-MA-SCU-05) |
| 2026 | 大连理工大学 | 二-1 | 将空间闭曲线积分化为第一卦限球面上的旋度通量。 | [查看解析](/filter?id=2026-MA-DLUT-01-2) |
| 2026 | 太原理工大学 | 5 | 将空间闭曲线积分化为平面椭圆盘上的旋度通量。 | [查看解析](/filter?id=2026-MA-TYUT-05) |
| 2026 | 太原理工大学 | 6 | 利用散度为零时补圆盘用高斯公式，或将第二型曲面积分转化为有向通量计算 | [查看解析](/filter?id=2026-MA-TYUT-06) |
| 2026 | 安徽大学 | 10 | 用散度定理证明通量积分为零，并用格林第二公式处理基本解 1/r 的奇点。 | [查看解析](/filter?id=2026-MA-AHU-10) |
| 2026 | 山西师范大学 | 一-6 | 将闭曲面的第二型曲面积分化为三重积分，再用线性变换求八面体体积 | [查看解析](/filter?id=2026-MA-SXNU-06) |
| 2026 | 江西师范大学 | 六 | 补上顶盖构成封闭曲面，用高斯公式计算曲面积分并注意方向 | [查看解析](/filter?id=2026-MA-JXNU-11) |
| 2026 | 河海大学 | 三-13 | 利用高斯公式将曲面积分转化为补面后的闭曲面积分。；场在原点有奇性，原点位于补底面内部，需挖去小球面。 | [查看解析](/filter?id=2026-MA-HHU-13) |
| 2026 | 浙江大学 | 一-4 | 补上顶面圆盘后对实心锥体使用高斯公式，将侧面通量转化为体积分与顶面通量之差。；补顶面封闭曲面并计算圆锥体积和圆盘上的一次项积分为零。 | [查看解析](/filter?id=2026-MA-ZJU-04) |
| 2026 | 浙江工业大学 | 6 | 将球面上的第二类曲面积分转化为球体上的三重积分 | [查看解析](/filter?id=2026-MA-ZJUT-06) |
| 2026 | 湖南师范大学 | 一-10 | 将第二类曲面积分写成向量场通量形式并处理曲面的定向 | [查看解析](/filter?id=2026-MA-HUNNU-10) |
| 2026 | 湘潭大学 | 4 | 在挖去原点奇点后对无散向量场使用高斯公式。；小球面通量为 $4\pi$，从而椭球通量等于该值。 | [查看解析](/filter?id=2026-MA-XTU-04) |
| 2026 | 福州大学 | 6 | 添加顶盖构成封闭曲面，利用高斯公式把通量化为体积分。；速度场的散度为被积函数，用于计算封闭曲面总通量。 | [查看解析](/filter?id=2026-MA-FZU-06) |
| 2026 | 福建师范大学 | 5 | 通过补上顶盘构成封闭曲面，应用高斯公式把第二型曲面积分化为体积分 | [查看解析](/filter?id=2026-MA-FJNU-05) |
| 2026 | 苏州科技大学 | 7 | 通过补平面圆盘将右半球面上的第二型曲面积分化为三重积分计算。 | [查看解析](/filter?id=2026-MA-USTS-07) |
| 2026 | 西北工业大学 | 8 | 构造向量场并用高斯公式把三重积分化为闭曲面积分计算 | [查看解析](/filter?id=2026-MA-NWPU-08) |
| 2026 | 西南交通大学 | 12 | 补上下底面后用高斯公式计算第二型曲面积分 | [查看解析](/filter?id=2026-MA-SWJTU-12) |
| 2026 | 西安电子科技大学 | 一-4 | 补上底面后应用 Gauss 公式把曲面积分化为三重积分 | [查看解析](/filter?id=2026-MA-XDU-04) |
| 2026 | 重庆统考 | 一-10 | 对闭曲面用高斯公式把第二类曲面积分化为三重积分 | [查看解析](/filter?id=2026-MA-CQTK-10) |
| 2026 | 长安大学 | 一-5 | 将空间闭曲线积分转化为平面区域上的旋度曲面积分 | [查看解析](/filter?id=2026-MA-CHD-05) |
| 2026 | 陕西师范大学 | 一-5 | 补上底面圆盘构成闭合曲面，用高斯公式计算第二类曲面积分 | [查看解析](/filter?id=2026-MA-SNNU-05) |
| 2026 | 首都师范大学 | 9 | 对闭曲面外侧用 Gauss 公式，把第二型曲面积分化为球体上的三重积分 | [查看解析](/filter?id=2026-MA-CNU-09) |

<!-- AUTO-QUESTIONS-END -->
