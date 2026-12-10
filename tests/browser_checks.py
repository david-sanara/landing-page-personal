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
AXE = Path(os.environ["AXE_PATH"]) if "AXE_PATH" in os.environ else None
violations = []
VIEWPORTS = ((1920,1080),(1644,928),(1440,900),(1280,800),(1024,768),(1000,800),(1001,800),(834,1194),(768,1024),(844,390),(430,932),(390,844),(360,800),(320,700))
PAGES = ("index", "human", "code", "projects", "contact", "music", "games",
         "comics", "cinema", "books", "zarot", "appxmen", "human-code", "accessibility", "travel")

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/preview-v2/"
try:
    with sync_playwright() as p:
        for engine in ("chromium", "firefox", "webkit"):
            browser = getattr(p, engine).launch()
            for width, height in VIEWPORTS:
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
                        # A document can fit the viewport while a title overlaps its neighbour.
                        bad = page.evaluate("""() => [...document.querySelectorAll('main h1, main h2, main h3')].flatMap(el => {
                          const box = el.getBoundingClientRect();
                          const range = document.createRange(); range.selectNodeContents(el);
                          return [...range.getClientRects()].filter(r => r.width > 0 && (r.left < box.left-3 || r.right > box.right+3)).map(r => el.textContent.trim());
                        })""")
                        assert not bad, (engine, width, name, suffix, "heading escapes its box", bad)
                        overlaps = page.evaluate("""() => [...document.querySelectorAll('.section, .hero, .exhibit-heading')].flatMap(grid => {
                          const heading = grid.querySelector('h1'); if (!heading) return [];
                          const owner = [...grid.children].find(el => el.contains(heading));
                          if (!owner) return [];
                          const range = document.createRange(); range.selectNodeContents(heading);
                          const siblings = [...grid.children].filter(el => el !== owner && !el.hasAttribute('aria-hidden'));
                          return siblings.some(el => { const s = el.getBoundingClientRect(); return [...range.getClientRects()].some(r => Math.min(r.right,s.right)-Math.max(r.left,s.left)>3 && Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>3); }) ? [heading.textContent] : [];
                        })""")
                        assert not overlaps, (engine,width,name,suffix,"heading overlaps adjacent content",overlaps)
                        if engine == "chromium" and width in (320,1280):
                            spacing = page.add_style_tag(content="* { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; } p { margin-bottom: 2em !important; }")
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (name,suffix,"text spacing overflow")
                            spacing.evaluate("(el) => el.remove()")
                        assert page.locator("img").evaluate_all("(imgs) => imgs.every(i => !i.complete || i.naturalWidth > 0)"), (name,"broken image")
                        if name == "comics":
                            cards = page.locator(".comic-card")
                            assert cards.count() == 20
                            assert page.locator(".comic-heroes .comic-card").count() == 9
                            assert page.locator(".comic-villains .comic-card").count() == 8
                            assert page.locator(".comic-mysteries .comic-card").count() == 3
                            assert page.locator(".comic-grid").evaluate_all("(els) => els.every(e => getComputedStyle(e).display === 'grid')")
                            assert page.locator(".comic-symbol svg").evaluate_all("(els) => els.length === 20 && els.every(e => {const r=e.getBoundingClientRect();return r.width >= 24 && r.width <= 40 && r.height >= 24 && r.height <= 40;})"), (engine,width,suffix,"oversized comic icon")
                            assert page.locator(".comic-card summary").evaluate_all("(els) => els.every(e => getComputedStyle(e).display === 'grid')")
                            assert page.locator('a[href*="share.marvel.com"]').count() == 0
                            first = cards.first
                            first.locator("summary").focus()
                            page.keyboard.press("Enter")
                            assert first.get_attribute("open") is not None
                            assert first.locator("p").is_visible()
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
                            page.keyboard.press("Enter")
                            assert first.get_attribute("open") is None
                        if name == "projects":
                            page.locator(".project-photo img").evaluate_all("(imgs) => imgs.forEach(i => i.loading='eager')")
                            page.wait_for_function("[...document.querySelectorAll('.project-photo img')].every(i => i.complete && i.naturalWidth > 0)")
                            assert page.locator(".project-photo img").evaluate_all("""imgs => imgs.length === 2 && imgs.every(i => {
                                const p = i.parentElement.getBoundingClientRect(), r = i.getBoundingClientRect();
                                const s = getComputedStyle(i);
                                return s.objectFit === 'contain' && s.objectPosition === '50% 50%' &&
                                    Math.abs(p.width-r.width)<=3 && Math.abs(p.height-r.height)<=3 &&
                                    i.naturalWidth === Number(i.getAttribute('width')) && i.naturalHeight === Number(i.getAttribute('height'));
                            })"""), (engine,width,suffix,"project screenshot framing")
                        if name == "index":
                            assert page.locator(".split").evaluate("""e => {
                                const r=e.getBoundingClientRect(), a=e.querySelector('.human').getBoundingClientRect(), b=e.querySelector('.code').getBoundingClientRect();
                                return Math.abs(a.width/r.width-.511)<.002 && Math.abs(a.right-b.left)<1 &&
                                       getComputedStyle(e.querySelector('.code')).overflow === 'hidden';
                            }"""), (engine,width,suffix,"portrait seam")
                        assert not errors, errors
                        assert not external, external
                        if AXE and engine == "chromium" and width in (1440,390):
                            page.add_script_tag(path=str(AXE))
                            report = page.evaluate("""async () => await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})""")
                            for issue in report["violations"]:
                                violations.append((width, name+suffix, issue["id"], [n["target"] for n in issue["nodes"]]))
                        if suffix == "" and name in ("index","human","code","projects","games","comics","travel") and width in (1440,390):
                            page.screenshot(path=str(OUT/f"{engine}-{width}-{name}.png"), full_page=True, animations="disabled")
                page.goto(base+"index.html")
                page.keyboard.press("Tab")
                assert page.locator(".skip").evaluate("(el) => el === document.activeElement")
                page.keyboard.press("Enter")
                assert page.locator("main").evaluate("(e) => e === document.activeElement")
                assert page.url.endswith("#main")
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
                print(f"PASS {engine} {width}x{height}: 30 pages + navigation", flush=True)
            # Exercise the actual motion-enabled path separately from reduced-motion checks.
            motion = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="no-preference")
            page = motion.new_page()
            page.goto(base+"index.html")
            if page.evaluate("matchMedia('(hover: hover)').matches"):
                page.locator(".half.code").hover()
                assert page.locator(".half.code").evaluate("(e) => getComputedStyle(e, '::after').animationName") == "portrait-scan", engine
            # Keyboard users must have a visible focus indicator, regardless of pointer capabilities.
            page.reload()
            for _ in range(24):
                page.keyboard.press("Tab")
                if page.locator(".half.code").evaluate("(e) => e === document.activeElement"):
                    break
            assert page.locator(".half.code").evaluate("(e) => e === document.activeElement && e.matches(':focus-visible')"), engine
            assert page.locator(".half.code").evaluate("(e) => getComputedStyle(e).outlineStyle !== 'none'"), engine
            page.keyboard.press("Enter")
            page.wait_for_url("**/code.html", timeout=8000)
            print(f"PASS {engine} motion-capability and keyboard navigation", flush=True)
            motion.close()
            # Enlarged default text, including the reported English experience page.
            enlarged = browser.new_context(viewport={"width":1280,"height":800}, reduced_motion="reduce")
            page = enlarged.new_page()
            for suffix in ("","-en"):
                for name in PAGES:
                    page.goto(base+name+suffix+".html")
                    page.add_style_tag(content="html { font-size: 200% !important; }")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (engine,name,suffix,"enlarged text overflow")
            enlarged.close()
            # Real touch input, rather than only resizing a desktop viewport.
            if engine != "firefox":
                touch = browser.new_context(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True, reduced_motion="reduce")
                page = touch.new_page()
                page.goto(base+"index.html")
                try:
                    page.locator(".half.human").tap()
                    page.wait_for_url("**/human.html", timeout=8000)
                    page.locator('a[href="games.html"]').tap()
                    page.wait_for_url("**/games.html", timeout=8000)
                    page.locator('a[href="accessibility.html"]').tap()
                    page.wait_for_url("**/accessibility.html", timeout=8000)
                    print(f"PASS {engine} touch navigation", flush=True)
                except Exception:
                    page.screenshot(path=str(OUT/f"{engine}-touch-failure.png"), full_page=True)
                    print(f"TOUCH navigation stopped at {page.url}", flush=True)
                    raise
                touch.close()
            # Core navigation must also work when JavaScript is unavailable.
            plain = browser.new_context(java_script_enabled=False, viewport={"width":390,"height":844}, reduced_motion="reduce")
            page = plain.new_page()
            page.goto(base+"index.html")
            page.locator(".half.code").click()
            assert page.url.endswith("/code.html")
            page.locator(".skill-module summary").first.click()
            assert page.locator(".skill-module").first.get_attribute("open") is not None
            plain.close()
            browser.close()
        for violation in violations:
            print("A11Y", violation, flush=True)
        assert not violations, f"{len(violations)} automated accessibility findings"
finally:
    server.shutdown()
