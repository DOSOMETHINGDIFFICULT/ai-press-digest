"""Search godly.design public data for design-inspiration references.

Use when no inspiration MCP server is available. Prints JSON with title,
description, URL and thumbnail for each match. It only reads public site data;
it never downloads or reuses the reference images.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

BASE = "https://godly.design"
UA = "ai-press-digest/1.0 (+design inspiration lookup)"


def fetch(path):
    req = Request(BASE + path, headers={"User-Agent": UA})
    with urlopen(req, timeout=25) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_listing(markdown):
    rows = []
    for match in re.finditer(r'^- \[(.+?)\]\((/[^)]+)\)(?: - (.*))?$', markdown, re.M):
        title, href, description = match.group(1).strip(), match.group(2).strip(), (match.group(3) or "").strip()
        parts = href.strip("/").split("/")
        if len(parts) < 2:
            continue
        kind = {"website": "website", "app": "app", "templates": "template", "template": "template"}.get(parts[0])
        if not kind:
            continue
        rows.append({"kind": kind, "slug": parts[-1], "title": title, "description": description, "url": BASE + href})
    return rows


def load_items():
    items = []
    try:
        data = json.loads(fetch("/search-data.json"))
    except Exception:
        data = {}
    for key, kind in (("websites", "website"), ("templates", "template")):
        for entry in data.get(key, []):
            href = entry.get("href") or ""
            items.append({
                "kind": kind,
                "slug": entry.get("slug", ""),
                "title": entry.get("title", ""),
                "description": entry.get("subtitle", ""),
                "url": BASE + href if href.startswith("/") else href,
                "image": entry.get("image"),
                "categories": entry.get("categories", []),
            })
    for path, kind in (("/websites.md", "website"), ("/apps.md", "app")):
        try:
            rows = parse_listing(fetch(path))
        except Exception:
            rows = []
        for row in rows:
            items.append({**row, "image": None, "categories": []})
    merged = {}
    for item in items:
        key = (item["kind"], item["slug"])
        current = merged.get(key)
        if current is None:
            merged[key] = item
            continue
        if len(item.get("description", "")) > len(current.get("description", "")):
            current["description"] = item["description"]
        for field in ("image", "categories"):
            if not current.get(field) and item.get(field):
                current[field] = item[field]
    return list(merged.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keywords", default="", help="comma- or space-separated words; all must match")
    parser.add_argument("--kind", choices=("website", "app", "template", "all"), default="all")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    words = [word.lower() for word in re.split(r"[\s,]+", args.keywords) if word]
    items = load_items()
    if args.kind != "all":
        items = [item for item in items if item["kind"] == args.kind]
    if words:
        def haystack(item):
            return " ".join([
                item.get("title", ""), item.get("description", ""), item.get("slug", ""),
                " ".join(item.get("categories", [])),
            ]).lower()
        items = [item for item in items if all(word in haystack(item) for word in words)]
    items = items[:args.limit]
    payload = {"query": args.keywords, "results": items}
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
