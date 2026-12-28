# 项目介绍：春联与诗词专家 Agent（couplet-rag-agent）

`couplet-rag-agent` 是一个**零依赖、跨平台通用**的对联与古典诗词 RAG（检索增强生成）项目。把本项目推送到 GitHub 后，只需让任意支持仓库拉取的 AI 工具读取它，就能立刻变成一个懂格律、有典故、说话自然、还能陪你对诗聊天的春联顾问。

## 为什么做这个项目

直接让通用 AI 写春联或对对子，往往容易遇到三个问题：

1. **千篇一律**：高频吐出「爆竹声声辞旧岁」「生意兴隆通四海」这类随处可见的套句，缺乏专属感。
2. **格律松散、AI 腔重**：偶尔出现合掌、平仄失调、典故乱用，解读文字又充满客服套话和模板化铺垫。
3. **大数据集难携带**：几十 MB 的原始 Excel 表格既不利于 GitHub 托管，也很难被不同 AI 工具直接检索。

本项目通过**压缩数据层 + 零依赖检索脚本 + 格律化典规则 + `Humanizer-zh` 去 AI 味润色**，一次性解决这三个问题。

## 核心特性

- **77.4 万副全量库轻量化**：将原本 **55.16 MB** 的全量 Excel 母表精简压缩为 `data/couplets_all.tsv.gz`（**27.83 MB**）与 `data/categories.json`（**2.9 KB**），体积减半且完整保留 **774,691 副**对联。
- **三层自动切换的零依赖 RAG**：`scripts/search_couplets.py` 仅使用 Python 标准库，按优先级自动使用：① 本地 `data/couplets.db`（毫秒级 SQLite 索引）→ ② 全量 `data/couplets_all.tsv.gz`（流式检索）→ ③ `data/chunlian_sheep_spring.csv`（4,707 副春节与羊年专项库，适合网页端直接上传）。
- **独一无二且有文化底蕴**：明确禁用常见烂俗套句，要求结合用户场景、行业、姓名或心境个性化入联，自然化用经史诗词与丁未羊年典故，并支持用检索脚本对核心词组做查重自检。
- **默认生成 3 组对照**：定制春联与对对子默认输出 **3 组风格迥异的方案**（如「雅正大气」「灵动巧思」「通俗喜庆」），每组附「上联 + 下联 + 横批」及一句化典/意象说明，方便直接对照挑选。
- **自动集成 `Humanizer-zh` 润色**：`scripts/ensure_humanizer_zh.py` 会自动检测本地是否已安装 `op7418/Humanizer-zh`；若缺失则自动拉取到 `skills/humanizer-zh/`（优先 `git clone`，无 `git` 时自动回退为 Python 标准库下载 GitHub ZIP）。只润色白话解读、点评与对话文本，**严禁改动对联、诗词正文与原库引文的格律和对仗**。

## 数据规模与分类

### 1. 全量对联母库（774,691 副）
- **构成**：原《羊年春联合集》精选 **200 副** + 扩展数据集 **774,491 副**。
- **分类体系**：涵盖 **11 个一级分类、31 个二级分类**，覆盖山水风光与名胜题咏（289,240）、情思离别与情感抒怀（90,459）、其他综合与散韵（80,449）、诗词书画与学业人文（72,117）、修身哲理与家国情怀（65,880）、商铺开业与事业发展（64,272）、宗教禅意与仙道超脱（33,515）、新春贺岁与节庆（29,044）、哀挽追思与历史人物（26,761）、家庭婚寿与喜庆（16,635）、趣味生活与农家百态（6,319）。

### 2. 春节与羊年专项库（4,707 副）
- **原精选200副（羊年春联合集）**：200 副（含横批）
- **羊年新春核心精选**：1,000 副
- **含羊且含春节迎春**：675 副
- **羊年典故与吉祥联**：2,545 副
- **辞羊迎猴过渡联**：287 副（单独拆分，避免写迎羊年春联时误用）
- **噪声清洗**：已剔除 **400 副**含「羊」字但非贺岁或带有贬义/饮食含义的对联。

## 工作流一览

1. **依赖自检**：首次运行 `python3 scripts/ensure_humanizer_zh.py`，确保 `Humanizer-zh` 的 `SKILL.md` 可读取。
2. **RAG 检索**：根据用户主题、字数、分类调用 `python3 scripts/search_couplets.py` 获取参考例句。
3. **格律与原创创作**：参考 `knowledge/poetics_guide.md` 创作 **3 组风格不同、化典切题且避开套话**的方案，并可按核心词组查重自检。
4. **去 AI 味润色**：按 `Humanizer-zh` 原则静默打磨白话点评、寓意解读和聊天回复，保留对联本体格律与原库引文。
5. **直接交付最终稿**：不展示中间草稿、检查清单或自评分。

## 目录结构

```text
couplet-rag-agent/
├── PROJECT_INTRO.md              # 项目介绍（本文件）
├── README.md                     # 快速上手与命令说明
├── AGENTS.md                     # 供 AI Agent 自动遵循的工作流协议
├── prompts/
│   └── SYSTEM_PROMPT.md          # 供网页端 AI 平台直接粘贴的系统提示词
├── knowledge/
│   └── poetics_guide.md          # 春联格律、平仄、避坑与化典心法速查
├── data/
│   ├── couplets_all.tsv.gz       # 全量 774,691 副压缩对联库（27.83 MB）
│   ├── categories.json           # 分类与字数结构字典（2.9 KB）
│   └── chunlian_sheep_spring.csv # 春节与羊年专项库（4,707 副，848 KB）
├── scripts/
│   ├── ensure_humanizer_zh.py    # Humanizer-zh 自动检测与拉取脚本（含 ZIP 兜底）
│   ├── search_couplets.py        # 零依赖 RAG 检索脚本（SQLite / tsv.gz / CSV）
│   └── build_sqlite_index.py     # 可选：零依赖构建本地 SQLite 极速索引
└── .gitignore                    # 忽略本地 SQLite 库、skills/humanizer-zh/ 与临时文件
```

## 适用场景与工具

- **代码 / Agent 工具**（Cursor、Claude Code、Codex、Gemini CLI、Trae 等）：拉取仓库后按 `AGENTS.md` 执行完整 RAG + `Humanizer-zh` 工作流。
- **网页端 / 手机端智能体**（Gemini Gems、ChatGPT GPTs、Claude Projects、Kimi / 豆包、Dify 等）：复制 `prompts/SYSTEM_PROMPT.md` 作为系统提示词，并上传 `data/chunlian_sheep_spring.csv` 与 `knowledge/poetics_guide.md` 即可直接开用。

## 后续可扩展方向

- 按需补充其他生肖年份或节庆（端午、中秋、婚庆、祝寿）的专项 CSV 子库；
- 在本地索引脚本中扩展拼音/平仄自动校验，辅助判断末字仄起平收与重字；
- 若团队多人共享，可将 `couplets_all.tsv.gz` 进一步导出为 Parquet 以适配数据分析或向量检索管线。
