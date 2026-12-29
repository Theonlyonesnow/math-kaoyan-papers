# λ-矩阵与 Smith 标准型

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：λ-矩阵 / 不变因子 / 初等因子 / 行列式因子 / 史密斯标准型 / Smith 标准型

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

设 $A(\lambda) \in M_{m \times n}(P[\lambda])$ 为数域 $P$ 上的 $\lambda$-矩阵。

1. **可逆 $\lambda$-矩阵**：$A(\lambda)$ 在 $M_n(P[\lambda])$ 中可逆 $\iff |A(\lambda)|$ 是 $P$ 中的**非零常数**（不依赖于 $\lambda$）。
2. **Smith 标准型**：任意 $\lambda$-矩阵 $A(\lambda)$ 均可通过初等行/列变换（即**等价**）化为唯一的标准型：
   $$\operatorname{diag}\big(d_1(\lambda), d_2(\lambda), \dots, d_r(\lambda), 0, \dots, 0\big),$$
   其中 $d_i(\lambda)$ 均为**首一**多项式，且满足整除链
   $$d_1(\lambda) \mid d_2(\lambda) \mid \dots \mid d_r(\lambda).$$
   $d_1, \dots, d_r$ 称为 $A(\lambda)$ 的**不变因子**。
3. **行列式因子与不变因子的关系**：
   记 $D_k(\lambda)$ 为 $A(\lambda)$ 所有 $k$ 阶子式的首一最大公因式（**行列式因子**，约定 $D_0(\lambda) = 1$）。则：
   - 等价不改变 $D_k(\lambda)$；
   - $D_k(\lambda) = d_1(\lambda) d_2(\lambda) \cdots d_k(\lambda)$，即 **$d_k(\lambda) = \frac{D_k(\lambda)}{D_{k-1}(\lambda)}$**。
4. **初等因子**：把每个非常数不变因子 $d_i(\lambda)$ 在数域 $P$ 上分解为互异首一不可约多项式幂次的乘积，所有这些幂次（**计重数**）构成 $A(\lambda)$ 在 $P$ 上的**初等因子组**。
5. **矩阵相似的三大等价判据**（$A, B \in M_n(P)$）：
   - $A \sim B$（在 $P$ 上相似）；
   - $\lambda I_n - A \simeq \lambda I_n - B$（$\lambda$-矩阵等价）；
   - $\lambda I_n - A$ 与 $\lambda I_n - B$ 有相同的行列式因子 / 相同的不变因子 / 相同的初等因子（在 $P$ 上，且在扩域 $\mathbb{C}$ 上也等价！）。
   **特别推论**：若实矩阵 $A, B$ 在 $\mathbb{C}$ 上相似，则它们在 $\mathbb{R}$ 上也相似！
6. **特征多项式与最小多项式**：对 $\lambda I_n - A$，有
   $$D_n(\lambda) = d_1(\lambda)\cdots d_n(\lambda) = f_A(\lambda), \qquad d_n(\lambda) = \frac{f_A(\lambda)}{D_{n-1}(\lambda)} = m_A(\lambda).$$

## 高频题型与解题套路

1. **不变因子与初等因子的互化（必考基本功）**：
   - **不变因子 $\to$ 初等因子**：把每个非常数 $d_i$ 分解为不可约因式幂次，全部收集起来（重复的不能合并！）。
   - **初等因子 $\to$ 不变因子**：对每个不同的不可约因式 $p(\lambda)$，把它的幂次按从大到小排齐（不足 $n$ 个的补 $1$），然后逐列相乘得到 $d_n, d_{n-1}, \dots, d_1$！
2. **求 $\lambda I_n - A$ 的 Smith 标准型与 Jordan 标准型**：
   - **技巧一（计算行列式因子）**：先算 $D_n = |\lambda I - A|$；若 $D_n$ 没有重根，则 $D_{n-1} = 1$，不变因子就是 $1, \dots, 1, f_A(\lambda)$；若有重根，优先找最简单的 $(n-1)$ 阶子式算最大公因式。
   - **技巧二（初等变换）**：利用含常数项 $1$ 或 $-1$ 的元素作为主元，通过行列消元迅速降低次数并化为对角形。
3. **利用“分块对角阵的初等因子 = 各块初等因子之并”**：
   若 $A = \operatorname{diag}(A_1, A_2)$，求整体初等因子只需分别求 $A_1, A_2$ 的初等因子再合并（**注意**：不能直接合并成不变因子，必须先拆成初等因子再重新按列组装！）。
4. **证明矩阵相似（含扩域降维）**：
   - 例：证明 $A$ 与 $A^T$ 相似：$\lambda I - A^T = (\lambda I - A)^T$ 与 $\lambda I - A$ 有完全相同的行列式因子，故必等价，从而 $A \sim A^T$！
   - 例：已知两实矩阵在 $\mathbb{C}$ 上相似（如由 Jordan 型相同），直接推出它们在 $\mathbb{R}$ 上也相似。

## 易错点与经典反例

1. **误以为“$A(\lambda) \simeq B(\lambda)$”可以随意做 $\lambda$-矩阵行变换时除以非常数多项式**：
   - 初等第三类变换只能乘以 $P[\lambda]$ 中的多项式加到另一行/列，初等倍乘变换**只能乘以非零常数** $c \in P^*$，绝不能除以 $\lambda - a$！
2. **合并分块对角阵的不变因子时直接拼接排序**：
   - 反例：$A_1$ 的不变因子为 $(\lambda - 1)$，$A_2$ 的不变因子为 $(\lambda - 2)$，则 $\operatorname{diag}(A_1, A_2)$ 的不变因子是 **$1, (\lambda - 1)(\lambda - 2)$**，而**不是** $\lambda - 1, \lambda - 2$（因为 $\lambda - 1 \nmid \lambda - 2$）！
3. **在求 $D_k$ 和 $d_k$ 时忘记首一化**：行列式因子和不变因子规定为**首一**多项式（如算得 $|2\lambda I - 2A|$ 或最大公因式带负号时需除掉首项系数）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **1** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 安徽大学 | 一-6 | 由初等因子按同一不可约多项式的幂次降序合并出不变因子。 | [查看解析](/filter?id=2026-HA-AHU-06) |

<!-- AUTO-QUESTIONS-END -->
