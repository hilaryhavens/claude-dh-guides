"""Checks on the built site. Run: python build_all.py && python -m unittest tests/test_site.py -v"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW = "https://hilaryhavens.github.io/claude-dh-guides/"
SLUGS = ["setup-github", "setup-claude-code", "setup-cowork", "setup-web",
         "plugins-skills", "dh-features"]
OLD_REPOS = ["claude-code-setup-guide", "cowork-setup-guide", "claude-code-web-setup-guide",
             "claude-github-setup-guide", "plugins-skills-guide", "claude-dh-features-guide"]


def read(p):
    return p.read_text(encoding="utf-8")


class GuidePages(unittest.TestCase):
    def test_every_guide_built(self):
        for slug in SLUGS:
            page = ROOT / slug / "index.html"
            self.assertTrue(page.exists(), slug)
            self.assertEqual(read(page).count('<p class="back"><a href="../">'), 1, slug)

    def test_images_resolve(self):
        for slug in SLUGS:
            for src in re.findall(r'src="(images/[^"]+)"', read(ROOT / slug / "index.html")):
                self.assertTrue((ROOT / slug / src).exists(), f"{slug}/{src}")

    def test_no_old_site_urls(self):
        built = [ROOT / "index.html"] + [ROOT / s / n for s in SLUGS
                                          for n in ("index.html", "canvas-paste.html")]
        for f in built:
            text = read(f)
            for old in OLD_REPOS:
                self.assertNotIn(f"github.io/{old}", text, f"{f} -> {old}")
                self.assertNotIn(f"hilaryhavens/{old}", text, f"{f} -> {old}")

    def test_canvas_images_absolute(self):
        for slug in SLUGS:
            for src in re.findall(r'<img[^>]*src="([^"]+)"', read(ROOT / slug / "canvas-paste.html")):
                self.assertTrue(src.startswith(f"{NEW}{slug}/images/"), f"{slug}: {src}")


class Landing(unittest.TestCase):
    def setUp(self):
        self.html = read(ROOT / "index.html")

    def test_landing_has_all_cards(self):
        self.assertEqual(self.html.count('<article class="card">'), 7)

    def test_landing_links_resolve(self):
        for href in re.findall(r'href="([^"#:]+)"', self.html):
            target = ROOT / href
            if href.endswith("/"):
                target = target / "index.html"
            self.assertTrue(target.exists(), href)
        for slug in SLUGS:
            self.assertIn(f'href="{slug}/"', self.html)
        self.assertIn("https://github.com/hilaryhavens/ai-use-log", self.html)
        self.assertIn("https://hilaryhavens.github.io/ai-use-log/", self.html)
        self.assertIn("/plugin marketplace add hilaryhavens/ai-use-log", self.html)

    def card_for(self, slug):
        return re.search(rf'<article class="card">(?:(?!</article>).)*href="{slug}/"(?:(?!</article>).)*</article>',
                         self.html, re.S).group(0)

    def test_cards_state_paid_plan(self):
        for slug in ["setup-claude-code", "setup-cowork", "setup-web"]:
            self.assertIn("paid Claude plan", self.card_for(slug), slug)

    def test_cards_match_guides(self):
        self.assertIn("the github.com website", self.card_for("setup-cowork"))
        self.assertIn("Superpowers and Playwright installed", self.card_for("dh-features"))
        self.assertIn("Node.js", self.card_for("plugins-skills"))


if __name__ == "__main__":
    unittest.main()
