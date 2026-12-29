# Gram-Schmidt 正交化

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：施密特正交化 / 标准正交基 / QR 分解

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $V$ 是欧氏空间（或酉空间），$\{\alpha_1, \alpha_2, \dots, \alpha_m\}$ 是一组线性无关向量。

1. **Gram-Schmidt 正交化公式**：
   依次构造正交向量组 $\{\beta_1, \beta_2, \dots, \beta_m\}$：
   $$\beta_1 = \alpha_1, \qquad \beta_k = \alpha_k - \sum_{j=1}^{k-1} \frac{(\alpha_k, \beta_j)}{(\beta_j, \beta_j)} \beta_j \quad (k = 2, \dots, m).$$
   再单位化得标准正交向量组 $\eta_k = \frac{\beta_k}{\|\beta_k\|}$。
   - **关键性质**：对每个 $k = 1, \dots, m$，均有 $\operatorname{span}\{\eta_1, \dots, \eta_k\} = \operatorname{span}\{\alpha_1, \dots, \alpha_k\}$，且过渡矩阵为**主对角元全为正的上三角矩阵**。
2. **QR 分解**：设实矩阵 $A_{m \times n}$ 列满秩，则存在**唯一**的分解
   $$A = Q R,$$
   其中 $Q_{m \times n}$ 列标准正交（$Q^T Q = I_n$；当 $m = n$ 时 $Q$ 为正交阵），$R_{n \times n}$ 为**主对角元全为正的上三角矩阵**。
   （若仅给一般方阵 $A$，则仍存在正交阵 $Q$ 和上三角阵 $R$ 使 $A = QR$，只是不唯一。）
3. **正交补与正交投影**：
   对任意子空间 $W \le V$，有正交直和分解 $V = W \oplus W^\perp$。向量 $v$ 在 $W$ 上的正交投影为
   $$P_W(v) = \sum_{j=1}^{r} (v, \eta_j) \eta_j,$$
   其中 $\{\eta_1, \dots, \eta_r\}$ 是 $W$ 的任一组标准正交基。
4. **Gram 矩阵与行列式**：$G(\alpha_1, \dots, \alpha_m) = \big((\alpha_i, \alpha_j)\big)$ 恒为半正定；且 $|G(\alpha_1, \dots, \alpha_m)| > 0 \iff \alpha_1, \dots, \alpha_m$ 线性无关。

## 高频题型与解题套路

1. **具体空间中的正交化（含多项式内积空间）**：
   - 欧氏空间 $\mathbb{R}^n$ 中套用公式，注意**每算出一个 $\beta_k$ 立刻与前面的 $\beta_j$ 做内积检验是否为 $0$**，避免错一步步步错。
   - 在 $C[-1, 1]$ 等函数空间（内积 $(f, g) = \int_{-1}^1 f(x)g(x)\,dx$）上对 $\{1, x, x^2, \dots\}$ 正交化，即得到 **Legendre 多项式**（利用奇偶性可大幅简化积分！）。
2. **最小二乘与最佳逼近**：
   - 向量 $v$ 到子空间 $W$ 的最短距离为 $\|v - P_W(v)\|$；
   - 超定方程组 $Ax = b$ 的最小二乘解满足法方程 $A^T A x = A^T b$；
   - **Gram 行列式距离公式**：$d(v, W)^2 = \frac{|G(\alpha_1, \dots, \alpha_m, v)|}{|G(\alpha_1, \dots, \alpha_m)|}$。
3. **QR 分解与 Hadamard 不等式证明**：
   - 将可逆方阵 $A$ 作 $QR$ 分解 $A = QR$，则 $|A| = |Q|\,|R| = \pm \prod_{i=1}^n r_{ii}$，而第 $j$ 列范数满足 $\|a_j\|^2 = \sum_{i=1}^j r_{ij}^2 \ge r_{jj}^2$，立刻一行推出 Hadamard 不等式 $|A|^2 \le \prod_{j=1}^n \|a_j\|^2$！
4. **证明复矩阵/实矩阵的 Schur 上三角化**：若只要求存在**酉矩阵** $U$ 使 $U^H A U$ 上三角，常用数学归纳法（取单位特征向量 $\eta_1$，扩充为标准正交基，利用 Gram-Schmidt 或正交补降维）。

## 易错点与经典反例

1. **酉空间（复内积）中的共轭顺序**：
   - 若约定内积对**第一变元线性、第二变元共轭线性**，则投影系数为 $\frac{(\alpha_k, \beta_j)}{(\beta_j, \beta_j)}$；若反过来对第二变元线性，则是 $\frac{(\beta_j, \alpha_k)}{(\beta_j, \beta_j)}$。做题前务必先声明自己的内积约定！
2. **正交化未完成就先单位化导致计算繁琐**：推荐先算未单位化的正交向量 $\beta_k$（可随时乘正整数消去分数分母！），全部算完后再统一单位化。
3. **QR 分解唯一性漏条件**：只有当 **$A$ 列满秩（方阵时可逆）且 $R$ 主对角元全为正** 时，$A = QR$ 才唯一。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 北京师范大学 | 10 | 在重特征值的特征子空间中选取正交单位基。 | [查看解析](/filter?id=2026-AG-BNU-10) |

<!-- AUTO-QUESTIONS-END -->
