# sarachristine.biz Static Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Wix site at sarachristine.biz with a six-page, plain-HTML "Quiet earth" site on GitHub Pages, on the same domain.

**Architecture:** Hand-written HTML pages sharing one stylesheet and one tiny menu script. No build step. A Python check script (`tools/check.py`) is the test suite: it validates every page's structure, links, images and SEO tags, and in `--launch` mode fails on any unresolved placeholder. GitHub Pages serves `main` at the repo root.

**Tech Stack:** HTML5, CSS (custom properties, grid/flex), vanilla JS (menu toggle only), Google Fonts (Cormorant Garamond, DM Sans), Python 3 stdlib (checks), macOS `sips` (image resizing), `gh` CLI (GitHub).

**Spec:** `docs/superpowers/specs/2026-11-27-sarachristine-site-design.md`

**Repo root:** `~/Sites/sarachristine.biz` (all paths below are relative to it)

**Asset source:** `~/Library/CloudStorage/OneDrive-Personal/Meditations/Insight Timer Covers/` (9 cover PNGs + `Final picks/` photos)

---

## Placeholder convention (used in every page task)

Facts only Sara can supply are wrapped like this, so the check script can find them:

```html
<span data-needs="podia-offer-url">#</span>
```

For attributes (e.g. `href`), use the literal value `#NEEDS-<key>`, e.g. `href="#NEEDS-podia-bss-url"`. `python3 tools/check.py` reports them as warnings; `python3 tools/check.py --launch` fails if any remain. Copy that Claude drafted but Sara has not yet approved is NOT a placeholder.

---

## File map

| File | Responsibility |
|---|---|
| `tools/check.py` | Test suite: structure, links, images, SEO, placeholders |
| `assets/css/styles.css` | Entire visual system (tokens, type, layout, components) |
| `assets/js/menu.js` | Mobile nav open/close |
| `assets/img/*` | Resized photos and meditation covers |
| `index.html` `about.html` `offers.html` `meditations.html` `classes.html` `404.html` | Pages |
| `favicon.svg` `robots.txt` `sitemap.xml` `CNAME` | Site metadata (CNAME added only at cutover) |
| `.nojekyll` | Tells GitHub Pages to serve files as-is |

---

### Task 1: Check script (the test suite)

**Files:**
- Create: `tools/check.py`

- [ ] **Step 1: Write the check script**

```python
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
    for n in NAV:
        if n not in p.hrefs: errors.append(f"{name}: nav link to {n} missing")
    for src in p.imgs_missing_alt: errors.append(f"{name}: <img {src}> has no alt")
    for ref in p.hrefs + p.srcs:
        if re.match(r"^(https?:|mailto:|#)", ref): continue
        target = ROOT / ref.split("#")[0].split("?")[0]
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
```

- [ ] **Step 2: Run it to verify it fails (no pages yet)**

Run: `python3 tools/check.py`
Expected: `ERROR index.html: missing` (and the other pages) then `FAIL`, exit code 1.

- [ ] **Step 3: Commit**

```bash
git add tools/check.py
git commit -m "Add site check script"
```

---

### Task 2: Stylesheet, menu script, static metadata

**Files:**
- Create: `assets/css/styles.css`, `assets/js/menu.js`, `favicon.svg`, `robots.txt`, `sitemap.xml`, `.nojekyll`

- [ ] **Step 1: Write `assets/css/styles.css`**

```css
:root{
  --sand:#F4EEE4; --linen:#EAE0D2; --clay:#D9C7B0;
  --ink:#3B2F26; --ink-soft:#6B5A4B;
  --terracotta:#A0542F; --terracotta-hover:#864526; --cream:#FFF8F0;
  --serif:"Cormorant Garamond",Georgia,serif;
  --sans:"DM Sans",system-ui,-apple-system,sans-serif;
  --max:1100px; --gutter:clamp(16px,5vw,48px);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--sand);color:var(--ink);font:400 17px/1.7 var(--sans)}
img{max-width:100%;height:auto;display:block}
a{color:var(--terracotta);text-underline-offset:3px}
a:hover{color:var(--terracotta-hover)}
:focus-visible{outline:2px solid var(--terracotta);outline-offset:3px}
h1,h2,h3{font-family:var(--serif);font-weight:500;line-height:1.1;margin:0 0 .5em;color:var(--ink)}
h1{font-size:clamp(2.4rem,6vw,4rem)}
h2{font-size:clamp(1.9rem,4vw,2.6rem)}
h3{font-size:1.5rem}
h1 em,h2 em{font-style:italic;font-weight:400}
p{margin:0 0 1.1em}
.lede{font-size:1.15rem;color:var(--ink-soft);max-width:38ch}
.eyebrow{font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-soft);margin-bottom:.8em}
.wrap{max-width:var(--max);margin:0 auto;padding:0 var(--gutter)}
.section{padding:clamp(56px,9vw,112px) 0}
.section--linen{background:var(--linen)}
.skip{position:absolute;left:-9999px}
.skip:focus{left:16px;top:16px;background:var(--cream);padding:8px 12px;z-index:10}

/* header */
.site-header{padding:20px 0}
.site-header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px}
.wordmark{font-family:var(--serif);font-size:1.6rem;color:var(--ink);text-decoration:none}
.nav{display:flex;gap:28px;font-size:.9rem;letter-spacing:.06em}
.nav a{color:var(--ink-soft);text-decoration:none}
.nav a:hover,.nav a[aria-current="page"]{color:var(--ink);text-decoration:underline}
.menu-btn{display:none;background:none;border:1px solid var(--ink-soft);border-radius:999px;padding:6px 14px;font:inherit;font-size:.85rem;color:var(--ink);cursor:pointer}
@media (max-width:760px){
  .menu-btn{display:block}
  .nav{display:none;position:absolute;top:70px;left:0;right:0;flex-direction:column;gap:0;background:var(--sand);border-bottom:1px solid var(--clay);z-index:5}
  .nav a{padding:14px var(--gutter);font-size:1.05rem}
  .nav.is-open{display:flex}
  .site-header{position:relative}
}

/* buttons */
.btn{display:inline-block;background:var(--terracotta);color:var(--cream);padding:12px 26px;border-radius:999px;text-decoration:none;font-weight:500;font-size:.95rem;border:0;cursor:pointer}
.btn:hover{background:var(--terracotta-hover);color:var(--cream)}
.btn--ghost{background:transparent;color:var(--terracotta);border:1px solid var(--terracotta)}
.btn--ghost:hover{background:var(--terracotta);color:var(--cream)}

/* hero + split layouts */
.split{display:grid;gap:clamp(32px,6vw,72px);align-items:center}
@media (min-width:761px){.split{grid-template-columns:1.2fr 1fr}.split--flip{grid-template-columns:1fr 1.2fr}.split--flip>:first-child{order:2}}
.arch{border-radius:999px 999px 14px 14px;overflow:hidden;background:var(--clay);aspect-ratio:4/5}
.arch img{width:100%;height:100%;object-fit:cover}

/* cards */
.cards{display:grid;gap:24px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.card{background:var(--cream);border-radius:14px;padding:28px;display:flex;flex-direction:column;gap:6px}
.card p{color:var(--ink-soft);flex:1}
.card .more{font-weight:500;text-decoration:none}
.card--img{padding:0;overflow:hidden}
.card--img img{aspect-ratio:1/1;object-fit:cover;width:100%}
.card--img .card-body{padding:20px 22px 24px;display:flex;flex-direction:column;gap:4px;flex:1}
.meta{font-size:.85rem;color:var(--ink-soft);letter-spacing:.04em}

/* signup */
.signup{text-align:center;max-width:640px;margin:0 auto}
.signup .lede{margin:0 auto 1.6em}

/* footer */
.site-footer{padding:48px 0;font-size:.9rem;color:var(--ink-soft);border-top:1px solid var(--clay)}
.site-footer .wrap{display:flex;flex-wrap:wrap;gap:16px 32px;justify-content:space-between}
.site-footer a{color:var(--ink-soft)}
.site-footer ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:20px}
```

- [ ] **Step 2: Write `assets/js/menu.js`**

```js
document.addEventListener("DOMContentLoaded", function () {
  var btn = document.querySelector(".menu-btn");
  var nav = document.getElementById("site-nav");
  if (!btn || !nav) return;
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("is-open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
});
```

- [ ] **Step 3: Write `favicon.svg`, `robots.txt`, `sitemap.xml`, `.nojekyll`**

`favicon.svg`:
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#F4EEE4"/><path d="M16 52V30a16 16 0 0 1 32 0v22" fill="none" stroke="#A0542F" stroke-width="5" stroke-linecap="round"/></svg>
```

`robots.txt`:
```
User-agent: *
Allow: /
Sitemap: https://www.sarachristine.biz/sitemap.xml
```

`sitemap.xml`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://www.sarachristine.biz/</loc></url>
  <url><loc>https://www.sarachristine.biz/about.html</loc></url>
  <url><loc>https://www.sarachristine.biz/offers.html</loc></url>
  <url><loc>https://www.sarachristine.biz/meditations.html</loc></url>
  <url><loc>https://www.sarachristine.biz/classes.html</loc></url>
</urlset>
```

`.nojekyll`: empty file (`touch .nojekyll`).

- [ ] **Step 4: Run checks**

Run: `python3 tools/check.py`
Expected: still FAIL, but only `ERROR <page>.html: missing` lines; no errors for the files created here.

- [ ] **Step 5: Commit**

```bash
git add assets favicon.svg robots.txt sitemap.xml .nojekyll
git commit -m "Add Quiet earth stylesheet, menu script, site metadata"
```

---

### Task 3: Images

**Files:**
- Create: `assets/img/` (14 files)

- [ ] **Step 1: Copy and resize with `sips`**

```bash
SRC="$HOME/Library/CloudStorage/OneDrive-Personal/Meditations/Insight Timer Covers"
mkdir -p assets/img
for f in "$SRC"/0*.png; do
  b=$(basename "$f" .png)
  sips -s format jpeg -s formatOptions 78 -Z 800 "$f" --out "assets/img/cover-$b.jpg" >/dev/null
done
sips -s format jpeg -s formatOptions 78 -Z 1200 "$SRC/Final picks/Profile - close-up 1600.jpg" --out assets/img/sara-closeup.jpg >/dev/null
sips -s format jpeg -s formatOptions 78 -Z 1200 "$SRC/Final picks/Profile - ocean 1440.jpg" --out assets/img/sara-ocean.jpg >/dev/null
sips -s format jpeg -s formatOptions 78 -Z 1400 "$SRC/Final picks/Photo - studio room (IMG_9329) 1600.jpg" --out assets/img/studio-room.jpg >/dev/null
sips -s format jpeg -s formatOptions 78 -Z 1400 "$SRC/Final picks/Photo - studio mats (IMG_9327) 1600.jpg" --out assets/img/studio-mats.jpg >/dev/null
sips -s format jpeg -s formatOptions 78 -Z 1200 assets/img/sara-ocean.jpg --out assets/img/og-default.jpg >/dev/null
ls -la assets/img
```

Expected: 9 `cover-*.jpg` + `sara-closeup.jpg`, `sara-ocean.jpg`, `studio-room.jpg`, `studio-mats.jpg`, `og-default.jpg`, each under 300 KB. If any is over, re-run that file with `formatOptions 65`.

- [ ] **Step 2: Look at each photo** (Read tool on the JPGs) to confirm orientation and that the subject suits an arch crop. Note which photo is portrait vs landscape for the page tasks.

- [ ] **Step 3: Commit**

```bash
git add assets/img
git commit -m "Add resized photos and meditation covers"
```

---

### Shared header and footer (copy verbatim into every page)

Header — set `aria-current="page"` on the link matching the current page (none on index/404):

```html
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="wordmark" href="index.html">Sara Christine</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="nav" id="site-nav" aria-label="Main">
      <a href="about.html">About</a>
      <a href="offers.html">Offers</a>
      <a href="meditations.html">Meditations</a>
      <a href="classes.html">Classes</a>
    </nav>
  </div>
</header>
```

Footer:

```html
<footer class="site-footer">
  <div class="wrap">
    <p>© 2026 Sara Christine · <a href="mailto:sarachristine.biz@gmail.com">sarachristine.biz@gmail.com</a></p>
    <ul>
      <li><a href="index.html#signup">Join the list</a></li>
      <li><a href="#NEEDS-instagram-url">Instagram</a></li>
      <li><a href="#NEEDS-insight-timer-profile-url">Insight Timer</a></li>
    </ul>
  </div>
</footer>
<script src="assets/js/menu.js" defer></script>
```

Shared `<head>` (fill TITLE, DESCRIPTION, PATH per page; PATH is empty for index):

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TITLE</title>
<meta name="description" content="DESCRIPTION">
<link rel="canonical" href="https://www.sarachristine.biz/PATH">
<meta property="og:title" content="TITLE">
<meta property="og:description" content="DESCRIPTION">
<meta property="og:image" content="https://www.sarachristine.biz/assets/img/og-default.jpg">
<meta property="og:url" content="https://www.sarachristine.biz/PATH">
<meta property="og:type" content="website">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=DM+Sans:wght@400;500&display=swap">
<link rel="stylesheet" href="assets/css/styles.css">
</head>
```

---

### Task 4: Home page

**Files:**
- Create: `index.html`

- [ ] **Step 1: Write `index.html`** — shared head (TITLE `Sara Christine · Breathwork, meditation and the Balanced Soul Strategy`, DESCRIPTION `Guided breathwork, in-person classes, and the Balanced Soul Strategy. Simple practices for a steadier, kinder life with Sara Christine.`, PATH empty), `<body>`, shared header, then:

```html
<main id="main">
  <section class="section">
    <div class="wrap split">
      <div>
        <p class="eyebrow">Breathwork · Meditation · Balanced Soul Strategy</p>
        <h1>Come home to a <em>balanced</em> soul.</h1>
        <p class="lede">Short practices for the life you're actually living. The 3am wake-ups, the Sunday dread, the days you've said yes to everyone but yourself.</p>
        <p><a class="btn" href="meditations.html">Try a free meditation</a></p>
      </div>
      <div class="arch"><img src="assets/img/sara-closeup.jpg" alt="Sara Christine smiling" width="800" height="1000"></div>
    </div>
  </section>

  <section class="section section--linen">
    <div class="wrap">
      <p class="eyebrow">Where to begin</p>
      <h2>Three ways in</h2>
      <div class="cards">
        <article class="card">
          <h3>Meditations</h3>
          <p>Free breathwork on Insight Timer, from a one-minute breath to a full wind-down for sleep.</p>
          <a class="more" href="meditations.html">Listen now →</a>
        </article>
        <article class="card">
          <h3>Classes</h3>
          <p>Breathe in a room with other people. In-person classes, small and unhurried.</p>
          <a class="more" href="classes.html">See upcoming classes →</a>
        </article>
        <article class="card">
          <h3>Balanced Soul Strategy</h3>
          <p>The deeper work. A guided path for finding your center and staying there.</p>
          <a class="more" href="offers.html">Explore offers →</a>
        </article>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap split split--flip">
      <div>
        <p class="eyebrow">Hi, I'm Sara</p>
        <h2>You don't have to fix yourself. You have to <em>come back</em> to yourself.</h2>
        <p>I teach breathwork and meditation for people who are tired of trying harder. Some of you have been on this path for years. Some of you just want to sleep through the night. You're both welcome here.</p>
        <p><a class="btn btn--ghost" href="about.html">Read my story</a></p>
      </div>
      <div class="arch"><img src="assets/img/studio-room.jpg" alt="Sara's quiet studio set up for a class" width="800" height="1000" loading="lazy"></div>
    </div>
  </section>

  <section class="section section--linen" id="signup">
    <div class="wrap signup">
      <h2>Letters to a <em>balanced</em> soul</h2>
      <p class="lede">A note from me, a practice to try, and first word on new classes. No noise.</p>
      <div data-needs="podia-signup-embed"><a class="btn" href="#NEEDS-podia-signup-url">Join the list</a></div>
    </div>
  </section>
</main>
```

then the shared footer, `</body></html>`.

- [ ] **Step 2: Run checks**

Run: `python3 tools/check.py`
Expected: the only `ERROR index.html` lines are `broken local link` for `about.html`, `offers.html`, `meditations.html`, `classes.html` (those pages arrive in Tasks 5–8). WARN lines for `podia-signup-embed`, `podia-signup-url`, `instagram-url`, `insight-timer-profile-url`.

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "Add home page"
```

---

### Task 5: About page

**Files:**
- Create: `about.html`

- [ ] **Step 1: Write `about.html`** — shared head (TITLE `About · Sara Christine`, DESCRIPTION `Sara Christine teaches breathwork and meditation for people who are tired of trying harder. Her story, and what she believes about coming back to yourself.`, PATH `about.html`), shared header with `aria-current="page"` on About, then:

```html
<main id="main">
  <section class="section">
    <div class="wrap split">
      <div>
        <p class="eyebrow">About</p>
        <h1>I'm Sara. I help people <em>breathe</em> their way back.</h1>
        <p class="lede">Breathwork, meditation, and a practical way of living I call the Balanced Soul Strategy.</p>
      </div>
      <div class="arch"><img src="assets/img/sara-ocean.jpg" alt="Sara Christine by the ocean" width="800" height="1000"></div>
    </div>
  </section>

  <section class="section section--linen">
    <div class="wrap" style="max-width:720px">
      <h2>How I got here</h2>
      <p data-needs="about-story">Sara's story goes here: two or three short paragraphs drafted with Sara from her own words (a voice note or bullet points), then run through the humanize-sara pass.</p>
      <h2>What I believe</h2>
      <p>Calm isn't a personality type. It's a skill, and your breath is the fastest way in. You don't need an hour, a retreat, or the right words. You need a few minutes and a little kindness toward yourself.</p>
      <p>That's what everything here is built on, whether you've meditated for twenty years or you're rolling your eyes at the word "breathwork" right now.</p>
      <p><a class="btn" href="meditations.html">Start with a free meditation</a></p>
    </div>
  </section>
</main>
```

then shared footer.

- [ ] **Step 2: Run checks** — `python3 tools/check.py`. Expected: no `ERROR about.html` lines other than broken links to pages not yet built; WARN `about-story`.

- [ ] **Step 3: Commit** — `git add about.html && git commit -m "Add about page"`

---

### Task 6: Offers page

**Files:**
- Create: `offers.html`

- [ ] **Step 1: Write `offers.html`** — shared head (TITLE `Offers · Sara Christine`, DESCRIPTION `The Balanced Soul Strategy and other ways to work with Sara Christine, from self-paced courses to deeper guided programs.`, PATH `offers.html`), header with `aria-current` on Offers, then:

```html
<main id="main">
  <section class="section">
    <div class="wrap">
      <p class="eyebrow">Offers</p>
      <h1>Go <em>deeper</em>.</h1>
      <p class="lede">When the free meditations have done their job and you're ready for more, this is where to go next.</p>
    </div>
  </section>

  <section class="section section--linen">
    <div class="wrap split">
      <div>
        <p class="eyebrow">Signature program</p>
        <h2>The Balanced Soul Strategy</h2>
        <p data-needs="bss-description">Two or three sentences on what the Balanced Soul Strategy is, who it's for, and what changes for them, drafted from Sara's Podia sales page.</p>
        <p><a class="btn" href="#NEEDS-podia-bss-url">Learn more on Podia</a></p>
      </div>
      <div class="arch"><img src="assets/img/studio-mats.jpg" alt="Mats laid out in Sara's studio" width="800" height="1000" loading="lazy"></div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <h2>Also available</h2>
      <div class="cards" data-needs="other-offers">
        <article class="card">
          <h3>Other offer name</h3>
          <p>One-line description from Podia.</p>
          <a class="more" href="#NEEDS-podia-offer-url">Details →</a>
        </article>
      </div>
      <p style="margin-top:2em">Not sure what's right for you? <a href="mailto:sarachristine.biz@gmail.com">Email me</a> and I'll point you in the right direction.</p>
    </div>
  </section>
</main>
```

Note for the implementer: if Sara has only one offer, delete the whole "Also available" `<section>`.

then shared footer.

- [ ] **Step 2: Run checks** — expected: no new ERRORs for offers.html beyond not-yet-built pages; WARNs for `bss-description`, `podia-bss-url`, `other-offers`, `podia-offer-url`.

- [ ] **Step 3: Commit** — `git add offers.html && git commit -m "Add offers page"`

---

### Task 7: Meditations page

**Files:**
- Create: `meditations.html`

Track list (titles from `Insight Timer Tracks/`, covers from Task 3):

| Cover file | Title | Subtitle |
|---|---|---|
| cover-01_quick_calm_now.jpg | Quick Calm Now | A 3-minute breathwork reset for overwhelm |
| cover-01b_one_calm_breath.jpg | One Calm Breath | A 1-minute practice |
| cover-02_cant_switch_off.jpg | Can't Switch Off | Breathwork for racing thoughts at night |
| cover-03_running_on_empty.jpg | Refilling Your Cup | Breathwork for running on empty |
| cover-04_back_to_sleep.jpg | Back to Sleep | Breathwork for 3am waking |
| cover-05_softening_the_self_blame.jpg | Coming Home to Kindness | Breathwork for self-compassion |
| cover-06_sunday_scaries.jpg | Sunday Night Calm | Breathwork for the Sunday scaries |
| cover-07_cant_stop_saying_yes.jpg | Your Honest Yes | Breathwork for people-pleasing |
| cover-08_a_calmer_wake_up.jpg | A Calmer Wake-Up | Gentle morning breathwork |

- [ ] **Step 1: Check `00 - Upload Order and Schedule.txt`** in `Insight Timer Tracks/` to see which tracks are already live. Tracks not yet published get the card but with `href="#NEEDS-it-url-<n>"`.

- [ ] **Step 2: Write `meditations.html`** — shared head (TITLE `Free meditations · Sara Christine`, DESCRIPTION `Free guided breathwork on Insight Timer for overwhelm, sleep, Sunday dread, people-pleasing and more. One minute to fifteen.`, PATH `meditations.html`), header with `aria-current` on Meditations, then:

```html
<main id="main">
  <section class="section">
    <div class="wrap">
      <p class="eyebrow">Meditations</p>
      <h1>Free breathwork for <em>real</em> moments.</h1>
      <p class="lede">Each one is made for a specific moment. Pick the one that sounds like today. They're all free on Insight Timer.</p>
    </div>
  </section>
  <section class="section section--linen">
    <div class="wrap">
      <div class="cards">
        <!-- one card per row of the track table, in table order -->
        <article class="card card--img">
          <img src="assets/img/cover-01_quick_calm_now.jpg" alt="" width="800" height="800" loading="lazy">
          <div class="card-body">
            <h3>Quick Calm Now</h3>
            <p>A 3-minute breathwork reset for overwhelm</p>
            <a class="more" href="#NEEDS-it-url-1">Listen on Insight Timer →</a>
          </div>
        </article>
        <!-- repeat the article above for each remaining row: 1b, 2, 3, 4, 5, 6, 7, 8,
             swapping src, h3, p, and the NEEDS key (it-url-1b, it-url-2, ...) -->
      </div>
      <p style="margin-top:2.5em;text-align:center"><a class="btn btn--ghost" href="#NEEDS-insight-timer-profile-url">See all on Insight Timer</a></p>
    </div>
  </section>
</main>
```

Cover images use `alt=""` because the title is right below them (decorative). Write all 9 `<article>` blocks out in full in the file. The repeat comment above is plan shorthand only; the HTML file must not contain it.

then shared footer.

- [ ] **Step 3: Run checks** — no new ERRORs; WARNs for each `it-url-*` key.

- [ ] **Step 4: Commit** — `git add meditations.html && git commit -m "Add meditations page"`

---

### Task 8: Classes page

**Files:**
- Create: `classes.html`

- [ ] **Step 1: Write `classes.html`** — shared head (TITLE `Classes and events · Sara Christine`, DESCRIPTION `Small, in-person breathwork and meditation classes with Sara Christine. See upcoming dates and save your spot.`, PATH `classes.html`), header with `aria-current` on Classes, then:

```html
<main id="main">
  <section class="section">
    <div class="wrap split">
      <div>
        <p class="eyebrow">Classes and events</p>
        <h1>Breathe in a room <em>together</em>.</h1>
        <p class="lede">Small, unhurried, in-person classes. No experience needed. Wear something comfortable. Mats are provided.</p>
      </div>
      <div class="arch"><img src="assets/img/studio-room.jpg" alt="Sara's studio ready for an evening class" width="800" height="1000"></div>
    </div>
  </section>

  <section class="section section--linen">
    <div class="wrap">
      <h2>Upcoming</h2>
      <div class="cards" data-needs="class-dates">
        <article class="card">
          <p class="meta">Day, Month Date · Time</p>
          <h3>Class name</h3>
          <p>Location. One or two lines on what this class is.</p>
          <a class="more" href="#NEEDS-class-signup-url">Save your spot →</a>
        </article>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap signup">
      <h2>Don't see a date that works?</h2>
      <p class="lede">New classes go to the list first, and they often fill before I post them anywhere else.</p>
      <p><a class="btn" href="index.html#signup">Join the list</a></p>
    </div>
  </section>
</main>
```

Note for the implementer: if Sara has no dates to list yet, replace the `Upcoming` cards with `<p>New dates are coming soon. Join the list to hear first.</p>` and remove the `data-needs`.

then shared footer.

- [ ] **Step 2: Run checks** — `python3 tools/check.py`. Expected: index/about/offers/meditations/classes have no ERRORs now (all nav targets exist). Only `404.html: missing` remains.

- [ ] **Step 3: Commit** — `git add classes.html && git commit -m "Add classes page"`

---

### Task 9: 404 page

**Files:**
- Create: `404.html`

- [ ] **Step 1: Write `404.html`.** GitHub serves it for any missing path, including nested ones, so every local URL in this file must be absolute (`/assets/...`, `/about.html`). Use the shared head with these changes: TITLE `Page not found · Sara Christine`, no canonical/og tags, and `href`/`src` values prefixed with `/` (`/favicon.svg`, `/assets/css/styles.css`, `/assets/js/menu.js`). Shared header and footer with every local link prefixed with `/`. Body:

```html
<main id="main">
  <section class="section">
    <div class="wrap signup">
      <h1>This page has <em>drifted</em> off.</h1>
      <p class="lede">Take a breath. Then head back home, or find a meditation.</p>
      <p><a class="btn" href="/index.html">Go home</a> <a class="btn btn--ghost" href="/meditations.html">Meditations</a></p>
    </div>
  </section>
</main>
```

- [ ] **Step 2: Make the checker accept root-absolute links.** In `tools/check.py`, change the local-link line:

```python
        target = ROOT / ref.split("#")[0].split("?")[0].lstrip("/")
```

And the nav check, so `/about.html` counts as `about.html`:

```python
    hrefs_norm = [h.lstrip("/") for h in p.hrefs]
    for n in NAV:
        if n not in hrefs_norm: errors.append(f"{name}: nav link to {n} missing")
```

- [ ] **Step 3: Run checks** — `python3 tools/check.py`. Expected: zero ERROR lines, only WARNs for placeholders, final line `PASS`.

- [ ] **Step 4: Commit** — `git add 404.html tools/check.py && git commit -m "Add 404 page"`

---

### Task 10: Fill placeholders with Sara

- [ ] **Step 1:** Run `python3 tools/check.py` and turn the WARN list into one message to Sara, grouped as: Podia (signup embed code, BSS URL, other offers), Insight Timer (profile URL, track URLs), classes (dates, places, signup links), Instagram handle, about story (ask for a voice note or bullets).
- [ ] **Step 2:** For each answer, replace the placeholder element/attribute with the real value and remove its `data-needs`. Podia embed: paste Sara's embed code inside the `#signup` div in place of the fallback button.
- [ ] **Step 3:** Draft the About story and BSS description from Sara's material, then run the `humanize-sara` skill on all page copy (every `<h1>`, `<h2>`, `.lede`, and paragraph).
- [ ] **Step 4:** `python3 tools/check.py --launch`. Expected: `PASS` with no WARN lines.
- [ ] **Step 5:** Commit: `git commit -am "Fill real content and links"`

---

### Task 11: Browser verification

- [ ] **Step 1:** Serve locally: `python3 -m http.server 8080` (run in the background from the repo root) and open `http://localhost:8080` in the built-in browser.
- [ ] **Step 2:** For each of the 6 pages, at 375×812 (mobile preset) and desktop: screenshot, confirm no horizontal scroll, the arch images crop well, and the menu button opens and closes the nav on mobile.
- [ ] **Step 3:** Visit `http://localhost:8080/nope` — Python's server won't serve 404.html, so instead open `/404.html` directly and confirm styling loads.
- [ ] **Step 4:** Click every external link once (Podia, Insight Timer, Instagram) and confirm each lands on the right page.
- [ ] **Step 5:** Run Lighthouse on Home: `npx --yes lighthouse@12.2.1 http://localhost:8080 --only-categories=accessibility,performance --quiet --chrome-flags="--headless" --output=json --output-path=./lh.json` then `python3 -c "import json;d=json.load(open('lh.json'));print({k:round(v['score']*100) for k,v in d['categories'].items()})"`. Expected: both ≥ 90. Delete `lh.json` afterwards (don't commit it).
- [ ] **Step 6:** Fix anything found, re-run `python3 tools/check.py --launch`, commit.

---

### Task 12: Publish to GitHub Pages (confirm with Sara before Step 1 — it makes the repo public)

- [ ] **Step 1: Create the repo and push**

```bash
gh repo create sarachristinebiz-lgtm/sarachristine.biz --public --source=. --remote=origin --push
```

- [ ] **Step 2: Enable Pages from `main` root**

```bash
gh api -X POST repos/sarachristinebiz-lgtm/sarachristine.biz/pages -f "source[branch]=main" -f "source[path]=/"
```

- [ ] **Step 3: Wait for the first build, then verify**

```bash
gh api repos/sarachristinebiz-lgtm/sarachristine.biz/pages/builds/latest --jq .status
```
Expected: `built`. Then open `https://sarachristinebiz-lgtm.github.io/sarachristine.biz/` in the browser. Page links work because they're relative. The CSS/JS on 404.html use root paths, so the 404 page will look unstyled at this subpath. That's expected and fixes itself on the custom domain.

- [ ] **Step 4:** Send Sara the link for final review. Apply any changes, commit, push.

---

### Task 13: Domain cutover (after Sara approves the live preview)

- [ ] **Step 1: Add CNAME and set custom domain**

```bash
echo "www.sarachristine.biz" > CNAME
git add CNAME && git commit -m "Point Pages at www.sarachristine.biz" && git push
gh api -X PUT repos/sarachristinebiz-lgtm/sarachristine.biz/pages -f cname=www.sarachristine.biz
```

- [ ] **Step 2: DNS in Wix (Sara does the clicks; Claude walks her through or drives Chrome with her approval).** In Wix → Domains → sarachristine.biz: disconnect it from the Wix site if required, then under DNS records set:
  - `A` @ → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (remove Wix's existing A records)
  - `CNAME` www → `sarachristinebiz-lgtm.github.io`
  - Leave MX and TXT records (email, verification) untouched.

- [ ] **Step 3: Verify DNS**

```bash
dig +short sarachristine.biz A
dig +short www.sarachristine.biz CNAME
```
Expected: the four GitHub IPs; `sarachristinebiz-lgtm.github.io.` (can take up to a few hours).

- [ ] **Step 4: Enforce HTTPS** once GitHub has issued the certificate:

```bash
gh api -X PUT repos/sarachristinebiz-lgtm/sarachristine.biz/pages -F https_enforced=true
```
If it errors with "certificate not yet issued", wait and retry later.

- [ ] **Step 5: Final verification** — open `https://sarachristine.biz`, `https://www.sarachristine.biz`, and `https://www.sarachristine.biz/does-not-exist` (styled 404) in the browser. Confirm the Podia signup form appears; Sara does one real test signup.

- [ ] **Step 6: Hand-off to Sara** — tell her it's safe to cancel the Wix Premium plan, and to keep the domain registration active (renewal on).
