# ZiiMath 自动化脚本流水线

本目录只保留主力流水线脚本；历史一次性补丁已归档至 `scripts/_legacy/`。

## 流水线总览

```text
原始 PDF / 照片文件夹
   │
   ▼ 1. parse_pdf.py          (MinerU VLM 解析 -> _parsed/)
   │
   ▼ 2. split_papers.py       (拆分为单校试卷 + v2 基础清洗 -> papers/<year>/)
   │
   ▼ 3. ai_standardize_papers.py (AI 精校统一 v2 格式 -> _ai_proofread/，验收后再人工拷入 papers/)
   │
   ▼ 4. lint_papers.py        (统一格式与 OCR 体检 -> _parsed/lint_report.md)
   │
   ▼ 5. extract_questions.py  (提取单题 -> data/questions.json)
   │
   ▼ 6. tag_questions.py      (AI 语义考点打标/重标 -> data/questions.json)
   │
   ▼ 7. build_pages.py        (生成 topics/、wiki/ 与 papers/<year>/README.md)
   │
   └─► solve_questions.py     (可选：按考点/学校批量生成解答与知识点，默认 --limit 5)
```

## 新增一年真题（例如 2027）标准命令

| 步骤 | 命令 | 说明 |
| :---: | :--- | :--- |
| 1a | `.\.venv\Scripts\python.exe scripts/parse_pdf.py` | 批量解析 `_raw_pdfs/` 下的所有 PDF |
| 1b | `.\.venv\Scripts\python.exe scripts/parse_pdf.py --images-dir "路径/2027真题照片"` | 将多张 JPG/PNG 按文件名排序合成为 PDF 后再解析 |
| 2 | `.\.venv\Scripts\python.exe scripts/split_papers.py` | 拆分为单校 `.md`，同步清洗规则与 `papers/<year>/README.md` |
| 3 | `.\.venv\Scripts\python.exe scripts/ai_standardize_papers.py --provider modelscope` | AI 精校并输出到 `_ai_proofread/`（绝不直接覆盖 `papers/`） |
| 4 | `.\.venv\Scripts\python.exe scripts/lint_papers.py --check-questions` | 对 `papers/` 与 `data/questions.json` 执行统一体检 |
| 5a | `.\.venv\Scripts\python.exe scripts/extract_questions.py` | 升级规则提取单题（跳过 `> 注：`、纯标题、`[题目缺失]`） |
| 5b | `.\.venv\Scripts\python.exe scripts/tag_questions.py --only-missing` | 仅用 AI 精标新题/待分类题（默认 Gemini） |
| 6 | `.\.venv\Scripts\python.exe scripts/build_pages.py` | 自动刷新 `topics/`、`wiki/` 与 `papers/<year>/README.md` |
| 7（可选） | `.\.venv\Scripts\python.exe scripts/solve_questions.py --topic 一致连续 --limit 5` | 试点生成 AI 参考解答并写入 `knowledge_points`（自动跳过 `incomplete` 题） |

## 注意事项

- `.env`、`papers/` 外的 `_raw_pdfs/`、`_parsed/`、`_ai_proofread/` 均为本地工作目录，不会被 VitePress 构建。
- `solve_questions.py` 默认限制 `--limit 5` 防止误刷 API 额度；新知识点会先进入 `data/knowledge.json` 的 `pending_knowledge` 待审缓冲区。
