# 春联与诗词专家 Agent

这是一个**拿来即用、跨平台通用**的春联与古典诗词 AI 助手项目。把它拉取到任意支持仓库的 AI 工具里，就能让 AI 成为懂格律、有文化底蕴、说话自然的对联伙伴——陪你定制春联、对对子、对诗、聊传统文化。

## 它能帮你做什么

- **定制独一无二的春联**：避开随处可见的烂俗套句，结合你的场景、行业、心境和典故原创，**默认一次给出 3 组不同风格**（如雅正大气、灵动巧思、通俗喜庆），附横批和简短寓意，方便直接对比挑选。
- **对对子与对诗**：你出上联或诗句，它会接出 **3 个不同风格**的下联，并用大白话点出平仄和对仗的妙处。
- **诗意聊天与文化共学**：日常聊天自然融入诗词意象，也能陪你玩飞花令、改联练习，通俗讲解平仄、典故与避坑技巧。
- **自带去 AI 味润色**：接入 `op7418/Humanizer-zh`，白话解读和聊天回复会自动去掉客服腔和模板化铺垫，同时完整保留春联与诗词本身的格律和对仗。

## 怎么用

### 方式一：在支持打开/拉取仓库的 AI 工具中使用
适用于 **Cursor、Claude Code、Codex、Gemini CLI、Trae** 等工具。

1. 克隆本项目到你的电脑并打开仓库目录。
2. 首次运行一次依赖检测（本地没有 `Humanizer-zh` 时会自动拉取）：
   ```bash
   python3 scripts/ensure_humanizer_zh.py
   ```
3. 直接把下面这句话发给 AI 即可开始：
   > 请阅读仓库中的 `AGENTS.md` 和 `knowledge/poetics_guide.md`；如未检测过，先运行 `python3 scripts/ensure_humanizer_zh.py` 并读取 `Humanizer-zh` 的 `SKILL.md`。之后按里面的工作流担任我的春联与诗词专家。

然后你就可以直接提需求，例如：
- 「帮我写一副咖啡馆开张的七言羊年春联，要雅致又带点年轻感。」
- 「我出上联：雪落梅枝香入梦。给我接 3 个不同风格的下联。」
- 「用大白话讲讲什么是合掌，再出两道题考考我。」

### 方式二：在网页端 / 手机端 AI 工具中使用
适用于 **Gemini Gems、ChatGPT GPTs、Claude Projects、Kimi / 豆包智能体、Dify** 等不支持运行脚本的平台：

1. 把 `prompts/SYSTEM_PROMPT.md` 的内容全文复制粘贴到「角色指令 / System Prompt」；
2. 把 `data/chunlian_sheep_spring.csv` 和 `knowledge/poetics_guide.md` 上传到「知识库」；
3. 保存后就可以随时对诗、写联、聊天。

### 常用命令（可选）

```bash
# 按关键词与字数检索参考对联
python3 scripts/search_couplets.py --query "梅花 明月" --length 七言 --top 5

# 仅在春节与羊年专项库中检索
python3 scripts/search_couplets.py --sheep-only --query "羊年 开业 财源" --length 七言 --top 5

# 可选：在本地构建 SQLite 索引以加快检索速度
python3 scripts/build_sqlite_index.py
```
