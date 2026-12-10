const { chromium, webkit, firefox } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const origin = 'http://127.0.0.1:8000/';
const pages = fs.readdirSync('.').filter(p=>p.endsWith('.html')&&!['404.html','cv.html','contacto.html','proyectos.html','sobremi.html'].includes(p));
const engine=process.env.BROWSER||'chromium';
(async()=>{
 const browser=await ({chromium,webkit,firefox}[engine]).launch();
 const context=await browser.newContext({viewport:{width:1280,height:800},reducedMotion:'reduce'});
 const page=await context.newPage();
 const findings=[];
 let cases=0;
 try{
  for(const file of pages){
   await page.goto(origin+file);
   const report=await page.evaluate(()=>{
    document.documentElement.style.fontSize='200%';
    const overflow=()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1;
    const textResize=overflow();
    document.documentElement.style.removeProperty('font-size');
    const sheet=document.styleSheets[0];
    sheet.insertRule('main *, header *, footer * {line-height:1.5 !important;letter-spacing:.12em !important;word-spacing:.16em !important;}');
    sheet.insertRule('main p {margin-bottom:2em !important;}');
    return {textResize,spacing:overflow()};
   });
   if(report.textResize||report.spacing)findings.push({file,...report});
   cases+=2;
  }
  for(const width of [390,1280]){
   await page.setViewportSize({width,height:800});
   for(const file of ['index.html','index-en.html','code.html','technologies.html','human.html','accessibility.html']){
    await page.goto(origin+file);
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(()=>document.activeElement.classList.contains('skip')),true,'skip link first: '+file);
    await page.keyboard.press('Enter');
    assert.equal(await page.evaluate(()=>document.activeElement.id),'main','skip link reaches main: '+file);
    let visited=0;
    for(let i=0;i<18;i++){
     await page.keyboard.press('Tab');
     const state=await page.evaluate(()=>{
      const e=document.activeElement;
      if(!e||!e.closest('main'))return null;
      const r=e.getBoundingClientRect(),h=document.querySelector('header').getBoundingClientRect();
      return {visible:r.bottom>Math.max(0,h.bottom)&&r.top<innerHeight,tag:e.tagName,text:e.textContent.trim().slice(0,40)};
     });
     if(state){visited++;if(!state.visible)findings.push({file,width,focusObscured:state});}
    }
    assert.ok(visited>0,'keyboard reaches main controls: '+file);
    cases++;
   }
  }
  // A 320 CSS pixel viewport approximates reflow at 400% browser zoom.
  // Keep the actual browser zoom and screen reader checks in manual acceptance.
  for(const file of ['code.html','code-en.html','technologies.html','technologies-en.html']){
   await page.setViewportSize({width:320,height:720});
   await page.goto(origin+file);
   const disclosures=page.locator('main details');
   assert.ok(await disclosures.count()>0,'content disclosures exist: '+file);
   for(const disclosure of await disclosures.all()){
    const summary=disclosure.locator('summary');
    if(!(await disclosure.evaluate(el=>el.open))){
     await summary.focus();
     await page.keyboard.press('Space');
     assert.ok(await disclosure.evaluate(el=>el.open),'Space opens disclosure: '+file);
    }
   }
   for(const [width,height] of [[320,720],[844,390],[390,844]]){
    await page.setViewportSize({width,height});
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const result=await page.evaluate(()=>{
     const header=document.querySelector('header');
     const disclosures=[...document.querySelectorAll('main details')];
     return {
      overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
      open:disclosures.every(el=>el.open),
      headerVisible:getComputedStyle(header).visibility!=='hidden',
      clipped:disclosures.filter(el=>el.clientHeight>0&&el.scrollHeight>el.clientHeight+2&&['hidden','clip'].includes(getComputedStyle(el).overflowY)).length
     };
    });
    if(result.overflow||!result.open||!result.headerVisible||result.clipped) findings.push({file,width,height,expanded:result});
    cases++;
   }
  }
  for(const file of ['index.html','index-en.html','human.html','human-en.html']){
   await page.setViewportSize({width:390,height:844});
   await page.goto(origin+file);
   const menu=page.locator('header .mobile-menu');
   await menu.locator('summary').focus();
   await page.keyboard.press('Space');
   assert.ok(await menu.evaluate(el=>el.open),'Space opens navigation: '+file);
   for(const [width,height] of [[390,844],[844,390],[390,844]]){
    await page.setViewportSize({width,height});
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const nav=menu.locator('nav');
    assert.equal(await nav.getByRole('link').count(),7,'seven navigation links after rotation');
    const result=await nav.evaluate(el=>{
     const h=document.querySelector('header').getBoundingClientRect();
     const navStyle=getComputedStyle(el);
     return {overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
       open:el.closest('details').open,headerFits:h.height<innerHeight,
       scrollable:el.scrollHeight<=el.clientHeight+2||['auto','scroll'].includes(navStyle.overflowY)};
    });
    if(result.overflow||!result.open||!result.headerFits||!result.scrollable)findings.push({file,width,height,menu:result});
    cases++;
   }
   await menu.locator('summary').focus();
   await page.keyboard.press('Space');
   assert.ok(!(await menu.evaluate(el=>el.open)),'Space closes navigation: '+file);
  }
  for(const file of ['index.html','index-en.html']){
   await page.goto(origin+file);
   const en=file.includes('-en');
   const personal=page.getByRole('link',{name:/^Personal:/});
   const professional=page.getByRole('link',{name:en?/^Professional:/:/^Profesional:/});
   assert.equal(await personal.count(),1,'distinct personal portrait accessible name');
   assert.equal(await professional.count(),1,'distinct professional portrait accessible name');
   assert.equal(await personal.getAttribute('href'),en?'human-en.html':'human.html');
   assert.equal(await professional.getAttribute('href'),en?'code-en.html':'code.html');
   cases+=2;
  }
  if(engine==='chromium'){
   await page.emulateMedia({forcedColors:'active'});
   await page.goto(origin+'index.html');
   for(const side of ['human','code']){
    const link=page.locator('.half.'+side);
    assert.ok(await link.locator('span').isVisible(),'forced colors portrait label');
    await link.focus();
    assert.ok(await link.evaluate(e=>parseFloat(getComputedStyle(e).outlineWidth)>=3),'forced colors outline');
   }
   cases+=2;
  }
  console.log('ACCESSIBILITY_ADVANCED '+JSON.stringify({engine,cases,findings}));
  assert.equal(findings.length,0,'Advanced accessibility layout or keyboard findings: '+JSON.stringify(findings));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
