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
│   └── chunlian_sheep_spring.csv # 春节与羊年专项对联库（4,707 副，约 848 KB，直接入库）
├── scripts/
│   ├── search_couplets.py        # 零依赖 Python RAG 检索脚本（支持 CSV / SQLite 双模式）
│   └── build_sqlite_index.py     # 可选：把 77 万副全量 Excel 母表转成本地极速 SQLite 索引
└── .gitignore
```

## 快速上手（3 步）

### 第 1 步：推送到你的 GitHub 仓库

在 GitHub 新建一个空仓库后，复制仓库地址，在本目录执行：

```bash
cd couplet-rag-agent
git init
git add .
git commit -m "init: couplet RAG agent"
git branch -M main
git remote add origin <你的GitHub仓库地址>
git push -u origin main
```

### 第 2 步：在任意 AI 工具中使用

- **支持拉取/打开仓库的 AI 工具（Cursor / Claude Code / Codex / Gemini CLI 等）**  
  克隆或打开本仓库后，直接对 AI 说：
  > 请阅读仓库中的 `AGENTS.md` 和 `knowledge/poetics_guide.md`，按里面的 RAG 工作流成为我的对联与诗词专家。现在帮我写一副适合茶叶店开张的七言羊年春联。

- **不支持运行脚本的网页端 AI（Gemini Gems / ChatGPT GPTs / Claude Projects / Kimi / 豆包）**  
  1. 复制 `prompts/SYSTEM_PROMPT.md` 的内容到「角色指令 / System Prompt」；
  2. 上传 `data/chunlian_sheep_spring.csv` 和 `knowledge/poetics_guide.md` 到「知识库」；
  3. 直接开始对诗、写联、聊天即可。

### 第 3 步（可选）：挂载 77.4 万副全量母表

GitHub 对单文件超过 **50 MB** 会有警告（100 MB 硬限制），因此仓库默认只放轻量的 `data/chunlian_sheep_spring.csv`（848 KB，clone 极快）。如果你希望在本地启用全部 **774,691 副**对联的毫秒级 RAG 检索：

1. 将 `春联合集_分表查询版.xlsx` 放在仓库外或 `data/raw/`（已被 `.gitignore` 忽略，不会误传）；
2. 运行：
   ```bash
   python3 scripts/build_sqlite_index.py /path/to/春联合集_分表查询版.xlsx
   ```
3. 完成后生成 `data/couplets.db`，`scripts/search_couplets.py` 会**自动优先使用全量 SQLite 库**检索。
