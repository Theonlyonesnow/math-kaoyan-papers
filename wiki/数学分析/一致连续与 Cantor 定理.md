# 一致连续与 Cantor 定理

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：一致连续 / Cantor 定理 / 康托定理

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $f: E \to \mathbb{R}$。
- **一致连续**：$\forall \varepsilon > 0,\ \exists \delta = \delta(\varepsilon) > 0$（**仅依赖于 $\varepsilon$，与点 $x, y$ 无关**），使得 $\forall x, y \in E$，只要 $|x - y| < \delta$，就有 $|f(x) - f(y)| < \varepsilon$。
- **不一致连续的否定刻画（序列判定）**：$f$ 在 $E$ 上不一致连续 $\iff \exists \varepsilon_0 > 0$ 及两列点 $\{x_n\}, \{y_n\} \subset E$，使得 $\lim_{n\to\infty} |x_n - y_n| = 0$，但 $|f(x_n) - f(y_n)| \ge \varepsilon_0$（$\forall n$）。
- **Cantor 定理**：若 $f$ 在**有界闭区间** $[a, b]$（或紧集 $K \subset \mathbb{R}^n$）上连续，则 $f$ 在 $[a, b]$ 上**一致连续**。

**常用拓展定理（开区间与无穷区间）**：
1. **有限开区间 $(a, b)$**：连续函数 $f$ 在 $(a, b)$ 上一致连续 $\iff$ 单侧极限 $f(a^+)$ 和 $f(b^-)$ 均存在且有限。
2. **无穷区间 $[a, +\infty)$**：若 $f$ 在 $[a, +\infty)$ 上连续且 $\lim_{x\to+\infty} f(x)$ 存在有限，则 $f$ 在 $[a, +\infty)$ 上一致连续。
3. **导数有界 / Lipschitz 条件**：若 $f$ 在区间 $I$ 上可导且 $|f'(x)| \le M$，则 $f$ 在 $I$ 上一致连续（由 Lagrange 中值定理立得）。

## 高频题型与解题套路

1. **证明在无穷区间上一致连续（分段粘合套路）**：若 $f$ 在 $[a, +\infty)$ 上连续且 $\lim_{x\to+\infty} f(x) = A$，先由极限定义取 $X > a$ 使 $x \ge X$ 时 $|f(x) - A| < \varepsilon/2$；再对闭区间 $[a, X+1]$ 用 Cantor 定理得 $\delta_1$；最后取 $\delta = \min\{\delta_1, 1\}$，覆盖 $x, y$ 分别落在 $[a, X+1]$ 或 $[X, +\infty)$ 的所有情形（多留出 $+1$ 是为了消除跨界点 $X$ 的缝隙）。
2. **证明一致连续但不满足极限存在条件（如 $f(x) = \sqrt{x}$ 或 $x + \sin x$）**：拆成两部分（如在 $[0, 1]$ 上 Cantor 定理，在 $[1, +\infty)$ 上导数有界），或直接用基本不等式 $|\sqrt{x} - \sqrt{y}| \le \sqrt{|x - y|}$。
3. **证明不一致连续**：构造满足 $x_n - y_n \to 0$ 但 $|f(x_n) - f(y_n)| \ge \varepsilon_0$ 的点列：
   - 震荡函数（如 $\sin(x^2), \sin(1/x)$）：分别取波峰与波谷对应的点列；
   - 增长过快函数（如 $x^2, e^x$）：取 $x_n = n + \frac{1}{n},\ y_n = n$。
4. **一致连续的性质应用**：一致连续函数将 **Cauchy 列映为 Cauchy 列**（因此能唯一连续延拓到集合的闭包 $\overline{E}$ 上），并把有界集映为有界集。

## 易错点与经典反例

1. **一致连续 $\nRightarrow$ 导数有界，也 $\nRightarrow$ Lipschitz 连续**：反例 $f(x) = \sqrt{x}$ 在 $[0, 1]$ 上连续故一致连续，但 $f'(x) = \frac{1}{2\sqrt{x}}$ 在 $0^+$ 无界。
2. **无穷区间上一致连续 $\nRightarrow \lim_{x\to+\infty} f(x)$ 存在，也 $\nRightarrow$ 函数有界**：反例 $f(x) = \sin x$（一致连续且有界，无极限）和 $f(x) = x$（一致连续，无界）。
3. **两个一致连续函数的乘积未必一致连续**：反例 $f(x) = g(x) = x$ 在 $\mathbb{R}$ 上均一致连续，但 $f(x)g(x) = x^2$ 在 $\mathbb{R}$ 上不一致连续（若限定在有界集上则成立，因一致连续函数在有界集上有界）。
4. **粘合区间时忘记重叠裕量**：证 $[a, +\infty)$ 一致连续时，若只分成 $[a, X]$ 和 $[X, +\infty)$ 而不留重叠部分 $[a, X+1]$，在讨论 $x < X < y$ 且 $|x - y| < \delta$ 时需额外用三角不等式过渡到端点 $X$（两种写法均可，留裕量更不容易漏掉边界）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

> 暂无已生成解答的关联真题。随着 `scripts/solve_questions.py` 逐步运行，这里会自动汇总引用本知识点的真题年份、学校、题号与一句话用法。

<!-- AUTO-QUESTIONS-END -->
