#!/usr/bin/env python3
"""Dependency-free smoke checks for the isolated portfolio prototype."""
from pathlib import Path
from html.parser import HTMLParser
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.local_assets = []
        self.tags = []
        self.lang = None
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "html": self.lang = a.get("lang")
        if "id" in a: self.ids.append(a["id"])
        if tag == "a": self.links.append(a.get("href", ""))
        if tag in ("script", "img"): self.local_assets.append(a.get("src", ""))
        if tag == "link" and a.get("rel") == "stylesheet": self.local_assets.append(a.get("href", ""))

class PrototypeTests(unittest.TestCase):
    def test_pages(self):
        for name, lang in (("index.html","es"), ("en.html","en")):
            with self.subTest(page=name):
                path = ROOT / "prototype" / name
                p = Page(path)
                self.assertEqual(p.lang, lang)
                self.assertEqual(len(p.ids), len(set(p.ids)))
                self.assertTrue({"main","about","journey","journey-title","experience","projects","contact"}.issubset(p.ids))
                self.assertNotIn("form", p.tags)
                self.assertEqual(p.tags.count("details"), 5)
                self.assertIn("https://open.spotify.com/playlist/3aVhnYkSu7NLa0ukdBNI83", p.links)
                self.assertEqual(path.read_text(encoding="utf-8").count('class="game-era"'), 5)
                for link in p.links:
                    self.assertTrue(link)
                    if link.startswith("#"): self.assertIn(link[1:], p.ids)
                    elif not link.startswith("https://"): self.assertTrue((path.parent / link).is_file())
                for asset in p.local_assets:
                    self.assertTrue(asset and "://" not in asset)
                    self.assertTrue((path.parent / asset).is_file())
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,}")
    def test_styles(self):
        css = (ROOT / "prototype/style.css").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("focus-visible", css)
        for asset in re.findall(r"url\(['\"]?([^)'\"]+)", css):
            self.assertTrue((ROOT / "prototype" / asset).is_file(), asset)
    def test_no_external_scripts(self):
        js = (ROOT / "prototype/interaction.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r"\b(fetch|XMLHttpRequest|sendBeacon)\s*\(")
        self.assertIn("prefers-reduced-motion", js)

if __name__ == "__main__":
    unittest.main()
