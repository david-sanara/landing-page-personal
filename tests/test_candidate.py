"""Verify the publication allowlist, including legacy redirects and relative paths."""
from pathlib import Path
from html.parser import HTMLParser
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate-site"

class CandidateTests(unittest.TestCase):
    @unittest.skipUnless(OUT.is_dir(), "build review candidate first")
    def test_candidate(self):
        names = {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()}
        self.assertEqual(len(names), 46)
        self.assertTrue({"img/human-code-portrait.webp", "img/zarot-preview.webp", "img/appxmen-preview.webp", "img/travel-postcards.webp", "img/music-art.webp", "img/games-pixel.webp", "img/games-fantasy.webp", "img/comics-art.webp", "img/cinema-art.webp", "img/books-art.webp"} <= names)
        self.assertFalse(any("prototype" in n or n.startswith(("tests/", "docs/")) for n in names))
        for p in OUT.glob("*.html"):
            data = p.read_text(encoding="utf-8")
            self.assertNotIn("../img/", data)
            self.assertNotRegex(data, r"(?i)mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,}")
            self.assertNotIn("<form", data.lower())
        for old, new in (("sobremi.html","human.html"),("cv.html","code.html"),("proyectos.html","projects.html"),("contacto.html","contact.html")):
            self.assertIn("url="+new, (OUT/old).read_text())
            self.assertTrue((OUT/new).is_file())
