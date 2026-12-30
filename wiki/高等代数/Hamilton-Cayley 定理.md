# Hamilton-Cayley 定理

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：凯莱-哈密顿定理 / Cayley-Hamilton 定理 / 哈密顿-凯莱定理 / 零化多项式

[← 返回知识点讲解总览](/wiki/)

## 核心定义与基本定理

**定理（Hamilton-Cayley 定理）**：设 $A$ 为数域 $P$ 上的 $n$ 阶矩阵，其特征多项式为
$$f_A(\lambda) = |\lambda I_n - A| = \lambda^n + c_{n-1}\lambda^{n-1} + \dots + c_1 \lambda + c_0,$$
则 $f_A(A) = 0$，即
$$A^n + c_{n-1} A^{n-1} + \dots + c_1 A + c_0 I_n = 0.$$
（注意：常数项 $c_0 = (-1)^n |A|$ 务必乘单位阵 $I_n$！）

**常见证明路线**（考研常直接考证明！）：
1. **伴随矩阵法（严密代数证法）**：令 $B(\lambda) = (\lambda I_n - A)^*$，其为关于 $\lambda$ 的次数 $\le n-1$ 的矩阵多项式，满足 $(\lambda I_n - A) B(\lambda) = f_A(\lambda) I_n$。展开按 $\lambda$ 的幂比较矩阵系数，再左乘 $A^k$ 求和即可消去（**严禁**直接把 $\lambda = A$ 代入行列式！）。
2. **上三角化法（复数域）**：存在可逆 $P$ 使 $T = P^{-1}AP$ 为上三角阵（对角元 $\lambda_1, \dots, \lambda_n$），直接验证 $(T - \lambda_1 I)(T - \lambda_2 I)\cdots(T - \lambda_n I) = 0$（每次乘一个因子把一个对角元变成 $0$，利用严格上三角化逐步推进）。
3. **连续性/密度性法**：先对特征值互异（可对角化）的矩阵证，再利用可对角化矩阵在 $M_n(\mathbb{C})$ 中稠密（及多项式映射连续）推广到一般矩阵。

## 高频题型与解题套路

1. **降次求矩阵高次幂 $A^k$ 或多项式 $g(A)$**：
   - 将 $g(\lambda)$ 除以 $f_A(\lambda)$ 得 $g(\lambda) = q(\lambda)f_A(\lambda) + r(\lambda)$（$\deg r < n$），则 $g(A) = r(A)$。
   - **逆矩阵与伴随矩阵多项式表达**：当 $|A| \neq 0$ 时，由 $f_A(A) = 0$ 移项得
     $$A^{-1} = -\frac{1}{c_0}\left(A^{n-1} + c_{n-1} A^{n-2} + \dots + c_1 I_n\right),$$
     且 $A^* = (-1)^{n-1}(A^{n-1} + c_{n-1} A^{n-2} + \dots + c_1 I_n)$（对不可逆矩阵也成立！）。
2. **幂零矩阵判定（$A^n = 0$）**：
   - 若 $A^k = 0$（对某个正整数 $k$），则 $A$ 的特征值全为 $0$，从而 $f_A(\lambda) = \lambda^n$，由 Hamilton-Cayley 定理立刻得 **$A^n = 0$**（降阶至不超过矩阵阶数 $n$）。
   - 推论：$\operatorname{tr}(A) = \operatorname{tr}(A^2) = \dots = \operatorname{tr}(A^n) = 0 \implies A$ 幂零（利用 Newton 恒等式推出 $f_A(\lambda) = \lambda^n$）。
3. **利用零化多项式证明可逆或 $X = 0$**：
   - 若 $f_A(x)$ 与 $g(x)$ 互素，则 $g(A)$ 可逆（由 Bézout 等式 $u f_A + v g = 1 \implies v(A) g(A) = I$）。
   - 若 $AX = XB$ 且 $\sigma(A) \cap \sigma(B) = \varnothing$，则 $0 = f_A(A)X = X f_A(B)$，而 $f_A(B)$ 的特征值为 $f_A(\mu_j) \neq 0$ 故可逆，从而 $X = 0$。
4. **低阶矩阵（$n = 2, 3$）的神奇恒等式**：
   - $2$ 阶矩阵必满足 **$A^2 - (\operatorname{tr} A) A + |A| I = 0$**；
   - 常见应用：若 $A, B$ 为 $2$ 阶阵，则 $(AB - BA)^2$ 为标量矩阵（因为 $\operatorname{tr}(AB - BA) = 0$！）。

## 易错点与经典反例

1. **证明中的经典“伪证”**：直接写“在 $f_A(\lambda) = |\lambda I - A|$ 中令 $\lambda = A$ 得 $f_A(A) = |AI - A| = 0$”。**这是严重逻辑错误！** 因为 $f_A(\lambda)$ 是标量多项式，代入矩阵 $A$ 后得到的是矩阵 $f_A(A)$，而 $|A \cdot I - A|$ 不是数也不是该矩阵的合法求值（行列式不能套在矩阵的矩阵上）。
2. **忘记常数项乘 $I_n$**：写 $A^2 - (\operatorname{tr} A) A + |A| = 0$ 是类型错误，必须写成 $+ |A| I_2 = 0$。
3. **误以为 $f_A(\lambda)$ 一定是次数最低的零化多项式**：一般只能说 $m_A(\lambda) \mid f_A(\lambda)$，两者相等当且仅当每个特征值的几何重数都等于 $1$（即每个特征值只对应一个 Jordan 块）。

## 状态说明

> 本文由 AI（Gemini Helium）撰写初稿，未经完全人工核验，欢迎点击底部「在 GitHub 上编辑勘误」共同完善。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **6** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 东华大学 | 5 | 三阶幂零矩阵满足 X 的三次方为零，用于导出矛盾。 | [查看解析](/filter?id=2026-HA-DHU-05) |
| 2026 | 中南大学 | 5 | 用 B 的特征多项式得到 Aχ_B(B)=χ_B(C)A=0，从而把问题化为 χ_B(C) 的可逆性。 | [查看解析](/filter?id=2026-HA-CSU-05) |
| 2026 | 中国地质大学（武汉） | 二-8 | 利用矩阵满足的化零关系将高次幂降阶为低次幂递推 | [查看解析](/filter?id=2026-GA-CUG-08) |
| 2026 | 大连理工大学 | 二-8 | 用矩阵的特征多项式零化矩阵，为构造逆矩阵多项式提供恒等式。 | [查看解析](/filter?id=2026-HA-DLUT-08) |
| 2026 | 河海大学 | 二-9 | 由矩阵满足的多项式关系限制其全部特征值。 | [查看解析](/filter?id=2026-HA-HHU-09) |
| 2026 | 长安大学 | 一-6 | 利用 A^3=2E 对矩阵多项式降幂计算 | [查看解析](/filter?id=2026-HA-CHD-06) |

<!-- AUTO-QUESTIONS-END -->
