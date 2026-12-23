# AI Press Digest · 一手 AI 日报剪报

[English](README.md) · 简体中文

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Styles](https://img.shields.io/badge/styles-5-black)
![Channels](https://img.shields.io/badge/channels-3-black)

> 把过去 24 小时的一手 AI 资讯，自动核验、按热度排序，排版成多种风格的报刊剪报（封面构图与插画每期自由切换），一键分发到小红书、微信公众号和横版图卡。

![五种风格封面](screenshots/styles.png?v=2)

## 为什么选它 —— 三大亮点

### 1. 一手数据源，覆盖广、可核验

不搬运二手标题，而是**回到原始发布方**逐条取证：

- **50+ 精选信源**，覆盖：
  - 国内大厂：阿里巴巴 Qwen、阿里云、腾讯、火山引擎、华为、百度、DeepSeek
  - 国际官方：OpenAI、Google DeepMind、Google AI、Anthropic、Claude、Hugging Face、GitHub、NVIDIA、AWS、Meta、Apple、Microsoft 365、Cloudflare、Perplexity、Notion
  - 独立作者：Simon Willison、Armin Ronacher、Max Woolf、Geoffrey Litt、Jeff Geerling、Sean Goedecke、Mitchell Hashimoto
  - 投资与长视频：a16z、Y Combinator
  - 热度与发现：Hacker News、GitHub Trending、Product Hunt、百度热搜、微博热搜、Bilibili、机器之心、36氪、量子位、X
- **打开原文核验**：发布时间与时区、发布方/作者、关键数字、单位、可用性与限制
- **严格 24 小时滚动窗口**：只收窗口内原创首发，去重、宁缺毋滥
- **热度证据 + 权重排序**：大厂 50% / 初创 30% / 独立开发者与社区 20%，每天至少 10 篇，最热的爆款永远排第 1

### 2. 多种风格 × 自由封面构图

五种报刊风格、三种封面构图（AI 字左 / 配图左 / 全幅图），插画每期重新生成；版式固定，风格与构图可选或随机：

| 风格 | 关键词 | 适用 |
|---|---|---|
| **Rationalist** 理性主义 | 米白纸、靛蓝报头、衬线标题 | 研究 / 模型 / 技术 |
| **Framer** 暗色海报 | 近黑画布、渐变聚光、蓝点缀 | 产品 / 创业 / 应用 |
| **Sketch** 柔和衬线 | 软灰纸、衬线标题、粉彩标签 | 设计 / 产品 |
| **Miro** 明亮便签 | 白底、可儿黄、彩色便签卡 | 协作 / 商业 |
| **Figma** 黑白彩块 | 等宽标签、青柠块、马卡龙色块 | 设计 / 创作者 |

封面构图可在 `ai-left`（AI 字左 + 配图右）、`ai-right`（配图左 + AI 字右）、`full`（全幅配图，无大 AI 字）之间切换，并含关键词与类目索引；内页有导读与正文卡片。演示图中五种风格使用了不同的原创插画。封面插画可先通过设计灵感 MCP（如 Godly）或 Web 搜索获取艺术方向，再生成原创插画；不复用参考图。

![正文卡片](screenshots/story-body.png)

### 3. 生成即可分发，多渠适配

一份 `issue.json` 驱动所有渠道，导出即用：

| 渠道 | 输出 |
|---|---|
| **小红书** | 1080×1440 图卡（封面 + 导读 + 正文，最多 18 张）＋ 标题/速览文案 |
| **微信公众号** | 900×383 头图 + 500×500 分享图 + 响应式 `wechat.html` + `wechat.md` |
| **横版图卡** | 1200×675 封面与文章卡 |

小红书还会额外生成一份可直接发布的文案：**标题（≤20 字，可用反问）＋ 日期开头 ＋ 一句话总结 ＋ 编号速览**。

| 小红书封面 | 公众号头图 | 横版封面 |
|---|---|---|
| ![小红书](screenshots/channel-xiaohongshu.png?v=2) | ![公众号](screenshots/channel-wechat.png) | ![横版](screenshots/channel-landscape.png) |

## 快速开始

```bash
# 1. 抓取过去 24 小时候选（--as-of 固定本次时间窗终点）
python scripts/collect.py --hours 24 --as-of "2026-12-22T00:00:00+08:00" \
  --limit 60 --output run/candidates.json

# 2. 依据 candidates.json 与原文取证，编写 run/issue.json（含热度排序与封面图）

# 3. 导出（默认小红书；风格与封面构图均可指定或随机）
python scripts/render.py run/issue.json --output run/distribution \
  --platform xiaohongshu --style random --cover-variant random

# 公众号 / 横版
python scripts/render.py run/issue.json --output run/distribution-wechat --platform wechat
python scripts/render.py run/issue.json --output run/distribution-landscape --platform landscape
```

## 工作流

```
采集 + 原文核验 → 按热度选稿 → 编辑 issue.json → 选风格 + 生成封面 → 导出并检查
```

- `collect.py`：抓取 RSS/Atom 与官方新闻页，提取正文、发布时间、OG 元数据
- `render.py`：读 `issue.json`，产出 HTML 与 PNG 卡片（PNG 需本机 Chromium/Edge）

## 目录结构

```
ai-press-digest/
├── SKILL.md                  # 技能入口与完整流程
├── README.md                 # English README
├── README.zh-CN.md           # 简体中文 README
├── references/
│   ├── editorial.md          # 编辑契约、热度权重、issue 格式、视觉规范
│   └── sources.json          # 信源清单
├── scripts/
│   ├── collect.py            # 抓取 + 原文取证
│   ├── render.py             # 排版 + 导出
│   └── inspire.py            # 设计灵感查询（Godly 公开数据）
├── assets/
│   ├── layout.css            # 五种风格样式
│   └── spotlight-illustration.png   # 归档/排版测试用示例图
└── screenshots/              # README 演示图
```

## 依赖

- Python 3.9+（`collect.py` / `render.py` 仅用标准库）
- 导出 PNG 需要本机 Chromium / Edge / Chrome；`--browser` 可指定，`--html-only` 可跳过截图
- 封面插画由图像生成工具产出，或使用自有授权图；脚本不依赖生成模型
