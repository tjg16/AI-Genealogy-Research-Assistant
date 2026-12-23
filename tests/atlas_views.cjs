// Unit-test rendered markup without a browser, a server or network access.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(process.argv[2], 'utf8');
const input = html.split('id="records" type="application/json">')[1].split('</script>')[0];
const elements = new Map();
function get(selector) {
  if (!elements.has(selector)) elements.set(selector, {
    innerHTML:'', textContent:'', clientWidth:960, scrollWidth:1000, value:'', focus(){}
  });
  return elements.get(selector);
}
get('#records').textContent=input;
let render;
const context = {clearInterval(){},
  location:{hash:''},
  document:{querySelector:get,querySelectorAll:()=>[]},
  window:{scrollTo(){},addEventListener(event,fn){render=fn}}
};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
const open=hash=>{context.location.hash=hash;render();return get('main').innerHTML};
assert.match(open('#tree/P1'), /href="#person\/P4"/);
assert.match(open('#tree/P1'), /href="#person\/P9"/);
assert.match(open('#fan/P1'), /href="#person\/P7"/);
get('#depth').onchange({target:{value:4}});
assert.ok((get('main').innerHTML.match(/<path /g)||[]).length >= 30);
for(const p of JSON.parse(input).people)assert.ok(open('#person/'+p.id).includes('Person · '+p.id));
const profile=open('#person/P1');
assert.match(profile,/Sketchbook/);
assert.match(profile,/File unavailable/);
assert.match(profile,/Portrait%20One.jpg/);
assert.match(profile,/Family%20Register.pdf/);
assert.ok(!profile.includes('<em>unsafe</em>'));
assert.match(open('#person/P2'),/Family%20Register.pdf/);
assert.match(open('#map/P1'),/Boston/);
assert.doesNotMatch(get('main').innerHTML,/Lyon/);
assert.match(get('#mapbox').innerHTML,/data-to="1"/);
assert.match(open('#map'),/Lyon/);
assert.match(get('#mapbox').innerHTML,/href="#land"/);
get('#world').onclick();
assert.match(get('#mapbox').innerHTML,/0 0 360 180/);
open('#people');
get('#search').value='emile';
get('#search').oninput();
assert.match(get('main .grid').innerHTML,/Émile/);
assert.doesNotMatch(get('main .grid').innerHTML,/Marion/);
assert.match(open('#person/REMOVED'),/Profile unavailable/);
assert.match(open('#timeline'),/1940/);
assert.match(open('#timeline/P1'),/Montréal/);
assert.doesNotMatch(get('main').innerHTML,/Lyon/);
get('#period').onchange({target:{value:'Marriage'}});
assert.match(get('#history').innerHTML,/Noah Lake/);
assert.doesNotMatch(get('#history').innerHTML,/1914/);
assert.match(open('#sources'),/Sketchbook/);
assert.match(open('#sources/S1'),/Page 4/);
assert.match(open('#person/P1'),/#sources\/S1/);
open('#people');get('#search').value='Boston';get('#search').oninput();
assert.match(get('main .grid').innerHTML,/June Lake/);
assert.match(open('#tree/P1'),/Life timeline/);
assert.match(open('#families'),/June Lake/);
assert.match(open('#tree/P1'),/Grandparent/);
assert.match(open('#tree/P1'),/Hide parents of Arthur Vale/);
assert.match(open('#tree/P1'),/Zoom in/);
assert.match(open('#person/P1'),/Clara Vale married .*Noah Lake/);
assert.match(open('#person/P1'),/View &amp; compare/);
assert.match(open('#book'),/Source register/);
assert.equal((get('main').innerHTML.match(/class="chapter"/g)||[]).length,10);
assert.match(open('#map/P1'),/Play residences/);
get('#backStop').onclick();
assert.match(get('#stopName').textContent,/1931/);
get('#forwardStop').onclick();
assert.match(get('#stopName').textContent,/1950/);
assert.match(get('#mapbox').innerHTML,/class="track"/);
assert.doesNotMatch(open('#map/P2'),/Play residences/);
assert.equal(vm.runInNewContext(`stopsFor({id:'P1',residences:[
 {date:'ABT 1900',lat:1,lon:2},{date:'1910',lat:1,lon:2},{date:'1910',lat:2,lon:3},
 {date:'2 FEB 1911',lat:3,lon:4},{date:'1912'}]}).length`,context),1);
assert.match(open('#map'),/All events with places/);
const mapMarkup=()=>get('#mapbox').innerHTML;
assert.match(mapMarkup(),/class="nation"/);
assert.match(mapMarkup(),/class="province"/);
assert.match(mapMarkup(),/Montréal, Canada/);
assert.match(mapMarkup(),/1931 · 2 people/);
get('#lines').onchange({target:{checked:false}});
assert.ok(!mapMarkup().includes('class="nation"'));
get('#names').onchange({target:{checked:false}});
assert.ok(!mapMarkup().includes('class="geo-country"'));
get('#layer').onchange({target:{value:'BIRT'}});
assert.match(get('main').innerHTML,/Coordinates pending/);
assert.doesNotMatch(get('main').innerHTML,/Play residences/);
open('#map/P1');
get('#backStop').onclick();
assert.match(get('#inspector').innerHTML,/Montréal/);
get('#forwardStop').onclick();
assert.match(get('#inspector').innerHTML,/Boston/);
