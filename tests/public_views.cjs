// A public edition must not present research-desk controls or empty evidence notices.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8'),elements=new Map();
const block=id=>html.split('id="'+id+'" type="application/json">')[1].split('</script>')[0];
const get=key=>{if(!elements.has(key))elements.set(key,{innerHTML:'',textContent:'',value:'',clientWidth:900,scrollWidth:900,focus(){},scrollIntoView(){}});return elements.get(key)};
for(const id of ['records','worldHistory','jurisdictions'])get('#'+id).textContent=block(id);
let render;
const context={clearInterval(){},clearTimeout(){},location:{hash:''},document:{querySelector:get,querySelectorAll:()=>[]},window:{scrollTo(){},addEventListener(event,fn){render=fn}}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
const open=hash=>{context.location.hash=hash;render();return get('main').innerHTML};
const internal=/progress-tag|Document checklist|Generation gaps|no source linked|No source image|No linked files|Research stage/;
for(const hash of ['#home','#person/P1','#person/P2','#timeline','#explore','#lifelines/P1','#places','#names','#calendar','#figures/P1'])assert.doesNotMatch(open(hash),internal,hash);
assert.match(open('#desk'),/class="welcome"/);
assert.match(open('#gaps/P1'),/class="welcome"/);
assert.match(open('#sources'),/class="welcome"/);
assert.doesNotMatch(get('nav').innerHTML,/Research|Sources/);
assert.match(get('footer').textContent,/Records stay in the family archive/);
