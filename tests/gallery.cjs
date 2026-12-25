// Render only the checked-in, fictional demo on a CI runner.
const {chromium} = require('playwright');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1360,height:930},deviceScaleFactor:1,colorScheme:'light',reducedMotion:'reduce',offline:true});
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  const base=pathToFileURL(resolve('downloads/FamilyAtlas-Demo.html')).href;
  fs.mkdirSync('gallery',{recursive:true});
  for(const [view,target] of [['home','.welcome'],['lifelines/P1/1931','.lifelines'],['person/P1','.facts'],['explore','.explore-grid'],['tree/P1','.canvas'],['fan/P1','a[href="#person/P7"]'],['desk/P1','.desk'],['timeline/P1','.story-timeline'],['gaps/P1','.gap-table'],['map','.geo-board']]){
   await page.goto(base+'#'+view);
   await page.locator(target).first().waitFor({state:'attached',timeout:7000});
   const name=view.split('/')[0];
   if(name==='tree')await page.locator('#fitTree').click();
   if(name==='map'){
    const item=page.locator('article').filter({hasText:'Crestview area, Florida'});
    await item.getByRole('button',{name:/Locate/}).click();
    await page.locator('#eventPick').selectOption({index:1});
    assert.match(await page.locator('#eraNote').innerText(),/1920/);
    await page.locator('.geo-board').screenshot({path:'gallery/map.png',animations:'disabled'});
   }else{
    await page.evaluate(()=>window.scrollTo(0,0));
    await page.screenshot({path:'gallery/'+name+'.png',animations:'disabled'});
   }
  }
  await page.goto(base+'#booklet/P1');
  await page.locator('#leaf0').waitFor({state:'visible'});
  assert.match(await page.locator('#leaf0').innerText(),/Illustrative local climate/);
  await page.locator('[data-leaf="1"]').click();
  await page.locator('#leaf1').waitFor({state:'visible'});
  assert.match(await page.locator('#leaf1').innerText(),/Local history/i);
  await page.screenshot({path:'gallery/booklet.png'});
  await page.goto(base+'#figures/P1');
  await page.locator('.folio-stat').first().waitFor({state:'visible'});
  assert.match(await page.locator('main').innerText(),/Illustrator/);
  await page.screenshot({path:'gallery/figures.png'});
  await page.goto(base+'#migration/P1');
  await page.locator('#backStop').click();
  assert.match(await page.locator('#stopName').innerText(),/Boston/);
  await page.screenshot({path:'gallery/migration.png'});
  await page.goto(base+'#person/P1');
  await page.locator('[data-photo="D2"]').first().click();
  await page.screenshot({path:'gallery/reader.png',animations:'disabled'});
  await page.locator('#screen').click();assert.equal(await page.locator('.artifact-info').isVisible(),false);
  await page.locator('#screen').click();assert.equal(await page.locator('.artifact-info').isVisible(),true);
  await page.locator('#close').click();
  await page.goto(base+'#fan/P1');
  await page.locator('#depth').selectOption('8');
  assert.equal(await page.locator('.fan path').count(),511);
  await page.getByRole('button',{name:'Zoom in',exact:true}).click();
  assert.equal(await page.locator('#fanRatio').innerText(),'140%');
  await page.locator('.fan a[href="#person/P7"]').click();
  assert.equal(await page.locator('main aside h2').innerText(),'Iris Ward');
  await page.locator('main aside').getByRole('link',{name:'Center fan',exact:true}).click();
  await page.waitForURL(/#fan\/P7$/);
  await page.locator('main aside').getByRole('link',{name:'Read story'}).click();
  await page.waitForURL(/#person\/P7$/);
  assert.match(await page.locator('.story').innerText(),/Iris Ward was born/);
  // One year is shared by the slider, chart pointer, quick find and page address.
  await page.goto(base+'#lifelines/P1/1931');
  assert.equal(await page.locator('#lifeNow').innerText(),'1931');
  await page.locator('#lifeRange').focus();await page.keyboard.press('ArrowRight');
  assert.equal(await page.locator('#lifeNow').innerText(),'1932');
  assert.equal(await page.locator('[data-life="P4"]').getAttribute('data-state'),'past');
  assert.equal(await page.locator('[data-life="P9"]').getAttribute('data-state'),'later');
  assert.equal(await page.locator('[data-life="P1"] .life-age').innerText(),'18');
  const lane=await page.locator('.life-track').first().boundingBox();
  await page.mouse.click(lane.x+lane.width/2,lane.y+4);
  assert.ok(Math.abs(Number(await page.locator('#lifeNow').innerText())-1925)<=1);
  await page.keyboard.press('/');
  await page.locator('#findInput').fill('emile');
  await page.keyboard.press('Enter');
  await page.waitForURL(/#person\/P6$/);
  await page.keyboard.press('/');await page.keyboard.press('Escape');
  assert.equal(await page.locator('#finder').isVisible(),false);
  await page.locator('[data-moment="0"]').click();
  assert.equal(await page.locator('.moment.found').count(),1);
  await page.locator('#theme').selectOption('night');
  await page.goto(base+'#lifelines/P1/1931');
  await page.screenshot({path:'gallery/lifelines-dark.png',animations:'disabled'});
  await page.locator('#theme').selectOption('system');
  await page.setViewportSize({width:390,height:844});
  for(const hash of ['#home','#fan/P1','#person/P1','#tree/P1','#people','#favorites','#timeline','#gaps/P1','#lifelines/P1','#explore','#places','#names','#calendar','#place/Boston%2C%20USA']){
   await page.goto(base+hash);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),hash+' fits a phone');
  }
  await page.emulateMedia({media:'screen'});
  await page.goto(base+'#home');
  await page.getByRole('link',{name:'Find a person',exact:true}).click();
  await page.locator('#clearFilters').click();
  await page.locator('#branchFilter').selectOption('P2');
  assert.ok((await page.locator('main .grid').innerText()).includes('Jasper Vale'));
  assert.ok(!(await page.locator('main .grid').innerText()).includes('Marion Roy'));
  await page.locator('#bornFrom').fill('1850');await page.locator('#bornThrough').fill('1860');
  assert.equal(await page.locator('main .grid .person-tile').count(),2);
  await page.locator('#clearFilters').click();
  await page.locator('#search').fill('Iris');
  await page.getByRole('button',{name:'Save Iris Ward to favorites',exact:true}).click();
  await page.locator('#onlyFavorites').check();
  assert.equal(await page.locator('main .grid .person-tile').count(),1);
  await page.getByRole('link',{name:'Favorites',exact:true}).click();
  await page.reload();
  assert.match(await page.locator('#favoritePeople').innerText(),/Iris Ward/);
  await page.getByRole('button',{name:'Remove Iris Ward from favorites',exact:true}).click();
  assert.match(await page.locator('#favoritePeople').innerText(),/Find someone to save/);
  await page.goto(base+'#person/P1');
  await page.locator('[data-photo="D2"]').first().click();
  assert.equal(await page.locator('#lightbox').isVisible(),true);
  await page.screenshot({path:'gallery/reader-mobile.png',animations:'disabled'});
  assert.match(await page.locator('.artifact-info').innerText(),/Key facts/);
  assert.match(await page.locator('.artifact-info').innerText(),/Fictional Vale residence index/);
  await page.locator('#larger').click();
  assert.match(await page.locator('#actual').innerText(),/150%/);
  await page.locator('#compare').selectOption('1');
  assert.equal(await page.locator('.slides figure').count(),2);
  await page.locator('.artifact-info [data-artifact="D3"]').click();
  assert.match(await page.locator('#caption').innerText(),/1950/);
  await page.locator('.artifact-info details').filter({has:page.locator('summary').filter({hasText:'Translation'})}).locator('summary').click();
  assert.match(await page.locator('.artifact-info').innerText(),/Place names appear/);
  await page.locator('#close').click();
  await page.goto(base+'#timeline/P1');
  assert.match(await page.locator('#history').innerText(),/A home recorded in Montréal/);
  await page.locator('#timelineMode').selectOption('events');
  assert.equal(await page.locator('.timeline-story').count(),0);
  await page.locator('#timelineMode').selectOption('stories');
  await page.locator('.story-image').first().click();
  assert.equal(await page.locator('#lightbox').isVisible(),true);
  await page.keyboard.press('Escape');
  await page.goto(base+'#tree/P4');
  assert.match(await page.locator('main aside .relationship-label').innerText(),/Grandparent relative to Clara Vale/);
  await page.goto(base+'#gaps/P1');
  assert.match(await page.locator('main').innerText(),/birth or baptism entry naming Jasper/);
  await page.locator('#gapDepth').selectOption('8');
  assert.equal(await page.locator('.gap-table tbody tr').count(),8);
  assert.equal(await page.locator('#lightbox').isVisible(),false);
  // A synthetic local PDF tests the same fileTile used on person and source pages.
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-preview-'));
  try{
   const pdfPage=await browser.newPage();
   await pdfPage.setContent('<h1>Fictional household register</h1><p>Test document, not historical evidence.</p>');
   const fixture=path.join(temp,'register.pdf');
   await pdfPage.pdf({path:fixture});await pdfPage.close();
   await page.evaluate(href=>{
    const a={id:'PDFTEST',title:'Fictional register',href};
    media.set(a.id,a);document.querySelector('main').innerHTML=fileTile(a);
   },pathToFileURL(fixture).href);
   assert.equal(await page.locator('.document-preview').count(),1);
   await page.getByRole('button',{name:'Preview & zoom PDF'}).click();
   await page.locator('#docMore').click();
   assert.equal(await page.locator('#docRatio').innerText(),'125%');
   assert.match(await page.locator('.document-reader').getAttribute('src'),/#page=1&zoom=125$/);
   await page.locator('#docFit').click();
   assert.match(await page.locator('.document-reader').getAttribute('src'),/view=FitH$/);
   await page.keyboard.press('Escape');
   assert.equal(await page.locator('#lightbox').isVisible(),false);
   await page.evaluate(()=>{
    const a={id:'TXTTEST',title:'Fictional transcription',transcript:'A household entry preserved in transcription.'};
    media.set(a.id,a);document.querySelector('main').innerHTML=fileTile(a);
   });
   await page.getByRole('button',{name:'Read & zoom transcript'}).click();
   await page.locator('#docMore').click();
   assert.equal(await page.locator('.document-text').evaluate(el=>el.style.fontSize),'22.5px');
   await page.locator('#closeDoc').click();
  }finally{fs.rmSync(temp,{recursive:true,force:true})}
  await page.emulateMedia({media:'print'});
  await page.goto(base+'#fan/P1');
  assert.equal(await page.locator('.tools').isVisible(),false);
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
