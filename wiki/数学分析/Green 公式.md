# Green 公式

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：格林公式 / 曲线积分与路径无关

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

**定理（Green 公式）**：设平面有界闭区域 $D$ 由分片光滑的简单闭曲线（或有限条不相交闭曲线）$\partial D$ 围成，$\partial D$ 取**正向**（沿曲线行进时区域 $D$ 总在左侧）。若函数 $P(x, y), Q(x, y)$ 在 $D$ 上具有一阶连续偏导数，则
$$\oint_{\partial D} P\,dx + Q\,dy = \iint_{D} \left(\frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y}\right) dx\,dy.$$

**推论（曲线积分与路径无关的等价条件）**：设 $D$ 为平面**单连通**区域，$P, Q \in C^1(D)$，则以下四条等价：
1. 对 $D$ 内任意分段光滑闭曲线 $L$，有 $\oint_L P\,dx + Q\,dy = 0$；
2. 对 $D$ 内任意两点，积分 $\int_A^B P\,dx + Q\,dy$ 与路径无关；
3. 存在 $u \in C^2(D)$ 使 $du = P\,dx + Q\,dy$（全微分）；
4. 在 $D$ 内恒有 $\frac{\partial Q}{\partial x} = \frac{\partial P}{\partial y}$。

## 高频题型与解题套路

1. **补线法闭合曲线**：给定非封闭曲线 $L$ 且直接参数化困难时，补一条直线段（如坐标轴线段）使之闭合，利用 Green 公式算二重积分，再减去补线上的曲线积分。
2. **挖洞法处理孤立奇点**：当 $P, Q$ 在 $D$ 内有限个点（如原点）无定义但在其余区域满足 $\frac{\partial Q}{\partial x} = \frac{\partial P}{\partial y}$ 时，以奇点为中心作小圆（或小椭圆）$C_\varepsilon$，在多连通域上用 Green 公式得 $\oint_L = \oint_{C_\varepsilon}$，再参数化计算。
3. **路径无关求原函数 / 曲线积分**：验证 $\frac{\partial Q}{\partial x} = \frac{\partial P}{\partial y}$ 后，改用平行于坐标轴的折线（从已知点出发先水平后竖直）直接求积分，或用偏积分法求势函数 $u(x, y)$。
4. **平面面积与重心公式**：取 $P = -y, Q = x$ 等特殊向量场，得面积 $S(D) = \frac{1}{2}\oint_{\partial D} x\,dy - y\,dx = \oint_{\partial D} x\,dy = -\oint_{\partial D} y\,dx$。

## 易错点与经典反例

1. **忽略单连通条件**：经典反例 $P = \frac{-y}{x^2+y^2},\ Q = \frac{x}{x^2+y^2}$ 在 $\mathbb{R}^2 \setminus \{(0,0)\}$ 上处处满足 $\frac{\partial Q}{\partial x} = \frac{\partial P}{\partial y}$，但沿单位圆逆时针积分等于 $2\pi \neq 0$，因此在去心平面上不存在全局原函数（与路径无关不成立）。
2. **忽略边界正向（多连通区域内边界方向）**：对环形区域的内边界，正向应为**顺时针**（保证区域在行进方向左侧），直接写逆时针会差一个负号。
3. **奇点在边界上误用 Green 公式**：若奇点落在 $L$ 上（如分母含 $x^2+y^2$ 且曲线过原点），不能直接套用 Green 公式，需先用小圆弧隔离奇点并讨论极限。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

> 暂无已生成解答的关联真题。随着 `scripts/solve_questions.py` 逐步运行，这里会自动汇总引用本知识点的真题年份、学校、题号与一句话用法。

<!-- AUTO-QUESTIONS-END -->
