from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Q_PATH = ROOT / "data" / "questions.json"

CH_NUM_RE = re.compile(r"^[一二三四五六七八九十]+[\.、]\s*")
SECTION_ONLY_RE = re.compile(
    r"^[一二三四五六七八九十]+[\.、]\s*"
    r"(?:高等代数|数学分析|常微分方程|线性代数|解析几何|近世代数|抽象代数|复变函数|实变函数|微分几何|概率论)?"
    r"(?:部分|计算题|证明题|填空题|选择题|判断题|辨析题|简答题|解答题|论述题|综合题|应用题|选做题)"
    r"(?:[，,；;。.\s\(\)（）每题共\d分]*)$"
)
SUB_Q_RE = re.compile(r"^(\d+)[\.、]\s*")


def is_real_parent_stem(stem: str) -> bool:
    s = stem.strip()
    if not CH_NUM_RE.match(s):
        return False
    if SECTION_ONLY_RE.match(s):
        return False
    # 必须像一道真实题干（含数学符号或典型设题词），避免误合并特殊小标题
    return bool(re.search(r"[\$设已知函数矩阵方程组数列级数向量空间多项式行列式二次型求计算证明]", s))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="确认预览无误后写入 data/questions.json")
    args = parser.parse_args()

    qs = json.loads(Q_PATH.read_text(encoding="utf-8"))
    out = []
    i = 0
    merged_groups = 0
    merged_children = 0

    while i < len(qs):
        cur = qs[i]
        cur_stem = cur.get("stem", "").strip()

        # 顺手补回西安电子科技大学-10 末尾被切掉的一句
        if cur["id"] == "2026-数学分析-西安电子科技大学-10" and "一致连续" not in cur_stem:
            print(f"[补句] {cur['id']} 末尾补回: 在 R 上一致连续。")
            if args.apply:
                cur["stem"] = cur_stem + "\n\n在 $\\mathbb{R}$ 上一致连续。"
                if "一致连续" not in cur.get("topics", []):
                    cur["topics"] = cur.get("topics", []) + ["一致连续"]

        # 仅当 cur 是中文大题真题干，且紧跟着同校同卷的 `1.` 小问时合并
        if is_real_parent_stem(cur_stem) and i + 1 < len(qs):
            children = []
            expected = 1
            j = i + 1
            while j < len(qs):
                nxt = qs[j]
                if (
                    nxt.get("year") != cur.get("year")
                    or nxt.get("school") != cur.get("school")
                    or nxt.get("subject") != cur.get("subject")
                ):
                    break
                m = SUB_Q_RE.match(nxt.get("stem", "").strip())
                if not m or int(m.group(1)) != expected:
                    break
                children.append(nxt)
                expected += 1
                j += 1

            if children:
                merged_groups += 1
                merged_children += len(children)
                print(
                    f"\n[合并组 {merged_groups}] 母题 {cur['id']}: "
                    f"{cur_stem.replace(chr(10), ' ')[:55]}..."
                )
                for c in children:
                    print(f"    + {c['id']}: {c['stem'].strip().replace(chr(10), ' ')[:55]}")

                if args.apply:
                    merged_stem = cur_stem + "\n\n" + "\n\n".join(
                        c["stem"].strip() for c in children
                    )
                    topics = list(cur.get("topics", []))
                    for c in children:
                        for t in c.get("topics", []):
                            if t not in topics:
                                topics.append(t)
                    cur["stem"] = merged_stem
                    cur["topics"] = topics
                    cur["incomplete"] = bool(cur.get("incomplete")) or any(
                        bool(c.get("incomplete")) for c in children
                    )
                out.append(cur)
                i = j
                continue

        out.append(cur)
        i += 1

    print(f"\n汇总：共检测到 {merged_groups} 组需合并（吸收 {merged_children} 个孤立小问）")
    print(f"题数变化：{len(qs)} -> {len(qs) - merged_children}")

    if args.apply:
        Q_PATH.write_text(
            json.dumps(out, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print("已写入 data/questions.json！请接着运行: python scripts/build_topic_pages.py")
    else:
        print("当前为预览模式（未修改文件）。确认上面合并组全部合理后，加上 --apply 执行！")


if __name__ == "__main__":
    main()