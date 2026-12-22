"""Render an edited issue as platform-specific HTML, text, and PNG cards."""
import argparse
import base64
from datetime import date, datetime, timedelta
from html import escape
import json
import os
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import tempfile
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / 'assets' / 'layout.css').read_text(encoding='utf-8')
PLATFORMS = ('xiaohongshu', 'wechat', 'landscape', 'social')
STYLES = ('rationalist', 'framer', 'sketch', 'miro', 'figma')
COVER_VARIANTS = ('ai-left', 'ai-right', 'full')


def esc(value):
    return escape(str(value), quote=True)


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('Timestamp must include a time zone')
    return parsed


def validate(issue, archive=False):
    date.fromisoformat(issue['date'])
    for field in ('coverage', 'headline'):
        if not isinstance(issue[field], str) or not issue[field].strip():
            raise ValueError(f'Issue requires nonempty {field}')
    if not isinstance(issue['stories'], list) or not issue['stories']:
        raise ValueError('An issue requires at least one story')
    if not archive:
        if 'window' not in issue:
            raise ValueError('A current issue requires its verified 24-hour window')
        start = timestamp(issue['window']['start'])
        end = timestamp(issue['window']['end'])
        if end - start != timedelta(hours=24):
            raise ValueError('A daily issue must cover exactly 24 hours')
    urls = set()
    for story in issue['stories']:
        for field in ('category', 'title', 'short_title', 'source', 'published', 'url', 'lead'):
            if not isinstance(story[field], str) or not story[field].strip():
                raise ValueError(f'A story requires nonempty {field}')
        date.fromisoformat(story['published'])
        if not archive:
            if not story.get('published_at'):
                raise ValueError(f'Missing verified publication timestamp: {story["title"]}')
            if not start <= timestamp(story['published_at']) <= end:
                raise ValueError(f'Article outside the 24-hour window: {story["title"]}')
        if story['url'] in urls:
            raise ValueError(f'Duplicate primary source: {story["url"]}')
        urls.add(story['url'])
        if not isinstance(story['paragraphs'], list) or not story['paragraphs'] or not all(isinstance(p, str) and p.strip() for p in story['paragraphs']):
            raise ValueError(f'Story needs substantive paragraphs: {story["title"]}')
        for url in [story['url'], *(item['url'] for item in story.get('additional_sources', []))]:
            if urlsplit(url).scheme not in ('https', 'http') or not urlsplit(url).netloc:
                raise ValueError(f'Invalid source URL: {url}')


def units(text):
    return sum(1 if ord(char) > 255 else 0.55 for char in text)


def split_text(text, limit):
    """Prefer sentence breaks, but retain all text even for unusually long sentences."""
    pieces = re.findall(r'[^。！？；.!?]+[。！？；.!?]*|[。！？；.!?]+', text)
    chunks, current = [], ''
    for piece in pieces:
        if current and units(current + piece) > limit:
            chunks.append(current)
            current = ''
        for char in piece:
            if current and units(current + char) > limit:
                chunks.append(current)
                current = ''
            current += char
    if current:
        chunks.append(current)
    return chunks


def paginate(story, budget):
    blocks = [(True, story['lead']), *((False, paragraph) for paragraph in story['paragraphs'])]
    pages, current, used = [], [], 0
    figure_reserve = 100 if budget < 400 else 0
    available = budget - (figure_reserve if story.get('figure') else 0)
    for lead, paragraph in blocks:
        for chunk in split_text(paragraph, (available if not current else budget) - 18):
            size = units(chunk) + 18
            if current and used + size > available:
                pages.append(current)
                current, used = [], 0
                available = budget
            current.append((lead, chunk))
            used += size
    if current:
        pages.append(current)
    return pages


def document(title, markup, width, height, style='rationalist'):
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}\n:root{{--width:{width}px;--height:{height}px}}</style></head><body class="style-{esc(style)}">{markup}<script>const s=document.querySelector('.sheet');let o=s.scrollHeight>s.clientHeight+1;for(const c of s.children){{if(c.getBoundingClientRect().bottom>s.getBoundingClientRect().bottom-4)o=true;}}document.body.dataset.overflow=o?'yes':'no';</script></body></html>'''


def top(issue, label='THE DAILY BRIEF / 一手剪报'):
    return f'<header class="top"><span>{esc(label)}</span><span>{esc(issue["date"].replace("-", "."))}</span></header>'


def headline_markup(headline):
    phrases = re.split(r'(?<=[、，；：])', headline)
    return ''.join(f'<span class="headline-phrase">{esc(phrase)}</span>' for phrase in phrases if phrase)


def footer(source, page, total):
    return f'<footer class="footer"><div class="source">{source}</div><span class="page">{page:02d} / {total:02d}</span></footer>'


def portrait_cover(issue, total, variant='ai-left'):
    stories = issue['stories']
    candidates = issue.get('cover_keywords') or [story['keywords'][index] for index in range(4) for story in stories if len(story.get('keywords', [])) > index]
    keywords = list(dict.fromkeys(candidates))[:10]
    keyword_markup = ''.join(f'<span>{esc(word)}</span>' for word in keywords)
    if len(stories) > 8:
        unique_categories = list(dict.fromkeys(story['category'] for story in stories))
        category_markup = ''.join(f'<div class="category"><span class="cname">{esc(category)}</span></div>' for category in unique_categories)
    else:
        category_markup = ''.join(f'<div class="category"><span class="cname">{esc(story["category"])}</span><span class="ctitle">{esc(story["short_title"])}</span></div>' for story in stories)
    topics = f'<section class="cover-topics"><div class="topic-row"><span class="topic-label">KEYWORDS<br>今日关键词</span><div class="keyword-list">{keyword_markup}</div></div><div class="topic-row"><span class="topic-label">TOPICS<br>内容类别</span><div class="category-list">{category_markup}</div></div></section>'
    img = f'<img src="{esc(issue["_image_url"])}" alt="原创编辑插画">'
    if variant == 'full':
        feature_art = f'<div class="feature-art variant-full"><span class="cover-eyebrow">TODAY’S SPOTLIGHT</span>{img}</div>'
    else:
        feature_art = f'<div class="feature-art variant-{variant}"><div class="feature-word"><span class="eyebrow">TODAY’S SPOTLIGHT</span><b>AI.</b></div>{img}</div>'
    return f'<main class="sheet portrait-cover{" many-stories" if len(stories) > 8 else ""}">{top(issue, "THE DAILY BRIEF")}<div class="brand"><strong>AI Daily</strong><span>人工智能日报</span></div><div class="section-label"><span><i class="mark"></i>今日剪报</span><span>{len(stories)} 篇精选</span></div><section class="feature">{feature_art}<div class="feature-caption"><h1>{headline_markup(issue["headline"])}</h1><p>{esc(issue.get("deck") or stories[0]["lead"])}</p></div></section>{topics}{footer(esc(issue["coverage"]), 1, total)}</main>'


def contents_card(issue, total, page, offset):
    rows = []
    n = len(issue['stories'])
    spacious = n <= 6
    for index, story in enumerate(issue['stories'][offset:], offset+1):
        note = f'<p class="index-note">{esc(story["index_note"])}</p>' if spacious and story.get('index_note') else ''
        rows.append(f'<div class="news-row"><span class="num">{index:02d}</span><div><strong>{esc(story["short_title"])}</strong><small>{esc(story["source"])} · {esc(story["category"])}</small>{note}</div></div>')
    spacing = ' contents-spacious' if spacious else ' contents-dense' if n > 11 else ' contents-many' if n > 8 else ''
    return f'<main class="sheet contents{spacing}">{top(issue)}<h1 class="contents-title">本期导读 · {n} 篇</h1><div class="news-list">{"".join(rows)}</div>{footer(esc(issue["coverage"]), page, total)}</main>'


def wide_cover(issue, mode):
    return f'<main class="sheet {mode}">{top(issue, "AI DAILY / 一手剪报")}<img class="wide-image" src="{esc(issue["_image_url"])}" alt="原创编辑插画"><h1 class="wide-title">{headline_markup(issue["headline"])}</h1><div class="wide-foot"><span>人工智能日报</span><span>{len(issue["stories"])} 篇</span></div></main>'


def figure_markup(figure):
    if not figure:
        return ''
    metrics = ''.join(f'<div class="fact"><strong>{esc(metric["value"])}</strong><span>{esc(metric["label"])}</span></div>' for metric in figure['metrics'])
    return f'<aside class="facts"><div class="facts-title">{esc(figure["title"])}</div><div class="facts-grid">{metrics}</div><p class="facts-note">{esc(figure["note"])}</p></aside>'


def story_card(issue, story, index, blocks, part, part_count, page, total, mode):
    paragraphs = ''.join(f'<p class="{"lead" if lead else ""}">{esc(text)}</p>' for lead, text in blocks)
    continuation = f'<span> · {part}/{part_count}</span>' if part_count > 1 else ''
    source = f'原文 <a href="{esc(story["url"])}">{esc(story["source"])}</a> · {esc(story["published"])}'
    figure = figure_markup(story.get('figure')) if part == 1 else ''
    return f'<main class="sheet {mode}{" with-figure" if figure else ""}">{top(issue)}<div class="story-header"><div class="index">{index:02d}</div><div class="meta"><span class="category">{esc(story["category"])}</span><span>{esc(story["source"])}{continuation}</span></div></div><h1 class="article-title">{esc(story["title"])}</h1><div class="article-body">{paragraphs}</div>{figure}{footer(source, page, total)}</main>'


def markdown(issue):
    lines = [f'# {issue["headline"]}', '', f'AI Daily · {issue["date"]} · {issue["coverage"]}', '', '　　' + issue.get('deck', ''), '']
    if issue.get('highlights'):
        lines += ['## 本期看点', '', *[f'- {item}' for item in issue['highlights']], '']
    for story in issue['stories']:
        lines.extend([f'## {story["title"]}', '', f'{story["source"]} · {story["published"]} · {story["category"]}', '', '　　' + story['lead'], '', *[line for p in story['paragraphs'] for line in ('　　' + p, '')]])
        if figure := story.get('figure'):
            lines.extend([figure['title'], *[f'{metric["label"]}：{metric["value"]}' for metric in figure['metrics']], figure['note'], ''])
        if story.get('keywords'):
            lines.extend(['关键词：' + '、'.join(story['keywords']), ''])
        if story.get('original_title'):
            lines.extend(['原标题：' + story['original_title'], ''])
        lines.extend([f'原文：{story["url"]}', ''])
        for item in story.get('additional_sources', []):
            lines.extend([f'{item["label"]}：{item["url"]}', ''])
    return '\n'.join(lines)


def caption(issue):
    return re.sub(r'^#{1,2} ', '', markdown(issue), flags=re.MULTILINE)


def xhs_copy_text(issue):
    d = date.fromisoformat(issue['date'])
    title = issue.get('xhs_title') or issue['headline']
    if len(title) > 20:
        title = title[:20]
    summary = issue.get('xhs_summary') or ''
    lines = [title, '', f'{d.month}月{d.day}日 · 过去24小时', '']
    if summary:
        lines.extend([summary, ''])
    lines.extend(f'{i}. {story["short_title"]}' for i, story in enumerate(issue['stories'], 1))
    return '\n'.join(lines) + '\n'


def article_html(issue):
    modern = False
    paper, accent, soft, red = ('#ffffff', '#292929', '#f3f2ef', '#bc2026') if modern else ('#fff7f4', '#363b8f', '#ecebf4', '#ce1238')
    nameplate = 'AI DAILY' if modern else 'AI Daily'
    alignment = 'center' if modern else 'left'
    masthead_border = '1px' if modern else '3px'
    parts = [f'<section style="max-width:680px;margin:0 auto;padding:26px 20px;font-family:Arial,Microsoft YaHei,sans-serif;color:#121212;font-size:17px;line-height:1.85"><p style="font-size:14px;border-top:{masthead_border} solid #121212;padding-top:12px;border-bottom:1px solid #121212;font-family:Consolas,monospace">THE DAILY BRIEF · {esc(issue["date"])}</p><div style="font:46px Georgia,serif;color:#121212;margin:18px 0;text-align:{alignment}">{nameplate}</div><img src="{esc(issue["_image_url"])}" alt="原创编辑插画" style="width:100%;max-height:300px;object-fit:cover;display:block"><h1 style="font-size:32px;line-height:1.4;margin:22px 0;font-family:SimSun,serif">{esc(issue["headline"])}</h1><p style="font-size:17px;text-indent:2em">{esc(issue.get("deck", ""))}</p><p style="font-size:13px;color:{accent}">{esc(issue["coverage"])} · {len(issue["stories"])} 篇</p>']
    if issue.get('highlights'):
        parts.append(f'<section style="border-top:1px solid #121212;background:{soft};padding:15px;margin-top:22px"><strong>本期看点</strong>')
        parts.extend(f'<p style="margin:12px 0;text-indent:2em">{esc(highlight)}</p>' for highlight in issue['highlights'])
        parts.append('</section>')
    parts.append('<section style="margin:24px 0"><strong>本期目录</strong>')
    parts.extend(f'<p style="margin:6px 0"><span style="color:{red}">{index:02d}</span> <a style="color:#121212" href="#story-{index}">{esc(story["title"])}</a></p>' for index, story in enumerate(issue['stories'], 1))
    parts.append('</section>')
    for index, story in enumerate(issue['stories'], 1):
        lead_border = 'border-top:1px solid #121212' if modern else f'border-left:4px solid {accent}'
        parts.append(f'<section id="story-{index}" style="border-top:1px solid #121212;margin:32px 0;padding-top:20px"><p style="color:{red};font-size:14px;font-weight:bold">{index:02d} / {esc(story["category"])}</p><h2 style="font-size:25px;line-height:1.5;margin:8px 0 12px;font-family:SimSun,serif">{esc(story["title"])}</h2><p style="font-size:13px;color:{accent}">{esc(story["source"])} · {esc(story["published"])}</p><p style="font-size:17px;font-weight:bold;background:{soft};{lead_border};padding:13px 16px;text-indent:2em">{esc(story["lead"])}</p>')
        parts.extend(f'<p style="margin:16px 0;line-height:1.85;text-indent:2em">{esc(paragraph)}</p>' for paragraph in story['paragraphs'])
        if figure := story.get('figure'):
            parts.append(f'<section style="border:1px solid #121212;padding:15px;background:{soft}"><strong>{esc(figure["title"])}</strong>')
            parts.extend(f'<p style="margin:10px 0"><strong style="font-size:24px;color:{accent}">{esc(metric["value"])}</strong> · {esc(metric["label"])}</p>' for metric in figure['metrics'])
            parts.append(f'<p style="font-size:13px;text-indent:2em">{esc(figure["note"])}</p></section>')
        if story.get('keywords'):
            parts.append(f'<p style="font-size:13px;color:{accent}">关键词 · {esc(" / ".join(story["keywords"]))}</p>')
        parts.append(f'<p style="font-size:14px">原文 <a style="color:{accent}" href="{esc(story["url"])}">{esc(story.get("original_title") or story["source"])}</a><br><span style="font-size:12px;word-break:break-all;color:#555">{esc(story["url"])}</span></p>')
        for item in story.get('additional_sources', []):
            parts.append(f'<p style="font-size:13px"><a href="{esc(item["url"])}">{esc(item["label"])}</a> · {esc(item["url"])}</p>')
        parts.append('</section>')
    parts.append('</section>')
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + esc(issue['headline']) + f'</title></head><body style="margin:0;background:{paper}">' + ''.join(parts) + '</body></html>'


def browser_path(explicit):
    if explicit:
        return explicit
    for name in ('msedge', 'chrome', 'chromium', 'chromium-browser', 'google-chrome'):
        if path := shutil.which(name):
            return path
    for base in (os.environ.get('ProgramFiles(x86)'), os.environ.get('ProgramFiles'), os.environ.get('LOCALAPPDATA')):
        if base:
            for suffix in ('Microsoft/Edge/Application/msedge.exe', 'Google/Chrome/Application/chrome.exe'):
                candidate = Path(base) / suffix
                if candidate.is_file():
                    return str(candidate)
    raise RuntimeError('Chromium/Edge/Chrome not found; use --browser or --html-only')


def capture(browser, path, target, width, height, profile):
    command = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--disable-background-networking', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={width},{height}', f'--user-data-dir={profile}', f'--screenshot={target}', '--dump-dom', path.resolve().as_uri()]
    if os.name == 'nt':
        # Windows Chromium GUI launchers can exit before their child writes the PNG.
        # Start-Process -Wait waits for the launched process tree.
        def literal(value):
            return "'" + value.replace("'", "''") + "'"
        argument_line = subprocess.list2cmdline(command[1:])
        script = f'$p=Start-Process -FilePath {literal(browser)} -ArgumentList {literal(argument_line)} -WindowStyle Hidden -PassThru -Wait; exit $p.ExitCode'
        encoded = base64.b64encode(script.encode('utf-16-le')).decode('ascii')
        result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-EncodedCommand', encoded], capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        result = subprocess.run(command, capture_output=True, timeout=60)
    if result.returncode or not target.is_file():
        raise RuntimeError(f'Browser export failed for {path.name}: {result.stderr.decode(errors="replace")[-400:]}')
    if b'data-overflow="yes"' in result.stdout:
        raise RuntimeError(f'Layout overflow: {path.name}. Split or shorten the content and render again.')
    png = target.read_bytes()
    if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (width, height):
        raise RuntimeError(f'Wrong PNG dimensions: {target.name}')


def gallery(output, issue, jobs, platform_set, html_only):
    parts = [f'<h1>{esc(issue["headline"])}</h1><p>{esc(issue["coverage"])} · {len(issue["stories"])} 篇</p>']
    if 'wechat' in platform_set:
        parts.append('<p><a href="wechat/wechat.html">打开微信公众号完整正文</a> · <a href="wechat/wechat.md">Markdown</a></p>')
    if 'xiaohongshu' in platform_set:
        parts.append('<p><a href="xiaohongshu/xiaohongshu-copy.txt">小红书发布文案</a> · <a href="xiaohongshu/xiaohongshu.txt">正文文案</a></p>')
    labels = {'xiaohongshu': '小红书', 'wechat': '微信公众号', 'landscape': '横版图卡'}
    for platform in platform_set:
        parts.append(f'<h2>{esc(labels[platform])}</h2><section class="cards">')
        for path, _, width, height in jobs:
            if path.parent.name != platform:
                continue
            html_path = path.with_suffix('.html').relative_to(output).as_posix()
            png_path = path.with_suffix('.png').relative_to(output).as_posix()
            preview = f'<img src="{esc(png_path)}" alt="{esc(path.stem)}" loading="lazy">' if not html_only else ''
            parts.append(f'<div><a href="{esc(html_path)}">{preview}{esc(path.stem)} · {width}×{height}</a></div>')
        parts.append('</section>')
    (output / 'index.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Daily · 预览</title><style>body{background:#fff7f4;color:#121212;font:16px Arial,sans-serif;max-width:1200px;margin:30px auto;padding:0 20px}h1,h2{font-family:SimSun,Georgia,serif}a{color:#363b8f}.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px}img{display:block;width:100%;height:auto;border:1px solid #121212;margin:0 0 8px}</style><body>' + ''.join(parts) + '</body></html>', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('issue', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--platform', choices=PLATFORMS, action='append', help='Select explicit channels; default: xiaohongshu (social is a legacy alias for landscape)')
    parser.add_argument('--style', choices=STYLES + ('random',), help='Override the issue style for this export; random picks one of the available styles')
    parser.add_argument('--cover-variant', choices=COVER_VARIANTS + ('random',), help='Override the cover feature composition; random picks one of the layout variants')
    parser.add_argument('--browser')
    parser.add_argument('--html-only', action='store_true')
    parser.add_argument('--archive', action='store_true', help='Explicit historical layout re-render; skips current-news window checks')
    args = parser.parse_args()
    issue = json.loads(args.issue.read_text(encoding='utf-8-sig'))
    style = args.style or issue.get('style') or random.choice(STYLES)
    if style == 'random':
        style = random.choice(STYLES)
    issue['style'] = style
    if issue['style'] not in STYLES:
        parser.error('Issue style must be one of: ' + ', '.join(STYLES))
    variant = args.cover_variant or issue.get('cover_variant') or random.choice(COVER_VARIANTS)
    if variant == 'random':
        variant = random.choice(COVER_VARIANTS)
    if all(isinstance(story.get('heat'), (int, float)) for story in issue['stories']):
        def heat_key(story):
            published = timestamp(story['published_at']).timestamp() if story.get('published_at') else 0
            return (-float(story['heat']), -published)
        issue['stories'] = sorted(issue['stories'], key=heat_key)
    validate(issue, archive=args.archive)
    if not args.archive:
        issue['coverage'] = '过去 24 小时 · 北京时间'
    platform_set = list(dict.fromkeys('landscape' if platform == 'social' else platform for platform in (args.platform or ['xiaohongshu'])))
    profiles = [('xiaohongshu', 480, 1080, 1440, ''), ('landscape', 310, 1200, 675, 'social')]
    plans = {}
    for platform, budget, _, _, _ in profiles:
        if platform not in platform_set:
            continue
        items = [(index, story, paginate(story, budget)) for index, story in enumerate(issue['stories'], 1)]
        oversized = [story['title'] for _, story, pages in items if len(pages) > 2]
        if oversized:
            parser.error(f'{platform}: each story must fit in at most 2 cards; edit these stories: {", ".join(oversized)}')
        total = (2 if platform == 'xiaohongshu' else 1) + sum(len(pages) for _, _, pages in items)
        if platform == 'xiaohongshu' and total > 18:
            parser.error(f'Xiaohongshu would require {total} images (maximum 18, including cover and contents). Edit lengths or select fewer stories.')
        plans[platform] = (items, total)
    bundled_image = ROOT / 'assets' / 'spotlight-illustration.png'
    if not args.archive and not issue.get('cover_image'):
        parser.error('A new issue requires its own topic-specific cover_image. Generate or select a fresh authorized illustration first.')
    image = Path(issue.get('cover_image') or bundled_image)
    if not image.is_absolute():
        image = args.issue.resolve().parent / image
    if image.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp') or not image.is_file():
        raise ValueError(f'Cover image must be a local raster file: {image}')
    if not args.archive and image.read_bytes() == bundled_image.read_bytes():
        parser.error('The bundled sample illustration is reserved for archive/layout testing. Supply a new cover image.')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    asset_folder = output / 'assets'
    asset_folder.mkdir(exist_ok=True)
    image_target = asset_folder / ('spotlight' + image.suffix.lower())
    if image.resolve() != image_target.resolve():
        shutil.copyfile(image, image_target)
    issue['_image_url'] = '../assets/' + image_target.name
    jobs = []
    if 'wechat' in platform_set:
        folder = output / 'wechat'
        folder.mkdir(exist_ok=True)
        (folder / 'wechat.html').write_text(article_html(issue), encoding='utf-8')
        (folder / 'wechat.md').write_text(markdown(issue), encoding='utf-8')
        jobs.extend([(folder / 'wechat-cover', wide_cover(issue, 'cover-wide'), 900, 383), (folder / 'wechat-share', wide_cover(issue, 'cover-square'), 500, 500)])
    for platform, _, width, height, mode in profiles:
        if platform not in platform_set:
            continue
        folder = output / platform
        folder.mkdir(exist_ok=True)
        (folder / f'{platform}.txt').write_text(caption(issue), encoding='utf-8')
        if platform == 'xiaohongshu':
            (folder / 'xiaohongshu-copy.txt').write_text(xhs_copy_text(issue), encoding='utf-8')
        items, total = plans[platform]
        contents_offsets = [0] if platform == 'xiaohongshu' else []
        cover = portrait_cover(issue, total, variant) if platform == 'xiaohongshu' else wide_cover(issue, 'social social-cover')
        jobs.append((folder / f'{platform}-01', cover, width, height))
        page = 2
        for offset in contents_offsets:
            jobs.append((folder / f'{platform}-{page:02d}', contents_card(issue, total, page, offset), width, height))
            page += 1
        for index, story, pages in items:
            for part, blocks in enumerate(pages, 1):
                jobs.append((folder / f'{platform}-{page:02d}', story_card(issue, story, index, blocks, part, len(pages), page, total, mode), width, height))
                page += 1
    for path, markup, width, height in jobs:
        path.with_suffix('.html').write_text(document(issue['headline'], markup, width, height, issue['style']), encoding='utf-8')
    if not args.html_only:
        browser = browser_path(args.browser)
        with tempfile.TemporaryDirectory(prefix='.ai-press-render-', dir=output.parent, ignore_cleanup_errors=True) as profile:
            for path, _, width, height in jobs:
                capture(browser, path.with_suffix('.html'), path.with_suffix('.png'), width, height, profile)
                print(f'{path.with_suffix(".png")} ({width}x{height})', flush=True)
    gallery(output, issue, jobs, platform_set, args.html_only)
    print(f'Wrote {len(jobs)} card layouts and editorial text to {output}')


if __name__ == '__main__':
    main()
