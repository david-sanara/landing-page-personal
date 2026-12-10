const { chromium, webkit, firefox } = require('playwright');
const axeSource = require('axe-core').source;
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

(async () => {
  const pages = fs.readdirSync('.').filter(p => p.endsWith('.html') && !['cv.html','contacto.html','proyectos.html','sobremi.html','404.html'].includes(p));
  const engine = process.env.BROWSER || 'chromium';
  const browser = await ({chromium,webkit,firefox}[engine]).launch({ headless: true });
  const errors = [];
  const descriptions = new Set();
  const titles = new Set();
  let checked = 0;
  try {
    for (const [width,height,touch] of [[320,720,true],[390,844,true],[844,390,true],[768,1024,true],[1194,834,true],[1024,768,false],[1440,900,false]]) {
      const context = await browser.newContext({ viewport: { width, height }, reducedMotion: 'reduce', hasTouch: touch });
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
          const menu = page.locator('header .mobile-menu');
          const desktopNav = page.locator('header .desktop-nav');
          if(width <= 900){
            assert.ok(await menu.isVisible(),'compact menu visible');
            assert.ok(!(await desktopNav.isVisible()),'desktop nav hidden');
            assert.ok(!(await menu.evaluate(el=>el.open)),'mobile menu initially collapsed');
            const height = await page.locator('header').evaluate(el=>el.getBoundingClientRect().height);
            assert.ok(height <= 82,'compact header: '+height);
            await menu.locator('summary').focus();
            await page.keyboard.press('Enter');
            assert.ok(await menu.evaluate(el=>el.open),'keyboard opens mobile menu');
            assert.equal(await menu.locator('nav a').count(),7,'all navigation options remain available');
            await page.keyboard.press('Enter');
            assert.ok(!(await menu.evaluate(el=>el.open)),'keyboard closes mobile menu');
          }else{
            assert.ok(await desktopNav.isVisible(),'desktop nav visible');
            assert.ok(!(await menu.isVisible()),'mobile menu hidden');
          }
          assert.equal(await page.locator('header').evaluate(el=>getComputedStyle(el).position),'sticky','persistent navigation');
          if (/^human(-en)?\.html$/.test(file)) {
            const scrollable = await page.evaluate(()=>document.documentElement.scrollHeight-window.innerHeight);
            if (scrollable > 100) {
              await page.evaluate(()=>window.scrollTo(0, Math.min(300, document.documentElement.scrollHeight-window.innerHeight)));
              await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
              assert.ok(await page.locator('header').evaluate(el=>Math.abs(el.getBoundingClientRect().top)<=2),'header stays visible while scrolling');
              await page.evaluate(()=>window.scrollTo(0,0));
            }
            assert.equal(await page.locator('#about > .museum .gallery-entry').count(),6,'all six archive exhibits in dedicated gallery');
            assert.equal(await page.locator('#about .gallery-arrow').count(),0,'decorative gallery arrows removed');
            assert.equal(await page.locator('#about .gallery-entry[href]').count(),6,'six real gallery links retained');
            assert.equal(await page.locator('#about > .human-story').count(),1,'biography preserved');
          }
          if (/^projects(-en)?\.html$/.test(file)) {
            assert.equal(await page.locator('.project-gallery > article').count(),3,'three project cards');
            assert.equal(await page.locator('.portfolio-art img').count(),1,'portfolio artwork');
          }
          if (width === 320) {
            const metadata = await page.evaluate(() => {
              const content = (name, attr='name') => document.querySelector('meta['+attr+'="'+name+'"]')?.content;
              return {title:document.title,description:content('description'),ogTitle:content('og:title','property'),ogDescription:content('og:description','property'),ogUrl:content('og:url','property'),ogImage:content('og:image','property'),canonical:document.querySelector('link[rel="canonical"]')?.href,alternates:[...document.querySelectorAll('link[rel="alternate"][hreflang]')].map(e=>e.hreflang)};
            });
            assert.ok(metadata.description && metadata.description.length >= 40, 'meaningful description');
            assert.ok(!descriptions.has(metadata.description), 'unique page description');
            assert.ok(!titles.has(metadata.title), 'unique page title');
            descriptions.add(metadata.description); titles.add(metadata.title);
            assert.equal(metadata.ogTitle,metadata.title,'social title matches title');
            assert.equal(metadata.ogDescription,metadata.description,'social description matches description');
            assert.equal(metadata.ogUrl,metadata.canonical,'social URL matches canonical');
            assert.equal(metadata.canonical,'https://david-sanara.github.io/landing-page-personal/'+(file==='index.html'?'':file));
            assert.ok(metadata.ogImage?.startsWith('https://david-sanara.github.io/landing-page-personal/img/'),'local social image');
            assert.ok(fs.existsSync(path.resolve('img',metadata.ogImage.split('/').pop())),'social image exists');
            assert.deepEqual(metadata.alternates.sort(),['en','es','x-default'],'bilingual alternate links');
          }
          assert.equal(await page.evaluate(()=>getComputedStyle(document.querySelector('main')).animationName),'none','reduced motion is respected');
          if (/^(music|games|comics|cinema|books|travel)(-en)?\.html$/.test(file)) {
            assert.equal(await page.locator('.chapter-nav a').count(),6,'all six chapters reachable');
            assert.equal(await page.locator('.chapter-nav [aria-current="page"]').getAttribute('href'),file,'chapter identifies current page');
            assert.equal(await page.locator('.exhibit-artwork img').count(),1,'one main artwork per chapter');
            assert.equal(await page.locator('.chapter-signature[aria-hidden="true"]').count(),1,'decorative signature hidden from AT');
            assert.ok(await page.locator('.exhibit-artwork img').evaluate(el=>el.complete && el.naturalWidth>0),'main artwork loaded');
            assert.equal(await page.locator('.exhibit-artwork img').evaluate(el=>getComputedStyle(el).animationName),'none','no image animation with reduced motion');
            if (/^games(-en)?\.html$/.test(file)) {
              assert.equal(await page.locator('.game-history').count(),0,'old hardware chronology removed');
              assert.equal(await page.locator('.genre-grid li').count(),4,'four favourite genres');
              assert.equal(await page.locator('.game-creator a').count(),1,'creator project link');
            }
          }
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
          if (width === 390 || width === 1440) {
            await page.locator('.skip').focus();
            await page.keyboard.press('Enter');
            assert.equal(await page.evaluate(()=>document.activeElement.id),'main','skip link moves focus to content');
          }
          if (/^code(-en)?\.html$/.test(file)) {
            const stages = page.locator('.career-stage');
            assert.equal(await stages.count(),4,'four career stages');
            assert.match(await stages.first().locator('summary').innerText(),/VASS/,'current software role comes first');
            assert.match(await stages.last().locator('summary').innerText(),/UOC/,'tourism comes last');
            assert.deepEqual(await page.locator('.career-num').allTextContents(),['01','02','03','04'],'career display order');
            assert.equal(await page.locator('.career-learning li').count(),2,'additional training entries');
            for (const stage of await stages.all()) {
              await stage.locator('summary').focus();
              await page.keyboard.press('Enter');
              assert.ok(await stage.evaluate(el=>el.open),'career detail opens by keyboard');
              assert.ok(await stage.locator('.career-detail').isVisible(),'career content visible');
              await page.keyboard.press('Enter');
              assert.ok(!(await stage.evaluate(el=>el.open)),'career detail closes by keyboard');
            }
          }
          if (file.startsWith('technologies')) {
            assert.equal(await page.locator('.tech-module').count(),9,'nine technology areas');
            assert.equal(await page.locator('.lab-core').count(),0,'no duplicate portrait');
            assert.match(await page.locator('.tech-module').first().innerText(),/Java/,'backend first');
            const module = page.locator('.skill-module').first();
            await module.locator('summary').focus();
            await page.keyboard.press('Enter');
            assert.ok(await module.evaluate(el => el.open), 'keyboard expands technology module');
          }
          if (file.startsWith('index') && touch) {
            const suffix = file.includes('-en')?'-en':'';
            if (await page.evaluate(()=>matchMedia('(hover:none),(pointer:coarse)').matches)) {
              assert.ok(await page.locator('.half.human span').isVisible(),'touch personal label visible');
              assert.ok(await page.locator('.half.code span').isVisible(),'touch professional label visible');
            }
            await page.locator('.half.human').tap();
            await page.waitForURL('**/human'+suffix+'.html');
            await page.goto('http://127.0.0.1:8000/'+file);
            await page.locator('.half.code').tap();
            await page.waitForURL('**/code'+suffix+'.html');
          }
          checked++;
        } catch (e) { errors.push(width + 'x' + height + ' / ' + file + ': ' + e.message); }
      }
      await context.close();
    }
    // Touch navigation must not combine animated document snapshots with moving content.
    for (const [width,height] of [[768,1024],[1194,834]]) {
      const touchContext = await browser.newContext({viewport:{width,height},hasTouch:true,reducedMotion:'no-preference'});
      const touchPage = await touchContext.newPage();
      try {
        for (const [side,target] of [['human','human.html'],['code','code.html']]) {
          await touchPage.goto('http://127.0.0.1:8000/index.html');
          const touchMedia=await touchPage.evaluate(()=>matchMedia('(hover:none),(pointer:coarse)').matches);
          await touchPage.locator('.half.'+side).tap();
          await touchPage.waitForURL('**/'+target);
          if(touchMedia){
            const motion=await touchPage.locator('main').evaluate(el=>({name:getComputedStyle(el).animationName,transform:getComputedStyle(el).transform}));
            assert.equal(motion.name,'touch-page-enter','single touch entrance');
            assert.equal(motion.transform,'none','no position jump on touch');
          }
          assert.equal(await touchPage.locator('header').evaluate(el=>getComputedStyle(el).viewTransitionName||'none'),'none','header does not use a separate snapshot');
        }
      } catch(e){errors.push('tablet motion '+width+'x'+height+': '+e.message);}
      finally{await touchContext.close();}
    }
    const context = await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'no-preference'});
    const page = await context.newPage();
    try {
      await page.goto('http://127.0.0.1:8000/index.html');
      await page.locator('.half.human').hover();
      await page.waitForTimeout(800);
      const orbitState=()=>page.locator('.portrait-orbit').evaluate(el=>{const s=getComputedStyle(el,'::after');return {left:s.left,distance:s.offsetDistance};});
      const human=await orbitState();
      await page.locator('.half.code').hover();
      await page.waitForTimeout(800);
      const code=await orbitState();
      assert.notDeepEqual(human,code,'orbit marker changes side');
      assert.ok(await page.locator('.half.code').isVisible(),'animated portrait link visible');
      await page.locator('.half.code').click();
      await page.waitForURL('**/code.html');
      console.log('Motion-enabled portrait interaction and orbit indicator passed.');
      await page.goto('http://127.0.0.1:8000/human.html');
      const card=page.locator('.gallery-entry').first();
      await card.hover();
      assert.equal(await card.locator('.gallery-art').evaluate(el=>getComputedStyle(el,'::after').display),'none','old shine removed');
      await card.focus();
      assert.ok(await card.evaluate(el=>el.matches(':focus')),'archive card keyboard focusable');
      const signatures = [
        ['music','.signature-music i:nth-child(2)','backgroundColor',null],
        ['games','.signature-games i:nth-child(2)','backgroundColor',null],
        ['comics','.signature-comics','transform',null],
        ['cinema','.artwork-cinema','boxShadow','::after'],
        ['books','.signature-books','transform',null],
        ['travel','.signature-travel i:first-child','backgroundColor',null]
      ];
      for (const [stem,selector,property,pseudo] of signatures) {
        await page.goto('http://127.0.0.1:8000/'+stem+'.html');
        await page.mouse.move(0,0);
        const art = page.locator('.exhibit-artwork');
        const target = page.locator(selector);
        await art.scrollIntoViewIfNeeded();
        await page.mouse.move(0,0);
        await page.waitForTimeout(850);
        const read = () => target.evaluate((el,args)=>getComputedStyle(el,args[1])[args[0]],[property,pseudo]);
        const before = await read();
        await art.hover();
        assert.ok(await art.evaluate(el=>el.matches(':hover')),'artwork receives hover: '+stem);
        for (let attempt=0;attempt<20 && await read()===before;attempt++) await page.waitForTimeout(100);
        assert.notEqual(await read(),before,'distinct hover treatment: '+stem);
      }
      console.log('Six themed chapter hover treatments passed.');
    } catch(e) {errors.push('motion-enabled portrait: '+e.message);}
    await context.close();
    if (engine === 'chromium' && process.env.SCREENSHOT_DIR && errors.length === 0) {
      const out = process.env.SCREENSHOT_DIR;
      fs.mkdirSync(out,{recursive:true});
      const galleryPages = ['index','human','code','technologies','projects','contact','music','games','comics','cinema','books','travel','zarot','appxmen','human-code'];
      for (const [label,width,height] of [['desktop',1440,900],['mobile',390,844]]) {
        const c = await browser.newContext({viewport:{width,height},reducedMotion:'reduce',hasTouch:label==='mobile',deviceScaleFactor:1});
        const p = await c.newPage();
        for (const stem of galleryPages) {
          await p.goto('http://127.0.0.1:8000/'+stem+'.html',{waitUntil:'load'});
          await p.evaluate(async()=>{for(const img of document.images)img.loading='eager';await Promise.all([...document.images].map(img=>img.decode().catch(()=>{})));await document.fonts.ready;});
          await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
          for (const img of await p.locator('main img').all()) {
            assert.ok(await img.evaluate(el=>el.complete && el.naturalWidth>0),'screenshot image loaded: '+stem);
          }
          await p.screenshot({path:path.join(out,label+'-'+stem+'.png'),fullPage:true,animations:'disabled'});
        }
        await c.close();
      }
      console.log('VISUAL_REVIEW 30 screenshots generated for manual inspection.');
    }
    const errorPage = await browser.newPage({viewport:{width:320,height:720}});
    try {
      await errorPage.goto('http://127.0.0.1:8000/404.html');
      assert.equal(await errorPage.locator('h1').count(),1,'error page heading');
      assert.equal(await errorPage.locator('a[href="/"]').count(),1,'error page home link');
      assert.ok(await errorPage.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1),'error page reflows');
    } catch (e) { errors.push('404 template: '+e.message); }
    await errorPage.close();
  } finally { await browser.close(); }
  console.log(checked + ' responsive page checks passed; ' + errors.length + ' failed.');
  if (errors.length) {console.error(errors.join('\n')); process.exitCode = 1;}
})().catch(e=>{ console.error(e); process.exitCode = 1; });
