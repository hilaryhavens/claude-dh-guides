"""Build the whole site: each guide's own build, the "All guides" back link, and the catalog landing page.

Usage:  python build_all.py
"""
import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

GUIDES = [
    dict(slug="setup-github", old_repo="claude-github-setup-guide", group="Set up",
         title="Claude and GitHub Setup", start_here=True,
         audience="Students using any Claude tool: Claude Code, Cowork, Claude Code on the web or the UT AI Hub.",
         covers="Creating a GitHub account and repository, connecting each Claude tool to GitHub, publishing a website with GitHub Pages, and asking GitHub Copilot to build things.",
         prereq="Nothing. This is the place to start; its opening table shows which Claude plan each tool needs."),
    dict(slug="setup-claude-code", old_repo="claude-code-setup-guide", group="Set up",
         title="Installing Claude Code and Connecting GitHub", start_here=False,
         audience="Students working in the terminal on macOS, Windows, Linux or a Chromebook.",
         covers="Installing Claude Code, first sign-in, sandboxing, installing Git and the GitHub CLI, connecting GitHub, and a practice exercise that publishes a website.",
         prereq="A paid Claude plan (Pro, $20 a month). The free plan does not include Claude Code."),
    dict(slug="setup-cowork", old_repo="cowork-setup-guide", group="Set up",
         title="Installing Claude Cowork and Connecting GitHub", start_here=False,
         audience="Students who prefer the Claude desktop app to the terminal.",
         covers="Installing Cowork on macOS, Windows or Linux (or using it from a Chromebook), sandboxing, connecting GitHub with GitHub Desktop or the github.com website, and publishing a one-page website.",
         prereq="A paid Claude plan (Pro, $20 a month) and a free GitHub account."),
    dict(slug="setup-web", old_repo="claude-code-web-setup-guide", group="Set up",
         title="Connecting GitHub to Claude Code on the Web", start_here=False,
         audience="Students who want to work in a browser with nothing installed.",
         covers="Opening Claude Code on the web, installing the Claude GitHub app, choosing a repository and environment, and running a first task.",
         prereq="A paid Claude plan (Pro or above), and a GitHub account and repository (Part 1 of Claude and GitHub Setup)."),
    dict(slug="plugins-skills", old_repo="plugins-skills-guide", group="Extend",
         title="Plugins and Skills: Playwright and Superpowers", start_here=False,
         audience="Students who have a Claude tool set up and want it to plan, test and check its own work.",
         covers="Installing the Playwright and Superpowers plugins in Claude Code and Cowork, the workarounds for Claude Code on the web and the UT AI Hub, and prompts to try.",
         prereq="One of the setup guides. Playwright also needs Node.js, except on the web."),
    dict(slug="dh-features", old_repo="claude-dh-features-guide", group="Use and document",
         title="Getting More from Claude Code for Your DH Project", start_here=False,
         audience="Students starting a digital humanities project with Claude Code.",
         covers="The required AI Use Log, habits for every project, working with Superpowers and Playwright, and checking every quotation, citation and fact.",
         prereq="Claude Code with Superpowers and Playwright installed (see Plugins and Skills)."),
]

AI_USE_LOG = dict(
    title="AI Use Log (Claude Code plugin)",
    audience="Instructors who want students to hand in their Claude Code conversations along with their work.",
    covers="Saves every Claude Code conversation to the project's ai-log folder and builds one AI-Use-Log.html file that students upload to Canvas. The viewer shows the conversations in a browser.",
    install="/plugin marketplace add hilaryhavens/ai-use-log",
    repo="https://github.com/hilaryhavens/ai-use-log",
    viewer="https://hilaryhavens.github.io/ai-use-log/",
)

GROUPS = [
    ("Set up", "Install a Claude tool and connect it to GitHub."),
    ("Extend", "Add plugins and skills that make Claude plan and test its work."),
    ("Use and document", "Work on a real project and keep a record of AI use."),
]

BACK_LINK = '<p class="back"><a href="../">← All guides</a></p>'
BACK_CSS = ".back{margin:0 0 1.4rem;font-size:.95rem}"


def inject_back_link(page: str) -> str:
    """Put the "All guides" link at the top of <main>; does nothing if it is already there."""
    if BACK_LINK in page:
        return page
    page = page.replace('<main id="content">', '<main id="content">\n' + BACK_LINK, 1)
    return page.replace("</style>", BACK_CSS + "\n</style>", 1)


def build_guides() -> None:
    for g in GUIDES:
        subprocess.run([sys.executable, str(ROOT / g["slug"] / "src" / "build.py")], check=True)
        page = ROOT / g["slug"] / "index.html"
        page.write_text(inject_back_link(page.read_text(encoding="utf-8")), encoding="utf-8")


CARD_CSS = """
.intro{font-size:1.05rem}
.group-lede{color:var(--muted);margin-top:0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px;margin:1rem 0 0}
.card{background:var(--panel);border:1px solid var(--rule);border-top:4px solid var(--accent);border-radius:8px;padding:14px 16px}
.card h3{margin:0 0 .5rem;font-size:1.12rem;line-height:1.3}
.card p{margin:.35rem 0;font-size:.95rem}
.card .label{font-weight:bold}
.badge{display:inline-block;font:bold .78rem/1 Georgia,serif;letter-spacing:.03em;text-transform:uppercase;color:var(--bg);background:var(--accent);padding:4px 7px;border-radius:4px;margin-bottom:.5rem}
footer{margin-top:3rem;color:var(--muted);font-size:.92rem;border-top:1px solid var(--rule);padding-top:1rem}
"""


def guide_css(src: str | None = None) -> str:
    """The guides' own stylesheet, so the landing page matches them.

    Reads the CSS = \"\"\"...\"\"\" block from setup-github/src/build.py (or from `src`, for tests).
    """
    if src is None:
        src = (ROOT / "setup-github" / "src" / "build.py").read_text(encoding="utf-8")
    match = re.search(r'CSS = """(.*?)"""', src, re.S)
    if not match:
        raise RuntimeError('Could not find the CSS = """...""" block in setup-github/src/build.py; '
                           "the landing page borrows its stylesheet from there. Restore that block "
                           "or update guide_css() in build_all.py.")
    return match.group(1).replace("\\\\", "\\")


def card(g: dict) -> str:
    e = html.escape
    badge = '<span class="badge">Start here</span>\n' if g.get("start_here") else ""
    return (f'<article class="card">\n{badge}<h3><a href="{g["slug"]}/">{e(g["title"])}</a></h3>\n'
            f'<p><span class="label">For:</span> {e(g["audience"])}</p>\n'
            f'<p><span class="label">Covers:</span> {e(g["covers"])}</p>\n'
            f'<p><span class="label">Before you start:</span> {e(g["prereq"])}</p>\n</article>')


def ai_use_log_card() -> str:
    a, e = AI_USE_LOG, html.escape
    return (f'<article class="card">\n<h3><a href="{a["repo"]}">{e(a["title"])}</a></h3>\n'
            f'<p><span class="label">For:</span> {e(a["audience"])}</p>\n'
            f'<p><span class="label">Covers:</span> {e(a["covers"])}</p>\n'
            f'<p><span class="label">Install in Claude Code:</span> <code>{e(a["install"])}</code>, then '
            f'<code>/plugin install ai-use-log@ai-use-log</code></p>\n'
            f'<p><a href="{a["viewer"]}">Open the log viewer</a></p>\n</article>')


def build_landing() -> None:
    sections = []
    for name, lede in GROUPS:
        cards = [card(g) for g in GUIDES if g["group"] == name]
        if name == "Use and document":
            cards.append(ai_use_log_card())
        sections.append(f'<section aria-labelledby="g-{name[:3].lower()}">\n'
                        f'<h2 id="g-{name[:3].lower()}">{name}</h2>\n<p class="group-lede">{lede}</p>\n'
                        f'<div class="cards">\n' + "\n".join(cards) + "\n</div>\n</section>")
    body = (ROOT / "src" / "landing.html").read_text(encoding="utf-8").replace("{{SECTIONS}}", "\n".join(sections))
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Claude for Digital Humanities: Guides</title>
<meta name="description" content="Free guides for setting up Claude tools with GitHub, adding plugins and skills, and documenting AI use in digital humanities courses.">
<style>{guide_css()}{CARD_CSS}</style>
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<main id="content">
{body}
</main>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print("built landing index.html")


if __name__ == "__main__":
    build_guides()
    build_landing()
