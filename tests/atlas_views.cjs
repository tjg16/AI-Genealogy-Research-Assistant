// Unit-test rendered markup without a browser, a server or network access.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(process.argv[2], 'utf8');
const input = html.split('id="records" type="application/json">')[1].split('</script>')[0];
const elements = new Map();
function get(selector) {
  if (!elements.has(selector)) elements.set(selector, {
    innerHTML:'', textContent:'', clientWidth:960, scrollWidth:1000, value:'', scrollIntoView(){}, focus(){}
  });
  return elements.get(selector);
}
get('#records').textContent=input;
get('#worldHistory').textContent=JSON.stringify([['Europe',18500101,18851231,'Fixture',[[[4,45],[5,46]]]]]);
get('#jurisdictions').textContent=html.split('id="jurisdictions" type="application/json">')[1].split('</script>')[0];
let render;
const context = {clearInterval(){},clearTimeout(){},
  location:{hash:''},
  document:{querySelector:get,querySelectorAll:()=>[]},
  window:{scrollTo(){},addEventListener(event,fn){render=fn}}
};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
const open=hash=>{context.location.hash=hash;render();return get('main').innerHTML};
// Interactive migration and booklet views stay usable without the network.
assert.match(open('#figures/P1'),/Family figures/);
assert.match(get('main').innerHTML,/1914 to 1955/);
for(let i=0;i<4;i++)get('[data-leaf="'+i+'"]').setAttribute=()=>{};
assert.match(open('#booklet/P1'),/Print or save PDF/);
get('[data-leaf="1"]').onclick();
assert.equal(get('#leaf0').hidden,true);
assert.equal(get('#leaf1').hidden,false);
assert.doesNotMatch(open('#person/P1').split('id="life-story"')[1].split('</article>')[0].split('<h3>')[0],/<div class="sub"/);
assert.match(open('#workshop'),/Photo workshop/);
assert.match(open('#migration/P1'),/Play migration/);
assert.match(get('main').innerHTML,/miles between stops/);
const measures=vm.runInNewContext(`(()=>{
 const p=people.get('P1');
 const a=life(p);
 const e={lat:1,lon:2,place:'X',date:'1931',tag:'CENS'};
 a.push({e});
 const ambiguous=migrationStops(p).some(q=>q.date==='1931');
 a.pop();
 return [ambiguous,Math.round(miles({lat:0,lon:179},{lat:0,lon:-179})),peers(people.get('P9')).length]
})()`,context);
assert.deepEqual([...measures],[false,138,0]);

assert.match(open('#desk'), /Research progress/);
assert.match(open('#desk'), /People audited/);
assert.doesNotMatch(open('#person/P1'), /progress-tag/);
assert.match(open('#tree/P1'), /href="#person\/P4"/);
assert.match(open('#tree/P1'), /href="#person\/P9"/);
assert.match(open('#fan/P1'), /href="#person\/P7"/);
const fanChart=()=>get('main').innerHTML.split('<svg class="fan"')[1].split('</svg>')[0],count=(text,re)=>(text.match(re)||[]).length;
// Open at the deepest recorded generation, with a segment per person and no blank ring.
assert.match(get('main').innerHTML,/<option selected>2<\/option>/);
assert.match(get('main').innerHTML,/<h1>Ancestors of Clara Vale<\/h1>/);
assert.equal(count(fanChart(),/class="seg"/g),7);
assert.equal(count(fanChart(),/class="fan-gap"/g),0);
assert.match(fanChart(),/1888–1971/);
get('#depth').onchange({target:{value:4}});
assert.equal(count(fanChart(),/class="fan-gap"/g),8);
assert.match(fanChart(),/Not recorded/);
get('#depth').onchange({target:{value:8}});
// Only the first missing ancestor on each line is outlined, whatever the depth.
assert.equal(count(fanChart(),/class="fan-gap"/g),8);assert.equal(count(fanChart(),/class="seg"/g),7);
assert.doesNotMatch(get('main').innerHTML,/fill="undefined"/);
assert.match(get('main').innerHTML,/Fit fan/);
for(const p of JSON.parse(input).people){
 const page=open('#person/'+p.id);
 assert.ok(!page.includes('Person · '+p.id));
 assert.match(page,/Life story/);
 assert.doesNotMatch(page,/No recorded events yet/);
}
const profile=open('#person/P1');
assert.doesNotMatch(profile,/<img class="avatar/);
vm.runInNewContext("media.get('M0').portrait='P1'",context);
assert.match(open('#tree/P1'),/class="card [^"]*" href="#person\/P1"><img class="avatar"/);
open('#people');
assert.match(get('main .grid').innerHTML,/href="#person\/P1"><img class="avatar"/);
assert.doesNotMatch(get('main .grid').innerHTML,/href="#person\/P2"><img class="avatar"/);

assert.match(profile,/Sketchbook/);
assert.match(profile,/File unavailable/);
assert.match(profile,/Portrait%20One.jpg/);
assert.match(profile,/Family%20Register.pdf/);
assert.match(profile,/class="document-preview"/);
assert.match(profile,/Preview &amp; zoom PDF/);
assert.match(profile,/data-photo="M0"/);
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
assert.match(open('#person/P1'),/Clara married .*Noah Lake/);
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
assert.match(mapMarkup(),/class="historic"/);
get('#era').onchange({target:{value:'modern'}});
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
assert.match(get('#eraNote').textContent,/1950-12-31/);
get('#nearby').onclick();
assert.ok(mapMarkup().includes('class="county"'));
get('#counties').onchange({target:{checked:false}});
assert.ok(!mapMarkup().includes('class="county"'));
get('#counties').onchange({target:{checked:true}});
get('#asOf').value='1840';
get('#era').onchange({target:{value:'manual'}});
assert.match(get('#eraNote').textContent,/1840-12-31/);
get('#era').onchange({target:{value:'modern'}});
assert.ok(mapMarkup().includes('Suffolk County'));
assert.ok(!mapMarkup().includes('class="historic"'));
const day=s=>vm.runInNewContext('boundaryDay('+JSON.stringify(s)+')',context);
assert.equal(day('FEB 1880'),18800229);
assert.equal(day('29 FEB 1900'),0);
assert.equal(day('ABT 1930'),0);
assert.equal(day('BET 1880 AND 1890'),0);
assert.equal(day('1 JAN 1850'),18500101);
const crypto=require('node:crypto');
const demo=fs.readFileSync(__dirname+'/../downloads/FamilyAtlas-Demo.html','utf8');
const [rounds,salt]=JSON.parse(demo.split('id="package" type="application/json">')[1].split('</script>')[0]);
const key=crypto.pbkdf2Sync('Vale-Demo-Test-2026',Buffer.from(salt,'base64'),rounds,32,'sha256');
const raw=Buffer.from(fs.readFileSync(__dirname+'/../downloads/boundaries.js','utf8').split('"')[1],'base64');
const reader=crypto.createDecipheriv('aes-256-gcm',key,raw.subarray(0,12));
reader.setAAD(Buffer.from('map'));
reader.setAuthTag(raw.subarray(-16));
const regions=JSON.parse(Buffer.concat([reader.update(raw.subarray(12,-16)),reader.final()])).jurisdictions;
vm.runInNewContext('jurisdictions.push(...extra)',{...context, jurisdictions:vm.runInNewContext('jurisdictions',context),extra:regions.filter(r=>r[1]==='Okaloosa')});
const florida=date=>vm.runInNewContext('boundaryRows('+date+',92,58,95,61).map(row=>row[1])',context);
assert.ok(!florida(19150906).includes('Okaloosa'));
assert.ok(florida(19150907).includes('Okaloosa'));
assert.ok(florida(18450302).includes('Florida Territory'));
assert.ok(florida(18450303).includes('Florida'));
assert.match(open('#desk/P1'),/Branch coverage/);
assert.match(open('#connections/P1'),/Hourglass/);
get('#from').value='P1';get('#to').value='P4';get('#to').onchange();
assert.match(get('#kin').innerHTML,/grandchild/);
get('#form').value='Descendants';get('#form').onchange();
assert.match(get('#lineage').innerHTML,/June Lake/);
assert.match(open('#person/P1'),/Document checklist/);
open('#map');
get('#split').onchange({target:{checked:true}});
assert.match(get('#modernPanel').innerHTML,/synchronized view/);
get('#density').onchange({target:{checked:true}});
assert.ok(mapMarkup().includes('#ca520e'));
get('#side').onchange({target:{value:'P2'}});
assert.ok(!mapMarkup().includes('Boston'));
open('#map');
get('#yearTrack').onchange({target:{value:'1'}});
assert.ok(mapMarkup().includes('Lyon'));
assert.ok(!mapMarkup().includes('Boston'));

assert.ok(mapMarkup().includes('class="international"'));
get('#era').onchange({target:{value:'modern'}});
assert.ok(!mapMarkup().includes('class="international"'));

// Welcome, composable family-line / birth-year filters and session favorites.
assert.match(open('#home'),/A few lives to explore/);
assert.match(get('main').innerHTML,/Choose a family branch/);
open('#people');get('#clearFilters').onclick();
assert.match(open('#people/P2'),/Family line/);
assert.match(get('main .grid').innerHTML,/Jasper Vale/);
assert.match(get('main .grid').innerHTML,/June Lake/);
assert.doesNotMatch(get('main .grid').innerHTML,/Marion Roy/);
get('#clearFilters').onclick();
get('#bornFrom').value='1850';get('#bornThrough').value='1860';get('#bornFrom').oninput();
assert.match(get('main .grid').innerHTML,/Iris Ward/);
assert.doesNotMatch(get('main .grid').innerHTML,/Clara Vale/);
get('#bornThrough').value='1800';get('#bornThrough').oninput();
assert.match(get('#directoryStatus').textContent,/starting year/);
get('#clearFilters').onclick();
vm.runInNewContext("toggleFavorite('P7')",context);
assert.match(open('#favorites'),/Iris Ward/);
assert.match(get('main').innerHTML,/Browser storage is unavailable/);
open('#people');get('#onlyFavorites').checked=true;get('#onlyFavorites').onchange();
assert.match(get('main .grid').innerHTML,/Iris Ward/);
assert.doesNotMatch(get('main .grid').innerHTML,/Clara Vale/);
vm.runInNewContext("toggleFavorite('P7')",context);
assert.match(open('#favorites'),/Find someone to save/);
const span=date=>Array.from(vm.runInNewContext('birthSpan({events:[{tag:"BIRT",date:'+JSON.stringify(date)+'}]})',context)||[]);
assert.deepEqual(span('BET 1850 AND 1860'),[1850,1860]);
assert.deepEqual(span('BEF 1850'),[-Infinity,1849]);
assert.deepEqual(span('AFT 1850'),[1851,Infinity]);
assert.deepEqual(span('ABT 1850'),[1850,1850]);
assert.deepEqual(span('unknown'),[]);
assert.equal(vm.runInNewContext('sourceLink({url:"javascript:alert(1)"})',context),'');
assert.match(vm.runInNewContext('sourceLink({url:"https://www.findagrave.com/memorial/123"})',context),/View original source/);

// Lifelines keep missing dates open instead of inventing an end.
const lives=JSON.parse(vm.runInNewContext(`(()=>{
 const make=(id,events)=>{const p={id,names:[id],events};people.set(id,p);family.set(id,[]);origins.set(id,[]);personalRows.set(p,events.map(e=>({e,who:[p],label:e.tag})));return p};
 const range=lifeRange(make('LA',[{tag:'BIRT',date:'1900'},{tag:'RESI',date:'1930',place:'X'}]));
 const late=lifeRange(make('LB',[{tag:'DEAT',date:'ABT 1950'}]));
 const wrong=lifeRange(make('LC',[{tag:'BIRT',date:'1950'},{tag:'DEAT',date:'1900'}]));
 const p=make('LD',[{tag:'BIRT',date:'10 MAY 1900'}]);
 const none=lifeRange(make('LE',[]));
 const result=JSON.stringify({range,late,wrong,none,
  states:[1899,1920,1931].map(y=>stateAt(range,y)),before:stateAt(late,1940),
  exact:ageAt(p,{tag:'MARR',date:'9 MAY 1920'}),loose:ageAt(p,{tag:'MARR',date:'1920'})});
 for(const id of ['LA','LB','LC','LD','LE'])people.delete(id);
 return result;
})()`,context));
assert.deepEqual([lives.range.born,lives.range.died,lives.range.end],[1900,null,1930]);
assert.equal(lives.late.approx,true);assert.equal(lives.wrong,null);assert.equal(lives.none,null);
assert.deepEqual(lives.states,['later','living','unknown']);assert.equal(lives.before,'unknown');
assert.equal(lives.exact,'age 19');assert.equal(lives.loose,'age about 20');
assert.match(open('#lifelines/P1'),/data-life="P7"/);
assert.match(get('main').innerHTML,/Birth or death year not recorded/);
assert.match(open('#home'),/class="lifelines"/);
assert.match(open('#explore'),/Through the year/);
assert.match(open('#places'),/#place\/Boston%2C%20USA/);
assert.match(open('#place/Boston%2C%20USA'),/June Lake/);
assert.doesNotMatch(get('main').innerHTML,/Marion Roy/);
assert.match(open('#place/%E0%A4%A'),/Place not found/);
assert.match(open('#names'),/<strong>Vale<\/strong><span>3 people/);
assert.match(open('#calendar'),/recorded events have a full date/);
assert.match(open('#person/P1'),/no source linked/);
assert.match(get('main').innerHTML,/link shows where to look; it is not a measure of proof/);
const found=q=>JSON.parse(vm.runInNewContext('JSON.stringify(findMatches('+JSON.stringify(q)+'))',context));
assert.equal(found('emile')[0].href,'#person/P6');
assert.equal(found('1931')[0].href,'#lifelines/P1/1931');
assert.ok(found('boston').some(h=>h.kind==='Place'));
assert.deepEqual(found('zzzz'),[]);
assert.match(get('nav').innerHTML,/Research/);
assert.equal(vm.runInNewContext("showDate('BET 3 MAR 1850 AND ABT 1860')",context),'between 3 Mar 1850 and about 1860');
assert.doesNotMatch(html,/filter:invert/);

// Rich record context stays escaped and uncertainty markers remain intact.
const contextMarkup=vm.runInNewContext(`artifactInfo({id:'RICH',title:'Register',summary:'<b>unsafe</b>',keyFacts:['Name: Clara'],transcript:'Clara [?]',translation:'[illegible]',reference:'Volume 2',imageNumber:'12'})`,context);
assert.match(contextMarkup,/&lt;b&gt;unsafe&lt;\/b&gt;/);
assert.doesNotMatch(contextMarkup,/<b>unsafe/);
assert.match(contextMarkup,/Clara \[\?\]/);
assert.match(contextMarkup,/Volume 2/);
assert.match(contextMarkup,/Related documents/);
assert.match(open('#timeline/P1'),/timeline-story/);
get('#timelineMode').onchange({target:{value:'events'}});
assert.match(get('#history').innerHTML,/class="moment"/);
get('#timelineMode').onchange({target:{value:'stories'}});
assert.match(get('#history').innerHTML,/timeline-story/);
assert.match(open('#person/P4'),/Grandparent relative to Clara Vale/);
open('#tree/P4');
assert.match(open('#person/P4'),/Grandparent relative to Clara Vale/);
assert.match(open('#gaps/P1'),/First parent of/);
assert.match(get('main').innerHTML,/No specific collection has been selected yet/);
get('#gapDepth').onchange({target:{value:8}});
assert.match(get('main').innerHTML,/Generation 8/);
const graphChecks=vm.runInNewContext(`(()=>{
 const ids=['TR','TP','TQ','TG','TA','TC','TU'];
 for(const id of ids){const p={id,names:[id]};people.set(id,p);origins.set(id,[]);family.set(id,[])}
 function group(child,first,second){
  const f={id:'F'+child,husband:first,children:[{person:child,pedigree:'BIRTH'}]};if(second)f.wife=second;
  origins.set(child,[f]);for(const p of parents(f).filter(Boolean))family.get(p.id).push(f);return f;
 }
 const root=people.get('TR'),target=people.get('TA');target.sex='F';
 const f=group('TR','TP','TQ');group('TP','TG');group('TQ','TG');group('TA','TG');group('TC','TA');
 const aunt=relationship(target,root),cousin=relationship(people.get('TC'),root);
 const repeated=generationRows(root,2)[1];
 f.children[0].pedigree='ADOPTED';const adoptive=relationship(people.get('TP'),root);
 group('TG','TR');const cycle=generationRows(root,3)[2];
 return JSON.stringify({aunt,cousin,adoptive,known:repeated.known,distinct:repeated.distinct,blocked:cycle.blocked,unrelated:relationship(people.get('TU'),root)});
})()`,context);
const checks=JSON.parse(graphChecks);
assert.equal(checks.aunt,'aunt');
assert.match(checks.cousin,/1st cousin/);
assert.match(checks.adoptive,/adoptive links/);
assert.equal(checks.known,2);assert.equal(checks.distinct,1);assert.equal(checks.blocked,2);
assert.equal(checks.unrelated,'No recorded connection');

// Confirm that actual relatives beyond the fourth ancestor ring remain linked.
const deepFan=vm.runInNewContext(`(()=>{
 let previous=people.get('P1');
 for(let i=1;i<=8;i++){
  const next={id:'DEEP'+i,names:['Ancestor '+i]};
  const f={id:'DEEPF'+i,husband:next.id,children:[{person:previous.id}]};
  people.set(next.id,next);origins.set(previous.id,[f]);origins.set(next.id,[]);
  previous=next;
 }
 depth=8;
 return fan(people.get('P1'));
})()`,context);
assert.match(deepFan,/href="#person\/DEEP8"/);
assert.match(deepFan,/data-n="256"/);
const fanText=JSON.parse(vm.runInNewContext(`(()=>{
 const p=(n,birth,death)=>({id:'F',names:[n],events:[...(birth?[{tag:'BIRT',date:birth}]:[]),...(death?[{tag:'DEAT',date:death}]:[])]});
 return JSON.stringify({both:fanYears(p('A','BEF 1850','12 MAR 1901')),born:fanYears(p('A','BET 1850 AND 1855')),none:fanYears(p('A')),
  short:fanName(p('Ann /Vale/'),200,15,2).lines,two:fanName(p('Ann Louise /de la Croix/'),75,15,2).lines,initial:fanName(p('William Henry /Vale/'),90,15,1).lines,nickname:fanName(p('Edwin Arthur "Ned" /Vale/'),90,15,1).lines,curly:fanName(p('Edwin (Ned) Arthur /Vale/'),90,15,1).lines,suffix:fanName(p('Edwin Arthur Vale Jr.'),95,15,2).lines,clipped:fanName(p('Maximiliana /Featherstonehaugh/'),40,15,1).lines[0]});
})()`,context));
assert.deepEqual([fanText.both,fanText.born,fanText.none],['bef. 1850–1901','b. c. 1850','']);
assert.deepEqual(fanText.short,['Ann Vale']);assert.deepEqual(fanText.two,['Ann Louise','de la Croix']);
assert.deepEqual(fanText.initial,['William H. Vale']);assert.deepEqual([fanText.nickname,fanText.curly,fanText.suffix],[['Edwin A. Vale'],['Edwin A. Vale'],['Edwin Arthur','Vale Jr.']]);assert.ok(fanText.clipped.endsWith('…'));

// Pin notes leave the place name, while other remarks stay with it.
const placeCases=JSON.parse(vm.runInContext(`JSON.stringify(['Oak Township, Vale County (pin approximate, Hollis)',"Route 5, Milton (mother's address, pin approximate)",'Molino (pin approximate; obituary spells it Molina)','Owen precinct (Foshee), Vale County (pin approximate)','Leeds (Yorkshire)','Main St. [as printed]'].map(a=>[placeParts(a).label,placeParts(a).note]))`,context));
assert.deepEqual(placeCases,[['Oak Township, Vale County','Map pin is approximate (Hollis)'],["Route 5, Milton (mother's address)",'Map pin is approximate'],['Molino (obituary spells it Molina)','Map pin is approximate'],['Owen precinct (Foshee), Vale County','Map pin is approximate'],['Leeds (Yorkshire)',''],['Main St. [as printed]','']]);
// The story and the facts share one set of source numbers.
const shared=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const n=noteBook(),c={source:data.sources[0].id,page:'1'};return [n.marks([{citations:[c,c]}]).match(/>1</g).length,n.marks([{citations:[{...c,page:'2'}]}]).includes('>2<'),n.marks([{citations:[c]}]).includes('>1<'),n.list.length]})())`,context));
assert.deepEqual(shared,[1,true,true,2]);
