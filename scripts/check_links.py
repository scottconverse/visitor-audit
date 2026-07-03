#!/usr/bin/env python3
"""Visitor-audit link checker: extract every link from a page/doc, resolve it, fetch it,
report final status per link. Stdlib only.

Usage:
  python check_links.py https://example.github.io/site/          # rendered HTML page
  python check_links.py README.md --base https://github.com/u/r/blob/main/
  python check_links.py page.md --base https://u.github.io/r/    # publish root, not repo root
  python check_links.py --self-test

Output: one line per link (STATUS  URL  <- original href), then a summary count.
--json for machine-readable output.
"""
import argparse
import html.parser
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "Mozilla/5.0 (visitor-audit link checker)"}
MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(\s*(<[^>]*>|[^()\s]+(?:\([^()]*\)[^()\s]*)*)")
SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:", "#")


class HrefParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if tag == "a" and k == "href" and v:
                self.hrefs.append(v)


def extract_links(text, is_html):
    if is_html:
        p = HrefParser()
        p.feed(text)
        raw = p.hrefs
    else:
        raw = [m.strip("<>") for m in MD_LINK.findall(text)]
    seen, out = set(), []
    for h in raw:
        h = h.strip()
        if not h or h.lower().startswith(SKIP_SCHEMES):
            continue
        if h not in seen:
            seen.add(h)
            out.append(h)
    return out


def fetch(url, method="GET", timeout=20):
    """Return (final_status, final_url, body_or_None). Follows redirects."""
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers=UA, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            body = r.read().decode("utf-8", "replace") if method == "GET" else None
            return r.status, r.url, body
    except urllib.error.HTTPError as e:
        return e.code, url, None
    except Exception as e:
        return 0, url, f"{type(e).__name__}: {e}"


def check_one(href, base):
    url = urllib.parse.urljoin(base, href) if base else href
    if not url.startswith(("http://", "https://")):
        return {"href": href, "url": url, "status": 0, "note": "unresolvable (no --base?)"}
    status, final_url, err = fetch(url, method="HEAD")
    if status in (0, 403, 405, 501):  # some hosts reject HEAD; retry with GET
        status, final_url, err = fetch(url, method="GET")
    if status == 429:  # rate-limited, not dead — one polite retry
        time.sleep(3)
        status, final_url, err = fetch(url, method="GET")
    note = err if status == 0 else ("rate-limited, unconfirmed" if status == 429 else "")
    return {"href": href, "url": final_url, "status": status, "note": note}


def self_test():
    md = "See [docs](docs/manual.md), [site](https://x.io/p), ![img](a.png), [m](mailto:x@y), [anchor](#top)."
    links = extract_links(md, is_html=False)
    assert links == ["docs/manual.md", "https://x.io/p"], links
    h = '<a href="/a">A</a> <a href="https://b.c/d">B</a> <img src="no"> <a href="#f">F</a>'
    assert extract_links(h, is_html=True) == ["/a", "https://b.c/d"]
    # the /docs publish-root trap: ../FILE.md escapes the site root
    assert urllib.parse.urljoin("https://u.github.io/r/", "../SECURITY.md") == "https://u.github.io/SECURITY.md"
    print("self-test OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", nargs="?", help="URL or local file (.md/.html)")
    ap.add_argument("--base", help="base URL for resolving relative links (the PUBLISH root)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.source:
        ap.error("source required")

    if a.source.startswith(("http://", "https://")):
        status, final_url, body = fetch(a.source)
        if status != 200 or body is None:
            print(f"FATAL: source fetch failed: {status} {a.source}", file=sys.stderr)
            sys.exit(2)
        text, is_html, base = body, True, a.base or final_url
    else:
        text = open(a.source, encoding="utf-8").read()
        is_html = a.source.lower().endswith((".html", ".htm"))
        base = a.base

    links = extract_links(text, is_html)
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda h: check_one(h, base), links))

    ok = sum(1 for r in results if r["status"] == 200)
    limited = sum(1 for r in results if r["status"] == 429)
    broken = len(results) - ok - limited
    if a.json:
        print(json.dumps({"source": a.source, "links_checked": len(results), "ok": ok,
                          "broken": broken, "rate_limited": limited, "results": results}, indent=2))
    else:
        for r in sorted(results, key=lambda r: r["status"] == 200):
            mark = "OK " if r["status"] == 200 else ("?? " if r["status"] == 429 else "BAD")
            extra = f"  ({r['note']})" if r["note"] else ""
            print(f"{mark} {r['status']:>3}  {r['url']}  <- {r['href']}{extra}")
        print(f"\n{len(results)} links checked, {ok} OK, {broken} broken, {limited} rate-limited (unconfirmed)")
    sys.exit(0 if broken == 0 else 1)


if __name__ == "__main__":
    main()
