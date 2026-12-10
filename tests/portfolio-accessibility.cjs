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
