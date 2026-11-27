#!/usr/bin/env python3
"""Site checks. Usage: python3 tools/check.py [--launch]"""
import sys, pathlib, re
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["index.html", "about.html", "offers.html", "meditations.html", "classes.html", "404.html"]
NAV = ["about.html", "offers.html", "meditations.html", "classes.html"]
BASE = "https://www.sarachristine.biz/"
LAUNCH = "--launch" in sys.argv

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""; self._in_title = False
        self.metas = {}; self.links = []; self.hrefs = []; self.srcs = []
        self.imgs_missing_alt = []; self.needs = []; self.h1 = 0; self.lang = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang = a.get("lang")
        if tag == "title": self._in_title = True
        if tag == "h1": self.h1 += 1
        if tag == "meta":
            k = a.get("name") or a.get("property")
            if k: self.metas[k] = a.get("content", "")
        if tag == "link": self.links.append(a)
        if tag == "a" and "href" in a: self.hrefs.append(a["href"])
        if tag in ("img", "script") and a.get("src"): self.srcs.append(a["src"])
        if tag == "link" and a.get("rel") in ("stylesheet", "icon") and a.get("href"): self.srcs.append(a["href"])
        if tag == "img" and "alt" not in a: self.imgs_missing_alt.append(a.get("src"))
        if "data-needs" in a: self.needs.append(a["data-needs"])
        for v in a.values():
            if v and "#NEEDS-" in v: self.needs.append(v.split("#NEEDS-")[1])
    def handle_endtag(self, tag):
        if tag == "title": self._in_title = False
    def handle_data(self, d):
        if self._in_title: self.title += d

errors, warnings = [], []
for name in PAGES:
    f = ROOT / name
    if not f.exists():
        errors.append(f"{name}: missing"); continue
    p = Page(); p.feed(f.read_text(encoding="utf-8"))
    if p.lang != "en": errors.append(f"{name}: <html lang=\"en\"> missing")
    if not p.title.strip(): errors.append(f"{name}: empty <title>")
    if p.h1 != 1: errors.append(f"{name}: expected exactly one <h1>, found {p.h1}")
    if name != "404.html":
        for k in ("description", "og:title", "og:description", "og:image"):
            if not p.metas.get(k): errors.append(f"{name}: meta {k} missing")
        canon = [l.get("href") for l in p.links if l.get("rel") == "canonical"]
        want = BASE if name == "index.html" else BASE + name
        if canon != [want]: errors.append(f"{name}: canonical should be {want}, got {canon}")
    hrefs_norm = [h.lstrip("/") for h in p.hrefs]
    for n in NAV:
        if n not in hrefs_norm: errors.append(f"{name}: nav link to {n} missing")
    for src in p.imgs_missing_alt: errors.append(f"{name}: <img {src}> has no alt")
    for ref in p.hrefs + p.srcs:
        if re.match(r"^(https?:|mailto:|#)", ref): continue
        target = ROOT / ref.split("#")[0].split("?")[0].lstrip("/")
        if not target.exists(): errors.append(f"{name}: broken local link {ref}")
    for n in p.needs: warnings.append(f"{name}: needs {n}")

for extra in ("assets/css/styles.css", "assets/js/menu.js", "favicon.svg", "robots.txt", "sitemap.xml", ".nojekyll"):
    if not (ROOT / extra).exists(): errors.append(f"{extra}: missing")

for img in (ROOT / "assets/img").glob("*"):
    if img.stat().st_size > 300_000: errors.append(f"{img.name}: {img.stat().st_size//1000} KB > 300 KB")

for w in warnings: print("WARN ", w)
for e in errors: print("ERROR", e)
if LAUNCH and warnings: print(f"LAUNCH BLOCKED: {len(warnings)} placeholder(s)")
ok = not errors and not (LAUNCH and warnings)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
