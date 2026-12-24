/* Read-only paper-trading dashboard. No broker credentials, no orders.
   The experimental blend is fixed at 50/50; the existing strategy is untouched. */
(function (root) {
  'use strict';
  const SOURCE = 'https://raw.githubusercontent.com/Rockinthemkicks/temp_predict/paper-log/paper_log.csv';
  const PROSPECTIVE = Date.parse('2026-12-25T00:00:00Z');
  const MAX_AGE = 2 * 60 * 60 * 1000;
  const MAX_SPREAD = .10;
  const CUTOFF = {high:9, low:3};
  const $ = (root, selector) => root.querySelector(selector);
  const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const number = v => v === '' || v == null || !Number.isFinite(Number(v)) ? null : Number(v);
  const probability = v => { const n=number(v); return n != null && n>=0 && n<=1 ? n : null; };
  const average = arr => arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : null;
  const percent = (n, digits=0) => n == null ? '—' : (n*100).toFixed(digits)+'%';
  const points = n => n == null ? '—' : (n>=0?'+':'−')+Math.abs(n*100).toFixed(1)+' pp';
  const dollars = n => n == null ? '—' : (n<0?'−':'')+'$'+Math.abs(n).toFixed(2);
  const cents = n => n == null ? '—' : (n*100).toFixed(1).replace(/\.0$/,'')+'¢';
  const score = n => n == null ? '—' : n.toFixed(4);
  const validResult = r => r.result==='yes'||r.result==='no';
  const isBet = r => r.bet==='YES'||r.bet==='NO';
  const marketYes = r => {
    const bid=probability(r.yes_bid),ask=probability(r.yes_ask);
    return bid!=null&&ask!=null&&ask>=bid?(bid+ask)/2:null;
  };
  const sideProb = (r,p) => p==null?null:r.bet==='NO'?1-p:p;
  const modelHit = r => sideProb(r,probability(r.our_p));
  const marketHit = r => sideProb(r,marketYes(r));
  const blendHit = r => {
    const p=modelHit(r),m=marketHit(r); return p==null||m==null?null:(p+m)/2;
  };
  const realized = r => isBet(r)&&validResult(r)&&number(r.pnl)!=null;
  const won = r => validResult(r) && r.bet.toLowerCase()===r.result;
  const ts = r => /(?:Z|[+-]\d{2}:\d{2})$/.test(r.snap_utc||'')?Date.parse(r.snap_utc):NaN;
  const dateRE = /^\d{4}-\d{2}-\d{2}$/;

  function parseCSV(text) {
    const rows=[];let row=[],field='',quoted=false;
    for(let i=0;i<text.length;i++){
      const c=text[i];
      if(quoted){if(c==='"'){if(text[i+1]==='"'){field+='"';i++;}else quoted=false;}else field+=c;}
      else if(c==='"')quoted=true;
      else if(c===','){row.push(field);field='';}
      else if(c==='\n'){row.push(field);rows.push(row);row=[];field='';}
      else if(c!=='\r')field+=c;
    }
    if(quoted)throw new Error('Incomplete paper log');
    if(field||row.length){row.push(field);rows.push(row);}
    const header=(rows.shift()||[]).map((v,i)=>i===0?v.replace(/^\uFEFF/,''):v);
    const required=['snap_utc','target_date','ticker','station','side','lo','hi','our_p','yes_bid','yes_ask','bet','entry','fee','edge','result','pnl'];
    if(required.some(k=>!header.includes(k)))throw new Error('Paper log columns missing');
    const body=rows.filter(r=>r.length>1);
    if(body.some(r=>r.length!==header.length))throw new Error('Incomplete paper log row');
    return body.map(r=>Object.fromEntries(header.map((key,i)=>[key,r[i]])));
  }

  function beforeCutoff(r, time, cities) {
    const tz=cities[r.station]?.tz,cutoff=CUTOFF[r.side];
    if(!tz||cutoff==null||!Number.isFinite(time)||!dateRE.test(r.target_date||''))return false;
    try{
      const parts=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',hourCycle:'h23'}).formatToParts(new Date(time)).map(p=>[p.type,p.value]));
      const local=parts.year+'-'+parts.month+'-'+parts.day;
      return local<r.target_date||(local===r.target_date&&+parts.hour<cutoff);
    }catch(e){return false;}
  }
  function eligible(r,cities){
    const bid=probability(r.yes_bid),ask=probability(r.yes_ask),p=probability(r.our_p);
    return r.ticker&&p!=null&&bid!=null&&ask!=null&&ask>=bid&&ask-bid<=MAX_SPREAD&&beforeCutoff(r,ts(r),cities);
  }
  function firstPairs(rows,cities){
    const first=new Map();
    for(const r of rows){
      if(!validResult(r)||!eligible(r,cities))continue;
      const old=first.get(r.ticker);
      if(!old||ts(r)<ts(old))first.set(r.ticker,r);
    }
    return [...first.values()];
  }
  function brier(rows) {
    const n=rows.length,err=(p,r)=>(p-(r.result==='yes'?1:0))**2;
    return {n,high:rows.filter(r=>r.side==='high').length,
      model:average(rows.map(r=>err(probability(r.our_p),r))),
      market:average(rows.map(r=>err(marketYes(r),r))),
      blend:average(rows.map(r=>err((probability(r.our_p)+marketYes(r))/2,r)))};
  }
  // Test odds for highs (shadow_odds.py), scored on the same first eligible quotes. Never used for bets.
  function newHighs(pairs) {
    const s=pairs.filter(r=>r.side==='high'&&probability(r.shadow_p)!=null),err=f=>average(s.map(r=>(f(r)-(r.result==='yes'?1:0))**2));
    return {n:s.length,days:new Set(s.map(r=>r.target_date)).size,current:err(r=>probability(r.our_p)),next:err(r=>probability(r.shadow_p)),market:err(marketYes)};
  }
  const BANDS=[[0,.25],[.25,.50],[.50,.75],[.75,1.01]];
  const bandOf=p=>p==null?-1:BANDS.findIndex(([lo,hi])=>p>=lo&&p<hi);
  const bandLabel=i=>['0–24%','25–49%','50–74%','75–100%'][i]||'—';
  function summarize(rows,cities) {
    const bets=rows.filter(isBet), settled=bets.filter(realized);
    const wins=settled.filter(won).length,pnl=settled.reduce((s,r)=>s+number(r.pnl),0);
    const allCosts=settled.every(r=>number(r.entry)!=null&&number(r.fee)!=null);
    const cost=allCosts?settled.reduce((s,r)=>s+number(r.entry)+number(r.fee),0):null;
    const pairs=firstPairs(rows,cities);
    const bands=BANDS.map((_,i)=>{
      const b=settled.filter(r=>bandOf(modelHit(r))===i);
      return {i,n:b.length,actual:average(b.map(r=>won(r)?1:0)),predicted:average(b.map(modelHit))};
    });
    return {bets,settled,wins,losses:settled.length-wins,open:bets.length-settled.length,
      pnl:settled.length?pnl:null,cost:settled.length?cost:null,roi:cost>0?pnl/cost:null,
      hit:average(settled.map(modelHit).filter(x=>x!=null)),
      historical:brier(pairs.filter(r=>ts(r)<PROSPECTIVE)),
      prospective:brier(pairs.filter(r=>ts(r)>=PROSPECTIVE)),bands,newHighs:newHighs(pairs),
      latest:rows.reduce((m,r)=>Number.isFinite(ts(r))?Math.max(m,ts(r)):m,0)};
  }

  function freshness(r,now,cities) {
    return isBet(r)&&!validResult(r)&&eligible(r,cities)&&now>=ts(r)&&now-ts(r)<=MAX_AGE&&beforeCutoff(r,now,cities);
  }
  function bracket(r) {
    const lo=number(r.lo),hi=number(r.hi);
    return lo==null&&hi==null?'Range unavailable':lo==null?hi+'°F or below':hi==null?lo+'°F or above':lo===hi?lo+'°F':lo+'–'+hi+'°F';
  }
  function formatTime(x){return x?new Date(x).toLocaleString(undefined,{month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'}):'—';}

  function mount({element,cities,fetcher=globalThis.fetch,now=Date.now,source=SOURCE}) {
    if(!element)return {refresh:()=>Promise.resolve()};
    const cityMap=Object.fromEntries(cities.map(c=>[c.station,c]));
    const name=r=>cityMap[r.station]?.city||r.station;
    const signalHTML=(r,active,bands)=>{
      const p=modelHit(r),m=marketHit(r),blend=blendHit(r),entry=number(r.entry),fee=number(r.fee);
      const edge=blend!=null&&entry!=null&&fee!=null?blend-entry-fee:null;
      const b=bands[bandOf(p)],state=realized(r)?(won(r)?'Won':'Lost'):active?'Fresh paper signal':'Awaiting settlement';
      return '<article class="paper-signal">'+
        '<div class="paper-signal-head"><div><strong>'+esc(name(r))+'</strong><div class="paper-muted">'+esc(r.target_date)+' · '+esc(r.side.toUpperCase())+' · '+esc(r.station)+'</div></div><span class="paper-state">'+esc(state)+'</span></div>'+
        '<div class="paper-selection"><span class="paper-direction">'+esc(r.bet)+'</span> '+esc(bracket(r))+'</div>'+
        '<div class="paper-prob-head"><span>Model hit probability</span><strong>'+percent(p)+'</strong></div>'+
        '<div class="paper-meter" role="img" aria-label="Model hit probability '+esc(percent(p))+'"><span style="width:'+((p??0)*100)+'%"></span></div>'+
        '<div class="paper-compare"><div><span>Market at capture</span><b>'+percent(m)+'</b></div><div><span>Experimental blend</span><b>'+percent(blend)+'</b></div></div>'+
        '<div class="paper-muted">Captured entry '+cents(entry)+' · assumed fee '+cents(fee)+' · raw edge '+points(number(r.edge))+' · experimental edge '+points(edge)+'</div>'+
        '<div class="paper-muted">'+(b?.n?('Observed hit rate in this raw-probability band: '+percent(b.actual)+' ('+b.n+' settled; '+bandLabel(b.i)+').'):'No settled trades in this probability band yet.')+'</div>'+
        '<div class="paper-muted">Captured '+esc(formatTime(ts(r)))+(realized(r)?' · paper P/L '+dollars(number(r.pnl)):'')+'</div></article>';
    };
    const scoreTable=(label,s)=>'<div class="paper-score"><div><strong>'+esc(label)+'</strong><span>'+s.n+' settled · '+s.high+' high / '+(s.n-s.high)+' low</span></div><dl><div><dt>Raw model</dt><dd>'+score(s.model)+'</dd></div><div><dt>50/50 blend</dt><dd>'+score(s.blend)+'</dd></div><div><dt>Market</dt><dd>'+score(s.market)+'</dd></div></dl></div>';
    element.innerHTML=
      '<div class="paper-top"><div><h2 id="paper-title">Paper trading lab</h2><div class="paper-muted">Temperature-market simulations · No real orders</div></div><button class="paper-refresh" type="button">Refresh paper data</button></div>'+
      '<p class="paper-status" role="status">Loading logged paper trades…</p>'+
      '<div class="paper-content" hidden>'+
      '<div class="paper-kpis"></div>'+
      '<details class="paper-panel" open><summary>Probability accuracy</summary><p class="paper-muted">Pre-cutoff, first eligible quote per settled bracket. Brier: lower is better. The fixed 50/50 blend is experimental; it does not select or place trades.</p><div class="paper-scores"></div><p class="paper-muted">Historical = before Dec 25 UTC; prospective = Dec 25 UTC onward. These data are correlated across brackets; a larger independent sample is needed to establish an edge.</p></details>'+
      '<details class="paper-panel"><summary>Hit-rate calibration</summary><p class="paper-muted">Raw probability of the selected YES/NO side vs its actual paper-trade win rate. Small samples are noisy.</p><div class="paper-bands"></div></details>'+
      '<div class="paper-picks"><div class="paper-subhead"><h3>Suggested paper bets</h3><p class="paper-muted">Only the existing strategy’s captured suggestions. No live quote or guaranteed outcome.</p></div>'+
      '<div class="paper-controls"><label>View<select class="paper-view"><option value="fresh">Fresh suggestions</option><option value="latest">Latest recorded picks</option><option value="history">All recorded picks</option></select></label>'+
      '<label>City<select class="paper-city"><option value="">All cities</option></select></label>'+
      '<label>Sort<select class="paper-sort"><option value="edge">Raw edge</option><option value="prob">Model hit probability</option><option value="newest">Most recent</option></select></label></div>'+
      '<p class="paper-signal-status paper-muted" role="status"></p><div class="paper-signals"></div><button type="button" class="paper-more" hidden>Show more</button>'+
      '</div><p class="paper-muted">Prices and fees are snapshot estimates from the <a href="https://github.com/Rockinthemkicks/temp_predict/blob/paper-log/paper_log.csv" target="_blank" rel="noopener">paper-trade log</a>. Fresh suggestions expire after 2 hours or the local trading cutoff (high 9 AM, low 3 AM), whichever comes first.</p></div>';
    const $e=s=>$(element,s),status=$e('.paper-status'),content=$e('.paper-content');
    let rows=[],stats=null,limit=12,busy=false,failed='',loadedAt=0;
    const renderSignals=()=>{
      if(!stats)return;
      const current=now(),view=$e('.paper-view').value,station=$e('.paper-city').value,sort=$e('.paper-sort').value;
      let list=stats.bets.filter(r=>!station||r.station===station);
      if(view==='fresh')list=list.filter(r=>freshness(r,current,cityMap));
      if(view==='latest'){
        const last=list.reduce((m,r)=>Number.isFinite(ts(r))?Math.max(m,ts(r)):m,0);
        list=list.filter(r=>ts(r)===last);
      }
      list.sort((a,b)=>sort==='edge'?(number(b.edge)??-Infinity)-(number(a.edge)??-Infinity):sort==='prob'?(modelHit(b)??-1)-(modelHit(a)??-1):ts(b)-ts(a));
      $e('.paper-signal-status').textContent=list.length?list.length+' '+(view==='fresh'?'fresh paper signals':'recorded paper picks (historical quotes; not live recommendations)'):
        view==='fresh'?'No fresh suggestions. Choose Latest recorded picks to inspect historical signals.':'No matching recorded picks.';
      $e('.paper-signals').innerHTML=list.slice(0,limit).map(r=>signalHTML(r,view==='fresh',stats.bands)).join('');
      $e('.paper-more').hidden=list.length<=limit;
      const age=stats.latest?current-stats.latest:null;
      status.textContent=stats.latest?'Latest logged snapshot: '+formatTime(stats.latest)+(age>MAX_AGE?' · stale for suggestions':' · captured quotes, not live prices'):'No snapshots recorded yet.';
      if(failed)status.textContent="Couldn't refresh ("+failed+'); showing data loaded '+formatTime(loadedAt)+'. '+status.textContent;
    };
    function render(){
      stats=summarize(rows,cityMap);
      const s=stats,rate=s.settled.length?s.wins/s.settled.length:null;
      const kpi=(label,value,desc)=>'<div class="paper-kpi"><span>'+esc(label)+'</span><strong>'+esc(value)+'</strong><small>'+esc(desc)+'</small></div>';
      $e('.paper-kpis').innerHTML=[kpi('Paper win rate',percent(rate,1),s.wins+' won · '+s.losses+' lost'),kpi('Settled trades',s.settled.length,s.open+' awaiting settlement'),kpi('Simulated P/L',dollars(s.pnl),percent(s.roi,1)+' return after assumed fees'),kpi('Mean raw hit estimate',percent(s.hit,1),'Compare with actual win rate')].join('');
      $e('.paper-scores').innerHTML=scoreTable('Historical replay',s.historical)+scoreTable('Prospective evaluation',s.prospective)+
        '<div class="paper-score"><div><strong>New highs odds (test)</strong><span>'+s.newHighs.n+' settled · '+s.newHighs.days+' days · not used for bets</span></div><dl><div><dt>Current odds</dt><dd>'+score(s.newHighs.current)+'</dd></div><div><dt>New odds</dt><dd>'+score(s.newHighs.next)+'</dd></div><div><dt>Market</dt><dd>'+score(s.newHighs.market)+'</dd></div></dl></div>';
      $e('.paper-bands').innerHTML='<table class="paper-calibration"><thead><tr><th>Probability band</th><th>Settled</th><th>Predicted</th><th>Hit rate</th></tr></thead><tbody>'+s.bands.map(b=>'<tr><td>'+bandLabel(b.i)+'</td><td>'+b.n+'</td><td>'+percent(b.predicted)+'</td><td>'+percent(b.actual)+'</td></tr>').join('')+'</tbody></table>';
      const city=$e('.paper-city'),old=city.value;
      city.innerHTML='<option value="">All cities</option>'+[...new Set(s.bets.map(r=>r.station))].sort((a,b)=>(cityMap[a]?.city||a).localeCompare(cityMap[b]?.city||b)).map(st=>'<option value="'+esc(st)+'">'+esc(cityMap[st]?.city||st)+'</option>').join('');
      if([...city.options].some(o=>o.value===old))city.value=old;
      content.hidden=false;renderSignals();
    }
    async function refresh(){
      if(busy)return;
      busy=true;$e('.paper-refresh').disabled=true;
      status.textContent='Loading logged paper trades…';
      try{
        const resp=await fetcher(source,{cache:'no-cache'});
        if(!resp.ok)throw new Error('HTTP '+resp.status);
        rows=parseCSV(await resp.text());failed='';loadedAt=now();render();
      }catch(err){
        // Keep what was already loaded; picks still expire on their own clock.
        if(stats){failed=err?.message||'no connection';renderSignals();}
        else status.textContent='Paper-trading data unavailable. No recommendations shown. '+(err?.message||'');}
      finally{busy=false;$e('.paper-refresh').disabled=false;}
    }
    for(const cl of ['.paper-view','.paper-city','.paper-sort'])$e(cl).addEventListener('change',()=>{limit=12;renderSignals();});
    $e('.paper-more').addEventListener('click',()=>{limit+=12;renderSignals();});
    $e('.paper-refresh').addEventListener('click',refresh);
    refresh();
    return {refresh,renderSignals};
  }

  const api={parseCSV,beforeCutoff,eligible,firstPairs,brier,summarize,modelHit,marketHit,blendHit,freshness,mount};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.PaperDashboard=api;
})(typeof window!=='undefined'?window:globalThis);
