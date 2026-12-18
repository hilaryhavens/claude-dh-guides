# Combined Guides Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One GitHub Pages site, `hilaryhavens.github.io/claude-dh-guides/`, with a catalog landing page for colleagues and all six guides as sub-pages; old guide sites redirect to it.

**Architecture:** Each guide's `src/` + `images/` is copied unchanged into its own top-level folder; its existing `build.py` keeps working with only `SITE_URL` changed. A root `build_all.py` runs the six builds, injects an "← All guides" link into each sub-page, and builds `index.html` (catalog) from `src/landing.html` with the guides' CSS. A stdlib test script checks every page, image and local link.

**Tech Stack:** Python 3 stdlib (build + tests), Playwright + axe-core (a11y check), gh CLI, GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-12-18-combined-guides-site-design.md`

## Global Constraints
- Repo `hilaryhavens/claude-dh-guides`, public; Pages from `main` `/`.
- Folder ↔ source: `setup-claude-code`←claude-code-setup-guide, `setup-cowork`←cowork-setup-guide, `setup-web`←claude-code-web-setup-guide, `setup-github`←claude-github-setup-guide, `plugins-skills`←plugins-skills-guide, `dh-features`←claude-dh-features-guide.
- Guide wording unchanged; only cross-links to the old sites are rewritten to the new sub-pages.
- `ai-use-log` repo untouched; linked only.
- Old repos keep their source; only `index.html` becomes a redirect stub, and only after the new site is verified live.
- Push from PowerShell with the GIT_CONFIG_COUNT extraHeader workaround (Git's sh.exe crashes the credential helper).

## Review Focus
- Image in a sub-page whose path still points at the old site → broken once old site is a stub. Test: no `hilaryhavens.github.io/<old-guide>` string in any built file except redirect stubs.
- In-page anchors (`#part-2`) on old URLs: redirect must keep the hash. Test: stub JS appends `location.hash`.
- Phone width (375px): catalog cards must not scroll sideways. Test: Playwright scrollWidth ≤ 375.
- Dark mode contrast on the new catalog cards. Test: axe in dark color scheme.
- Canvas paste versions now cite new URLs for images. Test: `canvas-paste.html` img srcs start with `https://hilaryhavens.github.io/claude-dh-guides/<slug>/images/`.

---

### Task 1: Import the six guides and build them in place

**Files:**
- Create: `<slug>/src/*`, `<slug>/images/*` (copied), `build_all.py`, `.gitignore` (`*/canvas-paste.html`, `*/preview.html`, `__pycache__/`)
- Modify: each `<slug>/src/build.py` (`SITE_URL` only), `setup-github/src/body.html` + `dh-features/src/body.html` cross-links
- Test: `tests/test_site.py`

**Interfaces:**
- Produces: `GUIDES: list[dict]` in `build_all.py` with keys `slug, old_repo, title, group, audience, covers, prereq`; `inject_back_link(html: str) -> str` (inserts `<p class="back"><a href="../">← All guides</a></p>` right after `<main id="content">`, idempotent).

- [ ] Step 1: Write `tests/test_site.py` (unittest): `test_every_guide_built` (each `<slug>/index.html` exists, has `href="../"` back link exactly once); `test_images_resolve` (every `src="images/…"` exists on disk); `test_no_old_site_urls` (no built `index.html`/`canvas-paste.html` contains `github.io/` + any old repo name except `ai-use-log`); `test_canvas_images_absolute` (Review Focus 5).
- [ ] Step 2: `python -m unittest tests/test_site.py -v` → FAIL (nothing built).
- [ ] Step 3: Copy `src/` and `images/` from each `~/claude/<old_repo>` into `<slug>/`; set `SITE_URL = "https://hilaryhavens.github.io/claude-dh-guides/<slug>/"`; rewrite old-site cross-links in body.html to `https://hilaryhavens.github.io/claude-dh-guides/<slug>/` (ai-use-log links stay). Write `build_all.py`: runs each `<slug>/src/build.py` via subprocess, then `inject_back_link` on each `<slug>/index.html` plus a `.back` CSS rule.
- [ ] Step 4: `python build_all.py && python -m unittest tests/test_site.py -v` → PASS.
- [ ] Step 5: Commit "Import six guides as sub-pages".

### Task 2: Catalog landing page

**Files:** Create `src/landing.html`; Modify `build_all.py` (`build_landing() -> None` writes `index.html`), `tests/test_site.py`.

**Interfaces:** Consumes `GUIDES`. Produces root `index.html`.

- [ ] Step 1: Add tests: `test_landing_has_all_cards` (7 `<article class="card">`: six guides + AI Use Log); `test_landing_links_resolve` (each local href's folder has index.html; AI Use Log card links `https://github.com/hilaryhavens/ai-use-log` and `https://hilaryhavens.github.io/ai-use-log/` and shows `/plugin marketplace add hilaryhavens/ai-use-log`).
- [ ] Step 2: Run → FAIL.
- [ ] Step 3: `src/landing.html` = h1 "Claude for Digital Humanities: Guides", byline "Written by Claude and Hilary Havens", 2–3 sentence intro for colleagues (built for UT DH students; free to adapt; each guide has a Canvas paste version), then three `<section>`s (h2 Set up / Extend / Use and document) of cards. Card fields from `GUIDES`: title link, who it's for, what it covers, "Read first:", Canvas link. Group: Set up = setup-github (marked "Start here: covers every tool"), setup-claude-code, setup-cowork, setup-web; Extend = plugins-skills; Use and document = dh-features, AI Use Log. Card CSS uses existing variables (`--rule`, `--panel`, `--accent`); grid `repeat(auto-fit,minmax(min(100%,320px),1fr))`.
- [ ] Step 4: Build + tests → PASS.
- [ ] Step 5: Commit "Add catalog landing page".

### Task 3: Accessibility check, publish, verify live

**Files:** Create `tests/a11y.py` (Playwright: load each page via local http.server, inject axe-core from `node_modules` or pip-free local copy; light + dark; 375px scrollWidth check), `README.md`.

- [ ] Step 1: `python tests/a11y.py` → 0 violations on 7 pages × 2 schemes; no h-scroll at 375px. Fix and re-run until clean.
- [ ] Step 2: Commit; `gh repo create hilaryhavens/claude-dh-guides --public --source . --push` (PowerShell workaround); enable Pages via `gh api -X POST repos/hilaryhavens/claude-dh-guides/pages -f "source[branch]=main" -f "source[path]=/"`.
- [ ] Step 3: Wait for Pages build; fetch landing + each sub-page + one image per guide → all 200.

### Task 4: Redirect old guide sites

**Files (each of the six old repos):** Modify `index.html` (stub), `README.md` (one line: moved to new URL); keep `src/`, `images/`.

- [ ] Step 1: Stub = `<meta http-equiv="refresh" content="0; url=NEW">`, `<link rel="canonical" href="NEW">`, script `location.replace(NEW + location.hash)`, visible "This guide has moved to <a>NEW</a>". Note in each old `src/build.py` header that the site moved (so a rebuild doesn't silently undo the stub).
- [ ] Step 2: Commit + push each repo.
- [ ] Step 3: Playwright: open each old URL with `#` anchor → lands on new sub-page with same hash.

### Task 5: Records
- [ ] Update memory: new project memory for claude-dh-guides (where sources now live; old repos are stubs; Claude Docs still masters → edit `<slug>/src/body.html` here), and point the six guide memories at it.
