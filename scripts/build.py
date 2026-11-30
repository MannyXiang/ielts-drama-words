"""把词表 + 故事生成网页，输出到 site/ 。每个页面都是独立文件，离线双击也能打开。

用法：python scripts/build.py
"""
import html, json
from common import ROOT, load_words, load_story, story_path, used_words

SITE = ROOT / "site"
TPL = (ROOT / "template" / "day.html").read_text(encoding="utf-8")
IDX = (ROOT / "template" / "index.html").read_text(encoding="utf-8")
esc = html.escape


def page_name(d):
    return f"day{d:02d}.html"


def main():
    words = load_words()
    ready = [d for d in sorted(words) if story_path(d).exists()]
    SITE.mkdir(exist_ok=True)
    items = []
    for d in sorted(words):
        ws = words[d]
        rng = f"{ws[0]['word']} → {ws[-1]['word']}"
        if d not in ready:
            items.append(f'<li class="soon"><a><span class="d">DAY {d:02d}</span><span class="t">待写<span class="r">{len(ws)} 词 · {esc(rng)}</span></span><span class="p">—</span></a></li>')
            continue
        s = load_story(d)
        used = set(used_words(s))
        wmap = {w["word"]: [w["phonetic"], w["pos"], w["meaning"], w["example"]] for w in ws if w["word"].lower() in used}
        data = {"day": d, "story": [[c["title"], "\n".join(c["paras"])] for c in s["chapters"]], "words": wmap}
        i = ready.index(d)
        prev = f'<a href="{page_name(ready[i-1])}">上一集</a>' if i > 0 else ""
        nxt = f'<a href="{page_name(ready[i+1])}">下一集</a>' if i + 1 < len(ready) else ""
        out = (TPL.replace("__TITLE__", esc(f"第{d}集 · {s['title']}｜追剧背完雅思词"))
               .replace("__H1__", esc(s["title"]))
               .replace("__INTRO__", esc(f"第 {d} 集 · {len(wmap)} 个雅思词（{rng}）。先读一遍，再默写。"))
               .replace("__PREV__", prev).replace("__NEXT__", nxt)
               .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
        (SITE / page_name(d)).write_text(out, encoding="utf-8")
        items.append(f'<li><a href="{page_name(d)}"><span class="d">DAY {d:02d}</span><span class="t">{esc(s["title"])}<span class="r">{len(wmap)} 词 · {esc(rng)}</span></span><span class="p" data-day="{d}">未开始</span></a></li>')
    total = sum(len(v) for v in words.values())
    stat = f"已更新 {len(ready)} 集 / 共 {len(words)} 集 · 词表 {total} 词"
    (SITE / "index.html").write_text(IDX.replace("__STAT__", stat).replace("__LIST__", "\n".join(items)), encoding="utf-8")
    print(f"生成完成：{stat}，输出在 site/")


if __name__ == "__main__":
    main()
