"""Build an isolated review candidate, never deploy it."""
from pathlib import Path
import shutil
import re
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "preview-v2"
OUT = ROOT / "candidate-site"
SLUGS = ("index", "human", "code", "projects", "contact", "music", "games",
         "comics", "cinema", "books", "zarot", "appxmen", "human-code", "accessibility", "travel")
PAGES = {slug + suffix + ".html" for slug in SLUGS for suffix in ("", "-en")}
ALIASES = {"sobremi.html":"human.html", "cv.html":"code.html", "proyectos.html":"projects.html", "contacto.html":"contact.html"}
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "img").mkdir(parents=True)
assert {p.name for p in SRC.glob("*.html")} == PAGES
for name in sorted(PAGES | {"style.css"}):
    text = (SRC / name).read_text(encoding="utf-8").replace("../img/", "img/")
    assert not re.search(r"(?i)mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,}", text), name
    if name.endswith(".html"):
        assert '<meta name="robots" content="noindex">' in text, name
        assert "<form" not in text.lower(), name
    (OUT / name).write_text(text, encoding="utf-8")
for asset in ("human-code-portrait.webp", "zarot-preview.webp", "appxmen-preview.webp", "travel-postcards.webp", "music-art.webp", "games-pixel.webp", "games-fantasy.webp", "comics-art.webp", "cinema-art.webp", "books-art.webp"):
    shutil.copyfile(ROOT / "img" / asset, OUT / "img" / asset)
for old, target in ALIASES.items():
    (OUT / old).write_text(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={target}"><title>Página trasladada</title></head><body><main><h1>Página trasladada</h1><p><a href="{target}">Ir a la nueva página</a></p></main></body></html>', encoding="utf-8")
(OUT / ".nojekyll").touch()
class LocalPaths(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ("href", "src") or not value or value.startswith(("#", "https://")):
                continue
            assert (OUT / value.split('?', 1)[0]).is_file(), value
for p in OUT.glob("*.html"):
    LocalPaths().feed(p.read_text(encoding="utf-8"))
for path in re.findall(r"url\(['\"]?([^)'\"]+)", (OUT / "style.css").read_text(encoding="utf-8")):
    assert (OUT / path).is_file(), path
expected = PAGES | set(ALIASES) | {"style.css", "img/human-code-portrait.webp", "img/zarot-preview.webp", "img/appxmen-preview.webp", "img/travel-postcards.webp", "img/music-art.webp", "img/games-pixel.webp", "img/games-fantasy.webp", "img/comics-art.webp", "img/cinema-art.webp", "img/books-art.webp", ".nojekyll"}
assert {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} == expected
print(f"Candidate packaged: {len(expected)} allowlisted files; no deployment; noindex retained.")
