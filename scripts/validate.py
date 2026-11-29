"""检查故事有没有把当天的单词全部用上、有没有重复或多余的词。

用法：python scripts/validate.py 1      （检查第1天）
      python scripts/validate.py all    （检查所有已写好的天）
"""
import sys
from common import load_words, load_story, story_path, used_words


def check(day, words):
    if not story_path(day).exists():
        print(f"第{day}天：还没有故事文件 {story_path(day).name}")
        return False
    s = load_story(day)
    used = used_words(s)
    target = {w["word"].lower() for w in words[day]}
    dup = sorted({w for w in used if used.count(w) > 1})
    miss = sorted(target - set(used))
    extra = sorted(set(used) - target)
    ok = not (dup or miss or extra) and s.get("title") and s.get("summary")
    print(f"第{day}天《{s.get('title', '缺标题')}》：{len(set(used))}/{len(target)} 个词，{len(s['chapters'])} 章 → {'通过' if ok else '有问题'}")
    if miss: print("  漏用：", ", ".join(miss))
    if dup: print("  重复：", ", ".join(dup))
    if extra: print("  不在当天词表：", ", ".join(extra))
    if not s.get("title") or not s.get("summary"): print("  头部缺 title 或 summary")
    return bool(ok)


if __name__ == "__main__":
    words = load_words()
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    days = sorted(d for d in words if story_path(d).exists()) if arg == "all" else [int(arg)]
    results = [check(d, words) for d in days]
    sys.exit(0 if all(results) else 1)
