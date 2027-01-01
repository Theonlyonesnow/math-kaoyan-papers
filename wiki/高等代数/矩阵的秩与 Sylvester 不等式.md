# 矩阵的秩与 Sylvester 不等式

> 所属科目：高等代数 · 状态：`AI 初稿（Wiki 2.0）`

> 常见别名：Sylvester 不等式 / 西尔维斯特不等式 / Frobenius 不等式 / 秩不等式 / 矩阵的秩与子式刻画 / 矩阵的秩 / 满秩分解

[← 返回知识点讲解总览](/wiki/)

## 大纲定位

- **定位**：矩阵的秩是矩阵（或线性映射）最重要的相似/等价不变量之一，可用“最大非零子式阶数”“行秩或列秩”“像空间维数”“等价标准形中单位块个数”多种方式刻画。秩的核心工具包括等价标准形与满秩分解、子加性与乘积上界、Sylvester 秩不等式、Frobenius 秩不等式、秩—零化度定理、幂等与对合矩阵的秩等式以及秩 $1$ 分解。
- **常见考法**：用秩不等式证明秩等式或求秩的范围；判断含参数矩阵或向量组的秩；利用秩标准形/满秩分解构造满足条件的矩阵；证明幂等矩阵、$A^2=0$ 型矩阵、秩一矩阵的秩与迹关系；证明秩的稳定性 $\mathrm{rank}(A^k)$；结合实矩阵 $\mathrm{rank}(A^TA)=\mathrm{rank}(A)$ 处理方程与最小二乘。
- **使用边界**：不等式等号成立需要附加空间相交或包含条件；复数域上必须用共轭转置 $A^H$ 而非 $A^T$；秩函数不是连续函数，不能对奇异情形随意套用可逆情形的秩等式；$AB=0$ 只能推出秩和不超过公共内维数。

## 核心定义与适用条件

设 $A$ 为 $m\times n$ 矩阵，$P$ 为数域（$\mathbb R$ 或 $\mathbb C$）。

1. **秩的定义与等价刻画**：
   - **子式定义**：$A$ 中非零子式的最高阶数称为 $A$ 的秩，记 $\mathrm{rank}(A)$；等价地，$\mathrm{rank}(A)\ge r$ 当且仅当 $A$ 存在一个 $r$ 阶非零子式，$\mathrm{rank}(A)=0$ 当且仅当 $A=0$。
   - **行秩与列秩**：$A$ 的行秩（行向量组的极大线性无关组大小）等于列秩（列向量组的极大线性无关组大小），并等于 $\mathrm{rank}(A)$，且 $\mathrm{rank}(A)\le\min(m,n)$。
   - **线性映射观点**：将 $A$ 看作线性映射 $x\mapsto Ax$（从 $P^n$ 到 $P^m$），则

   $$
   \mathrm{rank}(A)=\dim\mathrm{Im}(A),\qquad \ker A=\{x:Ax=0\},
   $$

   并由秩—零化度定理

   $$
   \dim\ker(A)+\mathrm{rank}(A)=n
   $$

   （注意是定义域维数/列数 $n$，不是行数 $m$）。
2. **初等变换与等价标准形**：初等行/列变换不改变秩；若 $P\in GL_m(P)$、$Q\in GL_n(P)$，则

$$
\mathrm{rank}(PAQ)=\mathrm{rank}(A).
$$

任何秩为 $r$ 的 $m\times n$ 矩阵都等价于

$$
\begin{pmatrix}I_r&0\\0&0\end{pmatrix}_{m\times n},
$$

即存在可逆 $P,Q$ 使 $PAQ=\begin{pmatrix}I_r&0\\0&0\end{pmatrix}$。
3. **满秩分解**：若 $\mathrm{rank}(A)=r>0$，则存在 $m\times r$ 列满秩矩阵 $F$ 与 $r\times n$ 行满秩矩阵 $G$ 使

$$
A=FG.
$$

取法：对 $A$ 作行初等变换化为行最简形，主元列对应的原矩阵列组成 $F$，行最简形的非零行组成 $G$；满秩分解一般不唯一。
4. **基本秩不等式**：
   - **子加性**：

   $$
   \mathrm{rank}(A+B)\le \mathrm{rank}(A)+\mathrm{rank}(B),
   $$

   且 $\mathrm{rank}(A+B)\ge |\mathrm{rank}(A)-\mathrm{rank}(B)|$（由 $A=(A+B)-B$ 与子加性得）；同理对 $A-B$。
   - **乘积上界**：

   $$
   \mathrm{rank}(AB)\le\min\{\mathrm{rank}(A),\mathrm{rank}(B)\}.
   $$

5. **Sylvester 秩不等式**：设 $A$ 为 $m\times n$，$B$ 为 $n\times s$，则

$$
\mathrm{rank}(A)+\mathrm{rank}(B)-n\le\mathrm{rank}(AB).
$$

等价地，$\mathrm{rank}(AB)=\mathrm{rank}(B)-\dim(\ker A\cap\mathrm{Im}B)$。特别地：
   - 若 $AB=0$，则 $\mathrm{rank}(A)+\mathrm{rank}(B)\le n$；
   - 等号 $\mathrm{rank}(A)+\mathrm{rank}(B)-n=\mathrm{rank}(AB)$ 成立当且仅当

   $$
   \ker A\subseteq\mathrm{Im}B
   $$

   （等价地 $\ker A+\mathrm{Im}B=\mathrm{Im}B$）；同时有：

   $$
   \mathrm{rank}(AB)=\mathrm{rank}(B)\iff \ker A\cap\mathrm{Im}B=\{0\},\qquad
   \mathrm{rank}(AB)=\mathrm{rank}(A)\iff \ker A+\mathrm{Im}B=P^n.
   $$

   这些条件都是相应等号成立的**充分必要条件**，不可只记结论而漏掉空间关系。
6. **Frobenius 秩不等式**：设 $A,B,C$ 使乘积 $ABC$ 有意义（$A$ 为 $m\times n$，$B$ 为 $n\times s$，$C$ 为 $s\times t$），则

$$
\mathrm{rank}(AB)+\mathrm{rank}(BC)\le \mathrm{rank}(B)+\mathrm{rank}(ABC).
$$

取 $B=I_n$（此时 $AB=A,BC=C,ABC=AC$）化为 Sylvester 不等式 $\mathrm{rank}(A)+\mathrm{rank}(C)-n\le\mathrm{rank}(AC)$，故 Frobenius 是 Sylvester 的推广。

## 二级结论与常用推论

- **秩的维数证明模板**：对复合映射 $ABC$ 限制 $A$ 在 $\mathrm{Im}(BC)$ 上，有

$$
\dim\mathrm{Im}(BC)=\dim(\ker A\cap\mathrm{Im}(BC))+\dim\mathrm{Im}(ABC),
$$

即 $\mathrm{rank}(BC)-\mathrm{rank}(ABC)=\dim(\ker A\cap\mathrm{Im}(BC))$；由 $\mathrm{Im}(BC)\subseteq\mathrm{Im}B$ 得
$\dim(\ker A\cap\mathrm{Im}(BC))\le\dim(\ker A\cap\mathrm{Im}B)=\mathrm{rank}(B)-\mathrm{rank}(AB)$，移项即得 Frobenius 不等式。对 $B$ 取 $I_n$（或直接令 $C$ 为相应矩阵）得 Sylvester 不等式。这是证明秩不等式最稳妥的方法。
- **实/复矩阵的转置乘积秩等式**：
  - 对实矩阵 $A$，$\mathrm{rank}(A^TA)=\mathrm{rank}(AA^T)=\mathrm{rank}(A)$，且 $\ker(A^TA)=\ker A$；
  - 对复矩阵 $A$，必须使用共轭转置：$\mathrm{rank}(A^HA)=\mathrm{rank}(AA^H)=\mathrm{rank}(A)$，且 $\ker(A^HA)=\ker A$。
  证明：$\ker A\subseteq\ker(A^HA)$ 显然；若 $A^HAx=0$，则 $x^HA^HAx=\|Ax\|_2^2=0$，故 $Ax=0$。于是两矩阵同核，由秩—零化度得秩相等。
- **幂等矩阵与对合矩阵的秩**：
  - 若 $A^2=A$（幂等），则 $A$ 可对角化且特征值只取 $0,1$，并且

  $$
  \mathrm{rank}(A)+\mathrm{rank}(I-A)=n,\qquad \mathrm{rank}(A)=\mathrm{tr}(A),
  $$

  且 $P^n=\mathrm{Im}A\oplus\ker A$，$\mathrm{Im}A=\ker(I-A)$。
  - 若 $A^2=I$（对合，特征不为 $2$），则 $A$ 可对角化，特征值只取 $\pm1$，并且

  $$
  \mathrm{rank}(I+A)+\mathrm{rank}(I-A)=n,
  $$

  其中 $\mathrm{rank}(I+A)=\dim V_1$、$\mathrm{rank}(I-A)=\dim V_{-1}$。
  - **直和投影判别**：若 $A_1+\cdots+A_k=I_n$ 且 $\sum_{i=1}^k\mathrm{rank}(A_i)=n$，则 $\mathrm{Im}A_1\oplus\cdots\oplus\mathrm{Im}A_k=P^n$，每个 $A_i$ 是沿其余像空间到 $\mathrm{Im}A_i$ 的投影，从而 $A_i^2=A_i$ 且 $A_iA_j=0$（$i\ne j$）。
- **幂的秩序列稳定**：对 $n$ 阶矩阵 $A$，

$$
\begin{aligned}
\mathrm{rank}(A) &\ge \mathrm{rank}(A^2) \\
&\ge \cdots \\
&\ge \mathrm{rank}(A^n) \\
&= \mathrm{rank}(A^{n+1}) \\
&= \cdots
\end{aligned}
$$

且一旦 $\mathrm{rank}(A^k)=\mathrm{rank}(A^{k+1})$，则此后所有秩均相等。理由：$\mathrm{Im}A^{k+1}\subseteq\mathrm{Im}A^k$，维数相等即子空间相等，再由 $A$ 作用保持相等；又由 Frobenius 不等式
$\mathrm{rank}(A^{k+1})+\mathrm{rank}(A^{k+1})\le\mathrm{rank}(A^k)+\mathrm{rank}(A^{k+2})$，秩差 $d_k=\mathrm{rank}(A^k)-\mathrm{rank}(A^{k+1})$ 是非负、单调不增的整数序列，故在至多 $n$ 步后降为零。
- **满秩分解的应用**：若 $A=FG$ 为满秩分解（$F$ 列满秩，$G$ 行满秩），则

$$
\mathrm{rank}(A)=r,\qquad \ker A=\ker G,\qquad \mathrm{Im}A=\mathrm{Im}F,
$$

且对任意 $B$，$\mathrm{rank}(AB)=\mathrm{rank}(GB)$（因 $F$ 列满秩左乘不改变秩/单射），$\mathrm{rank}(BA)=\mathrm{rank}(BF)$（因 $G$ 行满秩右乘不改变秩/满射）。由此可将一般秩问题化归到满秩矩阵。
- **秩一矩阵的秩与分解**：若 $A=\alpha\beta^T$（$\alpha\in P^m,\beta\in P^n$ 均非零），则 $\mathrm{rank}(A)=1$；特别地 $A$ 的像空间为 $\mathrm{span}\{\alpha\}$，核为 $\beta^T x=0$ 的超平面。任何秩 $r$ 矩阵都可写成 $r$ 个秩一矩阵之和（由满秩分解 $A=\sum_{i=1}^r f_i g_i^T$）。
- **秩与转置、数乘**：$\mathrm{rank}(A^T)=\mathrm{rank}(A)$；对非零常数 $k\ne0$，$\mathrm{rank}(kA)=\mathrm{rank}(A)$；$\mathrm{rank}(A)=0\iff A=0$。
- **$A+B$ 秩可加的条件**：$\mathrm{rank}(A+B)=\mathrm{rank}(A)+\mathrm{rank}(B)$ 当且仅当

$$
\begin{aligned}
\mathrm{Im}A\cap\mathrm{Im}B &= \{0\} \\
\text{且}\ \mathrm{Im}A^T\cap\mathrm{Im}B^T &= \{0\}.
\end{aligned}
$$

必要性由 $\mathrm{Im}(A+B)\subseteq\mathrm{Im}A+\mathrm{Im}B$ 及转置同秩得到；充分性利用列空间直和推出 $\ker(A+B)=\ker A\cap\ker B$，行空间直和推出 $\ker A+\ker B=P^n$，再由

$$
\dim\ker(A+B)=\dim(\ker A\cap\ker B)=\dim\ker A+\dim\ker B-n,
$$

得 $\mathrm{rank}(A+B)=n-\dim\ker(A+B)=\mathrm{rank}A+\mathrm{rank}B$。
- **秩与行列式/可逆性**：对 $n$ 阶方阵 $A$，$A$ 可逆 $\iff\mathrm{rank}(A)=n\iff|A|\ne0$；$\mathrm{rank}(A)=n-1$ 时 $\mathrm{rank}(A^*)=1$，$\mathrm{rank}(A)\le n-2$ 时 $A^*=0$；对实/复方阵，$A$ 奇异时 $\mathrm{rank}(A^HA)=\mathrm{rank}(A)\le n-1$ 仍成立。
- **秩的几何解释**：$\mathrm{Im}A$ 是列空间，$\ker A$ 是零空间；$\mathrm{rank}(A)=\dim\mathrm{Im}A$ 也是矩阵列向量组的极大无关组大小；行空间维数同样为 $\mathrm{rank}(A)$。

## 适用边界与反例

1. **复数域上误用 $A^TA$ 代替 $A^HA$（最小反例）**：取

$$
A=\begin{pmatrix}1\\ i\end{pmatrix}\in M_{2\times1}(\mathbb C).
$$

$\mathrm{rank}(A)=1$，但

$$
A^TA=\begin{pmatrix}1&i\end{pmatrix}\begin{pmatrix}1\\ i\end{pmatrix}=1+i^2=0,
$$

故 $\mathrm{rank}(A^TA)=0\ne1=\mathrm{rank}(A)$。因此 $\mathrm{rank}(A^TA)=\mathrm{rank}(A)$ 只对实矩阵成立；复矩阵必须使用共轭转置，$\mathrm{rank}(A^HA)=\mathrm{rank}(A)$（本例 $A^HA=2\ne0$，秩为 $1$）。类似地 $\ker(A^TA)$ 也可能扩大为全空间，而 $\ker(A^HA)=\ker A$。

2. **$AB=0$ 时秩和上界中的维数写错（最小反例）**：取 $A=\begin{pmatrix}1&0\end{pmatrix}_{1\times2}$，$B=\begin{pmatrix}0\\1\end{pmatrix}_{2\times1}$。则 $AB=0$，$\mathrm{rank}(A)+\mathrm{rank}(B)=1+1=2=n$（公共内维数 $n=2$），恰好取等；若把公共内维数误写成 $A$ 的行数 $m=1$，会得到 $2\le1$ 的错误结论。记住 $AB=0$ 的秩和上界 $n$ 是 $A$ 的列数（同时也是 $B$ 的行数），既不是 $A$ 的行数也不是 $B$ 的列数。

3. **Sylvester 等号条件误写为“$\ker A+\mathrm{Im}B=P^n$”（最小反例）**：取 $A=\mathrm{diag}(1,0)$、$B=\mathrm{diag}(0,1)$（$n=2$）。则 $\mathrm{rank}(A)=1,\mathrm{rank}(B)=1,\mathrm{rank}(AB)=0$，满足

$$
\mathrm{rank}(A)+\mathrm{rank}(B)-2=0=\mathrm{rank}(AB),
$$

但 $\ker A=\mathrm{span}\{e_2\}$、$\mathrm{Im}B=\mathrm{span}\{e_2\}$，故 $\ker A+\mathrm{Im}B=\mathrm{span}\{e_2\}\ne\mathbb R^2$。事实上正确等号条件是 $\ker A\subseteq\mathrm{Im}B$（本例成立），而“$\ker A+\mathrm{Im}B=P^n$”对应的是另一个命题 $\mathrm{rank}(AB)=\mathrm{rank}(A)$；不能把两个等号条件混用。

4. **$\mathrm{rank}(A+B)$ 可加只检查列空间或只检查行空间不够（最小反例）**：取

$$
A=\begin{pmatrix}1&0\\0&0\end{pmatrix},\qquad
B=\begin{pmatrix}0&1\\0&0\end{pmatrix}.
$$

二者秩均为 $1$，列空间都为 $\mathrm{span}\{e_1\}$（交非零），行空间分别为 $\mathrm{span}\{e_1\}$ 与 $\mathrm{span}\{e_2\}$（交为零）；此时 $A+B=\begin{pmatrix}1&1\\0&0\end{pmatrix}$ 秩为 $1\ne2$，不满足可加。反过来取 $A=\begin{pmatrix}1&0\\0&0\end{pmatrix}$、$B=\begin{pmatrix}0&0\\1&0\end{pmatrix}$：行空间相同、列空间不同，同样秩不增。必须同时要求列空间交为零与行空间交为零，缺一不可（例如 $A=\begin{pmatrix}1&0\\0&0\end{pmatrix}$、$B=\begin{pmatrix}0&0\\0&1\end{pmatrix}$ 两者交都为零，$A+B=I_2$ 秩为 $2=1+1$）。

5. **满秩不保持秩中可逆条件不可省**：若只要求 $P$ 或 $Q$ 一方可逆，$\mathrm{rank}(PAQ)=\mathrm{rank}(A)$ 未必成立；例如 $A=\begin{pmatrix}1&0\\0&0\end{pmatrix}$、$P=\begin{pmatrix}0&1\\0&0\end{pmatrix}$（不可逆）、$Q=I_2$，则 $PA=0$，$\mathrm{rank}(PA)=0\ne1=\mathrm{rank}(A)$。只有当左乘与右乘的矩阵都可逆时才保持秩；不可逆乘法只能用乘积上界 $\mathrm{rank}(PA)\le\min(\mathrm{rank}P,\mathrm{rank}A)$。

6. **不能由秩相同推出矩阵等价或相似（最小反例）**：矩阵 $A=\begin{pmatrix}1&0\\0&0\end{pmatrix}$ 与 $B=\begin{pmatrix}0&1\\0&0\end{pmatrix}$ 的秩均为 $1$，但它们不相似（$A^2=A$、$B^2=0$，最小多项式与 Jordan 型不同）；即使同阶同秩也不一定相似。若说“等价”，则同秩矩阵在初等行/列变换下确实等价于同一个 $\mathrm{diag}(I_r,0)$，但“等价”是 $PAQ$ 意义下的等价，不是相似；相似还要求 $P=Q^{-1}$ 并保持特征值等不变量。

7. **秩函数不连续，不能对奇异矩阵直接取极限套秩等式（最小反例）**：对 $A_\varepsilon=\begin{pmatrix}1&0\\0&\varepsilon\end{pmatrix}$（$\varepsilon\ne0$），$\mathrm{rank}(A_\varepsilon)=2$；但 $\lim_{\varepsilon\to0}A_\varepsilon=\mathrm{diag}(1,0)=A$ 的秩为 $1\ne2$。因此用多项式扰动证明行列式恒等式可行（行列式连续），但证明秩等式不能简单“令 $\varepsilon\to0$”；只能得到秩的上半连续性（$\mathrm{rank}(A)\le\liminf \mathrm{rank}(A_\varepsilon)$），或需要对具体结构作额外分析。

8. **$A^2=0$ 非零矩阵的秩上界（边界示例）**：若 $A^2=0$，则 $\mathrm{Im}A\subseteq\ker A$，故 $\mathrm{rank}(A)\le n-\mathrm{rank}(A)$，即 $\mathrm{rank}(A)\le n/2$。例如 $A=\begin{pmatrix}0&1\\0&0\end{pmatrix}$ 秩为 $1=n/2$，取到上界；$3$ 阶非零零矩阵 $A^2=0$ 的秩至多为 $1$，不可能达到 $2$。这说明仅由 $A^2=0$ 不能推出 $\mathrm{rank}(A)=0$，但秩受到阶数一半的限制。

## 高频例题与套路

**原型一：证明矩阵秩等式与秩不等式**

- 遇到抽象秩命题，优先把矩阵看作线性映射并用“限制—核—维数”论证：写出 $\mathrm{rank}(AB)=\mathrm{rank}(B)-\dim(\ker A\cap\mathrm{Im}B)$、$\mathrm{rank}(BC)-\mathrm{rank}(ABC)=\dim(\ker A\cap\mathrm{Im}(BC))$，再比较子空间包含关系或维数；
- 遇到乘积为零、幂等、对合、秩一分解，则用 $AB=0\Rightarrow\mathrm{Im}B\subseteq\ker A$、$A^2=A\Rightarrow V=\mathrm{Im}A\oplus\ker A$、$A^2=0\Rightarrow\mathrm{Im}A\subseteq\ker A$ 等包含关系配合秩—零化度。
- 需要构造满足给定秩的矩阵时用等价标准形或满秩分解；证明 $\mathrm{rank}(A^TA)=\mathrm{rank}(A)$（实）用 $\ker(A^TA)=\ker A$；证 $\mathrm{rank}(A^k)$ 稳定用降链与 Frobenius 秩差单调。
- [2026 上海交通大学·第8题](/filter?id=2026-HA-SJTU-08)（由 $AB$ 的零空间分解得到 Sylvester 秩不等式）、[2026 华中师范大学·第13题](/filter?id=2026-HA-CCNU-13)（Sylvester 秩不等式的像与原像维数证明）、[2026 厦门大学·第4题](/filter?id=2026-HA-XMU-04)（用 Frobenius 秩不等式约束 $\mathrm{rank}(A^2)$）与 [2026 湖南大学·第7题](/filter?id=2026-HA-HNU-07)（Frobenius 秩不等式的维数含义）属于此模板。

**原型二：具体矩阵求秩、满秩分解与秩一/秩标准形计算**

- 对具体（含参数）矩阵，优先作初等行变换化为阶梯形：非零行数即行秩，主元列数即列秩；需要满秩分解时取主元列组成 $F$、行最简形非零行组成 $G$，验证 $A=FG$；含参数时先找非零子式或阶梯形主元，再对主元可能为零的参数值分别讨论（注意不要随意除以含参数表达式）。
- 若矩阵呈现“秩一矩阵之和”“$A=\alpha\beta^T$”或低秩扰动结构，直接利用 $\mathrm{rank}(A)\le\sum\mathrm{rank}(A_i)$ 与秩一矩阵的像/核；若需证明秩下界，构造非零 $r$ 阶子式或找出 $r$ 个线性无关的列向量。
- [2026 中国人民大学·第1题](/filter?id=2026-HA-RUC-01)（秩标准形分解并构造秩 $n-1$ 的因子乘积）、[2026 陕西师范大学·第4题](/filter?id=2026-HA-SNNU-04)（秩分解与秩估计）与 [2026 东华大学·第4题](/filter?id=2026-HA-DHU-04)（列秩、行秩与乘积矩阵的秩分析）对应此模板。

<!-- AUTO-QUESTIONS-START -->

## 关联真题索引

共关联 **77** 道已解答真题（按年份倒序）：

| 年份 | 学校 | 题号 | 一句话用法 | 解析链接 |
| :---: | :--- | :---: | :--- | :--- |
| 2026 | 上海交通大学 | 2 | 用初等行变换同时判断系数矩阵与增广矩阵的秩，并由相容条件确定参数。 | [查看解析](/filter?id=2026-HA-SJTU-02) |
| 2026 | 上海交通大学 | 8 | 通过 AB 的零空间分解得到 Sylvester 秩不等式 | [查看解析](/filter?id=2026-HA-SJTU-08) |
| 2026 | 上海大学 | 二-3 | 由列空间包含关系与核包含关系得到秩的上界 | [查看解析](/filter?id=2026-HA-SHU-03) |
| 2026 | 上海财经大学 | 3 | 比较系数矩阵与增广矩阵的秩，据此判断有解、唯一解及无穷多解。 | [查看解析](/filter?id=2026-HA-SUFE-03) |
| 2026 | 东北大学 | 2 | 通过系数矩阵的秩讨论参数分情况下的自由未知量个数。 | [查看解析](/filter?id=2026-HA-NEU-02) |
| 2026 | 东北师范大学 | 3 | 本题结论是 Sylvester 行列式恒等式的分块形式 | [查看解析](/filter?id=2026-AG-NENU-03) |
| 2026 | 东华大学 | 3 | 通过列向量间的线性关系判定改动后矩阵的秩为 2。 | [查看解析](/filter?id=2026-HA-DHU-03) |
| 2026 | 东华大学 | 4 | 用列秩、行秩以及乘积矩阵的秩分析秩分解。 | [查看解析](/filter?id=2026-HA-DHU-04) |
| 2026 | 中国人民大学 | 1 | 利用秩标准型分解矩阵，并构造秩为 n-1 的因子乘积。 | [查看解析](/filter?id=2026-HA-RUC-01) |
| 2026 | 中国人民大学 | 4 | 以列向量组矩阵的秩确定极大线性无关组所含向量个数。 | [查看解析](/filter?id=2026-HA-RUC-04) |
| 2026 | 中国地质大学（武汉） | 二-9 | 利用系数矩阵的秩与齐次解空间维数的关系确定秩 | [查看解析](/filter?id=2026-GA-CUG-09) |
| 2026 | 中国矿业大学 | 一-4 | 利用秩一矩阵的分解式，其迹等于内积 $\beta^{T}\alpha$ | [查看解析](/filter?id=2026-HA-CUMT-04) |
| 2026 | 中国矿业大学 | 一-8 | 通过初等行变换或行列式判断表示矩阵的秩。 | [查看解析](/filter?id=2026-HA-CUMT-08) |
| 2026 | 中国矿业大学 | 一-13 | 由恒等式把 AB 表成 A 或 B 与可逆矩阵的乘积，利用可逆因子不改变秩。 | [查看解析](/filter?id=2026-HA-CUMT-13) |
| 2026 | 中国矿业大学（北京） | 一-4 | 由 $(A+E_n)(A-E_n)=0$ 得到秩之和的上界，再由两项之差为 $2E_n$ 得到下界。 | [查看解析](/filter?id=2026-HA-CUMTB-04) |
| 2026 | 中国科学技术大学 | 二-5 | 利用可逆矩阵列向量线性无关及零块所占坐标维数得到秩与维数估计。 | [查看解析](/filter?id=2026-LG-USTC-05-2) |
| 2026 | 中国科学院大学 | 6 | 通过限制映射满秩判断子空间与核的交为零 | [查看解析](/filter?id=2026-HA-UCAS-06) |
| 2026 | 中山大学 | 2 | 通过第三行与第二行相减分析系数矩阵的秩，进而讨论参数 a,b。 | [查看解析](/filter?id=2026-HA-SYSU-02) |
| 2026 | 云南大学 | 二-9 | 由齐次解空间维数得到系数矩阵秩的上界，再由前两行线性无关得到秩下界 | [查看解析](/filter?id=2026-HA-YNU-09) |
| 2026 | 北京工业大学 | 2 | 利用秩—零化度确定齐次解空间为一维。 | [查看解析](/filter?id=2026-HA-BJUT-02) |
| 2026 | 北京工业大学 | 3 | 利用幂等条件得到核与像的关系，并由秩—零化度求秩。 | [查看解析](/filter?id=2026-HA-BJUT-03) |
| 2026 | 北京工业大学 | 6 | 利用 A 的秩为 1 判断线性变换的秩与零度。 | [查看解析](/filter?id=2026-HA-BJUT-06) |
| 2026 | 北京师范大学 | 3 | 利用秩 r 确定左乘矩阵的像空间维数，并得 φ 的像空间维数 | [查看解析](/filter?id=2026-AG-BNU-03) |
| 2026 | 北京师范大学 | 5 | 利用秩为 r 的矩阵可化为等价标准形，确定分块尺寸 | [查看解析](/filter?id=2026-AG-BNU-05) |
| 2026 | 北京理工大学 | 一-1 | 由行列式非零判定矩阵满秩，从而确定秩为 2026。 | [查看解析](/filter?id=2026-HA-BIT-01) |
| 2026 | 北京理工大学 | 一-2 | 讨论 $\|A\|=0$ 时按秩分类，排除秩为 $2$ 的非零解。 | [查看解析](/filter?id=2026-HA-BIT-02) |
| 2026 | 北京理工大学 | 二-10 | 通过系数矩阵与增广矩阵的秩判定解的情况 | [查看解析](/filter?id=2026-HA-BIT-10) |
| 2026 | 北京科技大学 | 2 | 涉及秩与核维数的关系及线性无关解向量的个数估计。 | [查看解析](/filter?id=2026-HA-USTB-02) |
| 2026 | 北京邮电大学 | 2 | 由 $A^*$ 的秩为 $1$ 判断 $\mathrm{rank}(A)=2$ 且 $\|A\|=0$，从而确定构造方向 | [查看解析](/filter?id=2026-AP-BUPT-02) |
| 2026 | 华中师范大学 | 二-13 | 本题结论即 Sylvester 秩不等式，可用线性映射的像与原像维数证明 | [查看解析](/filter?id=2026-HA-CCNU-13) |
| 2026 | 华南理工大学 | 3 | 利用分块矩阵的秩不变性推出两个矩阵秩之差等于 m-n | [查看解析](/filter?id=2026-HA-SCUT-03) |
| 2026 | 南京理工大学 | 一-4 | 用系数矩阵和增广矩阵的秩判断解的存在性与唯一性。 | [查看解析](/filter?id=2026-HA-NJUST-04) |
| 2026 | 南京理工大学 | 一-12 | 由 A(A-E)=0 得秩和上界，再由 E=A-(A-E) 得秩和下界。 | [查看解析](/filter?id=2026-HA-NJUST-12) |
| 2026 | 南开大学 | 2 | 矩阵元素为二次型结构，可分解为三个秩一矩阵之和，从而秩不超过 3 | [查看解析](/filter?id=2026-HA-NKU-02) |
| 2026 | 南开大学 | 8 | 利用乘积秩不增推出 rank A^2=rank A，再由 rank B 确定分块 B11。 | [查看解析](/filter?id=2026-HA-NKU-08) |
| 2026 | 厦门大学 | 一-3 | 用最高阶子式是否全为零来判断含参数向量组的秩。 | [查看解析](/filter?id=2026-HA-XMU-03) |
| 2026 | 厦门大学 | 一-4 | 利用 Frobenius 秩不等式约束 rank(A^2) 的上界。 | [查看解析](/filter?id=2026-HA-XMU-04) |
| 2026 | 合肥工业大学 | 2 | 由行向量的线性关系确定系数矩阵及增广矩阵的秩。 | [查看解析](/filter?id=2026-HA-HFUT-02) |
| 2026 | 哈尔滨工业大学 | 2 | 识别 a1^T+1b^T 的秩至多为 2，从而利用低秩扰动的行列式公式 | [查看解析](/filter?id=2026-HA-HIT-02) |
| 2026 | 哈尔滨工业大学 | 3 | 利用秩的不等式从 AX=E_m 推出 rank(A)=m | [查看解析](/filter?id=2026-HA-HIT-03) |
| 2026 | 四川大学 | 二-1 | 通过比较系数矩阵与增广矩阵的秩序判定方程组是否有解。 | [查看解析](/filter?id=2026-HA-SCU-01-2) |
| 2026 | 四川大学 | 三-2 | 证明 A+B 可逆后，C 为 B 与可逆矩阵之积，从而秩相等 | [查看解析](/filter?id=2026-HA-SCU-02-3) |
| 2026 | 安徽大学 | 一-4 | 由矩阵乘积为零及差为可逆矩阵，结合秩不等式推出秩和等于阶数 | [查看解析](/filter?id=2026-HA-AHU-04) |
| 2026 | 山东大学 | 一-2 | 利用秩为 1 时列空间为一维，写出秩一分解 $A=ab^{T}$ | [查看解析](/filter?id=2026-LO-SDU-02) |
| 2026 | 山西师范大学 | 3 | 对增广矩阵作初等行变换求系数矩阵与增广矩阵的秩 | [查看解析](/filter?id=2026-HA-SXNU-03) |
| 2026 | 山西师范大学 | 6 | 利用零空间维数与矩阵秩的关系证明 r(AA^T)=r(A)，并计算分块矩阵的秩。 | [查看解析](/filter?id=2026-HA-SXNU-06) |
| 2026 | 新疆大学 | 7 | 利用线性无关解之差估计导出组解空间维数，再由非零二阶子式确定矩阵的秩。 | [查看解析](/filter?id=2026-HA-XJU-07) |
| 2026 | 江南大学 | 二-3 | 由 $Ax=0$ 仅有零解推出 $A$ 满秩 | [查看解析](/filter?id=2026-HA-JNU-03) |
| 2026 | 江南大学 | 二-5 | 由 $A$ 非零且 $AA^{\mathrm{T}}=\|A\|I$ 推出 $A$ 满秩 | [查看解析](/filter?id=2026-HA-JNU-05) |
| 2026 | 江苏师范大学 | 9 | 利用 A 可逆推出各行块行满秩。 | [查看解析](/filter?id=2026-HA-JSNU-09) |
| 2026 | 江西师范大学 | 一-4 | 矩阵等价由秩唯一决定，并由 Im A 包含于 Ker A 推出秩不超过 2 | [查看解析](/filter?id=2026-HA-JXNU-04) |
| 2026 | 河海大学 | 二-7 | 通过消元与秩判断两个方程组是否同解。 | [查看解析](/filter?id=2026-HA-HHU-07) |
| 2026 | 河海大学 | 二-10 | 利用 rank(A^TA)=rank(A) 及行列式为零确定参数 a。 | [查看解析](/filter?id=2026-HA-HHU-10) |
| 2026 | 河海大学 | 三-14 | 利用并排矩阵与上下堆叠矩阵的秩刻画列空间、行空间的包含关系。；通过 $A=PQ$、$B=UV$ 将可解性与唯一性问题化归为满秩矩阵的映射性质。 | [查看解析](/filter?id=2026-HA-HHU-14) |
| 2026 | 浙江大学 | 一-4 | 由坐标向量判断所给向量组的线性无关性与秩。 | [查看解析](/filter?id=2026-HA-ZJU-04) |
| 2026 | 浙江大学 | 一-5 | 由 $r(A)=3$ 得齐次解空间维数为 $5-3=2$。 | [查看解析](/filter?id=2026-HA-ZJU-05) |
| 2026 | 湖南大学 | 7 | 本题实质是 Frobenius 秩不等式，用矩阵秩的维数含义证明。 | [查看解析](/filter?id=2026-HA-HNU-07) |
| 2026 | 湖南师范大学 | 一-3 | 矩阵秩≥2 等价于存在非零二阶子式；结合非零矩阵排除零秩。 | [查看解析](/filter?id=2026-HA-HUNNU-03) |
| 2026 | 湖南师范大学 | 三-12 | 通过伴随矩阵的秩性质排除 $A$ 奇异的情形 | [查看解析](/filter?id=2026-HA-HUNNU-12) |
| 2026 | 电子科技大学 | 一-3 | 用秩不等式给出 $AC$ 的秩下界并构造取等情形 | [查看解析](/filter?id=2026-HA-UESTC-03) |
| 2026 | 电子科技大学 | 一-6 | 用维数公式 dim(U+W)=dim U+dim W-dim(U∩W) 求最大和空间维数 | [查看解析](/filter?id=2026-HA-UESTC-06) |
| 2026 | 电子科技大学 | 二-8 | 用系数矩阵与增广矩阵同秩且秩小于未知数个数刻画非唯一表示 | [查看解析](/filter?id=2026-HA-UESTC-08) |
| 2026 | 电子科技大学 | 三-11 | 利用核空间包含关系及矩阵乘积秩的标准估计处理极值。 | [查看解析](/filter?id=2026-HA-UESTC-11) |
| 2026 | 福州大学 | 一-4 | 利用乘积可逆时乘积的秩等于其阶数，再结合乘积秩不超过各因子的秩推出 A 的秩。 | [查看解析](/filter?id=2026-HA-FZU-04) |
| 2026 | 苏州大学 | 2 | 利用线性映射的核与秩关系，以及可逆矩阵不改变矩阵的秩 | [查看解析](/filter?id=2026-HA-SUDA-02) |
| 2026 | 苏州科技大学 | 3 | 用矩阵秩的比较判定方程组相容性 | [查看解析](/filter?id=2026-HA-USTS-03) |
| 2026 | 西北工业大学 | 3 | 利用秩与可逆分块变换，建立两个矩阵秩之间的关系并推出可逆性。 | [查看解析](/filter?id=2026-HA-NWPU-03) |
| 2026 | 西南交通大学 | 一-5 | 由自由未知量个数确定系数矩阵的秩，并据此处理列向量关系。 | [查看解析](/filter?id=2026-HA-SWJTU-05) |
| 2026 | 西南财经大学 | 3 | 用系数矩阵可逆推出两向量组等价，从而秩相同 | [查看解析](/filter?id=2026-HA-SWUFE-03) |
| 2026 | 重庆统考 | 一-2 | 将行列式对应矩阵分解为两个秩不超过 1 的矩阵之和，从而判断其秩不超过 2。 | [查看解析](/filter?id=2026-HA-CQTK-02) |
| 2026 | 重庆统考 | 一-5 | 将四个生成矩阵按标准基写成坐标矩阵，通过坐标矩阵的秩确定生成子空间的维数。 | [查看解析](/filter?id=2026-HA-CQTK-05) |
| 2026 | 重庆统考 | 一-7 | 由系数矩阵的秩确定齐次解空间维数并讨论解向量组的极大无关组 | [查看解析](/filter?id=2026-HA-CQTK-07) |
| 2026 | 重庆统考 | 二-10 | 由矩阵乘积为零得到秩与零空间维数的约束 | [查看解析](/filter?id=2026-HA-CQTK-10) |
| 2026 | 长安大学 | 一-8 | 将元素矩阵分解为两个秩不超过 1 的矩阵之和，从而得到 rank≤2 | [查看解析](/filter?id=2026-HA-CHD-08) |
| 2026 | 长安大学 | 一-9 | 利用矩阵的秩等于线性映射像空间维数，判断对任意右端项均有解时系数矩阵的秩。 | [查看解析](/filter?id=2026-HA-CHD-09) |
| 2026 | 长安大学 | 一-15 | 由 $\operatorname{rank}(A+B)=n$ 推出 $A+B$ 的零空间为零 | [查看解析](/filter?id=2026-HA-CHD-15) |
| 2026 | 陕西师范大学 | 4 | 利用秩分解和秩的估计刻画秩为给定值的矩阵。 | [查看解析](/filter?id=2026-HA-SNNU-04) |

<!-- AUTO-QUESTIONS-END -->
