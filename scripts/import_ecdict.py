"""从开源词典 ECDICT 生成完整雅思词表，并按每天 N 个分组。

1. 下载 ECDICT 的 ecdict.csv：https://github.com/skywind3000/ECDICT （MIT 协议）
2. python scripts/import_ecdict.py 路径/ecdict.csv [每天词数，默认100]

已经在 words/ielts.csv 里的词（比如第1天）会保留原样，新词接在后面分组。
ECDICT 的 tag 字段含 "ielts" 的词会被选中，并过滤掉：
- 中考词（tag 含 zk），如 in、say，这些太基础
- 变形词（exchange 含 0:），如 workshops，只保留原形
- 专有名词（大写开头或释义为地名/郡名）
按词频（frq，越小越常用）排序。
例句列留空，可以在写故事时让 AI 顺便补（见 prompts/story_prompt.md）。
"""
import csv, re, sys
from common import WORDS_CSV

POS = re.compile(r"^(n|v|vt|vi|adj|a|adv|ad|prep|conj|pron|num|int|art|abbr)\.\s*")


def parse_translation(t):
    pos, means = [], []
    for line in t.replace("\\n", "\n").splitlines():
        line = line.strip()
        if not line or line.startswith("["):
            continue
        m = POS.match(line)
        if m:
            p = {"vt": "v", "vi": "v", "a": "adj", "ad": "adv"}.get(m.group(1), m.group(1)) + "."
            if p not in pos: pos.append(p)
            line = line[m.end():]
        means.append(line.replace(",", "，").replace(";", "；"))
    parts = []
    for m in means:
        for x in re.split(r"[；;，,]", m):
            x = x.strip()
            if x and x not in parts:
                parts.append(x)
    return "/".join(pos), "；".join(parts[:4])


def main(src, per_day=100):
    rows, have = [], set()
    with open(WORDS_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    have = {r["word"].lower() for r in rows}
    last_day = max((int(r["day"]) for r in rows if r["day"]), default=0)

    cands = []
    with open(src, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            w = r["word"].strip()
            tags = (r.get("tag") or "").split()
            if "ielts" not in tags or "zk" in tags:
                continue
            if any(x.startswith("0:") for x in (r.get("exchange") or "").split("/")):
                continue
            if re.search(r"^n\. *[^；\n]*(郡|人名|地名|首都)", r.get("translation") or ""):
                continue
            if not re.fullmatch(r"[a-z][a-z\-]*", w) or w in have:
                continue
            frq = int(r.get("frq") or 0) or 10 ** 9
            pos, meaning = parse_translation(r.get("translation") or "")
            if not meaning or not pos:   # 没有词性的多半是专有名词
                continue
            cands.append((frq, w, r.get("phonetic", ""), pos, meaning))
    cands.sort()
    for i, (_, w, ph, pos, meaning) in enumerate(cands):
        rows.append({"word": w, "day": last_day + 1 + i // per_day, "phonetic": ph,
                     "pos": pos, "meaning": meaning, "example": ""})
    with open(WORDS_CSV, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["word", "day", "phonetic", "pos", "meaning", "example"])
        wr.writeheader(); wr.writerows(rows)
    print(f"新增 {len(cands)} 个词，共 {len(rows)} 个，分到第 {last_day + 1}–{last_day + (len(cands) + per_day - 1) // per_day} 天")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100)
