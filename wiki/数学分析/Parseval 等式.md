# Parseval 等式

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：帕塞瓦尔等式 / Bessel 不等式 / 贝塞尔不等式 / Riemann-Lebesgue 引理

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $f$ 是以 $2\pi$ 为周期且在 $[-\pi, \pi]$ 上平方可积（数学分析中常假设 Riemann 可积或 $f^2$ 可积）的函数，其 Fourier 系数为
$$a_n = \frac{1}{\pi}\int_{-\pi}^{\pi} f(x)\cos nx\,dx,\qquad b_n = \frac{1}{\pi}\int_{-\pi}^{\pi} f(x)\sin nx\,dx.$$

1. **Bessel 不等式**：对任何上述 $f$，有
   $$\frac{a_0^2}{2} + \sum_{n=1}^{\infty} (a_n^2 + b_n^2) \le \frac{1}{\pi}\int_{-\pi}^{\pi} f^2(x)\,dx.$$
2. **Riemann-Lebesgue 引理**：若 $f$ 在 $[a, b]$ 上可积（或绝对可积），则
   $$\lim_{\lambda \to +\infty} \int_a^b f(x)\sin(\lambda x)\,dx = \lim_{\lambda \to +\infty} \int_a^b f(x)\cos(\lambda x)\,dx = 0.$$
   特别地，Fourier 系数必满足 $\lim_{n\to\infty} a_n = \lim_{n\to\infty} b_n = 0$。
3. **Parseval 等式（封闭性方程）**：对任何 $2\pi$ 周期且在 $[-\pi, \pi]$ 上 Riemann 可积（更一般地 $L^2$）的函数 $f$，Bessel 不等式取等号：
   $$\frac{a_0^2}{2} + \sum_{n=1}^{\infty} (a_n^2 + b_n^2) = \frac{1}{\pi}\int_{-\pi}^{\pi} f^2(x)\,dx.$$
   在周期为 $2l$ 的区间 $[-l, l]$ 上，右端改为 $\frac{1}{l}\int_{-l}^{l} f^2(x)\,dx$。

## 高频题型与解题套路

1. **求数项级数和（尤其 $\sum \frac{1}{n^{2k}}$ 型）**：将多项式（如 $x, x^2, |x|$）在 $[-\pi, \pi]$ 上展开为 Fourier 级数，代入 Parseval 等式即可一次求出 $\sum \frac{1}{n^2} = \frac{\pi^2}{6},\ \sum \frac{1}{n^4} = \frac{\pi^4}{90}$ 等级数和。
2. **证明积分与 Fourier 系数的不等式（Wirtinger 不等式）**：若 $f \in C^1$、$2\pi$ 周期且 $\int_{-\pi}^{\pi} f(x)\,dx = 0$（即 $a_0 = 0$），因 $f'$ 的系数为 $nb_n, -na_n$ 且 $n^2 \ge 1$，由 Parseval 等式立得
   $$\int_{-\pi}^{\pi} f^2(x)\,dx \le \int_{-\pi}^{\pi} [f'(x)]^2\,dx.$$
3. **利用 Riemann-Lebesgue 引理求振荡积分极限**：通过分部积分或与阶梯函数/连续函数逼近结合，证明 $\lim_{n\to\infty} \int_a^b f(x)|\sin nx|\,dx = \frac{2}{\pi}\int_a^b f(x)\,dx$（将 $|\sin nx|$ 展开为 Fourier 级数或利用周期均值）。
4. **证明 Fourier 级数均方收敛**：$\lim_{N\to\infty}\int_{-\pi}^{\pi} [f(x) - S_N(x)]^2\,dx = 0$ 与 Parseval 等式互为等价。

## 易错点与经典反例

1. **漏掉 $a_0^2 / 2$ 中的系数 $1/2$ 或右端系数 $1/\pi$**：不同教材对 $a_0$ 定义不同（$\frac{1}{\pi}\int f$ 与 $\frac{1}{2\pi}\int f$），务必先确认 $a_0$ 定义再写 $\frac{a_0^2}{2}$ 还是 $a_0^2$。
2. **将 Bessel 不等式对“任意正交系”直接升级为 Parseval 等式**：只有在**完备**正交系（如三角函数系）下才有 Parseval 等式；若漏掉某些基函数（如只取 $\sin nx$ 而 $f$ 非奇函数），等式不成立，只能写 $\le$。
3. **误以为 $a_n, b_n \to 0$ 就能保证 Fourier 级数逐点收敛**：Riemann-Lebesgue 引理只是级数收敛的**必要条件**而非充分条件。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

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
| 2026 | 湘潭大学 | 8 | 配合傅里叶级数得到奇数倒数平方和 \(\pi^2/8\) | [查看解析](/filter?id=2026-MA-XTU-08) |
| 2026 | 电子科技大学 | 三-13 | 若该级数是某 Riemann 可积函数的 Fourier 级数，则系数平方和应有限，与 ∑1/(ln n)^2 发散矛盾 | [查看解析](/filter?id=2026-MA-UESTC-13) |

<!-- AUTO-QUESTIONS-END -->
