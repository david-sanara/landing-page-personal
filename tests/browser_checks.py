"""Run real-browser smoke checks against a localhost preview."""
from pathlib import Path
import os
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "browser-results"
OUT.mkdir(exist_ok=True)
PAGES = ("index", "human", "code", "projects", "contact", "music", "games",
         "comics", "cinema", "books", "zarot", "appxmen", "human-code")

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/preview-v2/"
try:
    with sync_playwright() as p:
        for engine in ("chromium", "firefox", "webkit"):
            browser = getattr(p, engine).launch()
            for width, height in ((1440, 900), (768, 1024), (390, 844), (320, 700)):
                context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
                page = context.new_page()
                errors = []
                external = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                def route_request(route):
                    if route.request.url.startswith(base.split("/preview-v2/")[0]+"/"):
                        route.continue_()
                    else:
                        external.append(route.request.url)
                        route.abort()
                context.route("**/*", route_request)
                for suffix, lang in (("", "es"), ("-en", "en")):
                    for name in PAGES:
                        response = page.goto(base+name+suffix+".html", wait_until="load")
                        assert response and response.ok, (engine, width, name)
                        assert page.locator("html").get_attribute("lang") == lang
                        assert page.locator("h1").count() == 1
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (engine,width,name,suffix,"overflow")
                        assert page.locator("main").is_visible()
                        assert page.locator("img").evaluate_all("(imgs) => imgs.every(i => !i.complete || i.naturalWidth > 0)"), (name,"broken image")
                        assert not errors, errors
                        assert not external, external
                        if suffix == "" and name in ("index","human","code","projects","games") and width in (1440,390):
                            page.screenshot(path=str(OUT/f"{engine}-{width}-{name}.png"), full_page=True, animations="disabled")
                page.goto(base+"index.html")
                page.keyboard.press("Tab")
                assert page.locator(".skip").evaluate("(el) => el === document.activeElement")
                page.locator(".half.human").click()
                assert page.url.endswith("/human.html")
                page.locator('a[href="games.html"]').click()
                assert page.url.endswith("/games.html")
                page.locator('a[href="games-en.html"]').click()
                assert page.url.endswith("/games-en.html")
                page.goto(base+"code.html")
                page.locator(".skill-module summary").first.click()
                assert page.locator(".skill-module").first.get_attribute("open") is not None
                context.close()
                print(f"PASS {engine} {width}x{height}: 26 pages + navigation", flush=True)
            browser.close()
finally:
    server.shutdown()
