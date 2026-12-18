# Combined guides site — design

**Date:** 2026-12-18 · **Size:** small change (short design)

## Intent
Hilary wants one link to share with **colleagues** (faculty/staff who may adopt her materials) that gathers her seven Claude/GitHub repositories, instead of seven separate URLs.

## Goals
- One new GitHub Pages site, `hilaryhavens.github.io/claude-dh-guides/` (repo `hilaryhavens/claude-dh-guides`, public).
- Landing page = **catalog** for colleagues: a short intro (what these are, built for DH students at UT, free to adapt), then one card per guide grouped into Set up / Extend / Use & document, each with who it's for, what it covers, prerequisite, and its Canvas-paste availability.
- All six guides copied in as sub-pages (`/setup-claude-code/`, `/setup-cowork/`, `/setup-web/`, `/setup-github/`, `/plugins-skills/`, `/dh-features/`), images included, same look as the existing guides, each with a "← All guides" link back.
- AI Use Log: catalog card links to the plugin repo (install command) and its live viewer — not copied.
- Old six guide sites redirect to their new sub-page.

## Non-goals / anti-goals
- Do NOT move, rename or alter the `ai-use-log` repo (would break `/plugin marketplace add hilaryhavens/ai-use-log`).
- Do NOT dedupe/rewrite guide content; text stays as it is.
- Do NOT delete or archive the old repos (redirect only), so Canvas links keep working.

## Constraints
- Existing guides: `src/body.html` → `python src/build.py` → `index.html` (+ canvas-paste.html). Reuse that CSS and pattern.
- Accessibility at least as good as the originals (axe 0 violations where runnable; 375px no h-scroll).
- Push via PowerShell + GIT_CONFIG_COUNT extraHeader workaround.

## Approaches
1. **One new site with copies + redirects** (chosen): single address, self-contained; costs duplicated source (old repos become redirect stubs, so no drift).
2. Landing page that only links to the six existing sites: fastest, but seven addresses and seven looks — not "one resource."
3. One giant merged page: heavy overlap in GitHub steps; rewriting content is out of scope.

## Left to the builder (Claude's calls)
- New repo's `build.py` builds landing + every sub-page from `guides/<slug>/body.html`; image paths rewritten to `../images/<slug>/` or kept per-folder.
- Canvas paste versions: keep per guide (built into each sub-folder, gitignored as before); no Canvas version of the landing page (colleagues get the site).
- Redirect stubs in old repos: `index.html` with meta refresh + canonical + visible link; README notes the move. Old repos' source moved? No — stubs replace index.html only after the new site is verified live.
- Masters remain the Claude Docs; memory notes updated to point at the new repo.
