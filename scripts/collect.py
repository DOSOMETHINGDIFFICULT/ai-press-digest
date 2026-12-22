"""Discover fresh RSS/Atom entries and retrieve primary article evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
TOPIC = re.compile(r'\b(ai|llms?|gpt|claude|gemini|agents?|machine learning|model|inference|neural|transformer|copilot|generative|artificial intelligence|robotics|multimodal|chatbot|speech recognition)\b|人工智能|大模型|智能体|生成式|机器学习', re.I)
VOID = {'meta', 'img', 'link', 'br', 'hr', 'input', 'source', 'wbr', 'area', 'base', 'embed', 'param', 'track', 'col'}
BLOCKS = {'p', 'h1', 'h2', 'h3', 'h4', 'li', 'blockquote', 'pre', 'tr', 'figcaption'}
EXCLUDED = {'script', 'style', 'noscript', 'nav', 'footer', 'aside', 'svg', 'form', 'button'}


def request(url):
    if urlsplit(url).scheme not in {'https', 'http'}:
        raise ValueError('Only public HTTP(S) URLs are supported')
    req = Request(url, headers={'User-Agent': 'AI-Press-Digest/1.0 (+RSS and public article reader)', 'Accept': 'application/rss+xml, application/atom+xml, text/html, application/xml, */*'})
    with urlopen(req, timeout=18) as response:
        data = response.read(8_000_001)
        if len(data) > 8_000_000:
            raise ValueError('Response exceeds 8 MB; open it with a browser')
        return data.decode(response.headers.get_content_charset() or 'utf-8', errors='replace'), response.geturl()


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.blocks = []
        self.meta = {}
        self.times = []
        self.links = []
        self.active = None
        self.title = ''

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == 'meta' and (key := attrs.get('property') or attrs.get('name') or attrs.get('itemprop')):
            self.meta[key.lower()] = attrs.get('content', '')
        if tag == 'time' and attrs.get('datetime'):
            self.times.append(attrs['datetime'])
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag in VOID:
            if self.active and tag == 'br':
                self.active[2].append(' ')
            return
        self.stack.append((tag, attrs))
        if self.active and self.active[0] == 'tr' and tag in {'th', 'td'} and self.active[2]:
            self.active[2].append(' | ')
        if tag in BLOCKS or tag == 'title':
            if self.active is None and not any(t in EXCLUDED for t, _ in self.stack):
                scope = 2 if any(t == 'article' or a.get('itemprop') == 'articleBody' for t, a in self.stack) else 1 if any(t == 'main' or a.get('role') == 'main' for t, a in self.stack) else 0
                self.active = [tag, scope, []]

    def handle_endtag(self, tag):
        if self.active and self.active[0] == tag:
            kind, scope, data = self.active
            content = ' '.join(''.join(data).split())
            if kind == 'title':
                self.title = content
            elif content:
                self.blocks.append((scope, content))
            self.active = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                self.stack = self.stack[:index]
                break

    def handle_data(self, data):
        if self.active and not any(t in EXCLUDED for t, _ in self.stack):
            self.active[2].append(data)

    def evidence(self):
        for scope in (2, 1, 0):
            blocks = list(dict.fromkeys(text for rank, text in self.blocks if rank >= scope))
            if sum(len(text) for text in blocks) >= 250:
                return '\n\n'.join(blocks), scope
        return '', 0


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = TextParser()
    parser.feed(value or '')
    return ' '.join(' '.join(parser.parts).split())


def parse_date(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError):
            return None
    # A date-only or timezone-free value cannot prove a rolling 24-hour window.
    return parsed.astimezone(timezone.utc) if parsed.tzinfo is not None else None


def child(element, *names):
    for name in names:
        for node in element:
            if node.tag.rsplit('}', 1)[-1] == name:
                value = ''.join(node.itertext()).strip()
                if value:
                    return value
    return ''


def feed_entries(source, beginning, end):
    try:
        data, address = request(source['feed'])
        root = ET.fromstring(data)
        items = []
        for node in root.iter():
            if node.tag.rsplit('}', 1)[-1] not in {'entry', 'item'}:
                continue
            published = parse_date(child(node, 'published', 'pubDate', 'date'))
            if not published or not beginning <= published <= end:
                continue
            link = ''
            for candidate in node:
                if candidate.tag.rsplit('}', 1)[-1] == 'link' and candidate.get('rel', 'alternate') == 'alternate':
                    link = candidate.get('href') or (candidate.text or '').strip()
                    if link:
                        break
            title = plain(child(node, 'title'))
            snippet = plain(child(node, 'encoded', 'content', 'description', 'summary'))
            if not link or not title:
                continue
            if (source['kind'] == 'independent author' or source.get('ai_filter')) and not TOPIC.search(title + ' ' + snippet[:1200]):
                continue
            items.append({'title': title, 'url': urljoin(address, link), 'source': source['name'], 'source_kind': source['kind'], 'published': published.isoformat(), 'feed_text': snippet[:15000]})
        return {'source': source['name'], 'status': 'ok', 'count': len(items)}, items
    except Exception as exc:
        return {'source': source['name'], 'status': 'failed', 'error': str(exc)}, []


def enrich(candidate):
    result = dict(candidate)
    discovery = result.get('source_kind') == 'discovery lead'
    if discovery:
        result['discovery_published'] = result.pop('published', '')
    try:
        raw, final_url = request(candidate['url'])
        parser = ArticleParser()
        parser.feed(raw)
        evidence, scope = parser.evidence()
        metadata = parser.meta
        result['resolved_url'] = final_url
        result['title'] = (metadata.get('og:title') or parser.title) if discovery else candidate.get('title') or metadata.get('og:title') or parser.title
        result['source'] = (metadata.get('og:site_name') or urlsplit(final_url).netloc) if discovery else candidate.get('source') or metadata.get('og:site_name') or urlsplit(final_url).netloc
        result['author'] = metadata.get('author') or metadata.get('article:author', '')
        raw_date = next((metadata[key] for key in ('article:published_time', 'datepublished', 'date', 'publishdate') if metadata.get(key)), '')
        if not raw_date:
            match = re.search(r'"datePublished"\s*:\s*"([^"]+)"', raw)
            raw_date = match.group(1) if match else ''
        published = parse_date(raw_date)
        if published:
            result['published'] = published.isoformat()
        if not published and re.fullmatch(r'\d{4}-\d{2}-\d{2}', raw_date):
            result['visible_date'] = raw_date
            if not result.get('published') or not result['published'].startswith(raw_date):
                result.pop('published', None)
        if not result.get('published') and parser.times:
            result['date_candidates'] = parser.times
        if not result.get('published'):
            for line in evidence.split('\n\n')[:8]:
                for date_format in ('%B %d, %Y', '%b %d, %Y', 'Published %B %d, %Y', 'Published %b %d, %Y'):
                    try:
                        result['visible_date'] = datetime.strptime(line, date_format).date().isoformat()
                        break
                    except ValueError:
                        continue
                if result.get('visible_date'):
                    break
        image_url = metadata.get('og:image') or metadata.get('twitter:image')
        if image_url:
            result['image_candidate'] = urljoin(final_url, image_url)
        result['article_text'] = evidence[:150000]
        result['truncated'] = len(evidence) > 150000
        result['extraction'] = ('article' if scope == 2 else 'main' if scope == 1 else 'page') if evidence else 'unavailable'
    except Exception as exc:
        result['extraction'] = 'unavailable'
        result['error'] = str(exc)
    return result


def listing_entries(source, beginning, end):
    """Discover links on official newsrooms and check dates on every article page."""
    try:
        raw, address = request(source['home'])
        parser = ArticleParser()
        parser.feed(raw)
        prefix = source['path_prefix']
        hostname = urlsplit(address).netloc
        urls = []
        for href in parser.links:
            url = urljoin(address, href).split('#', 1)[0].split('?', 1)[0].rstrip('/')
            parsed = urlsplit(url)
            slug = parsed.path.removeprefix(prefix)
            if parsed.netloc == hostname and parsed.path.startswith(prefix) and slug and '/' not in slug and url not in urls:
                urls.append(url)
        if not urls:
            raise ValueError('No article links matched newsroom; inspect the official page with a browser')
        candidates = [{'url': url, 'source': source['name'], 'source_kind': source['kind']} for url in urls[:source.get('listing_limit', 12)]]
        with ThreadPoolExecutor(max_workers=5) as pool:
            articles = list(pool.map(enrich, candidates))
        selected = []
        for article in articles:
            published = parse_date(article.get('published'))
            eligible_topic = not source.get('ai_filter') or TOPIC.search(article.get('title', '') + ' ' + article.get('article_text', '')[:2400])
            if published and beginning <= published <= end and eligible_topic:
                selected.append(article)
        readable = sum(bool(article.get('article_text')) for article in articles)
        date_checks = sum(bool(article.get('published') or article.get('visible_date')) for article in articles)
        status = 'ok' if readable and date_checks else 'failed'
        return {'source': source['name'], 'status': status, 'count': len(selected), 'pages_checked': len(articles), 'dated_pages': date_checks, 'readable_pages': readable}, selected
    except Exception as exc:
        return {'source': source['name'], 'status': 'failed', 'error': str(exc)}, []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hours', type=int, default=24)
    parser.add_argument('--as-of', help='ISO 8601 end of discovery window; defaults to now UTC')
    parser.add_argument('--limit', type=int, default=30, help='Maximum fresh feed articles to retrieve')
    parser.add_argument('--sources', type=Path, default=ROOT / 'references' / 'sources.json')
    parser.add_argument('--url', action='append', default=[], help='Direct primary URL; repeat to add more')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    end = parse_date(args.as_of) if args.as_of else datetime.now(timezone.utc)
    if end is None or args.hours <= 0 or args.limit < 0:
        parser.error('Provide a valid as-of date, positive hours, and nonnegative limit')
    beginning = end - timedelta(hours=args.hours)
    candidates, report = [], []
    if not args.url:
        sources = json.loads(args.sources.read_text(encoding='utf-8'))
        feeds = [source for source in sources if source.get('feed')]
        report.extend({'source': source['name'], 'status': 'manual discovery', 'home': source['home']} for source in sources if not source.get('feed') and not source.get('path_prefix'))
        with ThreadPoolExecutor(max_workers=8) as pool:
            for status, entries in pool.map(lambda s: feed_entries(s, beginning, end), feeds):
                report.append(status)
                candidates.extend(entries)
        failed = {status['source'] for status in report if status['status'] == 'failed'}
        listings = [source for source in sources if source.get('path_prefix') and (not source.get('feed') or source['name'] in failed)]
        with ThreadPoolExecutor(max_workers=3) as pool:
            for status, entries in pool.map(lambda s: listing_entries(s, beginning, end), listings):
                if status['source'] in failed:
                    previous = next(item for item in report if item['source'] == status['source'])
                    status['feed_error'] = previous.get('error', '')
                    report.remove(previous)
                report.append(status)
                candidates.extend(entries)
        candidates.sort(key=lambda item: item.get('published') or item.get('visible_date', ''), reverse=True)
        candidates = list({item['url']: item for item in reversed(candidates)}.values())[::-1][:args.limit]
    else:
        candidates = [{'url': url} for url in dict.fromkeys(args.url)]
    with ThreadPoolExecutor(max_workers=6) as pool:
        articles = list(pool.map(lambda item: item if item.get('extraction') else enrich(item), candidates))
    for article in articles:
        published = parse_date(article.get('published'))
        article['within_window'] = published is not None and beginning <= published <= end
    if not args.url:
        articles = [article for article in articles if article['within_window']]
    payload = {'window': {'start': beginning.isoformat(), 'end': end.isoformat()}, 'sources': report, 'articles': articles}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'sources': report, 'candidates': len(articles), 'article_text_available': sum(bool(item.get('article_text')) for item in articles), 'output': str(args.output)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
