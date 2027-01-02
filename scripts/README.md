# ZiiMath 自动化脚本流水线（v3 分片静态架构）

本目录按流水线职责划分为 4 个源码子目录 + 离线单测目录：

```text
scripts/
├── core/        # 公共读写层（data_store.py）
├── ingest/      # 原件解析与切卷（parse_pdf.py / split_papers.py / ai_standardize_papers.py）
├── pipeline/    # 抽取、打标、体检、重打包与站点页面生成（extract_questions / tag_questions / enrich_question_metadata / build_pages / lint_papers / repack_solutions）
├── content/     # AI 解答、Wiki 生成、公式与知识点维护（solve_questions / polish_solutions / clean_solution_briefs / generate_wiki / linkify_wiki_qids / wrap_long_formulas / normalize_knowledge / apply_knowledge_v2 / classify_pending_knowledge / audit_knowledge）
└── tests/       # 44 项离线单元测试（只用临时目录与 mock，不触碰真实 data/）
```

> 历史一次性补丁目录 `scripts/_legacy/` 仅保留于本地（已写入 `.gitignore` 并从 Git 索引移除）。

## 数据目录结构（`data/`）

```text
data/
├── manifest.json            # 轻量总目录：年份列表、各科题数、已解进度、每份试卷进度
├── taxonomy.json            # 考点分类表
├── knowledge.json           # 核心知识点词典 + 待审新知识点缓冲池
├── schools.json             # 校名简称/英文缩写映射表（code/name/aliases）
├── id_map.json              # 旧中文 ID -> 新英文短 ID 兼容映射
├── 2026/
│   ├── questions.json       # 仅存元数据 + 题干（不含长解答正文）
│   └── solutions/           # 解答按科目/整卷分组并按体积分片，前端按需懒加载
│       ├── MA-01.json       # 约 125 KiB 目标体积的编号 shard
│       ├── HA-01.json
│       └── MIX-01.json
├── 2025/
│   └── questions.json       # 已抽取并标注考点；暂无 solutions/（AI 解答待生成）
└── 2024/
    └── questions.json       # 已抽取并标注考点；暂无 solutions/（AI 解答待生成）
```

新题目 ID 规则：`<YEAR>-<SUBJ_CODE>-<SCHOOL_CODE>-<QNUM_2DIGIT>`（如 `2026-MA-SJTU-06`），同时保留 `legacy_id` 兼容旧链接。

重新整理年度解答分片：`python scripts/pipeline/repack_solutions.py --year 2026`。默认目标约 125 KiB，整卷尽量放在同一 shard；单卷超过 160 KiB 时才按题拆分。题目元数据通过 `solution_shard` 定位分包，manifest 索引 shard 路径、题数、字节数和学校列表。

全库现有 2024–2026 三年共 311 份卷、3,368 道题：2026 年 1,567 题（完整 1,516 全部有 AI 多解法初稿，回忆不全 51）、2025 年 508 题（完整 491、回忆不全 17）、2024 年 1,293 题（完整 1,230、回忆不全 63）。全库完整题 AI 初稿解答覆盖率为 1,516 / 3,237（46.8%），2025/2024 年解答待生成；该覆盖率只统计 AI 初稿是否存在，不代表人工复核完成，人工复核完成率尚未统计。

## 流水线总览

```text
原始 PDF / 照片文件夹
   │
   ▼ 1. ingest/parse_pdf.py             (MinerU VLM 解析 -> _parsed/)
   │
   ▼ 2. ingest/split_papers.py          (拆分为单校试卷 + 基础清洗 -> papers/<year>/)
   │
   ▼ 3. ingest/ai_standardize_papers.py (AI 精校统一格式 -> _ai_proofread/，验收后再人工拷入 papers/)
   │
   ▼ 4. pipeline/lint_papers.py         (统一格式与 v3 分片体检 -> _parsed/lint_report.md)
   │
   ▼ 5. core/data_store.py              (v3 分片读写与 manifest.json 汇总公共模块)
   │
   ▼ 5a. pipeline/extract_questions.py  (按 --year 从 papers/<year>/ 提取到 data/<year>/，增量合并且保真 v3 字段)
   │
   ▼ 5b. pipeline/tag_questions.py      (按年份补标 topics：只读/写 data/<year>/，支持 --dry-run/--only-missing)
   │
   ▼ 6. pipeline/build_pages.py         (生成轻量化 topics/、wiki/ 与 papers/<year>/README.md)
   │
   └─► content/solve_questions.py       (可选：批量生成多解法 AI 参考解答，人工解答永不覆盖)
```

> `scripts/pipeline/extract_questions.py` 已适配 v3：按 `--year <年份>` 通过 `core/data_store.py` 写入 `data/<year>/questions.json`，支持 `--dry-run` 预演、增量合并与 v3 字段保真；未知学校/科目会阻断并要求先补映射表。新年份标准流程：先 `extract_questions.py --year <年份> --dry-run` 预检 → 正式抽取 → `tag_questions.py --year <年份> --only-missing --dry-run` 预检 → 正式补标。

## 常用命令

| 步骤 | 命令 | 说明 |
| :---: | :--- | :--- |
| 1a | `.\.venv\Scripts\python.exe scripts/ingest/parse_pdf.py` | 批量解析 `_raw_pdfs/` 下的所有 PDF |
| 1b | `.\.venv\Scripts\python.exe scripts/ingest/parse_pdf.py --images-dir "路径/2027真题照片"` | 将多张 JPG/PNG 按文件名排序合成为 PDF 后再解析 |
| 2 | `.\.venv\Scripts\python.exe scripts/ingest/split_papers.py` | 拆分为单校 `.md`，同步清洗规则与 `papers/<year>/README.md` |
| 3 | `.\.venv\Scripts\python.exe scripts/ingest/ai_standardize_papers.py --provider modelscope` | AI 精校并输出到 `_ai_proofread/`（绝不直接覆盖 `papers/`） |
| 4 | `.\.venv\Scripts\python.exe scripts/pipeline/lint_papers.py --check-questions` | 对 `papers/` 与 `data/<year>/` 分片执行统一体检（PR 自动运行） |
| 4b | `.\.venv\Scripts\python.exe scripts/pipeline/extract_questions.py --year <年份> --dry-run` | 纯本地预演：输出待提取试卷数、新增/更新/未变化题数；未知学校/科目列为阻断警告，零写入 |
| 4c | `.\.venv\Scripts\python.exe scripts/pipeline/extract_questions.py --year <年份>` | 通过 `core/data_store.py` 按年提取并增量合并到 `data/<year>/questions.json`，自动重建 manifest 并增量补 `id_map.json`；已有题的 `topics`/`difficulty`/`solution_shard`/`incomplete` 等严格保留，已解题目题干默认不覆盖（需显式 `--update-solved-stems`） |
| 5 | `.\.venv\Scripts\python.exe scripts/content/solve_questions.py --stats` | 基于分片与 `manifest.json` 统计进度（含人工/AI 解答数） |
| 5b | `.\.venv\Scripts\python.exe scripts/pipeline/tag_questions.py --year <年份> --only-missing --dry-run` | 纯本地预演：仅统计空/占位 `topics`（`[]`、`["待分类"]`、`["其他"]`），不调 API、零写入；去掉 `--dry-run` 才真正打标 |
| 5c | `.\.venv\Scripts\python.exe scripts/pipeline/tag_questions.py --year <年份> --only-missing` | 通过 `core/data_store.py` 按年补标 `topics`，已有非占位标签默认严格保护（仅显式 `--overwrite-existing` 才覆盖）；断点按年存于 `_parsed/retag_done_<year>.json`，写入后自动 `rebuild_manifest()` |
| 6 | `.\.venv\Scripts\python.exe scripts/pipeline/build_pages.py` | 自动刷新轻量化 `topics/`、`wiki/` 与 `papers/<year>/README.md` |
| 7（可选） | `.\.venv\Scripts\python.exe scripts/content/solve_questions.py --topic 一致连续 --limit 4 --batch-size 4` | 生成多解法 AI 参考解答与知识点（自动跳过 `incomplete` 与已有 AI 初稿，绝不改动 `human_solutions`） |

排版预览：`python scripts/content/polish_solutions.py --dry-run` 会遍历编号 shard；人工检查后再加 `--write`。

长展示公式折行：`python scripts/content/wrap_long_formulas.py --dry-run` 只扫描 Wiki 正文区和 2026 解答 shard 中超过 85 字符的单行 `$$...$$` 公式，按顶层分隔符/关系链生成 `aligned` 候选，并用 KaTeX 校验原式与改写式；默认只预览，确认样本后才用 `--apply` 写入。矩阵、分段函数、已有多行环境和不满足长度收益阈值的公式会跳过；写入时保留 Wiki `AUTO-QUESTIONS` 区块，更新受影响 shard 并重建 manifest，同时生成本地 `_info_and_todo/active/LONG_FORMULAS_TIER3.md` 待人工处理清单。当前脚本范围固定为 2026，扩展新年份前需先增加 `--year` 支持。

## 知识库维护与质量工具（`scripts/content/`）

- `generate_wiki.py`：按 skeleton / legacy / all 范围生成 Wiki 2.0 草稿；支持 dry-run、断点续跑与人工核验页保护。调用模型前先检查目标范围和 prompt。
- `apply_knowledge_v2.py`：将审阅后的 Wiki 2.0 词典与映射应用到题库及解答 shard，先 dry-run 审阅，再显式写入。
- `audit_knowledge.py`、`normalize_knowledge.py`、`classify_pending_knowledge.py`：分别用于本地知识点审计、无语义别名规范化、以及生成待审分类映射草案；模型模式需显式启用。
- `linkify_wiki_qids.py`：将 Wiki 正文中的题目 ID 转成筛题页深链；`clean_solution_briefs.py`：清理解答知识点 brief 的公式定界符。
- `polish_solutions.py`：规范解答标题和短公式；`wrap_long_formulas.py`：保守折行超长单行展示公式（先 `--dry-run` 抽查，确认后才用 `--apply`）。

另见 `scripts/pipeline/enrich_question_metadata.py`（补齐缺失难度和空知识点；预览不调用服务）与 `scripts/pipeline/repack_solutions.py`（按年度显式重打包解答 shard）。

离线单测共 **44 项**：`test_extract_questions_v3.py` 17 项（v3 抽题 + 章节标题/说明句回归）、`test_tag_questions_v3.py` 10 项（v3 打标）、`test_build_pages_wiki_status.py` 4 项（Wiki 状态归一化、`AI 初稿（Wiki 2.0）` 计入 AI 初稿与生成器保留正文）、`test_wrap_long_formulas.py` 13 项（长公式折行保守规则与 KaTeX 校验）；全部用临时目录和 mock，不触碰真实 `data/`：

```powershell
python -m unittest discover -s scripts/tests -v
```

PR 门禁还运行 `python scripts/pipeline/lint_papers.py --check-questions` 与 `NODE_OPTIONS=--max-old-space-size=6144 npm run docs:build`；Pages 部署工作流使用 `npm ci` 和 npm 缓存，同样保留 6144 MB 堆上限。

## 注意事项

- `build_pages.py` 会重建 `data/manifest.json`，并重写 `topics/`、`wiki/` 的反链区块与 `papers/<year>/README.md`；**运行期间禁止与 `solve_questions.py`、`repack_solutions.py`、`extract_questions.py` 并发**，避免 manifest 与解答 shard 写入互相覆盖。确认没有其他数据任务在跑后再单独执行。
- `.env`、`_raw_pdfs/`、`_parsed/`、`_ai_proofread/`、`_info_and_todo/`、`.workbuddy/`、`scripts/_legacy/` 与 `public/data/` 均已加入 `.gitignore`。
- VitePress 构建前会自动通过 `syncPublicData()` 将 `data/` 分片同步到 `public/data/`。
- `topics/` 考点页不再重复内嵌长解答正文，改为轻量化卡片并一键跳转 `/filter?id=<new_id>`，防止未来扩充多年题库时 SSR OOM。
- `scripts/tests/` 存放离线单元测试（`python -m unittest discover -s scripts/tests`），只使用临时目录合成数据并 mock 外部 API，不读写真实 `data/`。
