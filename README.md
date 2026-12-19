# Claude for Digital Humanities: Guides

Student guides for using Claude tools with GitHub in digital humanities courses at the University of Tennessee, Knoxville, gathered on one site for colleagues:

**https://hilaryhavens.github.io/claude-dh-guides/**

| Folder | Guide |
|---|---|
| `setup-github/` | Claude and GitHub Setup (start here) |
| `setup-claude-code/` | Installing Claude Code and Connecting GitHub |
| `setup-cowork/` | Installing Claude Cowork and Connecting GitHub |
| `setup-web/` | Connecting GitHub to Claude Code on the Web |
| `plugins-skills/` | Plugins and Skills: Playwright and Superpowers |
| `dh-features/` | Getting More from Claude Code for Your DH Project |

The AI Use Log plugin lives in its own repository, [hilaryhavens/ai-use-log](https://github.com/hilaryhavens/ai-use-log), so that its install command keeps working.

## Editing

Each guide's text is in `<folder>/src/body.html`. After editing, rebuild everything and run the checks:

```
python build_all.py
python -m unittest tests/test_site.py
python tests/a11y.py path/to/axe-core/axe.min.js   # optional; needs Playwright and Microsoft Edge
```

To save offline copies, `python tests/make_pdfs.py OUTPUT_FOLDER` prints every page of the live site to a tagged, bookmarked PDF (needs Playwright, pypdf and Microsoft Edge).

`build_all.py` also writes a Canvas paste version of each guide (`<folder>/canvas-paste.html`, not committed).

These guides replace six earlier sites (claude-code-setup-guide, cowork-setup-guide, claude-code-web-setup-guide, claude-github-setup-guide, plugins-skills-guide, claude-dh-features-guide), which now redirect here.
