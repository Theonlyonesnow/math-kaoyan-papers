# 参与贡献指南（ZiiMath）

感谢参与完善 **ZiiMath** 公益开源数学考研真题库！无论是一个公式的修正、一条定理反例，还是一份往年真题线索，都能帮到更多数学系考研同学。

> 本项目收录考研数学真题及 AI/人工参考解答。AI 解答均为初稿，除非明确标记已人工核验。请勿提交未授权扫描件、商业机构版权解析、个人信息或本地私密资料。

---

## 1. 提交勘误

发现公式识别错误、错别字、题号缺失或学校切分问题时：

- **最简单**：打开在线网站对应试卷底部，点击「在 GitHub 上编辑勘误」直接提 PR；
- **不想改文件**：提交 [真题勘误 Issue](./.github/ISSUE_TEMPLATE/errata.md)，附上年份、学校、科目、题号及正确内容；
- **认领已知问题**：欢迎直接查看 [ISSUES_INDEX.md](./ISSUES_INDEX.md) 中的 `[回忆不全]`、`[疑似有误]`、`[题目缺失]` 条目。

## 2. 补充缺失年份或新年份真题

如果你手上只有照片、PDF 或网盘链接，不想自己排版，直接提交 [新真题投稿 Issue](./.github/ISSUE_TEMPLATE/add_paper.md) 即可。

如果你愿意直接提交 Markdown PR，请按当前试卷规范放到对应目录：

```text
papers/<年份>/<科目>/<学校>.md
# 例：papers/2027/数学分析/复旦大学.md
# 例：papers/2024/高等代数/清华大学.md
```

文件顶部必须包含 YAML Frontmatter：

```yaml
---
year: 2027
subject: 数学分析
school: 示例大学
source: 考生回忆版整理
status: 人工初校
---

# 示例大学 2027 年数学分析

1. 题目正文，行内公式用 $...$，独立公式用 $$...$$。

2. （若题干残缺或不确定，保留原文并显式打标：`[回忆不全]`、`[题目缺失]` 或 `[疑似有误]`，切勿自行编造。）
```

在本地完成新年份整理后，常用校验与生成命令（详情见 [scripts/README.md](./scripts/README.md)）：

```powershell
python -m unittest discover -s scripts/tests -v
python scripts/pipeline/lint_papers.py --check-questions
python scripts/pipeline/build_pages.py
$env:NODE_OPTIONS='--max-old-space-size=6144'; npm run docs:build
```

PR 工作流会对相关改动运行 81 项离线单测（v3 抽题/打标、章节标题/说明句回归、Wiki 状态统计、长公式折行、归档导出、知识点打标与 origin 修订引擎）、题库 lint 和 6144 MB 站点构建；合并到 main 后由 GitHub Pages 工作流部署（`npm ci` + npm 缓存）。

题目数据采用 v3 结构：`data/<year>/questions.json` 存题干与元数据；每题的 `solution_shard` 指向 `data/<year>/solutions/<shard>.json`。`tag_questions.py` 与 `extract_questions.py` 均已适配 v3：`extract_questions.py --year <年份>` 按年抽取并增量合并（`--dry-run` 可预演；已有题的 `topics`/`difficulty`/`solution_shard` 等保护不覆盖；未知学校/科目需先补映射表），`tag_questions.py --year <年份>` 通过 `data_store.py` 只更新 `topics`（已有非占位标签默认受保护，写入后自动重建 `manifest.json`）。新增年份请先 `--dry-run` 预检。`build_pages.py` 会重建 `data/manifest.json` 并改写 `topics/`、`wiki/` 反链与年度试卷索引，**不得与 `solve_questions.py`、`repack_solutions.py`、`extract_questions.py` 等数据写入脚本并发运行**，请单独执行。

## 3. 给 `wiki/` 补充定理或反例

`wiki/<科目>/<知识点>.md` 分为上下两区：

- **上方正文区**（核心概念/定理、常见题型与解题套路、易错点与反例）：可放心直接编辑，重跑 `scripts/pipeline/build_pages.py` **不会覆盖**；
- **下方 `<!-- AUTO-QUESTIONS-START -->` 区块**：由脚本自动汇总关联真题，请勿手动修改。

完成人工校对后，可将页面顶部状态行改为：

```markdown
> 所属科目：数学分析 · 状态：`已人工核验`
```

重跑 `scripts/pipeline/build_pages.py` 后，`wiki/README.md` 会自动扫描并更新状态统计。

## 4. 贡献人工校对解答

我们欢迎补充经过人工验证的严谨解答：

1. 在 `data/<year>/questions.json` 按题目 `id` 找到记录，并读取其 `solution_shard`；对应解答条目位于 `data/<year>/solutions/<solution_shard>.json`，对象键为该题 ID。
2. 在该条目的 `human_solutions` 数组中新增人工解答对象，至少包含清楚的 Markdown/LaTeX 解答正文 `content`；可附作者署名和 ISO 8601 完成时间。不要覆盖 `ai_solutions`，不要仅因补入 AI 初稿就标记人工核验。
3. PR 描述中注明校验方法、关键推导依据，以及是否对照过原题；若原题有歧义，保留原文并使用 `[疑似有误]` 等标记，不要擅自改题。
4. 数据结构变更需确认 `solution_shard` 与 manifest 一致，并运行下方 lint 命令。

## 5. Markdown 与 LaTeX 红线

- 行内公式使用 `$...$`，独立公式使用 `$$...$$`；不要使用 `\(...\)` 或 `\[...\]` 定界符。
- 禁止新增 `\operatorname`、`\rank`、`\displaylimits`、`\oiint` 等项目不兼容宏；多行公式、矩阵和分段函数使用现有支持的 fenced math 格式，并检查环境闭合。
- 不要将公式放进普通代码围栏，不要为了“修正”自行补造回忆不全条件。
- 不要手改 `public/data/` 或生成的 topics/Wiki 自动反链区块。

## 6. 提交 PR 前

请运行并确认通过：

```powershell
.\.venv\Scripts\python.exe scripts/pipeline/lint_papers.py --check-questions
```

同时对照 [PR 自检模板](./.github/PULL_REQUEST_TEMPLATE.md) 检查 diff，确认没有临时文件、私密资料或未经核验的版权内容。小型文字勘误也可通过网页编辑提交。
