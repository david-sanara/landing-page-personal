from pathlib import Path
from html.parser import HTMLParser
import re
import unittest

ROOT = Path(__file__).resolve().parents[1] / "preview-v2"
class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.headings, self.assets = [], [], [], []
        self.lang = None
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang = a.get("lang")
        if "id" in a: self.ids.append(a["id"])
        if tag == "a": self.links.append(a.get("href", ""))
        if tag == "h1": self.headings.append(tag)
        if tag == "link" and a.get("rel") == "stylesheet": self.assets.append(a.get("href", ""))
        if tag in ("img", "script"): self.assets.append(a.get("src", ""))

class MultipageTests(unittest.TestCase):
    def test_documents(self):
        for suffix, lang in (("", "es"), ("-en", "en")):
            for name in ("index", "human", "code", "projects", "contact", "music", "games", "comics", "cinema", "books", "zarot", "appxmen", "human-code", "accessibility", "travel"):
                with self.subTest(page=name+suffix):
                    path = ROOT / (name+suffix+".html")
                    p = Document(path)
                    self.assertEqual(p.lang, lang)
                    self.assertEqual(len(p.headings), 1)
                    self.assertEqual(len(set(p.ids)), len(p.ids))
                    self.assertIn("main", p.ids)
                    self.assertIn(name + ("-en" if lang == "es" else "") + ".html", p.links)
                    self.assertNotIn("<form", path.read_text(encoding="utf-8").lower())
                    for link in p.links:
                        if link.startswith("#"): self.assertIn(link[1:], p.ids)
                        elif not link.startswith("https://"): self.assertTrue((ROOT/link).is_file(), link)
                    for asset in p.assets:
                        self.assertTrue((ROOT/asset.split('?', 1)[0]).is_file(), asset)
                    self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,}")
    def test_styles(self):
        css = (ROOT/"style.css").read_text()
        self.assertIn("prefers-reduced-motion", css)
        for asset in re.findall(r"url\(['\"]?([^)'\"]+)", css):
            self.assertTrue((ROOT/asset).is_file(), asset)
        portrait = ROOT / "../img/human-code-portrait.webp"
        data = portrait.read_bytes()
        self.assertEqual(data[:4], b"RIFF")
        self.assertEqual(data[8:12], b"WEBP")
        self.assertLess(len(data), 250_000)
    def test_portrait_metadata(self):
        data = (ROOT / "../img/human-code-portrait.webp").read_bytes()
        offset = 12
        while offset + 8 <= len(data):
            kind = data[offset:offset+4]
            size = int.from_bytes(data[offset+4:offset+8], "little")
            self.assertNotIn(kind, (b"EXIF", b"XMP "))
            offset += 8 + size + size % 2
    def test_project_screenshots(self):
        for name in ("zarot-preview.webp", "appxmen-preview.webp"):
            with self.subTest(asset=name):
                data = (ROOT / "../img" / name).read_bytes()
                self.assertEqual(data[:4], b"RIFF")
                self.assertEqual(data[8:12], b"WEBP")
                self.assertLess(len(data), 300_000)
                offset = 12
                while offset + 8 <= len(data):
                    kind = data[offset:offset+4]
                    size = int.from_bytes(data[offset+4:offset+8], "little")
                    self.assertNotIn(kind, (b"EXIF", b"XMP "))
                    offset += 8 + size + size % 2
