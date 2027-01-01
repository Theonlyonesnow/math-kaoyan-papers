# ZiiMath — 公益开源数学考研真题库

[![在线阅读](https://img.shields.io/badge/在线阅读-VitePress_Site-3eaf7c?style=for-the-badge)](https://theonlyonesnow.github.io/math-kaoyan-papers/)
[![2026 AI 初稿解答覆盖](https://img.shields.io/badge/2026_AI_初稿解答-100.0%25_(1%2C516%2F1%2C516)-3b82f6?style=for-the-badge)](./papers/2026/README.md)
[![AI 多解法参考解答初稿](https://img.shields.io/badge/AI_初稿解答-100.0%25_(1%2C516%2F1%2C516)-f59e0b?style=for-the-badge)](./ISSUES_INDEX.md)

**在线网站入口：[https://theonlyonesnow.github.io/math-kaoyan-papers/](https://theonlyonesnow.github.io/math-kaoyan-papers/)**

- 支持按 **年份 / 科目 / 学校** 浏览整卷，或 **按考点精准刷题**（含 **`Ctrl + K` 全局搜题**、深浅色切换与手机端适配）。
- **在线阅读 vs GitHub 源码**：日常刷题推荐打开在线网站，公式与矩阵渲染更流畅；发现误差可直接点网页底部「在 GitHub 上编辑勘误」提 PR，或在本仓库提交 Issue。

> [!IMPORTANT]
> **免责与版权声明**
> - 本仓库收录考研数学真题及参考解答，内容主要整理自公开的「考生回忆版」，仅供个人学习与交流使用，严禁用于任何商业用途。
> - 2026 年共有 1,567 道题，其中 1,516 道完整题均有 AI 多解法参考解答初稿（AI 初稿解答覆盖率 100.0%，统计口径排除 51 道回忆不全题）；**人工复核完成率尚未统计，AI 初稿不代表已完成人工核验**。对于回忆不全或疑似有误的题目，保留原文并显式标注，不擅自补造或改写原题。
> - 如有任何版权或权益问题，请通过 GitHub Issue 联系，我们将在核实后第一时间删除。

## 快速导航

| 入口 | 说明 | 数量 / 状态 |
| :--- | :--- | :--- |
| [按考点刷题总览](./topics/README.md) | 数学分析 12 类 · 高等代数 9 类 · 拓展科目 7 类（解析几何/常微分方程/近世代数/概率论/复变/实变/微分几何） | **1567** 题（100% 已标注） |
| 2026 AI 多解法参考解答初稿 | 完整题 AI 初稿覆盖率 **100.0%**；全库共 1,567 题，排除 51 道回忆不全题 | **1,516 / 1,516**；人工复核完成率尚未统计 |
| [知识点讲解 Wiki](./wiki/README.md) | Wiki 2.0：126 条词典、125 篇活跃页均已完成 AI 初稿；课堂式分节与例题卡片，页面自动关联真题 | **125 / 125**；人工复核尚未完成 |
| [2026 年真题索引](./papers/2026/README.md) | 数学分析 71 份 · 高等代数 66 份（含合并卷） | **137** 份 |
| [待核验问题总表](./ISSUES_INDEX.md) | 集中汇总全库 `[回忆不全]`、`[疑似有误]`、`[题目缺失]` 题目 | 欢迎认领勘误 / 补题 |
| 2010–2025 年真题 | 持续整理收集中 | 欢迎投稿 / PR |

## 目录结构

```text
ZiiMath/
├── papers/                # 按年份/科目/学校整理的整卷真题（Markdown + LaTeX）
│   └── 2026/
│       ├── 数学分析/      # 71 份高校试卷
│       └── 高等代数/      # 66 份高校试卷
├── topics/                # 自动生成的 28 个考点汇总页（按科目分类）
├── wiki/                  # 知识点讲解 Wiki（人工区保留 + 自动刷新关联真题表）
├── data/                  # v3 题库：questions.json 存题干与元数据，solutions/ 按逻辑包及整卷分片存解答，manifest.json 提供索引
├── scripts/               # 解析、拆分、体检、生成与维护工具
│   └── tests/             # v3 抽取/打标离线单元测试
├── .vitepress/            # VitePress 配置、KaTeX 插件与 Vue 主题组件
├── public/                # favicon.svg、logo.svg 等公开静态资源
├── .github/workflows/     # PR lint/build 门禁与 Pages 部署
└── ISSUES_INDEX.md        # 待人工核验/回忆不全题目总汇
```

## 技术栈与构建

- 站点使用 VitePress 1.6、Vue 3，部署到 GitHub Pages。
- 正文 Markdown 与 `/filter` 数学公式统一使用 KaTeX；正文在构建期生成静态 HTML，筛题页按需加载 KaTeX。
- `public/favicon.svg` 与 `public/logo.svg` 共用雪花 × 4D 超立方体视觉标记。
- PR 工作流运行 Python 离线单测、`lint_papers.py --check-questions` 和 4 GB VitePress 构建；正式部署使用 `npm ci` 与 npm 缓存。
- 脚本说明和本地验证命令见 [scripts/README.md](./scripts/README.md)。

## 当前进度

- [x] **2026 年整卷入库**：137 份高校数分/高代真题（MinerU VLM 解析 + 去水印）
- [x] **v3 结构化题库**：题干与元数据独立存储，参考解答按逻辑包及整卷分片，前端按需加载
- [x] **考点题库与全量重标**：拆分单题并完成全量 AI 语义校准，清除假题/注记行，`待分类` 与 `其他` 均已清零
- [x] **免费在线站点**：GitHub Pages + VitePress 自动构建部署，首页直达全部 28 个考点
- [x] **Wiki 2.0**：126 条正式词典，125/125 篇活跃页完成 AI 初稿（尚待人工复核）
- [x] **P2 工程闭环**：抽题与打标适配 v3；PR 执行 31 项离线单测、题库 lint 和站点构建
- [ ] **2010–2025 历年真题补充**：持续收集和整理真题
- [x] **AI 初稿解答覆盖**：完整题 1,516 / 1,516（100.0%；排除 51 道回忆不全题）；人工复核完成率尚未统计

## 参与贡献

数学系考研资料长期存在散落、残缺与高价倒卖的问题，欢迎大家一起完善这个免费开源真题库，完整流程见 [贡献指南（CONTRIBUTING.md）](./CONTRIBUTING.md)：

- **公式 / 文字勘误**：对照 [ISSUES_INDEX.md](./ISSUES_INDEX.md) 或日常刷题时发现识别错误，可直接点击网页底部「在 GitHub 上编辑勘误」发起 PR，或提交 [勘误 Issue](./.github/ISSUE_TEMPLATE/errata.md)。
- **补充缺失年份 / 2027 真题**：欢迎按当前 v3 数据与 Markdown 规范提交 PR 补充 **2010–2025 年** 或 **2027 年** 真题，也可以直接在 [新真题投稿 Issue](./.github/ISSUE_TEMPLATE/add_paper.md) 贴出文字回忆、照片或线索链接。
- **完善 Wiki 与人工校对解答**：欢迎给 `wiki/` 补充定理证明与反例，或提交人工校对解答（提交 PR 前可参考 [PR 自检表](./.github/PULL_REQUEST_TEMPLATE.md)）。
- **分享扩散**：如果这个项目帮到了你，欢迎点个 **Star ⭐** 或分享给身边的数学系考研同学，让更多同学受益。
