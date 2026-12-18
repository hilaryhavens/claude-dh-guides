"""Build the whole site: each guide's own build, the "All guides" back link, and the catalog landing page.

Usage:  python build_all.py
"""
import html
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

GUIDES = [
    dict(slug="setup-github", old_repo="claude-github-setup-guide", group="Set up",
         title="Claude and GitHub Setup", start_here=True,
         audience="Students using any Claude tool: Claude Code, Cowork, Claude Code on the web or the UT AI Hub.",
         covers="Creating a GitHub account and repository, connecting each Claude tool to GitHub, publishing a website with GitHub Pages, and asking GitHub Copilot to build things.",
         prereq="Nothing. This is the place to start."),
    dict(slug="setup-claude-code", old_repo="claude-code-setup-guide", group="Set up",
         title="Installing Claude Code and Connecting GitHub", start_here=False,
         audience="Students working in the terminal on macOS, Windows, Linux or a Chromebook.",
         covers="Installing Claude Code, first sign-in, sandboxing, installing Git and the GitHub CLI, connecting GitHub, and a practice exercise that publishes a website.",
         prereq="Nothing."),
    dict(slug="setup-cowork", old_repo="cowork-setup-guide", group="Set up",
         title="Installing Claude Cowork and Connecting GitHub", start_here=False,
         audience="Students who prefer the Claude desktop app to the terminal.",
         covers="Installing Cowork on macOS, Windows or Linux (or using it from a Chromebook), sandboxing, connecting GitHub with GitHub Desktop, and publishing a one-page website.",
         prereq="Nothing."),
    dict(slug="setup-web", old_repo="claude-code-web-setup-guide", group="Set up",
         title="Connecting GitHub to Claude Code on the Web", start_here=False,
         audience="Students who want to work in a browser with nothing installed.",
         covers="Opening Claude Code on the web, installing the Claude GitHub app, choosing a repository and environment, and running a first task.",
         prereq="A GitHub account and repository (Part 1 of Claude and GitHub Setup)."),
    dict(slug="plugins-skills", old_repo="plugins-skills-guide", group="Extend",
         title="Plugins and Skills: Playwright and Superpowers", start_here=False,
         audience="Students who have a Claude tool set up and want it to plan, test and check its own work.",
         covers="Installing the Playwright and Superpowers plugins in Claude Code and Cowork, the workarounds for Claude Code on the web and the UT AI Hub, and prompts to try.",
         prereq="One of the setup guides."),
    dict(slug="dh-features", old_repo="claude-dh-features-guide", group="Use and document",
         title="Getting More from Claude Code for Your DH Project", start_here=False,
         audience="Students starting a digital humanities project with Claude Code.",
         covers="The required AI Use Log, habits for every project, working with Superpowers and Playwright, and checking every quotation, citation and fact.",
         prereq="Installing Claude Code, and ideally Plugins and Skills."),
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


if __name__ == "__main__":
    build_guides()
