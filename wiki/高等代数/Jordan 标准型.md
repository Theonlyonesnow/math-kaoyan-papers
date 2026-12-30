# Jordan 标准型

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：若尔当标准型 / 若当标准型 / 约当标准型 / Jordan 块

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $A \in M_n(\mathbb{C})$（或特征值全在数域 $P$ 中）。

1. **Jordan 块**：形如
   $$J_k(\lambda_0) = \begin{pmatrix} \lambda_0 & 1 & & \\ & \lambda_0 & \ddots & \\ & & \ddots & 1 \\ & & & \lambda_0 \end{pmatrix}_{k \times k}$$
   的矩阵称为特征值为 $\lambda_0$ 的 $k$ 阶 Jordan 块。
2. **Jordan 标准型定理**：复数域上任意 $n$ 阶矩阵 $A$ 都相似于一个分块对角阵 $J = \operatorname{diag}(J_{k_1}(\lambda_1), \dots, J_{k_s}(\lambda_s))$，且在不计块排列顺序的意义下**唯一**。
3. **Jordan 块个数与各阶数的精确计数公式**：
   对特征值 $\lambda_0$，记 $r_m = \operatorname{rank}\big((\lambda_0 I_n - A)^m\big)$（约定 $r_0 = n$）。则：
   - 特征值 $\lambda_0$ 对应的 **Jordan 块总个数** $= n - r_1 = \dim \ker(\lambda_0 I - A)$（即几何重数）；
   - **阶数 $\ge m$** 的 $\lambda_0$-Jordan 块个数 $= r_{m-1} - r_m$；
   - **阶数恰好等于 $m$** 的 $\lambda_0$-Jordan 块个数 $= (r_{m-1} - r_m) - (r_m - r_{m+1}) = r_{m-1} - 2r_m + r_{m+1}$。
   （直观理解：每个块 $J_k(\lambda_0)$ 在 $(\lambda_0 I - A)^m$ 中贡献 $\min(m, k)$ 个零度，差分即得块数！）
4. **与初等因子的对应**：$A$ 的每个 Jordan 块 $J_k(\lambda_0)$ 一一对应 $\lambda I_n - A$ 在 $\mathbb{C}[\lambda]$ 上的一个初等因子 $(\lambda - \lambda_0)^k$。

## 高频题型与解题套路

1. **由秩序列 / 最小多项式 / 特征多项式求 Jordan 标准型**：
   - 已知 $f_A(\lambda)$ 得每个特征值 $\lambda_i$ 的**所有块阶数之和**（代数重数 $a_i$）；
   - 已知 $m_A(\lambda)$ 得每个特征值 $\lambda_i$ 的**最大块阶数**；
   - 已知 $r_m = \operatorname{rank}((\lambda_i I - A)^m)$ 用差分公式 $r_{m-1} - 2r_m + r_{m+1}$ 直接算出每种阶数的块个数。
2. **求相似变换矩阵 $P$（满足 $P^{-1}AP = J$）**：
   - 对每个 $k$ 阶块 $J_k(\lambda_0)$，寻找一条 **Jordan 链** $v_1, v_2, \dots, v_k$：
     $$(A - \lambda_0 I) v_1 = 0, \quad (A - \lambda_0 I) v_2 = v_1, \quad \dots, \quad (A - \lambda_0 I) v_k = v_{k-1}.$$
   - 实战口诀：**从顶向下找**——先在 $\ker(A - \lambda_0 I)^k \setminus \ker(A - \lambda_0 I)^{k-1}$ 中选链头 $v_k$，然后依次左乘 $(A - \lambda_0 I)$ 得到 $v_{k-1}, \dots, v_1$（确保各链的 $v_1$ 线性无关即可保证全组向量线性无关）。
3. **证明 $A$ 与 $A^T$ 相似**：
   - 只需证单个 Jordan 块 $J_k(\lambda_0) \sim J_k(\lambda_0)^T$，用反向置换矩阵 $S$（副对角线全为 $1$）计算即得 $S^{-1} J_k(\lambda_0) S = J_k(\lambda_0)^T$。
4. **求 Jordan 块的高次幂与矩阵函数（如 $e^{tA}$）**：
   - 写 $J_k(\lambda_0) = \lambda_0 I_k + N_k$（$N_k^k = 0$，且 $\lambda_0 I_k$ 与 $N_k$ 交换），用二项式定理或指数幂级数展开：
     $$J_k(\lambda_0)^m = \sum_{j=0}^{\min(m, k-1)} \binom{m}{j} \lambda_0^{m-j} N_k^j, \qquad e^{t J_k(\lambda_0)} = e^{\lambda_0 t} \sum_{j=0}^{k-1} \frac{t^j}{j!} N_k^j.$$
5. **用 Jordan 标准型证明一般性矩阵命题**（如 $A^m$ 的迹/秩、幂零阵指数、$f(A)$ 的 Jordan 块、可对角化阵在复矩阵中稠密等）。

## 易错点与经典反例

1. **误以为 $J_k(\lambda_0)^2$ 的 Jordan 块阶数不变**：
   - 当 $\lambda_0 \neq 0$ 时，$J_k(\lambda_0)^2 \sim J_k(\lambda_0^2)$（块结构不变）；
   - 当 **$\lambda_0 = 0$** 时，$(J_k(0))^2$ 会**分裂**成两个阶数约为 $k/2$ 的 Jordan 块（例如 $k = 3$ 分裂为 $J_2(0) \oplus J_1(0)$）！
2. **用错差分公式的边界 $r_0$**：公式中 $r_0 = \operatorname{rank}(I_n) = n$，千万别写成 $0$。检验技巧：所有块阶数乘以各自个数再求和，必须等于该特征值的代数重数 $a_i$。
3. **写 Jordan 链时列向量排反了**：若 $P = (v_1, v_2, \dots, v_k)$ 且 $A v_1 = \lambda_0 v_1,\ A v_2 = v_1 + \lambda_0 v_2$，则 $P^{-1}AP$ 是**上三角** Jordan 块（$1$ 在主对角线上方）；若把 $(v_k, \dots, v_1)$ 倒排，得到的是下三角 Jordan 块。
4. **实矩阵在 $\mathbb{R}$ 上未必有 Jordan 标准型**：必须所有特征值都属于基域 $P$（特别是 $\mathbb{C}$ 上恒存在）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **25** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 东华大学 | 5 | 由幂零部分 N 的幂零指数确定 Jordan 块并求相似变换矩阵。 | [查看解析](/filter?id=2026-HA-DHU-05) |
| 2026 | 中国矿业大学（北京） | 一-7 | 由特征值、几何重数及广义特征向量链确定 Jordan 标准形与对应基。 | [查看解析](/filter?id=2026-HA-CUMTB-07) |
| 2026 | 北京理工大学 | 一-7 | 由特征多项式和最小多项式确定各特征值对应的 Jordan 块分拆 | [查看解析](/filter?id=2026-HA-BIT-07) |
| 2026 | 北京理工大学 | 二-14 | 用属于同一特征值的 Jordan 块个数刻画几何重数，并把最大块阶数用于确定最小多项式的指数。 | [查看解析](/filter?id=2026-HA-BIT-14) |
| 2026 | 华东师范大学 | 一-3 | 复矩阵的相似类由各特征值的 Jordan 块大小分拆唯一确定。 | [查看解析](/filter?id=2026-HA-ECNU-03) |
| 2026 | 华中师范大学 | 二-9 | 利用幂零矩阵的幂零性计算 ad_A 的高次幂，证明其为幂零变换。 | [查看解析](/filter?id=2026-HA-CCNU-09) |
| 2026 | 华中师范大学 | 二-12 | 根据幂零指数与秩确定零特征值对应的 Jordan 块结构 | [查看解析](/filter?id=2026-HA-CCNU-12) |
| 2026 | 华中科技大学 | 5 | 用零特征值的 Jordan 块大小判断矩阵有理函数的极限是否存在 | [查看解析](/filter?id=2026-HA-HUST-05) |
| 2026 | 合肥工业大学 | 6 | 按 2 阶 Jordan 标准型分类求中心化子的维数 | [查看解析](/filter?id=2026-HA-HFUT-06) |
| 2026 | 合肥工业大学 | 8 | 结论实质是幂零指数不超过 2 的变换的 Jordan 标准形 | [查看解析](/filter?id=2026-HA-HFUT-08) |
| 2026 | 合肥工业大学 | 10 | 根据最小多项式中各线性因子的指数确定 Jordan 块的最大阶数。 | [查看解析](/filter?id=2026-HA-HFUT-10) |
| 2026 | 吉林大学 | 4 | 由幂零指数为 n 确定 A 只有一个 n 阶 Jordan 块 | [查看解析](/filter?id=2026-AG-JLU-04) |
| 2026 | 哈尔滨工业大学 | 4 | 平方为零矩阵的幂零 Jordan 块阶数不超过 2 | [查看解析](/filter?id=2026-HA-HIT-04) |
| 2026 | 哈尔滨工业大学 | 6 | B 是 A 的有理函数，函数演算下特征值按同一函数对应 | [查看解析](/filter?id=2026-HA-HIT-06) |
| 2026 | 复旦大学 | 17 | 用负实特征值对应 Jordan 块的大小与个数刻画实矩阵方根的存在性 | [查看解析](/filter?id=2026-AD-FDU-17) |
| 2026 | 大连理工大学 | 一-3 | 可对角化矩阵的 Jordan 标准形为对角矩阵，对角元即全部特征值 | [查看解析](/filter?id=2026-HA-DLUT-03) |
| 2026 | 安徽大学 | 一-6 | 由零特征值的 Jordan 块个数与阶数判断矩阵的秩。 | [查看解析](/filter?id=2026-HA-AHU-06) |
| 2026 | 安徽大学 | 三-14 | 由幂零矩阵的秩与核维数确定 Jordan 块的块数和大小 | [查看解析](/filter?id=2026-HA-AHU-14) |
| 2026 | 江南大学 | 二-9 | 利用 A 相似于单个 Jordan 块 I_n+J(0,n)，取标准循环向量构造所需向量。 | [查看解析](/filter?id=2026-HA-JNU-09) |
| 2026 | 河海大学 | 一-5 | 由条件确定特征值 $a$ 的几何重数为 1，从而确定对应的 Jordan 块个数与阶数 | [查看解析](/filter?id=2026-HA-HHU-05) |
| 2026 | 福州大学 | 二-8 | 由幂零指数和块数确定 Jordan 块的大小与个数。 | [查看解析](/filter?id=2026-HA-FZU-08) |
| 2026 | 福州大学 | 二-10 | 实矩阵复相似时复 Jordan 型相同，从而实 Jordan 型也相同。 | [查看解析](/filter?id=2026-HA-FZU-10) |
| 2026 | 重庆统考 | 一-8 | 由各特征值对应的初等因子确定 Jordan 块的大小与个数 | [查看解析](/filter?id=2026-HA-CQTK-08) |
| 2026 | 长安大学 | 一-14 | 由特征值的几何重数确定 Jordan 块结构 | [查看解析](/filter?id=2026-HA-CHD-14) |
| 2026 | 首都师范大学 | 8 | 由若尔当块的结构确定特征子空间维数，并判断 A 与 A^2 的相似性 | [查看解析](/filter?id=2026-HA-CNU-08) |

<!-- AUTO-QUESTIONS-END -->
