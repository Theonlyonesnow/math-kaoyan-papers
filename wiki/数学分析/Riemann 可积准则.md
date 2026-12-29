# Riemann 可积准则

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：黎曼可积 / Darboux 和 / 达布和 / 可积性准则 / 勒贝格可积准则

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $f$ 在闭区间 $[a, b]$ 上**有界**。对分割 $T: a = x_0 < x_1 < \dots < x_n = b$，记 $\Delta x_i = x_i - x_{i-1}$，$\omega_i = M_i - m_i$ 为子区间振幅（$M_i = \sup_{I_i} f,\ m_i = \inf_{I_i} f$），Darboux 上和与下和为 $U(T) = \sum M_i \Delta x_i,\ L(T) = \sum m_i \Delta x_i$。

以下条件等价（均为 $f \in R[a, b]$ 的充要条件）：
1. **Darboux 准则（第一充要条件）**：$\forall \varepsilon > 0,\ \exists$ 分割 $T$，使得
   $$U(T) - L(T) = \sum_{i=1}^n \omega_i \Delta x_i < \varepsilon.$$
2. **第二充要条件（振幅控制）**：$\forall \varepsilon > 0,\ \forall \eta > 0,\ \exists$ 分割 $T$，使得振幅 $\omega_i \ge \varepsilon$ 的那些小区间总长度 $\sum_{\omega_i \ge \varepsilon} \Delta x_i < \eta$。
3. **Lebesgue 可积准则**：$f$ 在 $[a, b]$ 上有界，且其**不连续点集为零测集**（可被总长度任意小的可数个开区间覆盖）。

**常见充分条件**：连续函数、单调函数、有界且只有有限个（甚至可数个且聚点有限个）间断点的函数均 Riemann 可积。

## 高频题型与解题套路

1. **证明某函数可积（如 Riemann 函数）**：优先用第二充要条件或 Darboux 准则。对 $\varepsilon > 0$，找出所有满足 $\omega_i \ge \varepsilon$ 的“坏点”（如 Riemann 函数中分母 $q \le 1/\varepsilon$ 的有理点，只有有限个），用总长 $< \eta$ 的小区间盖住；其余“好区间”上 $\omega_i < \varepsilon$，总贡献 $\le \varepsilon(b-a)$。
2. **证明复合函数可积（$g \circ f$）**：当 $f \in R[a, b]$ 且 $g$ 在 $f$ 值域闭包上连续时，利用 $g$ 的一致连续性控制振幅（将“好区间”与“坏区间”拆开估计），证明 $g(f) \in R[a, b]$；由此立得 $|f|, f^2, f \cdot g$ 可积。
3. **证明函数不可积**：构造分割说明无论分割多细，总有 $U(T) - L(T) \ge c > 0$（如 Dirichlet 函数），或证明其间断点集测度大于 $0$。
4. **Darboux 上下积分逼近**：在证明中需要“取上/下极限或阶梯函数夹逼”时，由定义存在单调阶梯函数 $\varphi(x) \le f(x) \le \psi(x)$ 使 $\int_a^b (\psi - \varphi)\,dx < \varepsilon$。

## 易错点与经典反例

1. **复合函数顺序颠倒不保可积性**：若 $f$ 连续、$g$ 可积，复合函数 $g \circ f$ **未必**可积！反例：取 $g$ 为 Riemann 函数（可积），$f$ 为某种在 Cantor 集或稠密点集上取值微妙的连续函数，更经典的简化反例是取 $g(x) = \mathbf{1}_{\{0\}}(x)$（仅一点间断，可积），$f$ 为在 $[0,1]$ 上零点集测度为正的 Cantor 变体连续函数，或者 $f(x) = 0$ 时简单，令 $g$ 为在 $0$ 间断的指示函数、$f(x) = \text{Smith-Volterra-Cantor 集的距离函数}$，则 $g(f(x))$ 为肥 Cantor 集指示函数，间断点集测度 $>0$，不可积！
2. **忽视“有界”前提**：Riemann 可积必有界；若题目问 $f$ 是否可积，先检查是否有界（如 $1/x$ 在 $(0,1]$ 上无界，不是 Riemann 可积，只能讨论反常积分）。
3. **误以为可数个间断点一定不可积或一定可积**：Riemann 函数有可数个间断点却可积；但在 $[0,1]$ 上把有理点间断的振幅保持为 $1$（Dirichlet 函数），同样可数个间断点（其实处处间断）就不可积。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

> 暂无已生成解答的关联真题。随着 `scripts/solve_questions.py` 逐步运行，这里会自动汇总引用本知识点的真题年份、学校、题号与一句话用法。

<!-- AUTO-QUESTIONS-END -->
