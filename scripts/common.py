"""共用函数：读取词表和故事文件。"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS_CSV = ROOT / "words" / "ielts.csv"
STORIES = ROOT / "stories"
MARK = re.compile(r"\[([A-Za-z][A-Za-z\-' ]*)\|([^\]]+)\]")


def load_words():
    """返回 {day: [ {word, phonetic, pos, meaning, example}, ... ]}"""
    days = {}
    with open(WORDS_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["day"].strip():
                continue
            days.setdefault(int(r["day"]), []).append(
                {k: (r.get(k) or "").strip() for k in ("word", "phonetic", "pos", "meaning", "example")}
            )
    return days


def story_path(day):
    return STORIES / f"day{day:02d}.md"


def load_story(day):
    """解析 stories/dayNN.md：头部 --- 元数据 ---，## 章节标题，非空行为段落。"""
    text = story_path(day).read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        _, head, body = text.split("---", 2)
        for line in head.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    chapters, cur = [], None
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "paras": []}
            chapters.append(cur)
        elif line and cur is not None:
            cur["paras"].append(line)
    meta["chapters"] = chapters
    return meta


def used_words(story):
    return [m.group(1).lower() for c in story["chapters"] for p in c["paras"] for m in MARK.finditer(p)]
