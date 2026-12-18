"""Accessibility check: axe-core on every page in light and dark, plus no sideways scroll at 375px.

Usage:  python tests/a11y.py PATH/TO/axe.min.js
(axe-core is not vendored; install it anywhere with `npm install axe-core@4`.)
Serves the repo on a local port, so run `python build_all.py` first.
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["", "setup-github/", "setup-claude-code/", "setup-cowork/", "setup-web/",
         "plugins-skills/", "dh-features/"]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep the server's request log out of the results
        pass


def main(axe_path: str) -> int:
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/"
    problems = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")  # uses installed Edge; no browser download
        for scheme in ("light", "dark"):
            for width in (1200, 375):
                page = browser.new_page(color_scheme=scheme, viewport={"width": width, "height": 800})
                for path in PAGES:
                    page.goto(base + path)
                    page.add_script_tag(path=axe_path)
                    result = page.evaluate("axe.run().then(r => r.violations.map(v => v.id + ' x' + v.nodes.length))")
                    overflow = page.evaluate("document.documentElement.scrollWidth") > width
                    broken = page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
                    status = "ok" if not (result or overflow or broken) else f"{result} overflow={overflow} broken={broken}"
                    problems += status != "ok"
                    print(f"{scheme:5} {width:4} /{path:20} {status}")
                page.close()
        browser.close()
    server.shutdown()
    print(f"{problems} page checks with problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
