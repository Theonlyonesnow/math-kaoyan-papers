# ZiiMath 自动化脚本流水线（v3 分片静态架构）

本目录只保留主力流水线脚本；历史一次性补丁已归档至 `scripts/_legacy/`。

## 数据目录结构（`data/`）

```text
data/
├── manifest.json            # 轻量总目录：年份列表、各科题数、已解进度、每份试卷进度
├── taxonomy.json            # 考点分类表
├── knowledge.json           # 核心知识点词典 + 待审新知识点缓冲池
├── schools.json             # 校名简称/英文缩写映射表（code/name/aliases）
├── id_map.json              # 旧中文 ID -> 新英文短 ID 兼容映射
└── 2026/
    ├── questions.json       # 仅存元数据 + 题干（不含长解答正文）
    └── solutions/           # 解答按科目/整卷分组并按体积分片，前端按需懒加载
        ├── MA-01.json       # 约 125 KiB 目标体积的编号 shard
        ├── HA-01.json
        └── MIX-01.json
```

新题目 ID 规则：`<YEAR>-<SUBJ_CODE>-<SCHOOL_CODE>-<QNUM_2DIGIT>`（如 `2026-MA-SJTU-06`），同时保留 `legacy_id` 兼容旧链接。

重新整理年度解答分片：`python scripts/repack_solutions.py --year 2026`。默认目标约 125 KiB，整卷尽量放在同一 shard；单卷超过 160 KiB 时才按题拆分。题目元数据通过 `solution_shard` 定位分包，manifest 索引 shard 路径、题数、字节数和学校列表。

2026 年有 1,573 道题，其中 51 道标记为回忆不全；其余完整题的 AI 初稿解答覆盖率为 1,522 / 1,522（100.0%）。该覆盖率只统计 AI 初稿是否存在，不代表人工复核完成；人工复核完成率尚未统计。

## 流水线总览

```text
原始 PDF / 照片文件夹
   │
   ▼ 1. parse_pdf.py             (MinerU VLM 解析 -> _parsed/)
   │
   ▼ 2. split_papers.py          (拆分为单校试卷 + 基础清洗 -> papers/<year>/)
   │
   ▼ 3. ai_standardize_papers.py (AI 精校统一格式 -> _ai_proofread/，验收后再人工拷入 papers/)
   │
   ▼ 4. lint_papers.py           (统一格式与 v3 分片体检 -> _parsed/lint_report.md)
   │
   ▼ 5. data_store.py            (v3 分片读写与 manifest.json 汇总公共模块)
   │
   ▼ 5a. extract_questions.py    (按 --year 从 papers/<year>/ 提取到 data/<year>/，增量合并且保真 v3 字段)
   │
   ▼ 5b. tag_questions.py        (按年份补标 topics：只读/写 data/<year>/，支持 --dry-run/--only-missing)
   │
   ▼ 6. build_pages.py           (生成轻量化 topics/、wiki/ 与 papers/<year>/README.md)
   │
   └─► solve_questions.py        (可选：批量生成多解法 AI 参考解答，人工解答永不覆盖)
```

> `scripts/extract_questions.py` 已适配 v3：按 `--year <年份>` 通过 `data_store.py` 写入 `data/<year>/questions.json`，支持 `--dry-run` 预演、增量合并与 v3 字段保真；未知学校/科目会阻断并要求先补映射表。新年份标准流程：先 `extract_questions.py --year <年份> --dry-run` 预检 → 正式抽取 → `tag_questions.py --year <年份> --only-missing --dry-run` 预检 → 正式补标。

## 常用命令

| 步骤 | 命令 | 说明 |
| :---: | :--- | :--- |
| 1a | `.\.venv\Scripts\python.exe scripts/parse_pdf.py` | 批量解析 `_raw_pdfs/` 下的所有 PDF |
| 1b | `.\.venv\Scripts\python.exe scripts/parse_pdf.py --images-dir "路径/2027真题照片"` | 将多张 JPG/PNG 按文件名排序合成为 PDF 后再解析 |
| 2 | `.\.venv\Scripts\python.exe scripts/split_papers.py` | 拆分为单校 `.md`，同步清洗规则与 `papers/<year>/README.md` |
| 3 | `.\.venv\Scripts\python.exe scripts/ai_standardize_papers.py --provider modelscope` | AI 精校并输出到 `_ai_proofread/`（绝不直接覆盖 `papers/`） |
| 4 | `.\.venv\Scripts\python.exe scripts/lint_papers.py --check-questions` | 对 `papers/` 与 `data/<year>/` 分片执行统一体检（PR 自动运行） |
| 4b | `.\.venv\Scripts\python.exe scripts/extract_questions.py --year <年份> --dry-run` | 纯本地预演：输出待提取试卷数、新增/更新/未变化题数；未知学校/科目列为阻断警告，零写入 |
| 4c | `.\.venv\Scripts\python.exe scripts/extract_questions.py --year <年份>` | 通过 `data_store.py` 按年提取并增量合并到 `data/<year>/questions.json`，自动重建 manifest 并增量补 `id_map.json`；已有题的 `topics`/`difficulty`/`solution_shard`/`incomplete` 等严格保留，已解题目题干默认不覆盖（需显式 `--update-solved-stems`） |
| 5 | `.\.venv\Scripts\python.exe scripts/solve_questions.py --stats` | 基于分片与 `manifest.json` 统计进度（含人工/AI 解答数） |
| 5b | `.\.venv\Scripts\python.exe scripts/tag_questions.py --year <年份> --only-missing --dry-run` | 纯本地预演：仅统计空/占位 `topics`（`[]`、`["待分类"]`、`["其他"]`），不调 API、零写入；去掉 `--dry-run` 才真正打标 |
| 5c | `.\.venv\Scripts\python.exe scripts/tag_questions.py --year <年份> --only-missing` | 通过 `data_store.py` 按年补标 `topics`，已有非占位标签默认严格保护（仅显式 `--overwrite-existing` 才覆盖）；断点按年存于 `_parsed/retag_done_<year>.json`，写入后自动 `rebuild_manifest()` |
| 6 | `.\.venv\Scripts\python.exe scripts/build_pages.py` | 自动刷新轻量化 `topics/`、`wiki/` 与 `papers/<year>/README.md` |
| 7（可选） | `.\.venv\Scripts\python.exe scripts/solve_questions.py --topic 一致连续 --limit 4 --batch-size 4` | 生成多解法 AI 参考解答与知识点（自动跳过 `incomplete` 与已有 AI 初稿，绝不改动 `human_solutions`） |

排版预览：`python scripts/polish_solutions.py --dry-run` 会遍历编号 shard；人工检查后再加 `--write`。

## 注意事项

- `.env`、`_raw_pdfs/`、`_parsed/`、`_ai_proofread/` 与 `public/data/` 均已加入 `.gitignore`。
- VitePress 构建前会自动通过 `syncPublicData()` 将 `data/` 分片同步到 `public/data/`。
- `topics/` 考点页不再重复内嵌长解答正文，改为轻量化卡片并一键跳转 `/filter?id=<new_id>`，防止未来扩充多年题库时 SSR OOM。
- `scripts/tests/` 存放离线单元测试（`python -m unittest discover -s scripts/tests`），只使用临时目录合成数据并 mock 外部 API，不读写真实 `data/2026/`。
