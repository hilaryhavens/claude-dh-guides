"""Save every page of the live site as a tagged, bookmarked PDF for offline records.

Usage:  python tests/make_pdfs.py OUTPUT_FOLDER
Uses the installed Microsoft Edge (light colour scheme, print layout, US Letter).
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfWriter
from pypdf.generic import NameObject, TextStringObject

BASE = "https://hilaryhavens.github.io/claude-dh-guides/"
PAGES = [
    ("", "00 Claude for Digital Humanities - Guides (catalog)"),
    ("setup-github/", "01 Claude and GitHub Setup"),
    ("setup-claude-code/", "02 Installing Claude Code and Connecting GitHub"),
    ("setup-cowork/", "03 Installing Claude Cowork and Connecting GitHub"),
    ("setup-web/", "04 Connecting GitHub to Claude Code on the Web"),
    ("plugins-skills/", "05 Plugins and Skills - Playwright and Superpowers"),
    ("dh-features/", "06 Getting More from Claude Code for Your DH Project"),
]
PRINT_CSS = """
.back,.skip{display:none !important}
html,body{background:#fff !important}
body{font-size:12pt}
main{max-width:none;padding:0}
h2,h3{break-after:avoid}
figure,img,tr,pre{break-inside:avoid}
.table-wrap{overflow:visible}
"""
FOOTER = ('<div style="font:9px Georgia,serif;color:#595959;width:100%;padding:0 0.6in;display:flex;justify-content:space-between">'
          '<span class="title"></span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')


def fix_bookmarks(pdf_path: Path, headings: list[str]) -> None:
    """Edge drops the space where a heading wraps ("ClaudeCowork"); retitle bookmarks from the page's headings."""
    writer = PdfWriter(clone_from=str(pdf_path))
    items = []
    node = writer._root_object.get("/Outlines")
    stack = [node.get_object()["/First"]] if node and "/First" in node.get_object() else []
    while stack:  # depth-first, document order
        item = stack.pop().get_object()
        items.append(item)
        if "/Next" in item:
            stack.append(item["/Next"])
        if "/First" in item:
            stack.append(item["/First"])
    if len(items) != len(headings):
        raise RuntimeError(f"{pdf_path.name}: {len(items)} bookmarks but {len(headings)} headings")
    for item, text in zip(items, headings):
        item[NameObject("/Title")] = TextStringObject(text)
    with open(pdf_path, "wb") as fh:
        writer.write(fh)


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(color_scheme="light")
        for path, name in PAGES:
            page.goto(BASE + path, wait_until="networkidle")
            page.add_style_tag(content=PRINT_CSS)
            # <figure> wrappers would be tagged as a second, alt-less Figure; keep only the <img> as the Figure.
            page.evaluate("document.querySelectorAll('figure').forEach(f => f.setAttribute('role', 'group'))")
            target = out / f"{name}.pdf"
            page.pdf(path=str(target), format="Letter", print_background=True,
                     margin={"top": "0.7in", "bottom": "0.8in", "left": "0.75in", "right": "0.75in"},
                     display_header_footer=True, header_template="<span></span>", footer_template=FOOTER,
                     tagged=True, outline=True)
            headings = page.evaluate(
                "[...document.querySelectorAll('main h1, main h2, main h3, main h4, main h5, main h6')]"
                ".filter(h => h.offsetParent !== null).map(h => h.textContent.replace(/\\s+/g, ' ').trim())")
            fix_bookmarks(target, headings)
            print("saved", target.name)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])


