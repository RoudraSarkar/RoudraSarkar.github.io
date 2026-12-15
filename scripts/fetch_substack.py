"""Fetch the latest Substack articles and write them to site/posts.json.

Reads the Substack address from config.json. If the feed can't be reached,
the existing posts.json is kept, so the site never loses its article list.
Standard library only, so the GitHub workflow needs no installs.
"""
import json
import sys
import urllib.parse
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


BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def get(u, accept):
    req = urllib.request.Request(u, headers={"User-Agent": BROWSER_UA, "Accept": accept, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def iso(value):
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError):
        return value


def clean(items):
    out = []
    for title, link, date in items:
        title, link = (title or "").strip(), (link or "").strip()
        if title and link.startswith("https://"):
            out.append({"title": title, "url": link, "date": date or ""})
    return out[:MAX_POSTS]


def fetch_rss(url):
    channel = ET.fromstring(get(url + "/feed", "application/rss+xml, application/xml")).find("channel")
    return clean((i.findtext("title"), i.findtext("link"), iso(i.findtext("pubDate"))) for i in channel.findall("item"))


def fetch_api(url):
    data = json.loads(get(url + f"/api/v1/archive?sort=new&offset=0&limit={MAX_POSTS}", "application/json"))
    return clean((p.get("title"), p.get("canonical_url"), p.get("post_date")) for p in data)


def fetch_rss2json(url):
    q = urllib.parse.quote(url + "/feed", safe="")
    data = json.loads(get(f"https://api.rss2json.com/v1/api.json?rss_url={q}", "application/json"))
    if data.get("status") != "ok":
        raise ValueError(data.get("message", "bad status"))
    return clean((i.get("title"), i.get("link"), i.get("pubDate")) for i in data.get("items", []))


def main():
    url = json.loads(CONFIG.read_text(encoding="utf-8")).get("substackUrl", "").strip().rstrip("/")
    if not url:
        print("No substackUrl in config.json yet; skipping.")
        if not OUT.exists():
            write("", [])
        return 0
    if not url.startswith("https://"):
        url = "https://" + url.removeprefix("http://")

    posts = None
    for name, fetch in (("RSS feed", fetch_rss), ("Substack archive API", fetch_api), ("rss2json mirror", fetch_rss2json)):
        try:
            posts = fetch(url)
            if posts:
                print(f"Read {len(posts)} posts via {name}")
                break
            print(f"{name}: no posts returned")
        except Exception as e:  # blocked, network error, bad data...
            print(f"{name} failed: {e}", file=sys.stderr)
    if not posts:
        print("Could not read Substack by any route; keeping the previous list.", file=sys.stderr)
        if not OUT.exists():
            write(url, [])
        return 0

    write(url, posts)
    print(f"Wrote {len(posts)} posts from {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
