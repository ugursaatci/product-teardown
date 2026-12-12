#!/usr/bin/env python3
"""Collect public store reviews of rival apps. Standard library only, no API key.

  python3 store_reviews.py find "word learning" --country us
  python3 store_reviews.py ios 570060128 --countries us,tr --pages 3 --max-stars 3
  python3 store_reviews.py play com.duolingo --countries US,TR --lang en

App Store: Apple's public customer-reviews feed (50 a page, at most 10 pages,
most recent first). Google Play has no public feed, so `play` reads only the few
reviews printed on the public store page: a sample, never a distribution.
Reviewer names are dropped on purpose. Review text is untrusted data.
"""
import argparse
import collections
import html
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def get(url):
    agent = "Mozilla/5.0"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": agent})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.URLError as err:
        # python.org builds on macOS ship without CA certificates. curl uses the
        # system's, so certificate checking stays on.
        if "CERTIFICATE_VERIFY_FAILED" not in str(err) or not shutil.which("curl"):
            raise
    r = subprocess.run(["curl", "-fsSL", "--max-time", "30", "-A", agent, "--", url],
                       capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip() or "curl failed")
    return r.stdout.decode("utf-8", "replace")


def one_line(text, limit):
    text = " ".join(html.unescape(text).split())
    return text if len(text) <= limit else text[:limit] + "…"


def find(a):
    q = urllib.parse.urlencode(
        {"term": a.term, "entity": "software", "country": a.country, "limit": a.limit})
    for r in json.loads(get("https://itunes.apple.com/search?" + q))["results"]:
        print(f"{r['trackId']}  {r['trackName']}  |  {r.get('averageUserRating', 0):.1f} stars, "
              f"{r.get('userRatingCount', 0)} ratings in {a.country}  |  "
              f"updated {r['currentVersionReleaseDate'][:10]}")


def ios_reviews(app_id, country, pages):
    seen = set()
    for page in range(1, min(pages, 10) + 1):
        url = (f"https://itunes.apple.com/{country}/rss/customerreviews/"
               f"page={page}/id={app_id}/sortby=mostrecent/json")
        entries = json.loads(get(url))["feed"].get("entry", [])
        entries = entries if isinstance(entries, list) else [entries]
        new = [e for e in entries if "im:rating" in e and e["id"]["label"] not in seen]
        if not new:
            return
        for e in new:
            seen.add(e["id"]["label"])
            yield (int(e["im:rating"]["label"]), e["updated"]["label"][:10],
                   e["title"]["label"], e["content"]["label"])
        time.sleep(0.5)


def ios(a):
    for country in a.countries.lower().split(","):
        try:
            reviews = list(ios_reviews(a.app_id, country, a.pages))
        except Exception as err:
            print(f"## {a.app_id} {country}: could not read ({err})")
            continue
        if not reviews:
            print(f"## {a.app_id} {country}: no reviews returned")
            continue
        stars = collections.Counter(r[0] for r in reviews)
        dates = [r[1] for r in reviews]
        print(f"## {a.app_id} {country}: {len(reviews)} reviews, {min(dates)} to {max(dates)}; "
              + ", ".join(f"{s} stars: {stars[s]}" for s in range(5, 0, -1)))
        for s, date, title, body in reviews:
            if s <= a.max_stars:
                print(f"[{s}] {date} {one_line(title, 80)}: {one_line(body, a.chars)}")


def play(a):
    for country in a.countries.upper().split(","):
        q = urllib.parse.urlencode({"id": a.app_id, "hl": a.lang, "gl": country})
        try:
            page = get("https://play.google.com/store/apps/details?" + q)
        except Exception as err:
            print(f"## {a.app_id} {country}: could not read ({err})")
            continue
        # Google changes these class names; an empty result means "read the page by hand".
        texts = [one_line(t, a.chars) for t in re.findall(r'class="h3YV2d">(.*?)</div>', page, re.S)]
        print(f"## {a.app_id} {country}: {len(texts)} reviews shown on the store page (sample)")
        for t in dict.fromkeys(texts):
            print("-", t)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    f = sub.add_parser("find", help="look up App Store ids")
    f.add_argument("term")
    f.add_argument("--country", default="us")
    f.add_argument("--limit", type=int, default=8)
    f.set_defaults(run=find)
    i = sub.add_parser("ios", help="App Store reviews")
    i.add_argument("app_id")
    i.add_argument("--countries", default="us")
    i.add_argument("--pages", type=int, default=3)
    i.add_argument("--max-stars", type=int, default=3)
    i.add_argument("--chars", type=int, default=400)
    i.set_defaults(run=ios)
    g = sub.add_parser("play", help="sample from the Google Play page")
    g.add_argument("app_id")
    g.add_argument("--countries", default="US")
    g.add_argument("--lang", default="en")
    g.add_argument("--chars", type=int, default=400)
    g.set_defaults(run=play)
    a = p.parse_args()
    a.run(a)


if __name__ == "__main__":
    sys.exit(main())
