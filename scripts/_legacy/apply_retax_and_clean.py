from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAX_PATH = ROOT / "data" / "taxonomy.json"
Q_PATH = ROOT / "data" / "questions.json"
TOPICS_DIR = ROOT / "topics"

NEW_TAXONOMY = {
    "数学分析": [
        "数列极限",
        "函数极限与连续",
        "一致连续",
        "微分中值定理与导数应用",
        "不定积分与定积分",
        "反常积分",
        "数项级数",
        "函数项级数与一致收敛",
        "傅里叶级数",
        "多元函数微分",
        "重积分与含参变量积分",
        "曲线与曲面积分",
        "其他",
    ],
    "高等代数": [
        "多项式",
        "行列式",
        "矩阵",
        "线性方程组与向量空间",
        "线性变换",
        "特征值与对角化",
        "Jordan标准型与λ-矩阵",
        "二次型",
        "欧氏空间与酉空间",
        "其他",
    ],
    "其他科目": [
        "解析几何",
        "常微分方程",
        "近世代数（抽象代数）",
        "概率论",
        "复变函数",
        "实变函数",
        "微分几何",
    ],
}

# 明确要移除的纯章节标题 / 串台假题 ID
DROP_IDS = {
    "2026-解析几何与高等代数-中国地质大学（武汉）-01",  # 一、解析几何部分
    "2026-解析几何与高等代数-中国地质大学（武汉）-04",  # 二、高等代数部分
    "2026-高等代数-安徽大学-07",                      # 二、辨析题.
    "2026-高等代数-新疆大学-17",                      # 9. 西南财经大学 2026 年高等代数试卷
    "2026-数学分析-西安电子科技大学-11",              # 切分尾巴：在 R 上一致连续.
}

# 明确应标为 incomplete=True 的空壳回忆题（不进AI解答，也可选择剔除）
FORCE_INCOMPLETE_IDS = {
    "2026-数学分析-东北师范大学-05",            # 4. 想不起来了.
    "2026-数学分析-中国矿业大学（北京）-04",    # 4. 高阶无穷小问题
    "2026-数学分析与高等代数-国防科技大学-04",  # 4. 未知.
    "2026-高等代数-中国矿业大学（北京）-07",    # 八. 未知.
    "2026-高等代数-南京理工大学-02",            # 2. 未知.
    "2026-高等代数-南京理工大学-05",            # 5. 未知.
    "2026-数学分析-南京航空航天大学-04",        # (1) 未知.
}

# 旧标签 -> 新标签映射
TOPIC_RENAME = {
    "解析几何与综合": "解析几何",
    "近世代数": "近世代数（抽象代数）",
}


def main() -> None:
    # 1. 更新 taxonomy.json
    TAX_PATH.write_text(
        json.dumps(NEW_TAXONOMY, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("已更新 data/taxonomy.json（解析几何 / 复变 / 实变 / 微分几何 已独立拆出）")

    # 2. 清理与迁移 questions.json
    qs = json.loads(Q_PATH.read_text(encoding="utf-8"))
    new_qs = []
    dropped = 0
    fudan_retagged = 0
    marked_inc = 0

    for q in qs:
        qid = q["id"]
        if qid in DROP_IDS:
            dropped += 1
            continue
        # 过滤新疆大学串台出来的西南财经大学题目
        if q.get("school") == "新疆大学" and "西南财经大学" in q.get("stem", ""):
            dropped += 1
            continue

        # 修正标签改名
        topics = [TOPIC_RENAME.get(t, t) for t in q.get("topics", [])]
        # 去重保持顺序
        seen = set()
        topics = [t for t in topics if not (t in seen or seen.add(t))]

        # 精准重标复旦大学综合卷里的拓展科目（按题号）
        if q.get("school") == "复旦大学":
            stem = q.get("stem", "").lstrip()
            if stem.startswith(("9.", "10.")):
                topics = ["常微分方程"]
                fudan_retagged += 1
            elif stem.startswith(("11.", "12.")):
                topics = ["复变函数"]
                fudan_retagged += 1
            elif stem.startswith(("13.", "14.")):
                topics = ["实变函数"]
                fudan_retagged += 1
            elif stem.startswith(("20.", "21.", "22.")):
                topics = ["近世代数（抽象代数）"]
                fudan_retagged += 1
            elif stem.startswith(("23.", "24.")):
                topics = ["微分几何"]
                fudan_retagged += 1

        q["topics"] = topics

        if qid in FORCE_INCOMPLETE_IDS and not q.get("incomplete"):
            q["incomplete"] = True
            marked_inc += 1

        # 如果纯属"未知." / "想不起来了." 且没有任何数学内容，移除以免污染考点页（原整卷仍保留！）
        stem_clean = q.get("stem", "").strip()
        if qid in {
            "2026-数学分析-东北师范大学-05",
            "2026-数学分析与高等代数-国防科技大学-04",
            "2026-高等代数-中国矿业大学（北京）-07",
            "2026-高等代数-南京理工大学-02",
            "2026-高等代数-南京理工大学-05",
        }:
            dropped += 1
            continue

        new_qs.append(q)

    # 3. 顺手同步修复北邮 Q8 的乱码文本（如果仍存在）
    for q in new_qs:
        if "北京邮电大学" in q.get("school", "") and "\\notin" in q.get("stem", "") and "\\uparrow" in q.get("stem", ""):
            import re
            q["stem"] = re.sub(r"\\notin\s*\\setminus\s*\\uparrow\s*\\notin\.?", r"\\text{其他}.", q["stem"])

    Q_PATH.write_text(
        json.dumps(new_qs, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"已更新 data/questions.json：原 {len(qs)} 题 -> 现 {len(new_qs)} 题（剔除假题/空壳/串台 {dropped} 条，重标复旦拓展科目 {fudan_retagged} 条，补标 incomplete {marked_inc} 条）")

    # 4. 清空旧 topics/ 目录里的残余旧名文件（接下来由 build_topic_pages.py 重建）
    if TOPICS_DIR.exists():
        shutil.rmtree(TOPICS_DIR)
        print("已清理旧 topics/ 目录，准备重建...")


if __name__ == "__main__":
    main()