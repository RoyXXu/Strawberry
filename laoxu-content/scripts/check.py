#!/usr/bin/env python3
"""口播稿自查：实际字数、和旧视频、定稿范例、原视频重复的句子、套话。

用法：python3 check.py 稿子.txt [--source 原视频.txt ...]
稿子.txt 只放口播正文。
"""
import argparse
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRANSCRIPTS = HERE.parent / "references" / "transcripts.txt"
EXAMPLES = HERE.parent / "references" / "examples.md"
SLOGAN = "欢迎评论区留言建材增长老徐有办法"
MIN_RUN = 10  # 连续相同多少个字才报
CLICHES = [
    "别急着回答", "想一个答案", "你猜", "奇怪不奇怪", "这还没有完", "没有人偷",
    "底层逻辑", "赋能", "抓手", "闭环", "赛道", "值得注意的是", "综上所述", "总而言之",
    "不仅仅是", "更是一种", "让我们", "护城河",
]


def norm(s):
    return re.sub(r"[^\u4e00-\u9fff0-9a-zA-Z]", "", s)


def repeats(text, corpus):
    hits, i = [], 0
    while i + MIN_RUN <= len(text):
        if text[i:i + MIN_RUN] in corpus:
            j = i + MIN_RUN
            while j < len(text) and text[i:j + 1] in corpus:
                j += 1
            hits.append(text[i:j])
            i = j
        else:
            i += 1
    return hits


def main():
    p = argparse.ArgumentParser()
    p.add_argument("script")
    p.add_argument("--source", nargs="*", default=[])
    a = p.parse_args()

    raw = Path(a.script).read_text(encoding="utf-8")
    n = len(re.sub(r"\s", "", raw))
    print(f"实际字数：{n}（估计 {n / 280:.1f} 到 {n / 230:.1f} 分钟，以实际录制为准）")

    text = norm(raw).replace(SLOGAN, "")
    for path in [TRANSCRIPTS, EXAMPLES, *map(Path, a.source)]:
        if not path.exists():
            print(f"没找到 {path}，跳过比对")
            continue
        hits = repeats(text, norm(path.read_text(encoding="utf-8")))
        print(f"\n和 {path.name} 连续 {MIN_RUN} 字以上相同：{len(hits)} 处")
        for h in hits:
            print(f"  （{len(h)} 字）{h}")

    found = [c for c in CLICHES if c in raw]
    print("\n可能的套话：" + ("、".join(found) + "（老徐自己说过的可以留）" if found else "没有"))
    if not norm(raw).endswith("建材增长老徐有办法"):
        print("结尾缺少固定口号：建材增长，老徐有办法。")


if __name__ == "__main__":
    main()
