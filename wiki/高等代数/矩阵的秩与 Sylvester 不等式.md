# 矩阵的秩与 Sylvester 不等式

> 所属科目：高等代数 · 状态：`AI 初稿`

> 常见别名：Sylvester 不等式 / 西尔维斯特不等式 / Frobenius 不等式 / 秩不等式 / 矩阵的秩与子式刻画 / 矩阵的秩 / 满秩分解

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
| 2026 | 电子科技大学 | 一-3 | 用秩不等式给出 \(AC\) 的秩下界并构造取等情形 | [查看解析](/filter?id=2026-HA-UESTC-03) |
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
