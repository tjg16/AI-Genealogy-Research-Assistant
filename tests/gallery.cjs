// Render only the checked-in, fictional demo on a CI runner.
const {chromium} = require('playwright');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
const fs=require('node:fs');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1360,height:930},deviceScaleFactor:1,colorScheme:'light',reducedMotion:'reduce',offline:true});
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  const base=pathToFileURL(resolve('downloads/FamilyAtlas-Demo.html')).href;
  fs.mkdirSync('gallery',{recursive:true});
  for(const [view,target] of [['tree/P1','.canvas'],['fan/P1','a[href="#person/P7"]'],['desk/P1','.desk'],['map','.geo-board']]){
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
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
