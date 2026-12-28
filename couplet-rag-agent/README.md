# 楹联与诗词专家 Agent（GitHub RAG 版）

一个**零依赖、跨平台通用**的对联与古典诗词 RAG（检索增强生成）工作流仓库。

无论是 **Cursor、Claude Code、Codex、Gemini CLI、Trae** 等支持拉取仓库的 AI 工具，还是 **Gemini Gems、ChatGPT GPTs、Claude Projects、Kimi/豆包智能体、Dify、Coze** 等对话平台，都可以直接接入本仓库，实现：

- **对对子 / 对诗**：严格遵循字数相等、词性相对、仄起平收，先检索神韵参考，再给出多风格对句与格律简析。
- **定制春联**：按场景（春节/羊年、家门、商铺、婚庆、祝寿、乔迁、职场）、字数（五言/七言/长联）生成「上联 + 下联 + 横批」及寓意。
- **诗意聊天与文化共学**：日常对话自然融入诗词典故，陪玩飞花令、改联、拆解对仗与典故。

## 目录结构

```text
couplet-rag-agent/
├── AGENTS.md                     # 给支持拉取仓库的 AI Agent 读取的自动工作流协议
├── README.md                     # 项目说明与快速上手
├── prompts/
│   └── SYSTEM_PROMPT.md          # 可直接复制到任意聊天平台（Gems/GPTs/Kimi/Dify）的系统提示词
├── knowledge/
│   └── poetics_guide.md          # 楹联格律、仄起平收、避坑与羊年典故速查手册
├── data/
│   ├── couplets_all.tsv.gz       # 全量 774,691 副对联压缩库（27.83 MB，替代 55 MB Excel）
│   ├── categories.json           # 分类与字数结构字典（2.9 KB）
│   └── chunlian_sheep_spring.csv # 春节与羊年专项对联库（4,707 副，约 848 KB，适配网页端上传）
├── scripts/
│   ├── search_couplets.py        # 零依赖 Python RAG 检索脚本（支持 SQLite / tsv.gz / CSV）
│   └── build_sqlite_index.py     # 可选：零依赖将 couplets_all.tsv.gz 转为本地极速 SQLite 索引
└── .gitignore
```

## 快速上手

### 1. 在支持拉取仓库的 AI 工具中使用（Cursor / Claude Code / Codex / Gemini CLI / Trae）

克隆仓库后，直接对 AI 说：
> 请阅读仓库中的 `AGENTS.md` 和 `knowledge/poetics_guide.md`，按里面的 RAG 工作流担任我的对联与诗词专家。如需要更快的毫秒级检索，可先运行 `python3 scripts/build_sqlite_index.py` 构建本地 `data/couplets.db`。

### 2. 在网页端 AI 工具中使用（Gemini Gems / ChatGPT GPTs / Claude Projects / Kimi / 豆包）

1. 复制 `prompts/SYSTEM_PROMPT.md` 的内容到「角色指令 / System Prompt」；
2. 上传 `data/chunlian_sheep_spring.csv` 和 `knowledge/poetics_guide.md` 到「知识库」；
3. 直接开始对诗、写联、聊天即可。

### 3. 命令行直接检索示例

```bash
# 全量 77.4 万副检索（优先 SQLite，否则自动流式读 tsv.gz）
python3 scripts/search_couplets.py --query "梅花 明月" --length 七言 --top 5

# 仅在春节与羊年专项 4,707 副中检索
python3 scripts/search_couplets.py --sheep-only --query "羊年 开业 财源" --length 七言 --top 5

# 可选：零依赖构建本地毫秒级 SQLite 索引（仅需运行一次）
python3 scripts/build_sqlite_index.py
```
