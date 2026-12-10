"""Stage only explicitly approved, Git-tracked public files for Firebase Hosting."""
from pathlib import Path
import subprocess
import tempfile
import shutil
import argparse
import re
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser()
parser.add_argument('--production', action='store_true', help='Stage canonical URLs for the live Firebase site')
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist-hosting"
FILES = [
    "accessibility.html",
    "accessibility-en.html",
    "appxmen.html",
    "appxmen-en.html",
    "books.html",
    "books-en.html",
    "cinema.html",
    "cinema-en.html",
    "code.html",
    "code-en.html",
    "comics.html",
    "comics-en.html",
    "contact.html",
    "contact-en.html",
    "games.html",
    "games-en.html",
    "human-code.html",
    "human-code-en.html",
    "human.html",
    "human-en.html",
    "index.html",
    "index-en.html",
    "music.html",
    "music-en.html",
    "projects.html",
    "projects-en.html",
    "technologies.html",
    "technologies-en.html",
    "travel.html",
    "travel-en.html",
    "zarot.html",
    "zarot-en.html",
    "contacto.html",
    "cv.html",
    "proyectos.html",
    "sobremi.html",
    "404.html",
    "style.css",
    "favicon.svg",
    "sitemap.xml",
    "robots.txt",
    "img/appxmen-preview.webp",
    "img/aws-academy-cloud-foundations.webp",
    "img/books-art.webp",
    "img/cinema-art.webp",
    "img/comics-art.webp",
    "img/games-fantasy.webp",
    "img/games-pixel.webp",
    "img/human-code-portrait.webp",
    "img/music-art.webp",
    "img/travel-postcards.webp",
    "img/zarot-preview.webp"
]
tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0"))
with tempfile.TemporaryDirectory(prefix="human-code-hosting-", dir=ROOT) as temp:
    staging = Path(temp) / "public"
    staging.mkdir()
    for name in FILES:
        path = ROOT / name
        if name not in tracked or not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise SystemExit(f"Invalid or untracked public file: {name}")
        dest = staging / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    if args.production:
        old = "https://david-sanara.github.io/landing-page-personal/"
        new = "https://david-sanara.web.app/"
        for name in FILES:
            if name.endswith((".html", ".xml", ".txt")):
                dest = staging / name
                dest.write_text(dest.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
        ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
        ET.register_namespace("", ns)
        urlset = ET.Element(f"{{{ns}}}urlset")
        for name in FILES:
            if not name.endswith(".html"):
                continue
            doc = (staging / name).read_text(encoding="utf-8")
            if '<meta name="robots" content="index,follow">' not in doc:
                continue
            canonical = re.search(r'<link rel="canonical" href="([^"]+)"', doc)
            if not canonical or not canonical.group(1).startswith(new):
                raise SystemExit(f"Invalid live canonical URL: {name}")
            ET.SubElement(ET.SubElement(urlset, f"{{{ns}}}url"), f"{{{ns}}}loc").text = canonical.group(1)
        ET.ElementTree(urlset).write(staging / "sitemap.xml", encoding="utf-8", xml_declaration=True)
        (staging / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + new + "sitemap.xml\n", encoding="utf-8")
    else:
        (staging / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    if OUT.is_symlink() or (OUT.exists() and not OUT.is_dir()):
        raise SystemExit("Unsafe output path")
    if OUT.exists():
        shutil.rmtree(OUT)
    staging.rename(OUT)
size = sum((OUT / name).stat().st_size for name in FILES)
print(f"Prepared {len(FILES)} approved public files ({size:,} bytes) in {OUT.name}")
