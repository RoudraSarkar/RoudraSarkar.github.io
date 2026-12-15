"""Fetch the latest Substack articles and write them to site/posts.json.

Reads the Substack address from config.json. If the feed can't be reached,
the existing posts.json is kept, so the site never loses its article list.
Standard library only, so the GitHub workflow needs no installs.
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
OUT = ROOT / "site" / "posts.json"
MAX_POSTS = 20


def write(substack_url, posts):
    OUT.write_text(json.dumps({"substackUrl": substack_url, "posts": posts}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    url = json.loads(CONFIG.read_text(encoding="utf-8")).get("substackUrl", "").strip().rstrip("/")
    if not url:
        print("No substackUrl in config.json yet; skipping.")
        if not OUT.exists():
            write("", [])
        return 0
    if not url.startswith("https://"):
        url = "https://" + url.removeprefix("http://")

    req = urllib.request.Request(url + "/feed", headers={"User-Agent": "Mozilla/5.0 (personal-site feed reader)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            xml = r.read()
        channel = ET.fromstring(xml).find("channel")
        posts = []
        for item in channel.findall("item")[:MAX_POSTS]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if not title or not link.startswith("https://"):
                continue
            date = ""
            try:
                date = parsedate_to_datetime(item.findtext("pubDate") or "").isoformat()
            except (TypeError, ValueError):
                pass
            posts.append({"title": title, "url": link, "date": date})
    except Exception as e:  # network error, blocked, bad XML...
        print(f"Could not read the Substack feed ({e}); keeping the previous list.", file=sys.stderr)
        if not OUT.exists():
            write(url, [])
        return 0

    write(url, posts)
    print(f"Wrote {len(posts)} posts from {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
