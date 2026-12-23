# Editorial and distribution contract

## Source hierarchy

- Original company/lab announcements, technical blog posts, product documents, peer-reviewed papers or preprints by their authors, project maintainers' releases, and first-person engineering accounts are primary sources for their own work.
- Treat a vendor's comparison or benchmark as a vendor-reported result. Attribute it, keep the evaluation setup, and distinguish measured results from projected effects. A preprint or lab claim is not independent replication.
- Independent technical blogs can supply first-hand experiments or original analysis. If they merely link or quote another source, follow that source. Use primary-source authors' open accounts only when relevant and verifiable.
- Confirm the original publication time with a time zone; the rolling 24-hour window is a hard publication gate. An older article may be background within an eligible current report, with correct attribution, but never a standalone daily selection. A date-only listing or an aggregator's posting time cannot establish freshness.

### Topic coverage and primary-source discovery

Search for practical AI applications (education, design, productivity, healthcare, consumer and professional workflows), product features and availability, company adoption/case studies, startup launches and funding, business partnerships, commercialization and pricing, AI chips/infrastructure, technical research and safety. Discover across the configured feeds and relevant official changelogs, company newsrooms, maker launch pages, founder/investor announcements and regulatory filings. For funding record company, round, amount/currency, investors and purpose only if directly supported. For product releases explain the user problem, the concrete workflow, access, pricing and limitations when known. For enterprise adoption distinguish company-reported results from independently verified measurements. Avoid forcing every issue to cover every category when the evidence is insufficient.

Use the RSS-based curated technology-blog method for independent reporting, and public official blogs, X author posts, and long-form original videos for first-hand updates. An X post or YouTube/Bilibili video can qualify as a primary source when the author actually reports their own work, the timestamp is verifiable and the substance is directly accessible. Check public engagement for the event; for video, read the transcript or inspect the actual relevant segment and record its timecode as evidence. For secondary commentary follow the original release instead. If a feed or public page fails, search the title/publisher, try an accessible alternate official page, and verify the same event and original time. Keep acquisition failures private unless they materially limit the finished edition.

Product Hunt's date-specific launch listings can provide maker-authored release posts and current product disclosures, especially on slow-news days. Inspect the actual maker statement, original product site or code release, and whether the product was already introduced elsewhere. Label a platform debut or a new maker disclosure precisely. Do not describe an older product release as a new global launch. If the launch's posted time is not exposed, the platform's documented scheduled launch time can establish the launch event's timestamp when the date-specific listing and live status are both verified. Record this derivation and links privately. Avoid unsupported startup funding or performance claims; a maker statement can support an attributed report.

## Editorial voice

Write as a newsroom editor. Start with the event, actor and change. Then state the mechanism, scope, evidence or numbers and any limit that matters. Do not add a universal takeaway, prediction, judgment about readers, congratulation, invented recommendation or artificial flourish. Use natural Chinese syntax. Avoid mechanical patterns such as repeated “这意味着”, “值得注意的是”, “不仅……更……”, “从……到……” or “你一定要知道”. Avoid one-sentence summaries when the source contains material details. Avoid repetitive sections that merely rephrase the headline.

Keep a private evidence snapshot when permitted; publish original-language quotations only sparingly and with attribution. A concise faithful Chinese account is usually preferable to a literal translation. If the full material is permissively licensed and the user specifically wants to reproduce it, verify and comply with the license and attribution before doing so. Prefer facts over copied wording even then. For inaccessible texts, do not present a feed excerpt as a comprehensive article.

### Hotness and source mix

Classify each event by the organization or person whose work is being reported, regardless of the discovery platform or publisher. Target the following mix by selected story count, in this editorial order:

| Group | Weight | Examples |
|---|---:|---|
| Domestic and international major companies | 50% | Tencent, Alibaba/Qwen, ByteDance/Volcengine, Baidu, Huawei, Google, OpenAI, Anthropic, Microsoft, NVIDIA, Meta, Apple, Amazon |
| Startup teams | 30% | Independent AI companies, their founders, product launches, funding and customer deployments |
| Independent developers and communities | 20% | Individual authors, popular open-source projects, community research and developer tools |

Search Chinese and international major-company coverage deliberately and report both when qualified. For 5, 6, 7, 8 and 10 stories the respective target counts are 3/1/1, 3/2/1, 4/2/1, 4/2/2 and 5/3/2 (largest remainder, with ties favoring major companies). For more than 10 stories, scale the three groups approximately 50/30/20. These are targets for a finite page budget, subject to current qualified events. Search additional sources within underrepresented groups before reallocating. Never fill a group with a low-interest story, stale event or unsupported claim. Use the closest viable mix and deliver fewer stories when necessary. Treat a business group's project and an independent developer's project according to the actual actor rather than the brand mentioned in the headline.

For each candidate, open a current attention source and inspect the event-specific signal. Prefer actual public views, clicks or reads where accessible; otherwise use publicly visible trend rank, votes, comments, shares, downloads or recent star growth. Examples include a dated Chinese hot list (Weibo, Baidu or Bilibili), Product Hunt daily rankings and votes, Hacker News points/comments, GitHub Trending, and current discussion on official creator accounts. Compare within the platform and comparable topic/time range; a raw count alone can be misleading. When public engagement counts are unavailable, verify strong independent attention through at least two current independent reputable outlets or distinct substantive community discussions about the same event. A prominent vendor's ordinary post or a listing without meaningful attention does not qualify on its own. Different reposts of the same syndicated text do not count as independent corroboration. Open the original primary material separately and verify publication time and details; a popular resurfaced old story is ineligible.

Keep a private candidate ledger with actual actor, group, original URL/time, attention evidence URLs, public metric/rank and platform when available, observation time, and a short reason the signal establishes heat. Record unavailable or hidden counts as unavailable. Rank eligible candidates first by strength of verified current audience attention, then AI significance, evidence quality/depth and recency. Order the final `stories` array hottest-first and give each story a private numeric `heat` (0–100) from that evidence; `render.py` sorts by `heat` descending with newer `published_at` as the tiebreaker, so the single hottest and most recent breakout item must be the lead. Avoid equating the audience of an entire account with the popularity of a specific event. Do not infer unreadable click counts or fabricate popularity based on an organization's fame. The quotas and evidence ledger stay private; they are editorial tools, not public labels or claims.

### Selection and reporting depth

Reject duplicates and unattributed reposts. Select at least 10 qualified stories per day (typically 10–12), applying the hotness gate and source mix above alongside topic variety. Avoid a model-heavy lineup when meaningful product, business and application stories qualify. Cover keywords and categories are derived from the selected stories; the following contents page lists titles, publishers and categories once.

For each story, answer the questions applicable to the underlying article: What specifically happened? What problem or prior state explains it? What method, architectural change or research setup was used? What numbers, sample size, concrete examples, access conditions and remaining limitations are reported? Preserve disagreements or author qualifications. For a research result explain the baseline, experimental population and interpretation; for a product explain changes, platform, rollout and limitations; for engineering give the architecture and tradeoffs. Avoid repeating the lead in the body. A reader should be able to explain the article to another person after reading the clipping. Usually write 300–500 Chinese characters across 4–8 substantive sentences; scale to actual evidence, including shorter release notes where complete. Use as many cards as content needs. The first page is the main report, continued pages retain category, title, source and article number.

Use a natural Chinese factual headline retaining important model/company names and a faithful original title in source notes. The short title is an informative compact alternative for contents. Use a concrete deck and 6–10 representative keywords, plus the issue's actual topic categories. A figure displays only verified numbers with clear denominator/comparison, units and attribution. Keep scan counts, candidate counts, source counts, access status and selection scores private. Individual sources must still appear with each report.

## Issue format

`issue.json` is UTF-8 JSON. Each selected story uses one verified original article. Secondary supporting sources can be listed if needed; the main URL always identifies the primary article. Do not include placeholders in a published issue.

```json
{
  "date": "2026-12-20",
  "coverage": "过去 24 小时 · 北京时间",
  "window": {"start": "2026-12-19T18:00:00+08:00", "end": "2026-12-20T18:00:00+08:00"},
  "style": "rationalist",
  "headline": "以事实为主题的本期刊头",
  "deck": "用一到两句话说明具体看点。",
  "highlights": ["01、02 所报道的具体共同变化或相互区别。"],
  "xhs_title": "反问式小红书标题，最多 20 字（可选）",
  "xhs_summary": "1–2 句总结本期看点（可选）",
  "cover_image": "本期新生成的原创插画本地路径",
  "cover_variant": "full",
  "inspiration": [{"source": "Godly", "url": "https://godly.design/website/example", "direction": "dark grid, electric blue, oversized sans"}],
  "stories": [
    {
      "heat": 95,
      "category": "产品",
      "title": "完整的事实标题",
      "original_title": "Original title from the primary source",
      "short_title": "适合封面的短标题",
      "index_note": "可选，20–35 字的具体导读，仅在较短目录中显示。",
      "source": "原始发布机构或作者",
      "published": "2026-12-20",
      "published_at": "2026-12-20T08:15:00+08:00",
      "url": "https://example.org/original",
      "lead": "用一句话交代准确的事件及关键差异。",
      "paragraphs": ["用原创文字解释内容、机制或主要证据。", "说明适用范围、发布状态、限制或其他必要背景。"],
      "keywords": ["模型", "技术机制"],
      "figure": {"title":"经核验的实验结果", "metrics":[{"value":"12%","label":"明确统计口径"},{"value":"18%","label":"明确对照组"}],"note":"实验范围、数据来源或限制。"},
      "additional_sources": [{"label": "相关技术文档", "url": "https://example.org/docs"}]
    }
  ]
}
```

Use a short factual cover headline (about 14–26 Chinese characters) and story short titles (about 12–26 Chinese characters). `window` contains the exact rolling interval and `published_at` is the verified original timestamp with offset. `published` retains the date intended for display. Paragraphs should contain substantive details; for a long subject budget a second card, with a maximum of two. Use 6–10 editorial keywords in `cover_keywords` when fewer or more useful terms are present across stories; otherwise the renderer derives them. Each platform uses the same stories and source attributions. `heat` stays private and never appears in a layout; `render.py` sorts stories by `heat` descending, breaking ties by newer `published_at`. `xhs_title` is an attention-grabbing Xiaohongshu title of at most 20 characters (a rhetorical question is allowed, with no prefix or date suffix). `xhs_summary` is a 1–2 sentence takeaway for the whole issue. The Xiaohongshu export writes `xiaohongshu-copy.txt`: the title first, then the date and coverage, then the summary, then a numbered speed-read of every short title. `cover_variant` selects the cover feature composition: `ai-left` (AI lettering panel left, artwork right), `ai-right` (artwork left, AI lettering right) or `full` (full-bleed artwork, no large lettering panel); when absent the renderer picks randomly. Rotate compositions and freshly generated artwork across issues so covers do not always show the same large AI panel. `inspiration` is an optional private record of reference sources and the extracted art direction; it is never rendered.

## Cover inspiration

Before generating a cover illustration, gather an art direction from design-inspiration sources using the topic keywords:

- Prefer an available inspiration MCP tool, such as `godly` with its search, detail and image-view tools.
- If no MCP is available, run `python scripts/inspire.py --keywords "<topic words>" --output <RUN>/inspiration.json`, or search Dribbble, Awwwards, Pinterest, Mobbin and Godly through the browser.
- Open 2–4 references and extract a short art direction: composition, palette, lighting, texture, mood and one reusable visual motif. Record the source URLs and the direction privately under `inspiration`.
- Do not copy, hotlink, download or embed reference screenshots in an issue. Reference art only sets the direction; generate a new original illustration from it, using an image-generation tool when available or a programmatic fallback.

The published cover must be original artwork and must not reproduce a third-party work.

## Visual and distribution direction

All visual profiles share the same fixed layout: a clear newspaper hierarchy, a large nameplate, one dominant cover illustration, factual headline and indented deck, then today's keywords and a per-story category index (category plus short title). The contents page lists every story's title, source and category, followed by full edited stories; omit the highlight summary and use the compact title/line tiers so longer indexes still fit. Omit collection counts. Chinese narrative paragraphs start with two-character indentation, including leads and WeChat article text; headings, labels, tables and metadata are unindented. Use a single footer rule: the last topic row has no bottom border, with a deliberate small gap to the footer. When the issue has more than eight stories, the cover categories collapse to one evenly spaced row of unique category names and the footer rule sits directly below that row so the category text is optically centered.

- **Rationalist (`rationalist`, 理性主义):** an academic editorial design with serif editorial typography, monospaced metadata, warm paper, measured grid and indigo hero treatment. Use an asymmetric indigo nameplate/illustration split, warm ivory/pale pink paper, red index numerals and pale tinted evidence panels. Draw a fine-art scientific or industrial illustration with ink/engraving texture and one readable topic-related composition. This is especially suitable for research, model, technical engineering and infrastructure-led editions.
- **Framer (`framer`):** dark poster canvas, gradient spotlight feature panel, blue accent, tight sans display and dark rounded keyword chips. Suited to product-, startup- and application-led editions that want a modern, high-contrast feel.
- **Sketch (`sketch`):** soft grey paper, serif display, white feature panel, pastel capsule keywords and purple accent. Suited to design-, product- and feature-led editions.
- **Miro (`miro`):** white canvas, canary-yellow wordmark and feature panel, black rules and pastel keyword blocks. Suited to product, collaboration, business and startup editions.
- **Figma (`figma`):** monochrome black-and-white chrome with monospaced labels, lime feature panel and pastel color-block keywords. Suited to design, product and creator-led editions.

The overall layout is fixed across every profile; only the visual style layer changes. Choose the style randomly from the available profiles unless the user explicitly names one. Store the selection in `issue.json` and apply it to all channel layouts. The profiles are original implementations adapted for distribution card dimensions, with a consistent Chinese newspaper identity and full story text. Historical JSON without a style picks a random profile. Use the same verified issue when the user explicitly requests another style or channel for that edition.

Generate a distinct, full-color editorial illustration for every new issue after selection, based on the most important hot stories, chosen visual profile and cover headline. Vary subject, scene and composition according to the day's news. In every profile, use a deliberate color palette with visible chromatic accents and preserve the original colors of all illustrations and photographs across platform exports. Do not request black-and-white or grayscale images, apply desaturation filters, or substitute monochrome generated artwork. Keep the meaningful subject centered for cropping and omit printed text and logos. Save the image as an issue-specific asset and supply its relative or absolute path in `cover_image`. Compare it against previous issues' artwork when available; reuse is reserved for re-rendering the same issue. If image generation is unavailable, find a distinct authorized or openly licensed current topic illustration and record its source/license privately; if neither is available, report the image blocker. The bundled sample illustration is available only for explicit archive/layout testing. The image is editorial artwork; use attributed evidence for factual images and metric figures. Keep the cover feature horizontal: AI lettering and artwork side by side (lettering left, artwork right), never stacked vertically. Inspect the final composition for clipped headline, keywords, categories, intact artwork and preserved image color.

These are configurable working canvas choices, not claims about a platform's immutable upload requirements. The renderer generates:

| Channel | Deliverables |
|---|---|
| Xiaohongshu (default if no channel is specified) | 1080×1440 cover, contents, 1–2 pages per story, up to 18 images total; text and links in `xiaohongshu.txt` |
| WeChat public account | 900×383 headline cover, 500×500 square share cover, responsive `wechat.html` with inline typography and the full edited body, `wechat.md` |
| Explicit landscape request | 1200×675 cover and article cards, maximum 2 cards per story |

One issue JSON powers every output. HTML is locally viewable and can be copied into the platform editor. Platform editor formatting and upload constraints may need verification when publishing. For a different channel, use the relevant existing format or add a new profile in `scripts/render.py`; keep headlines and body text large enough for mobile previews and preserve attribution. No source illustrations are reused without rights; use original editorial typography and graphic layout, or licensed/source-authorized art where the story warrants it.
