# Cauchy 收敛准则

> 所属科目：数学分析 · 状态：`AI 初稿`

> 常见别名：柯西收敛准则 / 柯西准则 / Cauchy 准则

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

Cauchy 收敛准则刻画了实数域 $\mathbb{R}$ 完备性的内在特征，无需事先知道极限值即可判定收敛性。

1. **数列版**：数列 $\{x_n\}$ 收敛 $\iff$ $\forall \varepsilon > 0,\ \exists N \in \mathbb{N}$，当 $m, n > N$ 时，有 $|x_m - x_n| < \varepsilon$；等价写法为当 $n > N$ 时，对任意 $p \in \mathbb{N}^*$，有 $|x_{n+p} - x_n| < \varepsilon$。
2. **函数极限版**：$\lim_{x \to x_0} f(x)$ 存在 $\iff$ $\forall \varepsilon > 0,\ \exists \delta > 0$，当 $0 < |x' - x_0| < \delta,\ 0 < |x'' - x_0| < \delta$ 时，有 $|f(x') - f(x'')| < \varepsilon$（$x \to \infty$、单侧极限同理）。
3. **数项级数版**：$\sum_{n=1}^{\infty} a_n$ 收敛 $\iff$ $\forall \varepsilon > 0,\ \exists N$，当 $n > N$ 及 $\forall p \in \mathbb{N}^*$ 时，有 $\left|\sum_{k=n+1}^{n+p} a_k\right| < \varepsilon$。
4. **函数项级数一致收敛版**：$\sum_{n=1}^{\infty} u_n(x)$ 在 $E$ 上一致收敛 $\iff$ $\forall \varepsilon > 0,\ \exists N$，当 $n > N$ 及 $\forall p \in \mathbb{N}^*$ 时，对一切 $x \in E$ 都有 $\left|\sum_{k=n+1}^{n+p} u_k(x)\right| < \varepsilon$。
5. **反常积分版**：$\int_a^{+\infty} f(x)\,dx$ 收敛 $\iff$ $\forall \varepsilon > 0,\ \exists M > a$，当 $A', A'' > M$ 时，有 $\left|\int_{A'}^{A''} f(x)\,dx\right| < \varepsilon$。

## 高频题型与解题套路

1. **证明数列收敛（尤其是非单调递推）**：当 $|x_{n+1} - x_n| \le q|x_n - x_{n-1}|$（$0 < q < 1$）或 $|x_{n+1} - x_n| \le c_n$（$\sum c_n$ 收敛）时，用三角不等式放缩：
   $$|x_{n+p} - x_n| \le \sum_{k=n}^{n+p-1} |x_{k+1} - x_k| \le \frac{q^n}{1-q}|x_1 - x_0| \to 0.$$
2. **证明发散 / 不一致收敛（否定表述）**：写出逻辑否定，即 $\exists \varepsilon_0 > 0,\ \forall N,\ \exists n > N, p \in \mathbb{N}^*$ 使得 $|x_{n+p} - x_n| \ge \varepsilon_0$。常取 $p = n$，如证明调和级数发散时取 $\sum_{k=n+1}^{2n} \frac{1}{k} \ge \frac{n}{2n} = \frac{1}{2}$。
3. **函数极限存在性（证明右极限或一致连续延拓）**：若 $f$ 在 $(a, b)$ 上一致连续，则由 Cauchy 准则可立即推出 $\lim_{x \to a^+} f(x)$ 与 $\lim_{x \to b^-} f(x)$ 均存在且有限。
4. **反常积分收敛与发散**：处理 $\int_1^{+\infty} \frac{\sin x}{x}\,dx$ 或发散证明时，在 $[2k\pi, (2k+1)\pi]$ 等半周期区间上构造积分下界。

## 易错点与经典反例

1. **将“任意 $p$”误当成“固定 $p=1$”**：$|x_{n+1} - x_n| \to 0$ 不能推出 $\{x_n\}$ 收敛。经典反例：$x_n = \sum_{k=1}^n \frac{1}{k}$ 或 $x_n = \ln n$ 或 $x_n = \sin(\ln n)$，均有 $x_{n+1} - x_n \to 0$，但数列发散。
2. **忽略空间完备性**：在有理数集 $\mathbb{Q}$ 中 Cauchy 准则不成立。例如 $x_n = (1 + 1/n)^n$ 是 $\mathbb{Q}$ 中的 Cauchy 列，但在 $\mathbb{Q}$ 中无极限。
3. **函数项一致收敛中 $N$ 依赖 $x$**：若把“对一切 $x \in E$”放在 $\exists N$ 之前，退化为逐点收敛准则。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **16** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 上海财经大学 | 二-8 | 利用像列为 Cauchy 数列且含常数子列，确定其极限并推出序列连续性。 | [查看解析](/filter?id=2026-MA-SUFE-08) |
| 2026 | 东华大学 | 二 | 作为 p 级数收敛的判别依据，说明平方递推中的二阶误差有界 | [查看解析](/filter?id=2026-MA-DHU-06) |
| 2026 | 中国地质大学（武汉） | 一-4-(1) | 通过比较判别法说明级数通项不小于调和级数对应项，从而判定发散 | [查看解析](/filter?id=2026-MA-CUG-04-01) |
| 2026 | 北京工业大学 | 1 | 用部分和差分的尾项估计验证数列满足 Cauchy 收敛准则并判断收敛。 | [查看解析](/filter?id=2026-MA-BJUT-01) |
| 2026 | 北京工业大学 | 6 | 第二问用余项不趋于零说明非一致收敛。 | [查看解析](/filter?id=2026-MA-BJUT-06) |
| 2026 | 华东师范大学 | 二-9 | 利用一致 Cauchy 准则判断对角线子列一致收敛 | [查看解析](/filter?id=2026-MA-ECNU-09) |
| 2026 | 华东理工大学 | 1 | 基本数列的定义以及收敛数列必为基本数列的等价性 | [查看解析](/filter?id=2026-MA-ECUST-01) |
| 2026 | 华中师范大学 | 3 | 由函数增量可任意小推出左右极限 f(a+0)、f(b-0) 存在。 | [查看解析](/filter?id=2026-MA-CCNU-03) |
| 2026 | 华中师范大学 | 6 | 正项级数与反常积分审敛的理论基础 | [查看解析](/filter?id=2026-MA-CCNU-06) |
| 2026 | 大连理工大学 | 三-5 | 由反常积分收敛导出尾部积分任意小，与区间贡献累计矛盾 | [查看解析](/filter?id=2026-MA-DLUT-05-2) |
| 2026 | 大连理工大学 | 一-10 | 该命题混淆了固定步长差趋于零与 Cauchy 准则要求的一致步长控制。 | [查看解析](/filter?id=2026-MA-DLUT-10) |
| 2026 | 安徽大学 | 3 | 利用广义积分收敛的 Cauchy 准则，与函数在小区间上的固定增量产生矛盾 | [查看解析](/filter?id=2026-MA-AHU-03) |
| 2026 | 安徽大学 | 6 | 用一致收敛的 Cauchy 准则估计级数尾和 | [查看解析](/filter?id=2026-MA-AHU-06) |
| 2026 | 福州大学 | 3 | 对反常积分使用 Cauchy 收敛准则，推出任意远处小区间上的积分绝对值应任意小，从而产生矛盾。 | [查看解析](/filter?id=2026-MA-FZU-03) |
| 2026 | 长安大学 | 二-9 | 由反常积分收敛得到充分远区间上的积分增量任意小 | [查看解析](/filter?id=2026-MA-CHD-09) |
| 2026 | 首都师范大学 | 11 | 由反常积分收敛推出任意远尾区间上的积分趋于零 | [查看解析](/filter?id=2026-MA-CNU-11) |

<!-- AUTO-QUESTIONS-END -->
