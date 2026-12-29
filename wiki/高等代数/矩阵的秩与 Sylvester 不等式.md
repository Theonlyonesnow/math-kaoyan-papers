# 矩阵的秩与 Sylvester 不等式

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：Sylvester 不等式 / 西尔维斯特不等式 / Frobenius 不等式 / 秩不等式

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设矩阵尺寸均满足乘法或加法要求。

1. **基本秩等式与不等式**：
   - **子加性**：$|\operatorname{rank}(A) - \operatorname{rank}(B)| \le \operatorname{rank}(A \pm B) \le \operatorname{rank}(A) + \operatorname{rank}(B)$；
   - **乘积上界**：$\operatorname{rank}(AB) \le \min\{\operatorname{rank}(A), \operatorname{rank}(B)\}$；
   - **满秩不改变秩**：若 $P, Q$ 可逆，则 $\operatorname{rank}(PAQ) = \operatorname{rank}(A)$；
   - **实矩阵**：$\operatorname{rank}(A^T A) = \operatorname{rank}(AA^T) = \operatorname{rank}(A)$（复矩阵用 $A^H A$）。
2. **Sylvester 秩不等式**：设 $A$ 为 $m \times n$，$B$ 为 $n \times s$，则
   $$\operatorname{rank}(A) + \operatorname{rank}(B) - n \le \operatorname{rank}(AB).$$
   特例：若 $AB = 0$，则 $\operatorname{rank}(A) + \operatorname{rank}(B) \le n$。
3. **Frobenius 秩不等式**：设 $A, B, C$ 使 $ABC$ 有意义，则
   $$\operatorname{rank}(AB) + \operatorname{rank}(BC) \le \operatorname{rank}(B) + \operatorname{rank}(ABC).$$
   （取 $B = I_n$ 即退化为 Sylvester 不等式。）
4. **满秩分解**：若 $A$ 为 $m \times n$ 且 $\operatorname{rank}(A) = r > 0$，则存在列满秩阵 $F_{m \times r}$ 与行满秩阵 $G_{r \times n}$ 使 $A = FG$。

## 高频题型与解题套路

1. **证明矩阵等式 / 秩不等式（三件套）**：
   - **线性映射维数公式法（最稳妥）**：如证 Frobenius 不等式，把 $A, B, C$ 看作线性映射，比较 $\ker A$ 与 $\operatorname{Im}(BC) \subseteq \operatorname{Im}(B)$ 的交集维数：
     $$\operatorname{rank}(BC) - \operatorname{rank}(ABC) = \dim(\ker A \cap \operatorname{Im}(BC)) \le \dim(\ker A \cap \operatorname{Im}(B)) = \operatorname{rank}(B) - \operatorname{rank}(AB),$$
     移项即得 $\operatorname{rank}(AB) + \operatorname{rank}(BC) \le \operatorname{rank}(B) + \operatorname{rank}(ABC)$。
   - **分块打洞法**：如证 Sylvester 不等式，对分块矩阵 $\begin{pmatrix} I_n & B \\ A & 0 \end{pmatrix}$ 分别利用秩的下界与初等块变换消元（左乘 $\begin{pmatrix} I_n & 0 \\ -A & I_m \end{pmatrix}$ 化为 $\begin{pmatrix} I_n & B \\ 0 & -AB \end{pmatrix}$）。
2. **秩一矩阵与幂等矩阵的秩**：
   - 若 $A^2 = A$（幂等阵），则 $\operatorname{rank}(A) + \operatorname{rank}(I - A) = n$，且 $\operatorname{rank}(A) = \operatorname{tr}(A)$；
   - 一般地，若 $A^2 = I$（对合阵），则 $\operatorname{rank}(I + A) + \operatorname{rank}(I - A) = n$；
   - 推论（直和判别）：若 $A_1 + \dots + A_k = I_n$ 且 $\sum_{i=1}^k \operatorname{rank}(A_i) = n$，则每个 $A_i$ 幂等且 $A_i A_j = 0$ ($i \neq j$)。
3. **证明 $\operatorname{rank}(A^k) = \operatorname{rank}(A^{k+1})$ 稳定化**：
   对任意 $n$ 阶阵 $A$，有下降链 $\operatorname{rank}(A) \ge \operatorname{rank}(A^2) \ge \dots \ge \operatorname{rank}(A^n) = \operatorname{rank}(A^{n+1}) = \dots$，且一旦在某处 $\operatorname{rank}(A^k) = \operatorname{rank}(A^{k+1})$，往后全部相等（可用 Frobenius 不等式取 $A, A^{k-1}, A$ 证 $\operatorname{rank}(A^k) - \operatorname{rank}(A^{k+1}) \ge \operatorname{rank}(A^{k+1}) - \operatorname{rank}(A^{k+2})$）。
4. **Sylvester 等号成立条件**：$\operatorname{rank}(A) + \operatorname{rank}(B) - n = \operatorname{rank}(AB) \iff \ker A + \operatorname{Im} B = \mathbb{F}^n$。

## 易错点与经典反例

1. **复矩阵误用 $\operatorname{rank}(A^T A) = \operatorname{rank}(A)$**：
   - 反例：$A = \begin{pmatrix} 1 & i \end{pmatrix}$，$\operatorname{rank}(A) = 1$，但 $A^T A = \begin{pmatrix} 1 & i \\ i & -1 \end{pmatrix}$？不，$A A^T = (1 + i^2) = (0)$，秩为 $0 \neq 1$！在复数域上必须使用共轭转置 $A^H$，即 $\operatorname{rank}(A^H A) = \operatorname{rank}(A)$。
2. **混淆 $AB = 0$ 的推论**：若 $AB = 0$，只能得到 $\operatorname{rank}(A) + \operatorname{rank}(B) \le n$（$n$ 是 $A$ 的列数 / $B$ 的行数），不能错用成 $A$ 的行数。
3. **$\operatorname{rank}(A + B) = \operatorname{rank}(A) + \operatorname{rank}(B)$ 的等价条件**：不仅需要 $\operatorname{Im} A \cap \operatorname{Im} B = \{0\}$，**同时**还需要 $\operatorname{Im} A^T \cap \operatorname{Im} B^T = \{0\}$（即行空间和列空间都是直和）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **10** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 北京工业大学 | 2 | 利用秩—零化度确定齐次解空间为一维。 | [查看解析](/filter?id=2026-HA-BJUT-02) |
| 2026 | 北京工业大学 | 3 | 利用幂等条件得到核与像的关系，并由秩—零化度求秩。 | [查看解析](/filter?id=2026-HA-BJUT-03) |
| 2026 | 北京工业大学 | 6 | 利用 A 的秩为 1 判断线性变换的秩与零度。 | [查看解析](/filter?id=2026-HA-BJUT-06) |
| 2026 | 北京师范大学 | 3 | 利用秩 r 确定左乘矩阵的像空间维数，并得 φ 的像空间维数 | [查看解析](/filter?id=2026-AG-BNU-03) |
| 2026 | 北京师范大学 | 5 | 利用秩为 r 的矩阵可化为等价标准形，确定分块尺寸 | [查看解析](/filter?id=2026-AG-BNU-05) |
| 2026 | 北京理工大学 | 一-1 | 由行列式非零判定矩阵满秩，从而确定秩为 2026。 | [查看解析](/filter?id=2026-HA-BIT-01) |
| 2026 | 北京理工大学 | 一-2 | 讨论 $\|A\|=0$ 时按秩分类，排除秩为 $2$ 的非零解。 | [查看解析](/filter?id=2026-HA-BIT-02) |
| 2026 | 北京理工大学 | 二-10 | 通过系数矩阵与增广矩阵的秩判定解的情况 | [查看解析](/filter?id=2026-HA-BIT-10) |
| 2026 | 北京邮电大学 | 2 | 由 $A^*$ 的秩为 $1$ 判断 $\mathrm{rank}(A)=2$ 且 $\|A\|=0$，从而确定构造方向 | [查看解析](/filter?id=2026-AP-BUPT-02) |
| 2026 | 安徽大学 | 一-4 | 由矩阵乘积为零及差为可逆矩阵，结合秩不等式推出秩和等于阶数 | [查看解析](/filter?id=2026-HA-AHU-04) |

<!-- AUTO-QUESTIONS-END -->
