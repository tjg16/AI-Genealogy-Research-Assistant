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
const context = {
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
