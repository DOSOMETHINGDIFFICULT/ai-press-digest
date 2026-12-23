# AI Press Digest · Daily AI News Clippings

English · [简体中文](README.zh-CN.md)

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Styles](https://img.shields.io/badge/styles-5-black)
![Channels](https://img.shields.io/badge/channels-3-black)

> Turn the last 24 hours of first-hand AI news into verified, heat-ranked newspaper-style clippings in multiple visual styles — ready to publish on Xiaohongshu, WeChat Official Accounts, and landscape cards.

![Five editorial styles](screenshots/styles.png)

## Why use it — Three Highlights

### 1. First-hand sources — broad and verifiable

Instead of reposting second-hand headlines, it goes back to the original publisher and verifies each item:

- **50+ curated sources**:
  - Chinese majors: Alibaba Qwen, Alibaba Cloud, Tencent, Volcengine, Huawei, Baidu, DeepSeek
  - International official: OpenAI, Google DeepMind, Google AI, Anthropic, Claude, Hugging Face, GitHub, NVIDIA, AWS, Meta, Apple, Microsoft 365, Cloudflare, Perplexity, Notion
  - Independent authors: Simon Willison, Armin Ronacher, Max Woolf, Geoffrey Litt, Jeff Geerling, Sean Goedecke, Mitchell Hashimoto
  - Investors and long-form video: a16z, Y Combinator
  - Trends and discovery: Hacker News, GitHub Trending, Product Hunt, Baidu Hot Search, Weibo Hot Search, Bilibili, 机器之心 / 36Kr / 量子位, X
- **Opens the original article**: verifies publication time and timezone, publisher/author, key numbers, units, availability and limitations
- **Strict rolling 24-hour window**: only original items inside the window, deduplicated, quality over quantity
- **Heat evidence + source mix**: 50% major companies / 30% startups / 20% independent developers and communities, at least 10 stories per day; the hottest breakout story always comes first (private `heat` score, sorted by heat, recency as tiebreaker)

### 2. Multiple styles × free cover compositions

Five editorial styles and three cover compositions (AI lettering left / artwork left / full-bleed), with a fresh illustration generated for every issue. The layout is fixed, while style and composition can be chosen or randomized:

| Style | Keywords | Best for |
|---|---|---|
| **Rationalist** | Warm ivory paper, indigo nameplate, serif headlines | Research / models / technology |
| **Framer** | Near-black canvas, gradient spotlight, blue accents | Product / startups / applications |
| **Sketch** | Soft grey paper, serif headlines, pastel chips | Design / product |
| **Miro** | White canvas, canary yellow, colorful sticky-note cards | Collaboration / business |
| **Figma** | Monospace labels, lime block, pastel color blocks | Design / creators |

The cover composition can be switched between `ai-left` (AI lettering left + artwork right), `ai-right` (artwork left + AI lettering right) and `full` (full-bleed artwork, no large AI lettering), with keywords and a category index; inner pages include an index and story cards. The demo covers use different illustrations and compositions. Optionally gather an art direction from a design-inspiration MCP (such as Godly) or web search, then generate an original cover illustration; reference images are never reused.

![Story cards](screenshots/story-body.png)

### 3. Ready to publish across channels

One `issue.json` drives every channel, exported and ready to use:

| Channel | Output |
|---|---|
| **Xiaohongshu** | 1080×1440 cards (cover + index + stories, up to 18 images) + title/summary copy |
| **WeChat Official Accounts** | 900×383 header + 500×500 share card + responsive `wechat.html` + `wechat.md` |
| **Landscape** | 1200×675 cover and story cards |

For Xiaohongshu it also writes ready-to-post copy: **title (≤20 characters, a rhetorical question is allowed) + date at the start + one-sentence summary + numbered speed-read**.

| Xiaohongshu cover | WeChat header | Landscape cover |
|---|---|---|
| ![Xiaohongshu](screenshots/channel-xiaohongshu.png) | ![WeChat](screenshots/channel-wechat.png) | ![Landscape](screenshots/channel-landscape.png) |

## Quick Start

```bash
# 1. Collect candidates from the last 24 hours (--as-of sets the window end)
python scripts/collect.py --hours 24 --as-of "2026-12-22T00:00:00+08:00" \
  --limit 60 --output run/candidates.json

# 2. Verify originals from candidates.json and write run/issue.json (with heat order and cover image)

# 3. Export (Xiaohongshu by default; style and cover variant can be chosen or randomized)
python scripts/render.py run/issue.json --output run/distribution \
  --platform xiaohongshu --style random --cover-variant random

# WeChat / landscape
python scripts/render.py run/issue.json --output run/distribution-wechat --platform wechat
python scripts/render.py run/issue.json --output run/distribution-landscape --platform landscape
```

## Workflow

```
Collect + verify originals → select by heat → edit issue.json → choose style + generate cover → export and inspect
```

- `collect.py`: fetch RSS/Atom and official news pages, extract article text, publication time and OG metadata
- `render.py`: read `issue.json` and produce HTML and PNG cards (PNG export needs a local Chromium/Edge)

## Directory Structure

```
ai-press-digest/
├── SKILL.md                  # Skill entry and full workflow
├── README.md                 # English README
├── README.zh-CN.md           # 简体中文 README
├── references/
│   ├── editorial.md          # Editorial contract, heat weights, issue format, visual rules
│   └── sources.json          # Source list
├── scripts/
│   ├── collect.py            # Collection + original-source evidence
│   ├── render.py             # Layout + export
│   └── inspire.py            # Fallback design-inspiration lookup
├── assets/
│   ├── layout.css            # Styles for the five visual profiles
│   └── spotlight-illustration.png   # Sample illustration for archive/layout testing
└── screenshots/              # README demo images
```

## Requirements

- Python 3.9+ (`collect.py` / `render.py` use only the standard library)
- For PNG export: local Chromium / Edge / Chrome; `--browser` to specify, `--html-only` to skip screenshots
- Cover illustrations come from an image generation tool or authorized images; the scripts do not depend on a generation model
