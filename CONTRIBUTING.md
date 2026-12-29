# 参与贡献指南（ZiiMath）

感谢参与完善 **ZiiMath** 公益开源数学考研真题库！无论是一个公式的修正、一条定理反例，还是一份往年真题线索，都能帮到更多数学系考研同学。

> 仅收录**公开回忆版纯试题**，请勿提交盗版扫描件、商业机构版权解析或包含水印的资料。

---

## 1. 提交勘误

发现公式识别错误、错别字、题号缺失或学校切分问题时：

- **最简单**：打开在线网站对应试卷底部，点击「在 GitHub 上编辑勘误」直接提 PR；
- **不想改文件**：提交 [真题勘误 Issue](./.github/ISSUE_TEMPLATE/errata.md)，附上年份、学校、科目、题号及正确内容；
- **认领已知问题**：欢迎直接查看 [ISSUES_INDEX.md](./ISSUES_INDEX.md) 中的 `[回忆不全]`、`[疑似有误]`、`[题目缺失]` 条目。

## 2. 补充缺失年份或 2027 新真题（ZiiMath v2 格式）

如果你手上只有照片、PDF 或网盘链接，不想自己排版，直接提交 [新真题投稿 Issue](./.github/ISSUE_TEMPLATE/add_paper.md) 即可。

如果你愿意直接提交 Markdown PR，请按以下 **v2 格式** 放到对应目录：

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

常用流水线脚本（适合批量录入，详情见 [scripts/README.md](./scripts/README.md)）：

```bash
python scripts/lint_papers.py --check-questions   # 体检格式与 LaTeX 语法
python scripts/extract_questions.py               # 更新 data/questions.json
python scripts/build_pages.py                     # 刷新 topics/、wiki/ 与 papers/<year>/README.md
```

## 3. 给 `wiki/` 补充定理或反例

`wiki/<科目>/<知识点>.md` 分为上下两区：

- **上方正文区**（核心概念/定理、常见题型与解题套路、易错点与反例）：可放心直接编辑，重跑 `scripts/build_pages.py` **不会覆盖**；
- **下方 `<!-- AUTO-QUESTIONS-START -->` 区块**：由脚本自动汇总关联真题，请勿手动修改。

完成人工校对后，可将页面顶部状态行改为：

```markdown
> 所属科目：数学分析 · 状态：`已人工核验`
```

重跑 `scripts/build_pages.py` 后，`wiki/README.md` 会自动扫描并更新状态统计。

## 4. 贡献人工校对解答

我们欢迎补充经过人工验证的严谨解答：

1. **单题参考解答**：在 `data/questions.json` 中找到对应 `id` 的题目，完善 `ai_solution` 字段（或新增校对说明），然后在 PR 中注明「已人工校对」及验证思路；
2. **整卷状态更新**：如整份试卷题干已逐题核对无误，可将 YAML Frontmatter 中的 `status` 更新为 `已人工核验`；
3. **同步生成页面**：运行 `python scripts/build_pages.py` 刷新对应站点页面与索引。

## 5. 提交 PR 前

请对照 [PR 自检模板](./.github/PULL_REQUEST_TEMPLATE.md) 做简单检查。小改动直接网页编辑提交即可，无需完整本地环境。
