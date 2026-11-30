# 追剧背完雅思词

用知乎风连载小说背雅思单词：每天一集，100 个雅思词藏在剧情里，读完马上默写。

**在线阅读：https://mannyxiang.github.io/ielts-drama-words/**

词表共 3889 个雅思词，分 39 集连载，**已全部完结**。故事：被裁的项目经理林夏开面包店、遭资本围猎、留学伦敦、回国维权的五季连载。

- **三种模式**：阅读 / 看英文默写中文 / 看中文默写英文，答完立刻判对错
- **错词本**：默写错的词自动收集，保存在自己的浏览器里，不需要注册
- **词表**：每个词有音标、词性、雅思常考义项和英文例句
- **纯静态**：每一集都是独立的 HTML 文件，可以放到任何网站，也可以下载后离线打开

## 目录结构

```
words/ielts.csv          词表：word, day, phonetic, pos, meaning, example
stories/day01.md         每集一个故事文件
prompts/story_prompt.md  写作提示词（知乎风规则 + 输出格式）
template/                网页模板（单集页、目录页）
scripts/
  import_ecdict.py       从 ECDICT 导入完整雅思词表并按天分组
  make_prompt.py         生成某一集的提示词（自动带上当天单词和前情摘要）
  validate.py            检查故事是否用全当天单词、没有重复
  add_examples.py        把 AI 写的例句写回词表
  build.py               生成网站到 site/
```

只需要 Python 3，不用装任何第三方库。

## 快速开始

```bash
python scripts/validate.py all   # 检查故事
python scripts/build.py          # 生成网站
# 打开 site/index.html
```

## 第一步：导入完整雅思词表（只做一次）

1. 从 https://github.com/skywind3000/ECDICT 下载 `ecdict.csv`，放到项目根目录
2. 运行：

```bash
python scripts/import_ecdict.py ecdict.csv 100   # 每天 100 词
```

脚本会挑出 ECDICT 标记为 `ielts` 的词，按词频从常用到少用排序，接在第 1 天后面分组。已有的词不会被改动。

## 写新的一集

```bash
python scripts/make_prompt.py 2 > prompt.txt
```

1. 把 `prompt.txt` 的内容发给 Claude（或其他 AI）
2. 把 AI 输出的故事部分存成 `stories/day02.md`，整段输出存成 `out.txt`
3. 检查并补例句：

```bash
python scripts/validate.py 2       # 有漏用或重复的词，让 AI 修改那几句即可
python scripts/add_examples.py out.txt
python scripts/build.py
```

## 节省 token 的设计

- AI 只写故事和缺少的例句；音标、词性、释义全部来自开源词典，不花 token
- 提示词里只带最近 3 集的两三句摘要，不带全文，连载照样连得上
- 网页模板只写一次，每集只是一份数据，生成好之后所有人共用，不会再产生费用
- 校验脚本发现问题时，只让 AI 改有问题的几句，不用整篇重写
- 批量生成可以用 Claude API 的 Batch 方式和较便宜的模型，进一步降低成本

## 发布

推送到 GitHub 的 `main` 分支后，`.github/workflows/pages.yml` 会自动校验、生成并发布到 GitHub Pages（需要在仓库设置里把 Pages 的来源设为 GitHub Actions）。

国内访问 GitHub Pages 可能较慢或不稳定。因为 `site/` 里的每个页面都是独立文件，也可以直接打包分享，或者同步到 Gitee 等国内平台。

## 参与贡献

欢迎提交新的一集或修改错别字。提交前请先运行 `python scripts/validate.py all`，确保校验通过。

故事要求原创，不要照搬已有的小说或词汇书。

## 许可证

代码使用 MIT 许可证，故事和例句使用 CC BY-SA 4.0，词表释义来自 ECDICT（MIT）。详见 [LICENSE](LICENSE)。
