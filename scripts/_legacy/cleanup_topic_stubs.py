from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Q_PATH = ROOT / "data" / "questions.json"
TOPICS_DIR = ROOT / "topics"


def main() -> None:
    qs = json.loads(Q_PATH.read_text(encoding="utf-8"))
    new_qs = []
    dropped_notes = 0
    dropped_missing = 0
    fixed_xd = 0

    for q in qs:
        stem = q.get("stem", "").strip()

        # 1. 移除被误抓成题目的 v2 顶部说明行
        if (
            "题目整理自考生回忆版" in stem
            or "部分表述或数据可能存在误差" in stem
        ) and len(stem) <= 80:
            dropped_notes += 1
            continue

        # 2. 移除纯占坑的 [题目缺失] 空题（整卷和 ISSUES_INDEX.md 中依然完整保留）
        if "[题目缺失]" in stem and ("暂无回忆" in stem or len(stem) <= 60):
            dropped_missing += 1
            continue

        # 3. 补标全库唯一残留的真实 待分类 题（西安电子科技大学-17）
        if q["id"] == "2026-数学分析-西安电子科技大学-17" and "待分类" in q.get("topics", []):
            q["topics"] = ["重积分与含参变量积分", "反常积分"]
            fixed_xd += 1

        new_qs.append(q)

    Q_PATH.write_text(
        json.dumps(new_qs, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 清空旧 topics/ 避免残留空 其他.md / 待分类.md
    if TOPICS_DIR.exists():
        shutil.rmtree(TOPICS_DIR)

    print(
        f"清理完成：{len(qs)} -> {len(new_qs)} 题"
        f"（剔除注记行 {dropped_notes} 条，剔除纯缺失占坑 {dropped_missing} 条，补标西电-17 {fixed_xd} 条）"
    )
    # 顺手检查是否还有残留 待分类 / 其他
    leftover_other = [q["id"] for q in new_qs if set(q.get("topics", [])) & {"待分类", "其他"}]
    print(f"剩余 待分类/其他 数量：{len(leftover_other)}")
    for qid in leftover_other[:10]:
        print(" ", qid)


if __name__ == "__main__":
    main()