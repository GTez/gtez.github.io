# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

Jesse Houston's personal site, live at **https://gtez.com**: a landing page, his
career **Story**, and a **Press** kit. A Jekyll static site hosted on GitHub Pages
(repo: `GTez/gtez.github.io`, public). No JavaScript build step, no framework — just
Markdown, Liquid layouts, and one hand-written stylesheet.

The current design (shipped November 2026) is built around the GTez brush mark. The
approved mockups and the review history live on a Claude Design canvas:
https://claude.ai/artifact/DfffM8Wy4KaNznzwKcY2dN. The live copy is now in
`story.md` and `press.md`, so edit those, not the canvas.

## Layout of the repo

```
_config.yml              Site config: title, URL, author, SEO defaults, GA id, plugins, exclude
_layouts/default.html    Master template: <head> meta, theme script, JSON-LD, header, footer
_layouts/post.html       Blog post wrapper (inherits default)
_includes/mark.html      The GTez mark (GT + seal), theme-aware; use this, don't hand-roll it
_includes/theme-toggle.html  Light/Dark button (header only)
_includes/analytics.html GA4 snippet, production-only
index.md                 Home: "A Bias To Action", the mark, one intro line, LinkedIn
bio.md                   /bio/ — one-page professional bio around the headshot, for partners,
                         investors, press and publishers (first person, facts from Press/Story)
story.md                 /story/ — career chapters 01–06, Science World, closing line
                         (redirect_from /about/, which used to be the career page)
press.md                 /press/ — HIDDEN (published: false, no links to it): bios, fact sheet,
                         talks, images, contact. Kept so it is easy to bring back
blog.md, _posts/         The blog: still builds (and /feed.xml) but is unlinked on purpose
assets/css/style.css     All styling, with theme tokens at the top
assets/images/           Page images (photos, brush-stroke.png, washi.png paper tile)
assets/brand/gtez-mark/  The mark: SVGs, png/, manifest.json, README.md. Its source/ and
                         process/ folders are kept in the repo but excluded from the site
robots.txt               Static, not Liquid-processed
CNAME                    gtez.com — do not delete, GitHub Pages needs it
.github/workflows/jekyll.yml  Build + deploy
```

`_site/` and `.jekyll-cache/` are build output, gitignored, and stale in the working
tree — never edit them, never commit them. `Gemfile.lock` **is** committed on purpose,
so local and CI installs resolve identically; regenerate it with `bundle install` or
`bundle update` rather than editing it.

`CLAUDE.md` and `README.md` are listed under `exclude:` in `_config.yml`. Any new
top-level `.md` file is published to the live site and added to `sitemap.xml` unless
it is excluded there — check that before adding one.

## Deployment

Push to **`main`** → GitHub Actions builds and deploys to GitHub Pages. Live in
~1 minute. `workflow_dispatch` also allows manual runs from the Actions tab.
(The branch was renamed from `master` to `main` in September 2026; older commits and
run history still reference the old name.)

The workflow (`.github/workflows/jekyll.yml`) takes its Ruby version from
`.ruby-version`, runs
`bundle exec jekyll build` with `JEKYLL_ENV=production`, and deploys `_site/` via
`actions/upload-pages-artifact` + `actions/deploy-pages`. Concurrency group `pages`,
in-progress runs are not cancelled.

Check deploys with `gh run list --limit 5`.

DNS for gtez.com is managed through Cloudflare; SSL is handled by GitHub Pages.

## Local development

Ruby version is pinned in `.ruby-version` (3.3.14) and shared with CI. Requires
`bundle install` first — without it every command fails with
`Could not find gem 'github-pages'`.

```bash
bundle install                 # once, and after any Gemfile change
bundle exec jekyll serve       # http://localhost:4000, auto-reloads
bundle exec jekyll build       # one-shot build into _site/
```

Always use `bundle exec`. The `github-pages` gem pins **Jekyll 3.10**, not Jekyll 4 —
even though `gem list` may show Jekyll 4.x installed system-wide, and a bare `jekyll`
would use that wrong version. Anything written here must work on Jekyll 3.x syntax.

Local builds set `JEKYLL_ENV=development`, so Google Analytics is correctly absent
from local output. To reproduce a production build exactly:
`JEKYLL_ENV=production bundle exec jekyll build`.

## Adding a blog post

The blog is paused: `blog.md` and the one post still build, but nothing in the nav
links to them. Jesse will decide later whether to restart it or remove it. If it
restarts, add a nav link in `_layouts/default.html`.

Create `_posts/YYYY-MM-DD-slug.md`. The date in the filename must not be in the
future — Jekyll silently skips future-dated posts and the post will simply not appear.

```markdown
---
layout: post
title: "Post Title"
date: 2025-11-05
description: One to two sentences, used for meta description and social cards.
keywords: comma, separated, terms
image: /assets/images/something.jpg
categories: [announcements, personal]
---
```

`description`, `keywords`, and `image` are optional but the site's SEO depends on
them — include all three on new posts and pages. Without `description` the layout
falls back to the post excerpt, then to `site.description`. Without `image` it falls
back to `site.default_image` (the square GTez mark PNG). Don't use
`/assets/images/jesse-houston.jpg` on new pages: it's an outdated photo.

Post URLs are `/blog/:year/:month/:day/:title/` (set twice in `_config.yml`, under
both `permalink` and `collections.posts`).

## SEO conventions — important

All meta tags are **hand-written in `_layouts/default.html`**: title, description,
keywords, canonical, Open Graph, Twitter card, plus JSON-LD `Person` on every page
and `BlogPosting` on posts. Do not add `{% seo %}` — `jekyll-seo-tag` is listed in
`_config.yml` plugins but is never invoked, and calling it now would emit a second
set of duplicate tags.

Similarly, `jekyll-feed` generates `/feed.xml`, but `{% feed_meta %}` is not in the
layout, so there is no `<link rel="alternate">` discovery tag. `jekyll-sitemap`
generates `/sitemap.xml`, which `robots.txt` points at.

If you change the JSON-LD (`worksFor`, `alumniOf`, `jobTitle`), keep it consistent
with the prose in `story.md` and the fact sheet in `press.md`. There is no Twitter
account any more: don't add Twitter links, `sameAs` or `twitter:creator`.

`robots.txt` is static (no front matter, so no Liquid). It allows everything and
points at the sitemap. It previously carried `Disallow: /assets/`, which blocked
crawlers from both the Open Graph/Twitter card images and `style.css`; that was
removed, so don't reintroduce a blanket `/assets/` block.

## Styling

Edit `assets/css/style.css` directly. **Dark is the default for everyone**; light is
the alternate. `<html data-theme="dark">` is set in the layout, a small script in
`<head>` applies a saved choice before paint, and the header toggle stores it in
localStorage (`gtez-theme`). Images that differ by theme come in pairs marked
`.only-dark` / `.only-light`.

Tokens live on `:root[data-theme="dark"]` and `:root[data-theme="light"]`:

| Token | Dark | Light |
|---|---|---|
| `--bg` | `#1f1e1d` (warm charcoal) | `#f4f0e6` + `washi.png` paper tile |
| `--ink` / `--body` / `--muted` | `#ece9e1` / `#c9c4ba` / `#9d978d` | `#121010` / `#2a2520` / `#5a524a` |
| `--rule` / `--numeral` | `#3a3734` / `#46423d` | `#d9d1bf` / `#cfc6b3` |
| `--red` | `#e8534a` (cinnabar) | `#961c12` (seal red) |

**One red per theme.** Every red element (seal, links, job titles, labels, the "06",
nav underline) uses `--red`. Jesse chose cinnabar for dark after trying several; don't
introduce another red or orange.

Fonts (Google Fonts): Shippori Mincho 600/800 for display, Inter for body, IBM Plex
Mono for labels. Breakpoints: 1000, 960 (home becomes a centred stack sized by
viewport height), 768 (chapters stack), 600 and 480px. Pages must work at 390px wide
with no horizontal scroll.

## The GTez mark — brand rules

- The mark is the brush **GT** with the red **EZ** seal on it. The seal sits on the
  GT's 3:4 canvas at **left 54%, top 62%, width 15%**. Use `_includes/mark.html`.
- The GT may appear alone (e.g. the faded watermark behind page headings). The seal
  must **never** appear apart from the GT, except as a tiny end mark (the Story's
  closing line, the Press footer).
- Dark mode uses recoloured files (`*-dark.svg`, `gtez-gt-paper.svg`), not opacity.
- To regenerate the PNGs and `manifest.json`, see `assets/brand/gtez-mark/README.md`
  (`source/make_final.py`, `source/make_manifest.py`).

## Writing on the site

Story is first person, Press bios third person. The voice is plain, specific and
Canadian in tone: facts stated rather than sold, "we" for the team's work, at most one
light joke per chapter, and each chapter ends on a one-line lesson. Avoid PR words
("pivotal", "renowned") and over-built, AI-sounding lines ("less a product and more
a place"). Oxford commas throughout. Don't invent facts or figures: ask Jesse.

Still open for a later session: a review of some Story/Press lines Claude drafted,
new headshots (Press says "available on request"), publisher game art for Press,
and what to do with the blog.

## Conventions

- Images go in `assets/images/`, referenced as `/assets/images/name.ext`.
  Paths are case-sensitive on GitHub Pages.
- Use `{{ '/path' | relative_url }}` for internal links in layouts and pages.
- Commit messages are short and imperative ("Add Google Analytics 4 tracking").
- Commit and push only when asked — a push publishes to the live site.
