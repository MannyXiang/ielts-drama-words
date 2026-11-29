"""把 AI 输出的例句块写回词表。

AI 按提示词在故事后面输出：
<examples>
abandon|Many farmers abandoned their land.
</examples>
用法：python scripts/add_examples.py 例句文件.txt
（也可以直接把整段 AI 输出存成文件，脚本只读取 <examples> 块）
"""
import csv, re, sys
from common import WORDS_CSV

text = open(sys.argv[1], encoding="utf-8").read()
block = re.search(r"<examples>(.*?)</examples>", text, re.S)
pairs = dict(l.split("|", 1) for l in (block.group(1) if block else text).strip().splitlines() if "|" in l)
pairs = {k.strip().lower(): v.strip() for k, v in pairs.items()}
with open(WORDS_CSV, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
n = 0
for r in rows:
    if r["word"].lower() in pairs and not r["example"]:
        r["example"] = pairs[r["word"].lower()]; n += 1
with open(WORDS_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"补充了 {n} 条例句")
