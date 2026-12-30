# Stolz 定理

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：施托尔茨公式 / 施托尔茨定理 / Stolz-Cesàro 定理 / Stolz公式

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

Stolz 定理是数列版的 L'Hospital 法则，用于求解 $\frac{*}{\infty}$ 型与 $\frac{0}{0}$ 型数列极限。

1. **$\frac{*}{\infty}$ 型（最常用）**：设数列 $\{x_n\}, \{y_n\}$ 满足：
   - $\{y_n\}$ 从某项起**严格单调递增**且 $\lim_{n\to\infty} y_n = +\infty$；
   - $\lim_{n\to\infty} \frac{x_n - x_{n-1}}{y_n - y_{n-1}} = L$（$L$ 可为有限数或 $\pm\infty$）。

   则 $\lim_{n\to\infty} \frac{x_n}{y_n} = L$。
2. **$\frac{0}{0}$ 型**：设 $\lim_{n\to\infty} x_n = \lim_{n\to\infty} y_n = 0$，且 $\{y_n\}$ 从某项起**严格单调递减**（或递增趋于 $0$），若 $\lim_{n\to\infty} \frac{x_n - x_{n-1}}{y_n - y_{n-1}} = L$，则 $\lim_{n\to\infty} \frac{x_n}{y_n} = L$。

**经典推论（Cauchy 均值定理）**：若 $a_n \to A$，则 $\frac{a_1 + a_2 + \dots + a_n}{n} \to A$；若 $a_n > 0$ 且 $a_n \to A$，则 $\sqrt[n]{a_1 a_2 \cdots a_n} \to A$（取对数即可）。

## 高频题型与解题套路

1. **和式型数列极限**：遇到 $\frac{\sum_{k=1}^n a_k}{b_n}$ 型（如 $\frac{1^p + 2^p + \dots + n^p}{n^{p+1}}$），直接分子分母作差，常用 Taylor 展开或等价无穷小求差分极限。
2. **隐式递推数列渐近分析（核心压轴题）**：如已知 $x_{n+1} = x_n - x_n^2$（易知 $x_n \to 0^+$），要求 $\lim_{n\to\infty} n x_n$ 或更高阶展开。技巧是**取倒数化为 $\frac{*}{\infty}$ 型**：
   $$\lim_{n\to\infty} n x_n = \lim_{n\to\infty} \frac{n}{1/x_n} = \lim_{n\to\infty} \frac{1}{\frac{1}{x_n} - \frac{1}{x_{n-1}}} = \lim_{n\to\infty} \frac{x_n x_{n-1}}{x_{n-1} - x_n} = 1.$$
   对于 $x_{n+1} = \sin x_n$，同理可得 $\lim \frac{1}{x_n^2} - \frac{1}{x_{n-1}^2} = \frac{1}{3}$，从而 $x_n \sim \sqrt{\frac{3}{n}}$。
3. **证明数列上下极限关系**：$\liminf \frac{x_n - x_{n-1}}{y_n - y_{n-1}} \le \liminf \frac{x_n}{y_n} \le \limsup \frac{x_n}{y_n} \le \limsup \frac{x_n - x_{n-1}}{y_n - y_{n-1}}$。

## 易错点与经典反例

1. **逆命题不成立**：$\lim \frac{x_n}{y_n}$ 存在，不能推出差分之比极限存在。反例：$x_n = (-1)^n,\ y_n = n$，则 $\frac{x_n}{y_n} \to 0$，但 $\frac{x_n - x_{n-1}}{y_n - y_{n-1}} = 2(-1)^n$ 振荡发散。
2. **忽视分母 $\{y_n\}$ 的严格单调性**：若 $y_n$ 虽趋于 $+\infty$ 但不单调（如 $y_n = n + (-1)^n$ 或含有振荡），Stolz 定理不能直接套用，有时会导致结论错误甚至分母差分出现 $0$。
3. **$\frac{0}{0}$ 型漏检 $x_n \to 0$ 和 $y_n \to 0$**：若 $y_n$ 严格单调但极限非 $0$（如 $y_n = 1 + 1/n \to 1$），不能套用 Stolz 定理。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **7** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 北京邮电大学 | 8 | 对对数序列与序号序列应用 Stolz 定理求商的极限 | [查看解析](/filter?id=2026-MA-BUPT-08) |
| 2026 | 华中师范大学 | 2 | 第 (1) 题即 Stolz 定理的证明，第 (2) 题用其由差分极限推出商的极限 | [查看解析](/filter?id=2026-MA-CCNU-02) |
| 2026 | 华中科技大学 | 7 | 由倒数平方的差分极限得到数列的渐近阶。 | [查看解析](/filter?id=2026-MA-HUST-07) |
| 2026 | 吉林大学 | 一-2 | 对取对数后的数列使用 Stolz 定理求极限。 | [查看解析](/filter?id=2026-MA-JLU-02) |
| 2026 | 江南大学 | 二-6 | 可用差分或增长阶估计处理分式极限，本质是确定幂和部分和的增长阶 | [查看解析](/filter?id=2026-MA-JNU-06) |
| 2026 | 湖南大学 | 8 | 利用收敛数列的算术平均极限等于原极限求第一问中的极限。 | [查看解析](/filter?id=2026-MA-HNU-08) |
| 2026 | 福建师范大学 | 6 | 由相邻倒数差趋于常数推出 n x_n 的极限 | [查看解析](/filter?id=2026-MA-FJNU-06) |

<!-- AUTO-QUESTIONS-END -->
