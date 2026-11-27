# sarachristine.biz rebuild — design

Date: 2026-11-27
Status: Approved by Sara

## Goal

Replace the Wix site at https://www.sarachristine.biz with a hand-built static site hosted on GitHub Pages, on the same domain. The site is a **hub**: a home base that points visitors to everything Sara does (meditations, classes, offers, email list).

## Decisions

| Topic | Decision |
|---|---|
| Build | Plain HTML + one shared CSS file. No build step, no framework, no JavaScript beyond the Podia embed and a mobile-menu toggle. |
| Hosting | GitHub Pages from `main` branch root, repo `sarachristinebiz-lgtm/sarachristine.biz`. |
| Local folder | `~/Sites/sarachristine.biz` (deliberately outside OneDrive to avoid sync/git conflicts). |
| Maintenance | Sara asks Claude for changes; Claude edits, commits, pushes. |
| Look | "Quiet earth" (see Visual system). Completely new identity, not the Wix look. |
| Copy | Written fresh in Sara's voice, then run through the humanize-sara pass. Sara reviews before launch. |
| Email list | Podia email signup embed. |
| Wix apps | Blog, Bookings, Stores, Members, Groups, Invoices: unused, dropped. Nothing migrated. |

## Pages

| File | Purpose | Key content |
|---|---|---|
| `index.html` | Home | Hero ("Come home to a balanced soul" direction), short intro, three entry cards (Meditations, Classes, Offers), Podia signup block. |
| `about.html` | About | Sara's story, what she teaches, who it's for (spiritually aware and newcomers alike), photo. |
| `offers.html` | Offers | Balanced Soul Strategy + any other Podia offers; each card links out to its Podia page. |
| `meditations.html` | Meditations | Cards for Insight Timer tracks using existing covers from the Meditations folder; each links to the track on Insight Timer. |
| `classes.html` | Classes & events | Upcoming in-person classes: title, date, time, location, short description, sign-up link. Includes an "ongoing / join the list to hear first" fallback when no dates are listed. |
| `404.html` | Not found | Short on-brand message + link home. |

Every page shares the same header (logo wordmark + nav: About, Offers, Meditations, Classes) and footer (signup link, Instagram, Insight Timer, contact email, ©). Header/footer markup is duplicated per page (acceptable at 6 pages).

## Visual system — Quiet earth

- Colors (CSS custom properties in `:root`):
  - `--sand` #F4EEE4 (page background)
  - `--linen` #EAE0D2 (alternate section background)
  - `--clay` #D9C7B0 (image placeholders, dividers)
  - `--ink` #3B2F26 (text)
  - `--ink-soft` #6B5A4B (secondary text)
  - `--terracotta` #A0542F (buttons, links; darkened from the mockup's #B5643C so cream text on it passes WCAG AA); hover `#864526`
  - `--cream` #FFF8F0 (text on terracotta)
- Type: Cormorant Garamond (headings, 400/500 + italic) and DM Sans (body 400/500) from Google Fonts.
- Signature shapes: arch-topped image frames (`border-radius: 999px 999px 12px 12px`), pill buttons.
- Layout: mobile-first, single column under 760px, max content width 1100px, generous vertical spacing.
- Light theme only (the brand is the warm sand palette).

## File structure

```
sarachristine.biz/
  index.html  about.html  offers.html  meditations.html  classes.html  404.html
  CNAME                 # www.sarachristine.biz
  assets/css/styles.css
  assets/js/menu.js     # mobile nav toggle only
  assets/img/           # optimized photos + meditation covers (WebP/JPG, <300 KB each)
  favicon.svg
  robots.txt  sitemap.xml
  docs/superpowers/specs/...
```

## SEO and sharing

Each page has its own `<title>`, meta description, canonical URL, and Open Graph title/description/image so links look good when shared on Instagram and in messages. `sitemap.xml` lists all pages.

## Content Sara must supply or confirm

- Podia signup embed code (from Podia → Email → Signup forms).
- Podia URLs for each offer.
- Insight Timer track URLs (or her Insight Timer profile URL).
- Upcoming class dates/locations.
- Instagram handle.
- Photos of herself (or approval to use placeholders until she has them).

Where an item is missing at build time, the page uses a clearly marked placeholder and the item is listed in the launch checklist. No placeholder ships to the live domain.

## Domain cutover

1. Publish to `https://sarachristinebiz-lgtm.github.io/sarachristine.biz/` for review.
2. After Sara approves, add `CNAME` file, set custom domain in repo Pages settings.
3. In Wix domain DNS (or wherever the domain is registered): apex A records → 185.199.108.153, .109.153, .110.153, .111.153; `www` CNAME → `sarachristinebiz-lgtm.github.io`. Disconnect domain from the Wix site first if Wix requires it.
4. Wait for DNS + GitHub certificate; enable "Enforce HTTPS".
5. Verify both `sarachristine.biz` and `www.sarachristine.biz` load the new site over HTTPS.
6. Sara cancels Wix Premium only after step 5; keeps the domain registration active.

## Verification

- Every page checked in a browser at 375px and 1280px widths.
- All internal and external links followed (no 404s).
- Podia form renders and accepts input (Sara does the real test signup).
- Lighthouse accessibility and performance ≥ 90 on Home.
- Images have alt text; color contrast of text on sand and on terracotta meets WCAG AA.

## Out of scope

Blog, store, bookings, member logins, comments, analytics beyond what GitHub/Podia provide, a CMS.
