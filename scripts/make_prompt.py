"""生成某一天的写作提示词，复制给 Claude 等 AI 即可。

用法：python scripts/make_prompt.py 2 > prompt.txt
会自动带上：写作规则、当天单词、前几集的剧情摘要（保证连载衔接），
以及缺例句的单词（让 AI 顺便补，节省一次调用）。
"""
import sys
from common import ROOT, load_words, load_story, story_path

day = int(sys.argv[1])
words = load_words()
if day not in words:
    sys.exit(f"词表里没有第{day}天的词，先运行 import_ecdict.py")
rules = (ROOT / "prompts" / "story_prompt.md").read_text(encoding="utf-8")
prev = []
for d in range(max(1, day - 3), day):
    if story_path(d).exists():
        s = load_story(d)
        prev.append(f"第{d}天《{s.get('title','')}》：{s.get('summary','')}")
outline = {}
op = ROOT / "prompts" / "outline.md"
if op.exists():
    for line in op.read_text(encoding="utf-8").splitlines():
        parts = line.split("|")
        if len(parts) == 3 and parts[0].strip().isdigit():
            outline[int(parts[0])] = f"《{parts[1].strip()}》{parts[2].strip()}"
plan = "\n".join(f"- 第{d}集{'（本集）' if d == day else '（下一集，只需铺垫）'}：{outline[d]}" for d in (day, day + 1) if d in outline)
word_line = ", ".join(f"{w['word']}({w['meaning'].split('；')[0]})" for w in words[day])
need_ex = [w["word"] for w in words[day] if not w["example"]]
out = rules.replace("{{DAY}}", f"{day:02d}").replace("{{DAY_NUM}}", str(day))
out = out.replace("{{PREVIOUS}}", "\n".join(prev) or "（这是第一集）")
out = out.replace("{{OUTLINE}}", plan or "（自由发挥）")
out = out.replace("{{WORDS}}", word_line).replace("{{COUNT}}", str(len(words[day])))
out = out.replace("{{NEED_EXAMPLES}}", ", ".join(need_ex) or "（无，全部已有例句，跳过这一部分）")
print(out)
