const { chromium, webkit, firefox } = require('playwright');
const axeSource = require('axe-core').source;
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

(async () => {
  const pages = fs.readdirSync('.').filter(p => p.endsWith('.html') && !['cv.html','contacto.html','proyectos.html','sobremi.html'].includes(p));
  const engine = process.env.BROWSER || 'chromium';
  const browser = await ({chromium,webkit,firefox}[engine]).launch({ headless: true });
  const errors = [];
  let checked = 0;
  try {
    for (const width of [320, 390, 768, 1024, 1440]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, reducedMotion: 'reduce', hasTouch: width < 900 });
      const page = await context.newPage();
      const thirdParty = new Set();
      page.on('request', req => { if (!req.url().startsWith('http://127.0.0.1:8000/') && !req.url().startsWith('data:')) thirdParty.add(req.url()); });
      for (const file of pages) {
        try {
          thirdParty.clear();
          const response = await page.goto('http://127.0.0.1:8000/' + file, { waitUntil: 'domcontentloaded' });
          assert.equal(response.status(), 200);
          const result = await page.evaluate(async () => {
            const imgs = [...document.images];
            imgs.forEach(i => {i.loading = 'eager'});
            await Promise.all(imgs.map(i => i.decode().catch(() => {})));
            await document.fonts.ready;
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            return { width: document.documentElement.scrollWidth,
              overflow: [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > document.documentElement.clientWidth + 1 && getComputedStyle(e).position !== 'absolute').slice(0,8).map(e => ({tag:e.tagName,cls:typeof e.className === 'string'?e.className:'svg',right:Math.round(e.getBoundingClientRect().right)})),
              h1: document.querySelectorAll('h1').length,
              main: document.querySelectorAll('main').length,
              nav: [...document.querySelectorAll('header nav a')].map(a=>a.getAttribute('href')),
              broken: imgs.filter(i => !i.naturalWidth).map(i => i.getAttribute('src')),
              links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))
            };
          });
          assert.ok(result.width <= width + 1, 'horizontal overflow: ' + result.width + ' ' + JSON.stringify(result.overflow));
          assert.equal(result.h1, 1, 'one main heading');
          assert.equal(result.main, 1, 'one main landmark');
          assert.ok(await page.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute('content'), 'CSP exists');
          assert.equal(await page.locator('meta[name="referrer"]').getAttribute('content'), 'no-referrer');
          assert.ok(result.nav.includes(file.endsWith('-en.html') ? 'technologies-en.html' : 'technologies.html'), 'AI navigation');
          assert.deepEqual(result.broken, [], 'broken images');
          assert.deepEqual([...thirdParty], [], 'unexpected external requests');
          if (width === 320 || width === 1440) {
            // Exercise the CSP with a harmless inline script; it must not execute.
            const blocked = await page.evaluate(() => {
              const probe = document.createElement('script');
              probe.textContent = 'window.__portfolioCspProbe = true';
              document.head.append(probe);
              probe.remove();
              return window.__portfolioCspProbe !== true;
            });
            assert.ok(blocked, 'CSP blocks inline script');
            // Evaluate the test library through the browser automation channel, without disabling CSP.
            await page.evaluate(axeSource);
            const audit = await page.evaluate(async () => window.axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));
            const violations = audit.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}));
            assert.equal(violations.length, 0, 'automated WCAG findings: '+JSON.stringify(violations));
          }
          for (const href of result.links) {
            if (/^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i.test(href)) continue;
            const target = href.split(/[?#]/)[0];
            if (target) assert.ok(fs.existsSync(path.resolve(target)), 'missing local link: ' + target);
          }
          if (file.startsWith('technologies')) {
            const module = page.locator('.skill-module').first();
            await module.locator('summary').focus();
            await page.keyboard.press('Enter');
            assert.ok(await module.evaluate(el => el.open), 'keyboard expands technology module');
          }
          checked++;
        } catch (e) { errors.push(width + 'px / ' + file + ': ' + e.message); }
      }
      await context.close();
    }
  } finally { await browser.close(); }
  console.log(checked + ' responsive page checks passed; ' + errors.length + ' failed.');
  if (errors.length) {console.error(errors.join('\n')); process.exitCode = 1;}
})().catch(e=>{ console.error(e); process.exitCode = 1; });
