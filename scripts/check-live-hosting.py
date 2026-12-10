"""Verify the live portfolio against the explicitly staged production files."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist-hosting"
ORIGIN = "https://david-sanara.web.app/"
SECURITY = {
    "content-security-policy": "frame-ancestors 'none'",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "no-referrer",
    "permissions-policy": "camera=()",
}
FILES = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p.name != "404.html")

def check():
    for name in FILES:
        path = "" if name == "index.html" else name
        req = Request(ORIGIN + path, headers={"Cache-Control": "no-cache", "User-Agent": "Human-Code-Release-Check/1.0"})
        with urlopen(req, timeout=15) as response:
            assert response.status == 200 and response.geturl().startswith(ORIGIN), name
            assert response.read() == (OUT / name).read_bytes(), "Published content differs: " + name
            if name.endswith(".html"):
                for key, value in SECURITY.items():
                    assert value.lower() in response.headers.get(key, "").lower(), f"{name}: missing or incorrect {key}"
                assert "noindex" not in response.headers.get("X-Robots-Tag", "").lower(), name
    try:
        with urlopen(ORIGIN + "__human_code_missing_page__", timeout=15):
            raise AssertionError("Expected HTTP 404")
    except HTTPError as error:
        assert error.code == 404 and b"Human &amp; Code" in error.read(), "Custom 404 missing"
    for path in [".git/config", ".firebaserc", "firebase.json", "firebase.production.json", ".github/workflows/portfolio-browser.yml", "scripts/prepare-hosting.py", "tests/portfolio-browser.cjs", "README.md", ".env"]:
        try:
            with urlopen(ORIGIN + path, timeout=15):
                raise AssertionError("Unexpected public development path: " + path)
        except HTTPError as error:
            assert error.code in (403, 404), (path, error.code)
    print("Nine development or credential-related paths denied or absent.")
    print(f"Live Firebase verified: {len(FILES)} exact files, HTTP security headers and custom 404")

for attempt in range(5):
    try:
        check()
        break
    except (AssertionError, URLError, TimeoutError) as error:
        if attempt == 4:
            raise
        print(f"Verification retry {attempt + 1}: {error}")
        time.sleep(5)
