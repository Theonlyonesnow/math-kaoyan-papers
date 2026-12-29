# Dirichlet 与 Abel 判别法

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：狄利克雷判别法 / 阿贝尔判别法 / Dirichlet 判别法 / Abel 判别法

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

两类判别法的统一根基是 **Abel 变换（分部求和法）** 与积分中的 **分部积分 / 第二积分中值定理**。

1. **数项级数 $\sum a_n b_n$**：
   - **Dirichlet 判别法**：若部分和 $A_n = \sum_{k=1}^n a_k$ 有界，且 $\{b_n\}$ 单调趋于 $0$，则 $\sum a_n b_n$ 收敛。
   - **Abel 判别法**：若 $\sum a_n$ 收敛，且 $\{b_n\}$ 单调有界，则 $\sum a_n b_n$ 收敛。
2. **函数项级数 $\sum a_n(x) b_n(x)$ 在集合 $E$ 上的一致收敛性**：
   - **Dirichlet**：部分和 $A_n(x)$ 在 $E$ 上**一致有界**（$\exists M, |A_n(x)| \le M$），且 $\{b_n(x)\}$ 对每个 $x$ 关于 $n$ 单调、在 $E$ 上**一致趋于 $0$**。
   - **Abel**：$\sum a_n(x)$ 在 $E$ 上**一致收敛**，且 $\{b_n(x)\}$ 对每个 $x$ 关于 $n$ 单调、在 $E$ 上**一致有界**。
3. **无穷限反常积分 $\int_a^{+\infty} f(x)g(x)\,dx$**：
   - **Dirichlet**：$\int_a^A f(x)\,dx$ 对一切 $A \ge a$ 有界（或一致有界），$g(x)$ 单调趋于 $0$（或一致趋于 $0$）。
   - **Abel**：$\int_a^{+\infty} f(x)\,dx$ 收敛（或一致收敛），$g(x)$ 单调有界（或一致有界）。

## 高频题型与解题套路

1. **含振荡因子的条件收敛与一致收敛**：见到 $\sin nx, \cos nx, (-1)^n, \sin x, \cos x$ 时优先拆为 $a_n$（部分和有界），常用三角求和恒等式：
   $$\left|\sum_{k=1}^n \sin kx\right| \le \frac{1}{\sin(x/2)},\quad \left|\sum_{k=1}^n \cos kx\right| \le \frac{1}{\sin(x/2)}\quad (x \notin 2\pi\mathbb{Z}).$$
2. **单调因子验证技巧**：若 $b_n(x)$ 复杂，可求导或取对数验证其关于 $n$（或 $x$）的最终单调性（只需从某项 $N$ 之后单调即可）。
3. **乘积多因子拆分**：如 $\sum \frac{\sin nx}{n^\alpha} \ln(1 + \frac{1}{n})$，把已收敛的部分划给 Abel，把有界振荡部分划给 Dirichlet；也可利用单调有界函数 $g(x) = c - h(x)$（$h \downarrow 0$）实现 Abel 与 Dirichlet 的互推。
4. **Abel 第二定理（幂级数端点）**：若 $\sum a_n$ 收敛，则 $\sum a_n x^n$ 在 $[0, 1]$ 上一致收敛（取 $b_n(x) = x^n$，在 $[0, 1]$ 上单调且 $0 \le x^n \le 1$，直接用 Abel 判别法）。

## 易错点与经典反例

1. **遗漏“一致”二字**：在一致收敛判别中，Dirichlet 要求部分和**一致**有界且 $b_n$ **一致**趋于 $0$；Abel 要求 $b_n$ **一致**有界（不能仅逐点有界）。
2. **忽视 $b_n(x)$ 单调性**：去掉单调性后 Dirichlet/Abel 均失效。反例：数项级数取 $a_n = (-1)^n,\ b_n = \frac{(-1)^n}{n}$，则 $A_n$ 有界且 $b_n \to 0$，但 $\sum a_n b_n = \sum \frac{1}{n}$ 发散。
3. **混淆反常积分与级数的单调条件**：对于 $\int_0^{+\infty} \frac{\sin x}{\sqrt{x} + \sin x}\,dx$，不能直接套 Dirichlet，因为分母非单调；需做有理化拆项：
   $$\frac{\sin x}{\sqrt{x}+\sin x} = \frac{\sin x}{\sqrt{x}} - \frac{\sin^2 x}{\sqrt{x}(\sqrt{x}+\sin x)},$$
   前项用 Dirichlet 收敛，后项与 $\frac{\sin^2 x}{x}$ 同阶而发散，整体发散！

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 北京师范大学 | 4 | 对余下的交错级数作符号判断与余项估计 | [查看解析](/filter?id=2026-MA-BNU-04) |

<!-- AUTO-QUESTIONS-END -->
