# Gauss 与 Stokes 公式

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：高斯公式 / 斯托克斯公式 / 散度定理 / 旋度定理

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

1. **Gauss 公式（散度定理）**：设 $\Omega \subset \mathbb{R}^3$ 是由分片光滑闭曲面 $\Sigma$ 围成的有界闭区域，$\Sigma$ 取**外侧**，向量场 $\mathbf{F} = (P, Q, R)$ 在 $\Omega$ 上具有一阶连续偏导数，则
   $$\iint_{\Sigma} P\,dy\,dz + Q\,dz\,dx + R\,dx\,dy = \iiint_{\Omega} \left(\frac{\partial P}{\partial x} + \frac{\partial Q}{\partial y} + \frac{\partial R}{\partial z}\right) dx\,dy\,dz.$$
   向量形式为 $\iint_{\Sigma} \mathbf{F} \cdot d\mathbf{S} = \iiint_{\Omega} \mathrm{div}\,\mathbf{F}\,dV$。
2. **Stokes 公式（旋度定理）**：设 $\Sigma$ 为分片光滑的有向曲面，边界 $\Gamma = \partial \Sigma$ 为分片光滑闭曲线，且 $\Sigma$ 的法向量方向与 $\Gamma$ 的切向满足**右手定则**。若 $\mathbf{F} = (P, Q, R)$ 在包含 $\Sigma$ 的开区域上具一阶连续偏导数，则
   $$\oint_{\Gamma} P\,dx + Q\,dy + R\,dz = \iint_{\Sigma} \begin{vmatrix} dy\,dz & dz\,dx & dx\,dy \\ \partial/\partial x & \partial/\partial y & \partial/\partial z \\ P & Q & R \end{vmatrix} = \iint_{\Sigma} \mathrm{curl}\,\mathbf{F} \cdot d\mathbf{S}.$$

## 高频题型与解题套路

1. **补面法用 Gauss 公式**：曲面不封闭时补一个简单平面（如 $z = h$），注意补面的法向朝外/朝内与原曲面保持一致，最后减去补面上的积分。
2. **挖洞法处理奇点（点源场）**：对含 $r^{-3}(x, y, z)$（其中 $r = \sqrt{x^2+y^2+z^2}$）的积分，因原点处 $\mathrm{div}\,\mathbf{F} = 0$，可用足够小的球面 $S_\varepsilon$ 挖去原点，在夹层区域用 Gauss 公式把原积分化为球面积分（常得 $4\pi$ 倍系数）。
3. **空间闭曲线积分用 Stokes 公式**：首选将 $\Gamma$ 视为平面截曲面所得边界，取最简单的**平面片** $\Sigma$ 应用 Stokes 公式，将旋度与平面单位法向量点乘后转化为二重积分。
4. **物理场与调和函数恒等式**：结合 Green 第一、第二恒等式：
   $$\iiint_{\Omega} (u \Delta v + \nabla u \cdot \nabla v)\,dV = \iint_{\partial\Omega} u \frac{\partial v}{\partial n}\,dS,$$
   常用于证明 Laplace 方程边值问题解的唯一性及平均值性质。

## 易错点与经典反例

1. **曲面积分方向符号搞错**：Gauss 公式要求 $\Sigma$ 必须取**外侧**；Stokes 公式要求曲面法向与边界定向满足**右手定则**。若题目给的是内侧，结果必须整体加负号。
2. **忽略区域内部奇点**：对 $\mathbf{F} = \frac{(x, y, z)}{(x^2+y^2+z^2)^{3/2}}$，虽然在 $\mathbb{R}^3 \setminus \{0\}$ 上 $\mathrm{div}\,\mathbf{F} = 0$，但若直接对包含原点的单位球面套用 Gauss 公式会误得 $0$，实际结果为 $4\pi$。
3. **Stokes 公式中曲面选错或存在自交**：$\Gamma$ 必须是所选曲面 $\Sigma$ 的**完整边界**，且 $\mathbf{F}$ 在 $\Sigma$ 上不能有奇点。若存在奇点（如含 $1/(x^2+y^2)$ 的磁场），不能直接换用穿过 $z$ 轴的平面片。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **12** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 东华大学 | 一-5 | 在挖去原点小球后的区域使用高斯公式，并由小球面的通量求出原积分 | [查看解析](/filter?id=2026-MA-DHU-05) |
| 2026 | 中南大学 | 一-7 | 将球面内侧的第二型曲面积分化为球体上的三重积分并注意方向符号 | [查看解析](/filter?id=2026-MA-CSU-07) |
| 2026 | 中南大学 | 一-11 | 用 Gauss 公式把闭曲面的通量化为区域上的散度积分，并在奇点外挖去小球处理奇性。 | [查看解析](/filter?id=2026-MA-CSU-11) |
| 2026 | 中国矿业大学 | 三-11 | 利用高斯公式将闭曲面上的第二型曲面积分转化为三重积分。 | [查看解析](/filter?id=2026-MA-CUMT-11) |
| 2026 | 中国矿业大学（北京） | 4 | 补上平面圆盘后用高斯公式把曲面积分化为体积分 | [查看解析](/filter?id=2026-MA-CUMTB-04) |
| 2026 | 北京交通大学 | 8 | 对除原点外散度为零的向量场应用 Gauss 公式，并挖去小球处理奇点 | [查看解析](/filter?id=2026-MA-BJTU-08) |
| 2026 | 北京工业大学 | 10 | 把第二类曲面积分写成沿球面外法向的通量形式，并处理法向投影与奇点延拓 | [查看解析](/filter?id=2026-MA-BJUT-10) |
| 2026 | 华中师范大学 | 1 | 利用高斯公式把封闭曲面上的第二型曲面积分化为球体上的三重积分 | [查看解析](/filter?id=2026-MA-CCNU-01) |
| 2026 | 大连理工大学 | 二-1 | 将空间闭曲线积分化为第一卦限球面上的旋度通量。 | [查看解析](/filter?id=2026-MA-DLUT-01-2) |
| 2026 | 安徽大学 | 10 | 用散度定理证明通量积分为零，并用格林第二公式处理基本解 1/r 的奇点。 | [查看解析](/filter?id=2026-MA-AHU-10) |
| 2026 | 重庆统考 | 一-10 | 对闭曲面用高斯公式把第二类曲面积分化为三重积分 | [查看解析](/filter?id=2026-MA-CQTK-10) |
| 2026 | 首都师范大学 | 9 | 对闭曲面外侧用 Gauss 公式，把第二型曲面积分化为球体上的三重积分 | [查看解析](/filter?id=2026-MA-CNU-09) |

<!-- AUTO-QUESTIONS-END -->
