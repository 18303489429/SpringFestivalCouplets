# 楹联与诗词专家 Agent（GitHub RAG + Humanizer-zh 版）

一个**零依赖、跨平台通用**的对联与古典诗词 RAG（检索增强生成）工作流仓库，并内置 `op7418/Humanizer-zh` 自动拉取与输出润色流程（去除 AI 腔，同时完整保留对联与诗词的格律和文体）。

## 目录结构

```text
couplet-rag-agent/
├── AGENTS.md                     # 给 AI Agent 读取的自动工作流协议（含 Humanizer-zh + RAG）
├── README.md                     # 项目说明与快速上手
├── prompts/
│   └── SYSTEM_PROMPT.md          # 可直接复制到任意网页端 AI 的系统提示词（已内置去 AI 味规则）
├── knowledge/
│   └── poetics_guide.md          # 楹联格律、仄起平收、避坑与羊年典故速查手册
├── data/
│   ├── couplets_all.tsv.gz       # 全量 774,691 副对联压缩库（27.83 MB）
│   ├── categories.json           # 分类与字数结构字典（2.9 KB）
│   └── chunlian_sheep_spring.csv # 春节与羊年专项对联库（4,707 副，约 848 KB，适配网页端上传）
├── scripts/
│   ├── ensure_humanizer_zh.py    # 自动检测本地 Humanizer-zh，缺失时自动拉取到 skills/humanizer-zh/
│   ├── search_couplets.py        # 零依赖 Python RAG 检索脚本（SQLite / tsv.gz / CSV）
│   └── build_sqlite_index.py     # 可选：零依赖将 couplets_all.tsv.gz 转为本地极速 SQLite 索引
└── .gitignore                    # 自动忽略 skills/humanizer-zh/、data/couplets.db 等本地产物
```

## 快速上手

### 1. 在支持拉取仓库的 AI 工具中使用（Cursor / Claude Code / Codex / Gemini CLI / Trae）

克隆仓库后，运行一次初始化并让 AI 读取协议：

```bash
python3 scripts/ensure_humanizer_zh.py
```

然后直接对 AI 说：
> 请阅读仓库中的 `AGENTS.md` 和 `knowledge/poetics_guide.md`；如未检测过，先运行 `python3 scripts/ensure_humanizer_zh.py` 并读取 `Humanizer-zh` 的 `SKILL.md`。之后按 RAG + Humanizer-zh 工作流担任我的对联与诗词专家：定制春联和对对子默认每次生成 **3 组不同风格**供我对照挑选；对联与诗词本体严禁破坏格律，白话解读与聊天回复按 Humanizer-zh 规则去 AI 味。

### 2. 在网页端 AI 工具中使用（Gemini Gems / ChatGPT GPTs / Claude Projects / Kimi / 豆包）

1. 复制 `prompts/SYSTEM_PROMPT.md` 的内容到「角色指令 / System Prompt」（已内置 Humanizer-zh 润色原则）；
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
