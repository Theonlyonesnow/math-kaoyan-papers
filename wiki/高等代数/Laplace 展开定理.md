# Laplace 展开定理

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：拉普拉斯展开 / 按行按列展开

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $A = (a_{ij})$ 为 $n$ 阶矩阵。

1. **$k$ 阶子式、余子式与代数余子式**：
   取定 $k$ 行 $i_1 < i_2 < \dots < i_k$ 和 $k$ 列 $j_1 < j_2 < \dots < j_k$，交叉元素构成的行列式称为 $k$ 阶子式 $N = A\binom{i_1, \dots, i_k}{j_1, \dots, j_k}$；划去这 $k$ 行 $k$ 列后剩余的 $(n-k)$ 阶行列式称为余子式 $M$；其**代数余子式**为
   $$A_N = (-1)^{(i_1 + \dots + i_k) + (j_1 + \dots + j_k)} M.$$
2. **Laplace 展开定理**：在 $n$ 阶行列式 $D = |A|$ 中任取 $k$ 行 $i_1 < \dots < i_k$（$1 \le k \le n-1$），则 $D$ 等于这 $k$ 行中所能取出的**全部** $k$ 阶子式与各自代数余子式乘积之和：
   $$|A| = \sum_{1 \le j_1 < \dots < j_k \le n} A\binom{i_1, \dots, i_k}{j_1, \dots, j_k} \cdot (-1)^{\sum i_r + \sum j_r} A\binom{i_1', \dots, i_{n-k}'}{j_1', \dots, j_{n-k}'},$$
   按 $k$ 列展开同理。
3. **直接推论（分块三角行列式）**：
   $$\begin{vmatrix} A & C \\ 0 & B \end{vmatrix} = \begin{vmatrix} A & 0 \\ D & B \end{vmatrix} = |A|\,|B|, \qquad \begin{vmatrix} 0 & A \\ B & C \end{vmatrix} = (-1)^{mn} |A|\,|B|,$$
   其中 $A$ 为 $m$ 阶方阵，$B$ 为 $n$ 阶方阵。
4. **Cauchy-Binet 公式（高阶乘积行列式）**：设 $A$ 为 $m \times n$ 矩阵，$B$ 为 $n \times m$ 矩阵。
   - 若 $m > n$，则 $|AB| = 0$；
   - 若 $m \le n$，则
     $$|AB| = \sum_{1 \le k_1 < \dots < k_m \le n} A\binom{1, \dots, m}{k_1, \dots, k_m} B\binom{k_1, \dots, k_m}{1, \dots, m}.$$

## 高频题型与解题套路

1. **十字型 / 反对角分块 / 双对角线带状行列式**：
   - 如形如 $\begin{vmatrix} a & 0 & \dots & 0 & b \\ 0 & a & \dots & b & 0 \\ \vdots & & \ddots & & \vdots \end{vmatrix}$ 的行列式，选定第 $1$ 行和第 $n$ 行（或第 $1, n$ 列）按 Laplace 展开，立即降阶为递推关系 $D_n = (ad - bc) D_{n-2}$。
2. **三对角 / 递推行列式**：按第一行（或最后一行）展开建立二阶常系数线性递推 $D_n = p D_{n-1} + q D_{n-2}$，结合特征方程求解。
3. **Cauchy-Binet 公式的经典应用**：
   - **Gram 行列式非负性**：$|A^T A| = \sum (\text{A 的所有 } m \text{ 阶子式})^2 \ge 0$，且等号成立 $\iff \operatorname{rank}(A) < m$；
   - **证明行列式等式**（如 $\det(I_m + AB) = \det(I_n + BA)$ 也可由特征多项式或分块打洞得出）；
   - 计算形如 $\sum_{i=1}^n x_i y_i$ 组成的矩阵的行列式（写成 $A B$ 后展开）。
4. **异乘变零定理（$k=1$ 情形）**：某一行元素乘另一行对应元素的代数余子式之和必为 $0$，常用于证明 $A A^* = |A| I$ 以及求解线性方程组/反演代数余子式求和问题。

## 易错点与经典反例

1. **反对角分块行列式的符号错写成 $(-1)^n$**：
   $$\begin{vmatrix} 0 & A_m \\ B_n & C \end{vmatrix} = (-1)^{mn} |A_m|\,|B_n|.$$
   注意不是 $(-1)^{m+n}$ 也不是 $(-1)^{\frac{n(n-1)}{2}}$！记忆法：取前 $m$ 行，唯一可能非零的 $m$ 阶子式取后 $m$ 列，行下标和为 $1+\dots+m$，列下标和为 $(n+1)+\dots+(n+m)$，两者相加后奇偶性等同于 $mn$。
2. **展开时漏掉部分子式**：按 $k$ 行展开必须枚举 $\binom{n}{k}$ 个列组合中所有非零子式，不能只看对角块。
3. **Cauchy-Binet 中子式阶数与矩阵形状**：$A_{m \times n} B_{n \times m}$ 的结果是 $m$ 阶方阵；若 $m > n$，结果必为奇异阵（$|AB| = 0$），切勿套用求和公式（求和为空集，约定为 $0$）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 北京工业大学 | 1 | 先作相邻列差把行列式化为稀疏结构，再按第一列展开求值。 | [查看解析](/filter?id=2026-HA-BJUT-01) |

<!-- AUTO-QUESTIONS-END -->
