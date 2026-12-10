"""Audit the staged static portfolio, without dependencies or network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist-hosting"
ORIGIN = "https://david-sanara.web.app/"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
PAGES = sorted(OUT.glob("*.html"))

class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

def one(values, label):
    assert len(values) == 1, label
    return values[0]

canonicals = set()
titles = set()
for page in PAGES:
    doc = Document()
    doc.feed(page.read_text(encoding="utf-8"))
    tags = doc.tags
    def meta(name):
        return [a.get("content", "") for t, a in tags if t == "meta" and a.get("name") == name]
    for tag, a in tags:
        assert tag not in {"script", "form", "iframe", "object", "embed", "video", "audio"}, (page.name, tag)
        assert not any(key.startswith("on") for key in a), (page.name, "inline event handler")
        if tag == "img":
            assert "alt" in a, (page.name, "missing alt")
        urls = []
        if tag in {"img", "source"}:
            urls.append(a.get("src", ""))
            assert "srcset" not in a, (page.name, "review new srcset separately")
        if tag == "link" and a.get("rel") in {"stylesheet", "icon", "preload", "preconnect", "dns-prefetch"}:
            urls.append(a.get("href", ""))
        for url in urls:
            u = urlsplit(url)
            assert not u.scheme and not u.netloc, (page.name, "external runtime asset")
            target = OUT / unquote(u.path).lstrip("/")
            assert target.is_file() and target.resolve().is_relative_to(OUT), (page.name, url)
        if tag == "a":
            href = a.get("href", "")
            assert not href.lower().startswith(("javascript:", "data:", "http:")), (page.name, "unsafe link scheme")
    if meta("robots") != ["index,follow"]:
        assert meta("robots") == ["noindex"], (page.name, "unexpected robots policy")
        continue
    canonical = one([a.get("href") for t,a in tags if t=="link" and a.get("rel")=="canonical"], page.name)
    expected = ORIGIN + ("" if page.name=="index.html" else page.name)
    assert canonical == expected, (page.name, canonical)
    assert canonical not in canonicals, page.name
    canonicals.add(canonical)
    alternates = {a.get("hreflang"):a.get("href") for t,a in tags if t=="link" and a.get("rel")=="alternate"}
    stem = page.stem.removesuffix("-en")
    es = ORIGIN + ("" if stem=="index" else stem+".html")
    en = ORIGIN + stem+"-en.html"
    assert alternates == {"es":es,"en":en,"x-default":es}, (page.name, alternates)
    assert one([a.get("content") for t,a in tags if t=="meta" and a.get("property")=="og:url"], page.name) == canonical
    assert len(meta("description")) == 1 and len(meta("description")[0]) >= 40, page.name

urls = [n.text for n in ET.parse(OUT/"sitemap.xml").getroot().iter(NS+"loc")]
assert len(urls) == 32 and set(urls) == canonicals, "Sitemap must list exactly the canonical pages"
assert "Sitemap: "+ORIGIN+"sitemap.xml" in (OUT/"robots.txt").read_text()
assert len(PAGES) == 37, len(PAGES)
print(f"Static audit passed: {len(PAGES)} HTML documents, {len(canonicals)} canonical pages, local assets, no scripts/forms/embeds or inline handlers.")
