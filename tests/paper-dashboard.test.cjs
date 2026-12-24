const {test}=require('node:test');
const assert=require('node:assert/strict');
const p=require('../site/paper-dashboard.js');
const cities={KDEN:{city:'Denver',tz:'America/Denver'}};
const row=(over={})=>({snap_utc:'2026-12-24T14:00+00:00',target_date:'2026-12-24',ticker:'T',
  station:'KDEN',side:'high',lo:'50',hi:'51',our_p:'.2',yes_bid:'.3',yes_ask:'.39',
  bet:'NO',entry:'.66',fee:'.02',edge:'.12',result:'no',pnl:'.32',...over});
const approx=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
test('side-specific likelihood and immutable historical outcome',()=>{
  const r=row();
  approx(p.modelHit(r),.8);
  approx(p.marketHit(r),.655);
  approx(p.blendHit(r),.7275);
  const s=p.summarize([r,row({ticker:'OPEN',result:'',pnl:''})],cities);
  assert.equal(s.bets.length,2);assert.equal(s.open,1);assert.equal(s.wins,1);
  approx(s.pnl,.32);approx(s.cost,.68);approx(s.hit,.8);
  assert.equal(s.bands[3].n,1);assert.equal(s.bands[3].actual,1);
});
test('pre-cutoff paired calibration chooses earliest eligible ticker',()=>{
  const r=row();
  const sample=[row({snap_utc:'2026-12-24T15:30+00:00',our_p:'.9'}),r,
    row({ticker:'LATE',snap_utc:'2026-12-24T16:00+00:00'}),
    row({ticker:'LOW',side:'low'}),row({ticker:'WIDE',yes_ask:'.55'}),
    row({ticker:'BAD',yes_ask:'.2'}),row({ticker:'MISSING',our_p:''}),
    row({ticker:'UNSETTLED',result:'',pnl:''}),row({ticker:'ZONE',snap_utc:'2026-12-24T14:00:00'})];
  const s=p.brier(p.firstPairs(sample,cities));assert.equal(s.n,1);
  approx(s.model,.04);approx(s.market,.345**2);approx(s.blend,(.2725)**2);
});
test('fresh signals require quality, correct local cutoff, and unexpired fresh quote',()=>{
  const r=row({result:'',pnl:''});
  assert.equal(p.freshness(r,Date.parse('2026-12-24T14:30Z'),cities),true);
  assert.equal(p.freshness(r,Date.parse('2026-12-24T16:00Z'),cities),false);
  assert.equal(p.freshness(r,Date.parse('2026-12-24T13:59Z'),cities),false);
  assert.equal(p.freshness(row({result:'',pnl:'',snap_utc:'2026-12-24T12:00Z'}),Date.parse('2026-12-24T14:01Z'),cities),false);
  assert.equal(p.freshness(row(),Date.parse('2026-12-24T14:30Z'),cities),false);
});
test('CSV parser rejects missing or partial data, handles CRLF',()=>{
  const r=row(),keys=Object.keys(r),csv=keys.join(',')+'\r\n'+Object.values(r).join(',')+'\r\n';
  assert.deepEqual(p.parseCSV(csv),[r]);assert.throws(()=>p.parseCSV('error page'));assert.throws(()=>p.parseCSV(keys.join(',')+'\n1,2'));
});
test('historical and prospective metrics are separated and empty safe',()=>{
  const report=p.summarize([row(),row({ticker:'NEW',snap_utc:'2026-12-25T14:00+00:00',target_date:'2026-12-25'})],cities);
  assert.equal(report.historical.n,1);assert.equal(report.prospective.n,1);
  const empty=p.summarize([],cities);assert.equal(empty.historical.model,null);assert.equal(empty.pnl,null);
});

test('dashboard render: captured signals, controls, and fetch failure',async()=>{
  // A lightweight DOM stand-in tests render state even on CI without Chromium.
  class Element {
    constructor(){this.value='';this.hidden=false;this.listeners={};this._html='';this.textContent='';this.options=[];}
    set innerHTML(s){this._html=s;this.options=[...s.matchAll(/<option value="([^"]*)"/g)].map(m=>({value:m[1]}));if(this.options.length&&!this.options.some(o=>o.value===this.value))this.value=this.options[0].value;}
    get innerHTML(){return this._html;}
    addEventListener(t,fn){this.listeners[t]=fn;}
    emit(t){return this.listeners[t]?.();}
  }
  const nodes=new Map();
  const el=new Element();el.querySelector=s=>{if(!nodes.has(s))nodes.set(s,new Element());return nodes.get(s);};
  const get=s=>el.querySelector(s);
  get('.paper-view').value='fresh';get('.paper-sort').value='edge';
  const r=row({result:'',pnl:''}),csv=Object.keys(r).join(',')+'\n'+Object.values(r).join(',')+'\n';
  let fail=false,now=Date.parse('2026-12-24T14:30Z');
  const dashboard=p.mount({element:el,cities:[{station:'KDEN',...cities.KDEN}],
    now:()=>now,fetcher:async()=>({ok:!fail,status:503,text:async()=>csv})});
  await new Promise(resolve=>setImmediate(resolve));
  assert.match(get('.paper-signals').innerHTML,/Fresh paper signal/);
  assert.match(get('.paper-signals').innerHTML,/Experimental blend/);
  assert.match(get('.paper-signals').innerHTML,/80%/);
  assert.equal(get('.paper-content').hidden,false);
  now=Date.parse('2026-12-24T16:01Z');dashboard.renderSignals();
  assert.match(get('.paper-signal-status').textContent,/No fresh suggestions/);
  get('.paper-view').value='latest';get('.paper-view').emit('change');
  assert.match(get('.paper-signals').innerHTML,/Awaiting settlement/);
  assert.match(get('.paper-signal-status').textContent,/historical quotes/);
  fail=true;await dashboard.refresh();
  assert.equal(get('.paper-content').hidden,false);
  assert.match(get('.paper-status').textContent,/Couldn't refresh/);
  assert.match(get('.paper-signals').innerHTML,/Awaiting settlement/);
  fail=false;await dashboard.refresh();
  assert.doesNotMatch(get('.paper-status').textContent,/Couldn't refresh/);
});

test('first load failure shows no picks',async()=>{
  const nodes=new Map(),mk=()=>({value:'',hidden:true,textContent:'',innerHTML:'',addEventListener(){}});
  const el=mk();el.querySelector=k=>{if(!nodes.has(k))nodes.set(k,mk());return nodes.get(k);};
  p.mount({element:el,cities:[],fetcher:async()=>({ok:false,status:503})});
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(el.querySelector('.paper-content').hidden,true);
  assert.match(el.querySelector('.paper-status').textContent,/unavailable/);
});

test('new highs odds are scored only on highs that have them',()=>{
  const s=p.summarize([row({shadow_p:'.1'}),row({ticker:'OLD'}),row({ticker:'L',side:'low',shadow_p:'.1',snap_utc:'2026-12-24T08:00+00:00'})],cities).newHighs;
  assert.equal(s.n,1);assert.equal(s.days,1);approx(s.current,.04);approx(s.next,.01);approx(s.market,.345**2);
  assert.equal(p.summarize([],cities).newHighs.next,null);
});
