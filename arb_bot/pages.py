"""HTML for the ArbBot website: shared style, home page, dashboard, models.

Design: premium dark glass — translucent panels with backdrop blur over a
deep navy gradient. Text tiers (--ink, --ink2, --ink3) all clear WCAG AA
on that background.

Dashboard structure: every list is one row anatomy ([figure] [market +
meta line] [actions]); a live arb is the same anatomy at ticket size.
Updates patch the DOM in place (morph) so focus and hover survive the
5-second refresh, and only state transitions are announced.
"""

STYLE = """<style>
 :root{
  /* --ink3 is the label/secondary tier: it must clear WCAG AA (4.5:1) on
     the page background, since it carries every column header and caption. */
  --ink:#eef3fb; --ink2:#a9b7d0; --ink3:#8496b3;
  --accent:#79b8ff; --accent-deep:#4f97ee; --accent-soft:rgba(121,184,255,.12);
  --pos:#3ddc97; --neg:#ff8a93; --warn:#e6b45c;
  --glass:rgba(255,255,255,.055); --glass-2:rgba(255,255,255,.095);
  --brd:rgba(255,255,255,.12); --brd-soft:rgba(255,255,255,.07);
 }
 :focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
 @media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;
   transition-duration:.01ms!important}
 }
 *{box-sizing:border-box}
 body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;color:var(--ink);
  background:
   radial-gradient(1100px 700px at 85% -10%, rgba(37,72,138,.55) 0%, transparent 60%),
   radial-gradient(900px 650px at -15% 110%, rgba(24,52,104,.5) 0%, transparent 55%),
   linear-gradient(180deg,#080d18 0%,#05080f 100%);
  background-attachment:fixed;
  min-height:100vh;-webkit-font-smoothing:antialiased}
 .blob{position:fixed;border-radius:50%;filter:blur(110px);opacity:.5;z-index:-1;pointer-events:none}
 .b1{width:560px;height:560px;background:#1c3d78;top:-180px;right:-130px}
 .b2{width:460px;height:460px;background:#251d5e;bottom:-160px;left:-110px}
 .wrap{max-width:1120px;margin:0 auto;padding:0 24px 72px}
 /* nav */
 nav{display:flex;align-items:center;gap:20px;flex-wrap:wrap;margin:20px 0 30px;
  background:var(--glass);backdrop-filter:blur(24px) saturate(1.4);
  border:1px solid var(--brd);border-radius:18px;padding:12px 20px;
  box-shadow:0 18px 50px rgba(2,6,16,.45), inset 0 1px 0 rgba(255,255,255,.10)}
 .brand{font-size:17px;font-weight:750;letter-spacing:-.02em;color:var(--ink);text-decoration:none}
 .brand em{font-style:normal;color:var(--accent)}
 .brand small{font-size:11px;font-weight:550;color:var(--ink3);margin-left:8px;letter-spacing:0}
 nav .links{display:flex;gap:16px;font-size:13.5px}
 nav .links a{color:var(--ink2);text-decoration:none;font-weight:550}
 nav .links a:hover,nav .links a.on{color:var(--accent)}
 .updated{font-size:12px;color:var(--ink2);margin-left:auto;display:flex;align-items:center;
  gap:8px;border:1px solid var(--brd-soft);border-radius:99px;padding:6px 13px;
  background:var(--glass-2);font-variant-numeric:tabular-nums;white-space:nowrap}
 .updated b{color:var(--ink);font-weight:650}
 .updated.stale{color:var(--warn);border-color:rgba(168,120,31,.4)}
 @keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
 .dot{width:7px;height:7px;border-radius:99px;background:var(--pos);
      animation:pulse 2s ease-in-out infinite;flex:none}
 .updated.stale .dot{background:var(--warn);animation:none}
 .dot.err{background:var(--neg);animation:none}
 /* panels + type */
 .panel{background:var(--glass);backdrop-filter:blur(24px) saturate(1.4);
  border:1px solid var(--brd);border-radius:22px;
  box-shadow:0 24px 60px rgba(2,6,16,.5), inset 0 1px 0 rgba(255,255,255,.10)}
 /* Heading scale. h2.lead marks the one section that answers the page's
    question; the rest stay quiet so the primary task reads as primary. */
 h1{font-size:26px;font-weight:750;letter-spacing:-.025em;margin:30px 0 4px;line-height:1.15}
 h1 + .sub{font-size:14px;color:var(--ink2);margin:0 0 4px;line-height:1.5}
 h2{font-size:14px;font-weight:650;color:var(--ink2);letter-spacing:-.01em;margin:40px 0 12px}
 h2.lead{font-size:19px;font-weight:700;color:var(--ink);letter-spacing:-.02em;margin:34px 0 14px}
 h2 small{font-weight:400;color:var(--ink3);font-size:12.5px}
 h2.lead small{font-size:13px}
 a{color:var(--accent)} .muted{color:var(--ink3)}
 .vh{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
  clip:rect(0 0 0 0);white-space:nowrap;border:0}
 .skip{position:absolute;left:-9999px;top:0;background:var(--accent);color:#04070d;
  padding:10px 16px;border-radius:0 0 10px 0;font-weight:650;z-index:50}
 .skip:focus{left:0;text-decoration:none}
 .pos{color:var(--pos)} .neg{color:var(--neg)}
 button.ghost,a.ghost{background:var(--glass-2);border:1px solid var(--brd);color:var(--ink2);
  border-radius:99px;padding:8px 16px;font-size:12.5px;cursor:pointer;font-family:inherit;
  font-weight:550;text-decoration:none;display:inline-block;transition:all .18s ease}
 button.ghost:hover,a.ghost:hover{border-color:var(--accent);color:var(--accent);
  text-decoration:none;background:rgba(121,184,255,.10)}
 /* Touch-sized targets: coarse pointers, and narrow viewports (which are
    overwhelmingly phones) so the rule is testable at emulated widths too. */
 @media (pointer:coarse),(max-width:700px){
  button.ghost,a.ghost,.seg button,.stakeIn,input[type=search]{min-height:44px}
  nav .links a{display:inline-block;padding:13px 6px}
  td.links a,.act a{display:inline-block;padding:12px 4px}
  .badge{min-height:36px;padding:9px 13px}
  input[type=checkbox]{width:22px;height:22px}
  .chk{gap:10px}
 }
 /* Compact the mobile nav: it was eating a fifth of the first screen. */
 @media (max-width:700px){
  nav{padding:10px 14px;gap:6px 10px;margin:14px 0 18px}
  nav .links{gap:6px;font-size:13.5px}
  .updated{margin-left:0;font-size:11px;padding:5px 10px;gap:6px}
  nav button.ghost{padding:8px 10px;font-size:11px;min-height:40px}
 }
 a.cta{display:inline-block;background:linear-gradient(180deg,#3570d4,#2a5bbb);color:#fff;
  font-weight:650;padding:12px 26px;border-radius:14px;text-decoration:none;font-size:15px;
  box-shadow:0 10px 26px rgba(2,6,16,.5), inset 0 1px 0 rgba(255,255,255,.22);
  transition:transform .18s ease,box-shadow .18s ease}
 a.cta:hover{transform:translateY(-1px);
  box-shadow:0 14px 32px rgba(2,6,16,.55), inset 0 1px 0 rgba(255,255,255,.22)}
 a.cta.sub{background:var(--glass-2);color:var(--accent);border:1px solid var(--brd);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
 .caution{font-size:12.5px;color:var(--warn);border:1px solid rgba(230,180,92,.28);
  border-radius:14px;padding:10px 16px;margin:0 0 8px;line-height:1.55;
  background:rgba(230,180,92,.07);backdrop-filter:blur(12px)}
 footer{color:var(--ink3);font-size:12.5px;line-height:1.7;margin-top:56px;
  border-top:1px solid var(--brd-soft);padding-top:18px}
 /* Nav status pill: the same glance answer on every page. */
 .w{color:var(--warn)}
 .updated b.pos{color:var(--pos)} .updated b.w{color:var(--warn)}
 body[data-state=arb] .updated{border-color:rgba(61,220,151,.42)}
 body[data-state=suspect] .updated{border-color:rgba(230,180,92,.38)}

 /* ── One row idiom, shared by every page ─────────────────────────────
        [figure]   [name + one meta line]   [actions]
    Read one row and you can read them all. */
 .rows{padding:2px 22px}
 .rows.flush{padding:0}
 .mrow{display:grid;grid-template-columns:6.25rem minmax(0,1fr) auto;gap:3px 18px;
  align-items:center;padding:13px 0;border-bottom:1px solid var(--brd-soft)}
 .rows>.mrow:last-child{border-bottom:none}
 .fig{font-size:17px;font-weight:750;letter-spacing:-.015em;line-height:1.1;
  font-variant-numeric:tabular-nums;white-space:nowrap}
 .fig small{display:block;font-size:11px;font-weight:600;color:var(--ink3);
  letter-spacing:0;margin-top:4px;white-space:normal;line-height:1.3}
 .fig .nz{color:var(--ink2)}
 .nm{font-size:13.5px;font-weight:550;line-height:1.4;color:var(--ink);overflow-wrap:anywhere}
 .meta{font-size:12px;color:var(--ink3);line-height:1.55;margin-top:3px}
 .meta b{color:var(--ink2);font-weight:650}
 .act{display:flex;gap:14px;align-items:center;justify-content:flex-end;
  white-space:nowrap;font-size:12.5px}
 .act a{font-weight:650;text-decoration:none}
 .act a:hover{text-decoration:underline}
 .none{margin:0;padding:16px 0;font-size:13px;color:var(--ink2)}
 @media(max-width:700px){
  .rows{padding:2px 16px}
  .mrow{grid-template-columns:4.75rem minmax(0,1fr);gap:2px 14px}
  .mrow>.act{grid-column:2;justify-content:flex-start;margin-top:6px}
  .mrow>.act:empty{display:none}
  .brand small{display:none}
  .updated .clk,.updated .uw{display:none}
 }
</style>"""

# Shared by Home and Models (the Dashboard keeps its richer version):
# formatting helpers and the nav pill, driven by the server's one verdict.
COMMON_JS = """
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pctS=e=>(e>=0?'+':'')+(e*100).toFixed(2)+'%';
function durTxt(ms){const s=Math.max(0,Math.round(ms/1000));
 if(s<60)return s+'s';const m=Math.floor(s/60);
 if(m<60)return m+'m '+(s%60)+'s';
 const h=Math.floor(m/60);if(h<48)return h+'h '+(m%60)+'m';
 return Math.floor(h/24)+'d '+(h%24)+'h';}
const lasts=ms=>ms<5e3?'a single scan':durTxt(ms);
/* An edge as a yearly return on the money tied up until settlement. */
function perYear(r){if(!r.closes||!r.cost)return '';
 const ms=Date.parse(r.closes)-Date.now();if(!(ms>864e5))return '';
 return '≈ '+(r.edge/r.cost*365*864e5/ms*100).toFixed(1)+'% a year';}
function startPill(every,onData){
 const box=document.getElementById('updated'),txt=document.getElementById('upd-text'),
  dot=document.getElementById('dot'),base=document.title;
 let last=null,clock='',lost=false;const S={st:'warming',n:0};
 function tick(){
  if(last===null){txt.textContent=lost?'connection lost, retrying…':'connecting…';return}
  const s=Math.max(0,Math.round((Date.now()-last)/1000)),stale=lost||s>Math.max(30,every/333);
  box.classList.toggle('stale',stale);
  const lead=S.st==='arb'?`<b class="pos">${S.n} arb${S.n>1?'s':''} live</b> · `
   :S.st==='suspect'?`<b class="w">${S.n} likely mismatch${S.n>1?'es':''}</b> · `:'scanning · ';
  txt.innerHTML=lost?`connection lost, retrying · last update <b>${s}s ago</b>`
   :stale?`stale · last update <b>${s}s ago</b>`
   :`${lead}<span class="uw">updated </span><b>${s<2?'just now':s+'s ago'}</b><span class="clk"> · ${clock} UTC</span>`;}
 async function refresh(){
  let d;
  try{const r=await fetch('/api/state',{cache:'no-store'});if(!r.ok)throw 0;d=await r.json()}
  catch(e){lost=true;dot.className='dot err';tick();if(onData)onData(null,S);return}
  lost=false;dot.className=d.status==='ok'?'dot':'dot err';
  if(d.last_scan){last=Date.parse(d.last_scan);clock=d.last_scan.slice(11,19)}
  const opps=d.opportunities||[],cred=opps.filter(o=>!(o.suspect&&o.suspect.length)),
   sus=opps.filter(o=>o.suspect&&o.suspect.length);
  S.st=cred.length?'arb':sus.length?'suspect':'quiet';S.n=cred.length||sus.length;
  document.body.dataset.state=S.st;
  /* No percentage in the title: it is the one place no caveat fits. */
  document.title=S.st==='arb'?`● ${S.n>1?S.n+' arbs':'Arb'} live — ArbBot`:base;
  tick();if(onData)onData(d,S,cred,sus);}
 refresh();setInterval(refresh,every);setInterval(tick,1000);}
"""

HOME = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ArbBot — Polymarket ⇄ Kalshi Arbitrage Tracker</title>
<meta name="description" content="Live, post-fee price gaps between Polymarket and Kalshi, with the reasons an apparent arbitrage is usually not real.">
""" + STYLE + """<style>
 .hero{display:grid;grid-template-columns:1.05fr .95fr;gap:32px;align-items:center;margin-top:40px}
 .hero h1{font-size:clamp(32px,4.6vw,52px);line-height:1.06;letter-spacing:-.03em;margin:0 0 18px;
  text-wrap:balance}
 .hero h1 em{font-style:normal;color:var(--accent)}
 .lede{font-size:16.5px;color:var(--ink2);line-height:1.65;margin:0 0 24px;max-width:34em}
 .ctas{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
 /* The glance answer: the same verdict the dashboard and every nav pill give. */
 .now{padding:26px 28px;display:flex;flex-direction:column;gap:12px;min-height:248px}
 .now .k{font-size:12.5px;font-weight:650;color:var(--ink3)}
 .now .v{font-size:30px;font-weight:720;letter-spacing:-.025em;line-height:1.12;margin:0;
  text-wrap:balance}
 .now .v.pos{color:var(--pos)} .now .v.w{color:var(--warn)}
 .now p{margin:0;font-size:14px;line-height:1.6;color:var(--ink2)}
 .now p b{color:var(--ink);font-weight:650}
 .now .near{font-size:13px;color:var(--ink3);border-top:1px solid var(--brd-soft);padding-top:12px}
 .now .go{font-weight:650;text-decoration:none;align-self:flex-start;font-size:14px}
 .now .go:hover{text-decoration:underline}
 body[data-state=arb] .now{border-color:rgba(61,220,151,.42)}
 body[data-state=suspect] .now{border-color:rgba(230,180,92,.34)}
 .how .fig{color:var(--accent)}
 .book{padding:20px 24px}
 .book p{margin:0;font-size:14.5px;line-height:1.7;color:var(--ink2);max-width:70ch}
 .book p b{color:var(--ink);font-weight:650}
 @media(max-width:860px){.hero{grid-template-columns:1fr;gap:24px}.now{min-height:0}}
 @media(max-width:700px){.hero{margin-top:22px}.now{padding:20px 18px}.now .v{font-size:26px}}
</style></head><body data-state="warming">
<a class="skip" href="#main">Skip to content</a>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/" class="on" aria-current="page">Home</a><a href="/dashboard">Dashboard</a><a href="/models">Models</a></div>
 <div class="updated" id="updated"><span class="dot" id="dot"></span><span id="upd-text">connecting…</span></div>
</nav>
<p id="sr" class="vh" role="status" aria-live="polite"></p>
<main id="main">
<div class="hero">
 <div>
  <h1>Similar questions.<br><em>Different prices.</em></h1>
  <p class="lede">Polymarket and Kalshi often list near-identical questions at different
   prices. ArbBot reads both order books every few seconds, adds Kalshi's fee and a
   slippage buffer, and shows when buying YES on one and NO on the other costs less
   than the $1 the pair pays out. It says just as plainly when two questions
   probably aren't the same event.</p>
  <div class="ctas"><a class="cta" href="/dashboard">Open the live dashboard</a>
   <a class="cta sub" href="#how">How it works</a></div>
 </div>
 <section class="panel now" aria-labelledby="now-k">
  <div class="k" id="now-k">Right now</div>
  <p class="v" id="now-v">Connecting…</p>
  <p id="now-p">Reading both order books.</p>
  <p class="near" id="now-near" hidden></p>
  <a class="go" id="now-go" href="/dashboard" hidden>Open the dashboard →</a>
 </section>
</div>
<div class="caution" style="margin-top:28px">Pairs are matched by title similarity and
 <b>not verified</b>. A similar title is not the same contract: two markets can resolve
 on different rules, sources or dates. Check both rulebooks before trading. Not
 financial advice.</div>

<h2 id="how">How it works</h2>
<div class="panel how"><div class="rows">
 <div class="mrow"><div class="fig">1<small>match</small></div><div>
  <div class="nm">Find questions that look the same</div>
  <div class="meta">Every 30 minutes ArbBot compares thousands of open markets on both
   venues, in every category, and keeps the closest title matches. It drops pairs whose
   names contradict each other, and flags pairs whose stated deadlines differ.</div></div><div class="act"></div></div>
 <div class="mrow"><div class="fig">2<small>price</small></div><div>
  <div class="nm">Price both sides after fees</div>
  <div class="meta">Every 5 seconds it reads both order books, adds Kalshi's taker fee and
   a slippage buffer, and works out what YES on one venue plus NO on the other really
   costs.</div></div><div class="act"></div></div>
 <div class="mrow"><div class="fig">3<small>judge</small></div><div>
  <div class="nm">Say whether it's real</div>
  <div class="meta">Under $1.00 is an edge. A credible one becomes a ticket sized to your
   stake, with links to both venues. One that looks like a mismatch is shown with the
   reasons, and never sounds the alarm.</div></div><div class="act"></div></div>
</div></div>

<h2>The data book</h2>
<div class="panel book"><p id="book">Loading the record…</p></div>
</main>
<footer>ArbBot reads public prices only. It never places orders, holds no keys, and has
no record of trades or profits. Not financial advice.</footer>
</div>
<script>""" + COMMON_JS + """
let prevSt=null;
const $=id=>document.getElementById(id);
function show(id,html){const el=$(id);el.hidden=!html;if(html)el.innerHTML=html;}
function context(d){
 const hist=d.history||[],day=Date.now()-864e5,recent=hist.filter(h=>Date.parse(h.first)>day);
 if(!recent.length)return '';
 const mk=new Set(recent.map(h=>h.pair)).size;
 const durs=hist.filter(h=>!h.live&&h.last).map(h=>Date.parse(h.last)-Date.parse(h.first))
  .filter(x=>x>=0).sort((a,b)=>a-b),med=durs.length?durs[durs.length>>1]:null;
 return ` In the last 24 hours the scanner logged ${recent.length} brief edge${recent.length>1?'s':''} across ${mk} market${mk>1?'s':''}${med!=null?`, typically gone within ${lasts(med)}`:''}.`;}
function render(d,S,cred,sus){
 if(!d){$('now-v').textContent='Connection lost';$('now-v').className='v';
  $('now-p').textContent='Retrying every 5 seconds.';show('now-near','');show('now-go','');return}
 const v=$('now-v');
 if(S.st==='arb'){const r=cred[0],y=perYear(r);
  v.textContent=S.n>1?S.n+' arbs live':'1 arb live';v.className='v pos';
  $('now-p').innerHTML=`<b>${esc(r.pair)}</b><br>${pctS(r.edge)} after fees${y?' · '+y:''}. Unverified match: the dashboard shows both venues' exact wording.`;
  show('now-near','');show('now-go','Open the ticket →');$('now-go').href='/dashboard#opps-h';}
 else if(S.st==='suspect'){const why=sus[0].suspect[0];
  v.textContent='Nothing credible right now';v.className='v w';
  $('now-p').innerHTML=`${S.n} edge${S.n>1?'s are':' is'} showing, but ${S.n>1?'they look':'it looks'} like a mismatch, not money. ${esc(why.split('. ')[0])}.`;
  show('now-near','');show('now-go','See the reasons on the dashboard →');$('now-go').href='/dashboard#opps-h';}
 else{const me=(d.config.min_edge_pct||0.5)/100,
   close=(d.rows||[]).filter(r=>r.edge!=null&&r.edge<me).sort((a,b)=>b.edge-a.edge)[0];
  v.textContent='No arbitrage right now';v.className='v';
  $('now-p').innerHTML=`That's the normal state.${context(d)}`;
  show('now-near',close?`Closest to the ${(me*100).toFixed(1)}% bar: <b>${pctS(close.edge)}</b> on ${esc(close.pair)}`:'');
  show('now-go','Open the dashboard →');$('now-go').href='/dashboard';}
 if(prevSt&&prevSt!==S.st)$('sr').textContent=v.textContent;
 prevSt=S.st;
 const eps=(d.history||[]).length,mk=new Set((d.history||[]).map(h=>h.pair)).size;
 $('book').innerHTML=`ArbBot has logged <b>${(d.samples||0).toLocaleString()}</b> price samples, one per tracked pair per minute, and <b>${eps}</b> edge episode${eps===1?'':'s'} across <b>${mk}</b> market${mk===1?'':'s'}. The record survives restarts and is <a href="/export.csv">downloadable as a CSV</a>, so what this strategy actually does can be checked against what happened, not asserted.`;}
startPill(5000,render);
</script></body></html>"""

DASHBOARD = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dashboard — ArbBot</title>
<script defer src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
""" + STYLE + """<style>
 /* The one row idiom (.rows/.mrow/.fig/.nm/.meta/.act) lives in the shared
    STYLE. A live arb is the same anatomy at ticket size, legs below. */
 .cap{margin:12px 0 2px;font-size:12px;color:var(--ink3);max-width:75ch;line-height:1.55}
 .mrow .pbar{position:relative;height:8px;border-radius:99px;margin-top:9px;max-width:440px;
  background:rgba(255,255,255,.06);border:1px solid var(--brd-soft)}
 .pbar .fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#2f6fd4,#79b8ff)}
 .pbar .tick{position:absolute;top:-4px;width:2.5px;height:14px;border-radius:2px}
 /* Venue marks are not money colours: green means profit on this page. */
 .tick.tp{background:#c48af7} .tick.tk{background:#eef3fb}
 .fcLegend{font-size:11.5px;color:var(--ink3);display:flex;gap:16px;align-items:center;
  padding:14px 22px 2px}
 .fcLegend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:6px}

 /* ── The arb slot: the same anatomy at ticket size ───────────────────
    Its height is reserved in every state so an arb arriving never pushes
    the rest of the page out from under a reader's cursor. */
 .tickets{display:flex;flex-direction:column;gap:14px;min-height:252px}
 .ticket{padding:22px 24px 18px;display:flex;flex-direction:column;gap:14px;
  border-color:rgba(61,220,151,.42);
  box-shadow:0 18px 40px rgba(2,6,16,.5),inset 0 1px 0 rgba(255,255,255,.12)}
 .ticket.sus{border-color:rgba(230,180,92,.34);
  box-shadow:0 24px 60px rgba(2,6,16,.5),inset 0 1px 0 rgba(255,255,255,.10)}
 .ticket.ended{border-color:var(--brd);
  box-shadow:0 18px 44px rgba(2,6,16,.45),inset 0 1px 0 rgba(255,255,255,.08)}
 .ticket.ended .fig{color:var(--ink3)}
 .ticket>.mrow{grid-template-columns:auto minmax(0,1fr) auto;gap:4px 24px;
  padding:0;border:none;align-items:start}
 .ticket .fig{font-size:40px;letter-spacing:-.035em;line-height:1}
 .ticket .fig small{font-size:11.5px;margin-top:9px}
 .ticket .nm{font-size:16.5px;font-weight:620;letter-spacing:-.012em;line-height:1.35;margin:1px 0 0}
 /* Both venues' questions, always visible: unverified matching is the
    central risk, so the wording is never behind a click on a ticket. */
 .ticket .nm2{font-size:14px;font-weight:500;color:var(--ink2);line-height:1.4;margin:4px 0 0;
  overflow-wrap:anywhere}
 .ticket .vn{display:inline-block;min-width:76px;font-size:11.5px;font-weight:650;color:var(--ink3);
  letter-spacing:.01em;margin-right:6px;vertical-align:.08em}
 @media (max-width:700px){.ticket .vn{display:block;min-width:0;margin:0 0 1px}}
 .legs{list-style:none;margin:0;padding:0;display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 .leg{display:flex;align-items:center;gap:12px;height:100%;padding:13px 15px;
  border-radius:14px;background:var(--glass-2);border:1px solid var(--brd);color:var(--ink);
  text-decoration:none;font-size:13.5px;line-height:1.4;
  transition:border-color .18s ease,background-color .18s ease}
 .leg:hover{border-color:rgba(121,184,255,.55);background:rgba(121,184,255,.08);text-decoration:none}
 .leg .n{width:24px;height:24px;border-radius:8px;background:var(--accent-soft);color:var(--accent);
  display:flex;align-items:center;justify-content:center;font-weight:750;font-size:12px;flex:none}
 .leg .lt{flex:1;min-width:0}
 .leg .lt b{font-variant-numeric:tabular-nums}
 .leg .lt small{display:block;color:var(--ink3);font-size:12px;margin-top:2px;
  font-variant-numeric:tabular-nums}
 .leg .go{color:var(--accent);font-weight:650;font-size:12.5px;white-space:nowrap}
 .payout{margin:0;font-size:14px;color:var(--ink2);line-height:1.55}
 .payout b{color:var(--ink);font-variant-numeric:tabular-nums}
 .payout>.pos,.payout>.w{font-weight:750;margin-left:2px}
 .flag{margin:0;font-size:12.5px;color:var(--warn);background:rgba(230,180,92,.07);
  border:1px solid rgba(230,180,92,.25);border-radius:12px;padding:9px 13px;line-height:1.55}
 .foot{display:flex;gap:6px 16px;flex-wrap:wrap;align-items:center;font-size:12px;
  color:var(--ink3);border-top:1px solid var(--brd-soft);padding-top:12px}
 .foot b{color:var(--ink2)}
 .badge{font-size:11.5px;color:var(--ink2);border:1px solid var(--brd-soft);cursor:pointer;
  border-radius:99px;padding:3px 9px;background:var(--glass-2);white-space:nowrap;
  font-weight:600;font-family:inherit;line-height:1.4}
 .badge.ver{color:var(--pos);border-color:rgba(61,220,151,.3);cursor:default}
 button.badge:hover{border-color:var(--accent);color:var(--accent)}
 .vdetail{display:none;font-size:12.5px;line-height:1.65;background:var(--glass-2);
  border:1px solid var(--brd-soft);border-radius:12px;padding:10px 13px;color:var(--ink2)}
 .vdetail.open{display:block}
 .vdetail b{color:var(--ink)}
 /* The page's one authored motion: an arb arriving. Starts already visible
    (never from nothing) and settles with an exponential ease-out. */
 @keyframes arrive{from{opacity:.35;transform:translateY(10px);filter:blur(8px)}
  to{opacity:1;transform:none;filter:none}}
 .ticket.enter{animation:arrive .8s cubic-bezier(.16,1,.3,1)}
 .quiet{padding:22px 24px 10px}
 .say{margin:0 0 8px;font-size:14.5px;line-height:1.65;color:var(--ink2);max-width:72ch}
 .say b{color:var(--ink);font-weight:650}
 .say.last{font-size:13px;color:var(--ink3)}
 .quiet h3{font-size:12.5px;font-weight:650;color:var(--ink3);margin:16px 0 0}

 /* stake selector + controls */
 .controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:34px 0 0}
 .controls input[type=search]{background:var(--glass-2);border:1px solid var(--brd-soft);
  border-radius:99px;padding:8px 16px;font-size:13px;font-family:inherit;color:var(--ink);
  outline:none;width:220px}
 .controls input[type=search]:focus{border-color:var(--accent)}
 .chk{display:flex;gap:7px;align-items:center;font-size:12.5px;color:var(--ink2);cursor:pointer}
 .seg{display:flex;border:1px solid var(--brd-soft);border-radius:99px;overflow:hidden;background:var(--glass-2)}
 .seg button{background:none;border:none;padding:7px 14px;font-size:12.5px;font-weight:650;
  color:var(--ink2);cursor:pointer;font-family:inherit}
 .seg button.on{background:linear-gradient(180deg,#3570d4,#2a5bbb);color:#fff}
 .stakeIn{width:104px;background:var(--glass-2);border:1px solid var(--brd-soft);border-radius:99px;
  padding:7px 12px;font-size:12.5px;font-family:inherit;color:var(--ink);outline:none}
 .stakeIn:focus{border-color:var(--accent)}
 .lblc{font-size:12px;color:var(--ink3);font-weight:600}
 /* table: the one place many numbers need comparing side by side */
 .tablebox{overflow-x:auto;padding:6px 18px 12px;scrollbar-width:thin;
  scrollbar-color:rgba(255,255,255,.2) transparent}
 table{width:100%;border-collapse:collapse;font-size:13px}
 th{font-size:11px;font-weight:700;color:var(--ink3);text-transform:uppercase;letter-spacing:.1em;
  text-align:left;padding:12px 12px 9px 0;border-bottom:1px solid var(--brd);white-space:nowrap}
 /* Sort controls are real buttons inside real column headers. */
 .sortb{background:none;border:0;padding:0;margin:0;font:inherit;color:inherit;
  letter-spacing:inherit;text-transform:inherit;cursor:pointer}
 .sortb:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:4px}
 th[data-k]:hover,th[data-k]:focus-within{color:var(--accent)}
 th.sorted::after{content:' ▾';color:var(--accent)}
 th.sorted.asc::after{content:' ▴'}
 td{padding:9px 12px 9px 0;border-bottom:1px solid var(--brd-soft);white-space:nowrap;
  color:var(--ink2);font-variant-numeric:tabular-nums}
 td.q{white-space:normal;min-width:220px;color:var(--ink);font-weight:550}
 td.num,th.num{text-align:right}
 tr:hover td{background:rgba(121,184,255,.05)}
 tr.detail td{white-space:normal;font-size:12.5px;line-height:1.65;background:rgba(255,255,255,.03);
  padding:10px 12px}
 tr.detail b{color:var(--ink)}
 .chartbox{height:230px;padding:18px}
 details{font-size:13.5px;color:var(--ink2);line-height:1.65;margin:14px 0 0}
 /* +EV: a different kind of bet, folded away so it can't outbid the hedge. */
 details.sect{margin:0}
 details.sect>summary{list-style:none;cursor:pointer;color:inherit;font-weight:inherit}
 details.sect>summary::-webkit-details-marker{display:none}
 details.sect>summary h2::before{content:'▸ ';color:var(--accent)}
 details.sect[open]>summary h2::before{content:'▾ '}
 details.sect>summary:hover h2{color:var(--ink)}
 details summary{cursor:pointer;font-weight:600;color:var(--accent)}
 details .panel{padding:14px 18px;margin-top:8px}
 @media(max-width:700px){
  /* fire drill on a phone: the ticket, not the page intro, gets the first screen */
  body[data-state=arb] main>h1,body[data-state=arb] main>.sub,
  body[data-state=arb] main>details.howto{display:none}
  .fcLegend{padding:12px 16px 2px}
  .tickets{min-height:0}
  .ticket{padding:18px 16px 16px}
  .ticket>.mrow{grid-template-columns:minmax(0,1fr)}
  .ticket>.mrow>.act{grid-column:1}
  .ticket .fig{font-size:34px}
  .legs{grid-template-columns:minmax(0,1fr)}
  .leg{min-height:58px;padding:12px 14px}
  .leg .gp{display:none}
  .quiet{padding:18px 16px 8px}
  /* the comparison table folds into compact cards */
  .tablebox{padding:6px 16px 10px}
  table,tbody{display:block}
  thead{display:none}
  tr{display:grid;grid-template-columns:1fr 1fr;gap:3px 18px;padding:13px 2px;
     border-bottom:1px solid var(--brd)}
  td{display:flex;justify-content:space-between;border:none;padding:2px 0;white-space:normal}
  td::before{content:attr(data-l);font-size:11px;font-weight:700;color:var(--ink3);
   text-transform:uppercase;letter-spacing:.09em;padding-top:3px}
  td.q{grid-column:1/-1;display:block;font-size:14.5px;order:1;line-height:1.4}
  td.q::before{display:none}
  td.edge{order:2;font-size:15px;font-weight:750}
  td.cost{order:3}
  td.py{order:4}td.pn{order:5}td.ky{order:6}td.kn{order:7}
  td.combo{order:8;grid-column:1/-1}
  td.match{order:9}
  td.links{order:10;justify-content:flex-end;gap:16px}
  td.links::before{display:none}
  tr.detail{display:block;padding:0 0 12px}
  tr.detail td{display:block;border-radius:10px}
  tr.detail td::before{display:none}
 }
</style></head><body data-state="warming">
<a class="skip" href="#opps-h">Skip to opportunities</a>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/">Home</a><a href="/dashboard" class="on" aria-current="page">Dashboard</a><a href="/models">Models</a></div>
 <div class="updated" id="updated"><span class="dot" id="dot"></span><span id="upd-text">connecting…</span></div>
 <button class="ghost" id="notif-btn">notifications</button>
</nav>
<p id="sr" class="vh" role="status" aria-live="polite"></p>
<main>
<h1>Live arbitrage between Polymarket and Kalshi</h1>
<p class="sub">Both order books, priced after fees, refreshed every few seconds.</p>
<div class="caution">Pairs are auto-matched by title similarity and <b>not verified</b>.
Every ticket shows both platforms' exact questions; in the list, a match badge opens
them. Verify both rulebooks before trading. Not financial advice.</div>
<details class="howto"><summary>How to read this dashboard</summary>
 <div class="panel">Buying YES on one platform and NO on the other pays exactly $1
 at resolution, <i>if both markets resolve identically</i>. “Cost/$1” is the all-in
 price of both legs including Kalshi's taker fee and a slippage buffer; anything
 under $1.000 is an <b>edge</b>. When an edge clears the minimum bar, the top panel
 becomes a <b>ticket</b>: both orders sized to your stake and capped at the contracts
 Polymarket's book holds at that price (Kalshi doesn't report its depth here, so
 check it before buying). Real edges are rare and usually gone within a minute or
 two. When one closes, its ticket stays briefly, marked “ended”, so that if you
 already placed one leg you can still reach the other venue. A pair that keeps
 flashing an edge, or an edge far bigger than a few percent, is almost always two
 markets that don't resolve identically, and the ticket says so instead of
 sounding the alarm. The “a year” figure spreads the edge over the money tied up
 until settlement: a small edge on a market that settles months away can earn less
 than cash.</div>
</details>

<h2 class="lead" id="opps-h" tabindex="-1" style="margin-bottom:8px">Money on the table right now</h2>
<div class="controls" style="margin:0 0 14px">
 <span class="lblc" id="stake-lbl">orders sized for a stake of</span>
 <div class="seg" id="seg" role="group" aria-labelledby="stake-lbl">
  <button data-s="10">$10</button><button data-s="25">$25</button><button data-s="100">$100</button>
 </div>
 <input class="stakeIn" id="stakeIn" type="number" min="1" step="1"
  placeholder="custom" aria-label="Custom stake in dollars">
</div>
<section class="tickets" id="arb" aria-labelledby="opps-h">
 <div class="panel quiet"><p class="say">Connecting to the scanner…</p></div></section>

<h2 id="forecasts-h">Forecasts <small>— market-implied probability, both venues blended · when the
 venues disagree, the pair may not be the same event</small></h2>
<div class="panel">
 <div class="fcLegend" aria-hidden="true"><span><i style="background:#c48af7"></i>Polymarket</span>
  <span><i style="background:#eef3fb"></i>Kalshi</span>
  <span>bar = blended consensus</span></div>
 <div class="rows" id="fc"><p class="none">warming up…</p></div>
</div>

<details class="sect" id="evbox"><summary><h2>Directional bets <span id="ev-n"></span>
 <small>— one venue priced below the other's implied fair value · these are not hedged
 and can lose the whole stake · “fair” assumes the pair is the same event</small></h2></summary>
<div class="panel"><div class="rows" id="ev"><p class="none">warming up…</p></div></div></details>

<h2>The list <small>— every tracked pair · sort by a column header · rows hold still
 while your pointer is over them</small></h2>
<div class="controls" style="margin:0 0 12px">
 <input type="search" id="q" placeholder="search markets…" aria-label="Search markets">
 <label class="chk"><input type="checkbox" id="dust" checked>
  hide illiquid pairs (any side under 2¢)</label>
 <span class="muted" style="font-size:12px;margin-left:auto" id="count"></span>
 <a class="ghost" href="/export.csv">⤓ export data (CSV)</a>
</div>
<div class="panel tablebox"><table id="watch">
 <caption class="vh">Every tracked market pair with both venues' prices and the
  post-fee edge. The Market, Match, Cost/$1 and Edge headers are buttons that sort.</caption>
 <thead><tr>
 <th scope="col" data-k="pair"><button type="button" class="sortb" title="Polymarket question">Market</button></th>
 <th scope="col" data-k="similarity"><button type="button" class="sortb" title="Title similarity score; 'verified' = hand-confirmed">Match</button></th>
 <th scope="col" class="num" title="Cheapest ask for YES on Polymarket">Poly Y</th>
 <th scope="col" class="num" title="Cheapest ask for NO on Polymarket">Poly N</th>
 <th scope="col" class="num" title="Effective YES ask on Kalshi">Kalshi Y</th>
 <th scope="col" class="num" title="Effective NO ask on Kalshi">Kalshi N</th>
 <th scope="col" title="Cheapest YES+NO combination across both platforms">Best combo</th>
 <th scope="col" class="num" data-k="cost"><button type="button" class="sortb" title="All-in cost per $1 payout, incl. Kalshi fee + slippage">Cost/$1</button></th>
 <th scope="col" class="num sorted" data-k="edge" aria-sort="descending"><button type="button" class="sortb" title="Profit per $1 pair if both markets resolve identically">Edge</button></th>
 <th scope="col"><span class="vh">Links</span></th></tr></thead><tbody></tbody></table></div>

<h2 id="chart-h">Best credible edge over time <small>— the closest any well-matched,
 liquid pair came to profit, per 10 minutes of scanning · above the dashed line is an arb</small></h2>
<div class="panel chartbox"><canvas id="chart" role="img" aria-label="Best credible edge over time"></canvas></div>
<p class="cap" id="chart-cap"></p>

<h2>Opportunity log <small>— every edge the scanner has caught, grouped by market ·
 a market that keeps reappearing is the tell of a pair that doesn't really match</small></h2>
<div class="panel"><div class="rows" id="hist"><p class="none">warming up…</p></div></div>

</main>
<footer>ArbBot reads public prices only. It never places orders, holds no keys, and has
no record of trades or profits. Not financial advice.</footer>
</div>
<script>
/* ---------- state ---------- */
let D=null, chart=null, chartSig='', G=null, GD=null;
const openV=new Set();     // keys whose match comparison is open
const copied=new Map();    // key -> ms until "copied ✓" reverts
const copyErr=new Map();   // key -> ms until "copy blocked" reverts
const arrived=new Map();   // key -> ms the arb appeared (drives the one entrance)
const ended=new Map();     // key -> {r, at, lasted}: plan kept on screen after an arb closes
const engaged=new Set();   // keys the visitor acted on: their ended plan stays until dismissed
let prevLive=null, lost=false, forceOrder=false, watchOrder=[];
let lastScanMs=null, lastScanClock='', warming=true;
const GRACE=20e3;          // how long an ended ticket lingers if nobody touched it
/* Thresholds come from the server with every poll (config), so the log's
   flicker marks and the server's verdict always agree. */
let SUSPECT_EDGE=0.05, REPEAT_FLAG=5;
const arbBox=document.getElementById('arb');

/* ---------- formatting ---------- */
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const href=u=>{u=String(u||'');return /^https?:/i.test(u)?esc(u):'#'};
const keyOf=r=>r.pair+'|'+(r.kalshi_url||'');
const pctS=e=>(e>=0?'+':'')+(e*100).toFixed(2)+'%';
const pct=e=>e==null?'<span class="muted">–</span>':`<span class="${e>=0?'pos':'neg'}">${pctS(e)}</span>`;
const f=v=>v==null?'–':(+v).toFixed(3);
const usd=v=>'$'+(+v).toFixed(2);
const sent=t=>/[.?!]$/.test(t)?t:t+'.';
const minEdge=()=>((D&&D.config&&D.config.min_edge_pct)??0.5)/100;
function durTxt(ms){const s=Math.max(0,Math.round(ms/1000));
 if(s<60)return s+'s';const m=Math.floor(s/60);
 if(m<60)return m+'m '+(s%60)+'s';
 const h=Math.floor(m/60);if(h<48)return h+'h '+(m%60)+'m';
 return Math.floor(h/24)+'d '+(h%24)+'h';}
const lasts=ms=>ms<5e3?'a single scan':durTxt(ms);
/* An edge as a yearly return on the money tied up until settlement. */
function perYear(r,ci){if(ci==null||!(ci>864e5)||!r.cost)return '';
 return '≈ '+(r.edge/r.cost*365*864e5/ci*100).toFixed(1)+'% a year';}
function closesIn(r){if(!r.closes)return null;
 const ms=Date.parse(r.closes)-Date.now();return isNaN(ms)?null:ms;}
function ageTxt(){if(lastScanMs===null)return '';
 const s=Math.max(0,Math.round((Date.now()-lastScanMs)/1000));
 return 'prices '+(s<2?'just fetched':s+'s old');}
function say(m){const sr=document.getElementById('sr');sr.textContent='';
 setTimeout(()=>{sr.textContent=m},60);}

/* ---------- DOM patching ----------
   Patch in place instead of replacing: a focused button, a hover or an open
   comparison survives the 5-second refresh. Children carrying data-key are
   matched by key, so a reorder never turns row A's button into row B's. */
function morph(a,b){
 if(a.nodeType!==b.nodeType||a.nodeName!==b.nodeName){a.replaceWith(b);return}
 if(a.nodeType!==1){if(a.nodeValue!==b.nodeValue)a.nodeValue=b.nodeValue;return}
 for(const at of [...a.attributes])if(!b.hasAttribute(at.name))a.removeAttribute(at.name);
 for(const at of [...b.attributes])if(a.getAttribute(at.name)!==at.value)a.setAttribute(at.name,at.value);
 morphKids(a,b);}
function morphKids(a,b){
 const byKey=new Map();
 for(const c of a.children)if(c.dataset&&c.dataset.key)byKey.set(c.dataset.key,c);
 let i=0;
 for(const n of [...b.childNodes]){
  const cur=a.childNodes[i]||null, k=n.nodeType===1&&n.dataset.key;
  const hit=k?byKey.get(k)
   :(cur&&!(cur.nodeType===1&&cur.dataset.key)&&cur.nodeName===n.nodeName?cur:null);
  if(hit){
   if(hit!==cur){const ae=document.activeElement,had=hit.contains(ae);
    a.insertBefore(hit,cur);if(had&&document.activeElement!==ae)ae.focus({preventScroll:true});}
   morph(hit,n);
  }else a.insertBefore(n,cur);
  i++;}
 while(a.childNodes.length>i)a.lastChild.remove();}
function paint(el,html){
 if(el._h===html)return;el._h=html;
 const t=document.createElement('template');t.innerHTML=html;morphKids(el,t.content);}

/* The one row. Every list on the page is made of these. */
function mrow(o){return `<div class="mrow" data-key="${esc(o.key)}">`
 +`<div class="fig${o.figCls?' '+o.figCls:''}">${o.fig}${o.sub?`<small>${o.sub}</small>`:''}</div>`
 +`<div><div class="nm">${o.nm}</div>${o.meta?`<div class="meta">${o.meta}</div>`:''}${o.extra||''}</div>`
 +`<div class="act">${o.act||''}</div></div>`;}
const venueLinks=r=>`<a href="${href(r.poly_url)}" target="_blank" rel="noopener">Polymarket ↗</a>`
 +`<a href="${href(r.kalshi_url)}" target="_blank" rel="noopener">Kalshi ↗</a>`;
const badge=r=>r.verified?'<span class="badge ver">verified match</span>'
 :`<button type="button" class="badge" data-act="match" aria-expanded="${openV.has(keyOf(r))}"
    title="compare both platforms' wording">${esc(Math.round(r.similarity))}% title match</button>`;
const compare=r=>`<b>Polymarket asks:</b> ${esc(r.pair)}<br><b>Kalshi asks:</b> ${esc(r.kalshi_title||'–')}<br>
 <b>Closes:</b> Polymarket ${esc((r.poly_end||'?').slice(0,10))} · Kalshi ${esc((r.kalshi_close||'?').slice(0,10))}.
 If these don't describe the same event, this is not an arb.`;

/* ---------- history, grouped by market ---------- */
function groups(){
 if(GD===D)return G;
 const g=new Map(), now=Date.now();
 for(const h of D.history||[]){let x=g.get(h.pair);
  if(!x)g.set(h.pair,x={pair:h.pair,n:0,peak:null,last:'',live:false,durs:[]});
  x.n++;if(h.peak_edge!=null&&(x.peak==null||h.peak_edge>x.peak))x.peak=h.peak_edge;
  if((h.first||'')>x.last)x.last=h.first||'';if(h.live)x.live=true;
  const d=(h.live?now:Date.parse(h.last))-Date.parse(h.first);if(d>=0)x.durs.push(d);}
 for(const x of g.values()){x.durs.sort((a,b)=>a-b);
  x.med=x.durs.length?x.durs[x.durs.length>>1]:null;}
 GD=D;G=g;return g;}
/* An arb is "suspect" when the evidence says it's a mismatch, not money.
   Suspect arbs are still shown, flagged; they just don't sound the alarm. */
/* The verdict is the server's (one classification for every page, the nav
   pill, notifications and Discord): reasons in words, or null = credible. */
function suspicion(r){return r.suspect&&r.suspect.length?r.suspect:null;}

/* ---------- the arb slot ---------- */
let stake=+(localStorage.getItem('stake')||10);
function sizing(r){const n0=Math.floor(stake/r.cost+1e-9), cap=r.depth!=null&&r.depth<n0;
 return {n:cap?r.depth:n0,n0,cap};}
function legHTML(r,l,i,n,cur){
 const isK=l.platform==='Kalshi', fee=isK?(+r.fee||0):0, each=(+l.price)+fee;
 let line, sub;
 if(cur){   /* ended: show what it was and what it is now */
  const now=(cur.legs||[]).find(x=>x.platform===l.platform&&x.side===l.side);
  line=`<b>${esc(l.side)}</b> on ${esc(l.platform)}: was <b>$${(+l.price).toFixed(3)}</b>`;
  sub=now?`now $${(+now.price).toFixed(3)}`:'no current quote';
 }else{
  line=`Buy <b>${n} ${esc(l.side)}</b> on ${esc(l.platform)} at <b>$${(+l.price).toFixed(3)}</b>`;
  sub=n?`≈ ${usd(n*each)} on this leg${fee?` incl. $${fee.toFixed(3)} fee each`:''}`:'';}
 return `<li><a class="leg" href="${href(l.url)}" target="_blank" rel="noopener" data-act="leg">`
  +`<span class="n">${i+1}</span><span class="lt">${line}${sub?`<small>${sub}</small>`:''}</span>`
  +`<span class="go">open<span class="gp"> ${esc(l.platform)}</span> ↗</span></a></li>`;}
function ticket(r){
 const k=keyOf(r), now=Date.now(), ci=closesIn(r), sus=suspicion(r);
 const liveMs=r.since?now-Date.parse(r.since):0, sz=sizing(r);
 const flags=[];
 if(sus)flags.push(...sus);
 const bookUsd=r.depth!=null&&r.cost!=null?r.depth*r.cost:null;
 if(bookUsd!==null&&bookUsd<25)flags.push(`Thin book: only about $${bookUsd.toFixed(0)} sits at this price on Polymarket. Edges on books this small are often stale quotes that vanish, or fill you when you're already wrong.`);
 const meta=[r.since?`<span data-since="${esc(r.since)}">live for ${durTxt(liveMs)}</span>`:'',
  `<span data-age>${ageTxt()}</span>`,
  ci!==null?`<span${ci<3600e3?' class="w"':''}>settles in ${durTxt(ci)}</span>`:'',
  perYear(r,ci)?`<span title="the edge as a yearly return on the money tied up until settlement">${perYear(r,ci)}</span>`:''
 ].filter(Boolean).join(' · ');
 const pay=sz.n
  ?`<b>${sz.n} pair${sz.n>1?'s':''}</b> cost <b>${usd(sz.n*r.cost)}</b> all-in → collect <b>${usd(sz.n)}</b> at resolution <span class="${sus?'w':'pos'}">+${usd(sz.n-+(sz.n*r.cost).toFixed(2))}</span>`
   +(sz.cap?` <span class="w">· capped: Polymarket's book holds only ${r.depth} at this price, not the ${sz.n0} your stake would buy</span>`:'')
  :`$${stake} is less than one pair costs ($${f(r.cost)}).`;
 const flagsHTML=flags.map(t=>`<p class="flag">${t}</p>`).join('');
 return `<article class="panel ticket${sus?' sus':''}${!sus&&now-(arrived.get(k)||0)<1500?' enter':''}" data-key="${esc(k)}">`
  +`<div class="mrow"><div class="fig ${sus?'w':'pos'}">${pctS(r.edge)}<small>${sus?'edge, only if they match':'edge after fees'}</small></div>`
  +`<div><h3 class="nm"><span class="vn">Polymarket</span>${esc(r.pair)}</h3>`
  +`<p class="nm2"><span class="vn">Kalshi</span>${esc(r.kalshi_title||'–')}</p><div class="meta">${meta}</div></div>`
  +`<div class="act"><button type="button" class="ghost" data-act="copy">${(copied.get(k)||0)>now?'copied ✓':(copyErr.get(k)||0)>now?'copy blocked: use the links':'copy plan'}</button></div></div>`
  +(sus?flagsHTML:'')
  +`<ol class="legs">${(r.legs||[]).map((l,i)=>legHTML(r,l,i,sz.n,null)).join('')}</ol>`
  +`<p class="payout">${pay}</p>`
  +(sus?'':flagsHTML)
  +`<div class="foot">${badge(r)}<span>cost <b>$${f(r.cost)}</b>/$1 incl. $${f(r.fee)} Kalshi fee + $${f(D.config.slippage)} slippage buffer</span>`
  +(r.depth!=null?`<span>up to <b>${usd(r.depth*r.edge)}</b> at top of book</span>`:'')+`</div>`
  +`<div class="vdetail${openV.has(k)?' open':''}">${compare(r)}</div></article>`;}
function endedTicket(k,e){
 const r=e.r, cur=D.rows.find(x=>keyOf(x)===k)||{legs:[]};
 return `<article class="panel ticket ended" data-key="${esc(k)}">`
  +`<div class="mrow"><div class="fig">ended<small>was ${pctS(r.edge)}</small></div>`
  +`<div><h3 class="nm">${esc(r.pair)}</h3><div class="meta">${e.lasted!=null?'lasted '+durTxt(e.lasted)+' · ':''}closed ${durTxt(Date.now()-e.at)} ago</div></div>`
  +`<div class="act"><button type="button" class="ghost" data-act="dismiss">dismiss</button></div></div>`
  +`<p class="flag">The edge is gone. If you already placed one leg, the other is still linked below; check its current price first, because buying it now may lock in a loss.</p>`
  +`<ol class="legs">${(r.legs||[]).map((l,i)=>legHTML(r,l,i,0,cur)).join('')}</ol></article>`;}
function quietPanel(priced,nSus){
 const me=minEdge(), close=priced.filter(r=>r.edge<me).sort((a,b)=>b.edge-a.edge).slice(0,3);
 const hist=D.history||[], day=Date.now()-864e5;
 const recent=hist.filter(h=>Date.parse(h.first)>day);
 const mk=new Set(recent.map(h=>h.pair)).size;
 const durs=hist.filter(h=>!h.live&&h.last).map(h=>Date.parse(h.last)-Date.parse(h.first))
  .filter(x=>x>=0).sort((a,b)=>a-b);
 const med=durs.length?durs[durs.length>>1]:null, g=groups();
 const flick=h=>{const x=g.get(h.pair);return (x&&x.n>=REPEAT_FLAG)||(h.peak_edge||0)>=SUSPECT_EDGE;};
 const nFlick=recent.filter(flick).length;
 const last=hist.find(h=>!h.live&&!flick(h));
 const lead=nSus
  ?`<b>Nothing credible right now.</b> The edge${nSus>1?'s':''} above ${nSus>1?'look':'looks'} like ${nSus>1?'mismatches':'a mismatch'}, not money.`
  :`<b>No arbitrage right now.</b> That's the normal state.`;
 const ctx=recent.length?` In the last 24 hours the scanner logged ${recent.length} brief edge${recent.length>1?'s':''} across ${mk} market${mk>1?'s':''}${med!=null?`, typically gone within ${lasts(med)}`:''}${nFlick>recent.length/2?', most of them from markets that keep flickering':''}.`:'';
 return `<div class="panel quiet" data-key="~quiet">`
  +`<p class="say">${lead}${ctx} When a real one appears, this panel becomes a ticket with both orders sized to your stake, and this tab's title changes. Browsers slow down background tabs, so turn on notifications for the fastest ping.</p>`
  +(last?`<p class="say last">Last one that wasn't a repeat flicker peaked at ${pctS(last.peak_edge||0)} and lasted ${durTxt(Date.parse(last.last)-Date.parse(last.first))}, ${durTxt(Date.now()-Date.parse(last.first))} ago: ${esc(sent(last.pair))}</p>`:'')
  +`<h3>Closest to the ${(me*100).toFixed(1)}% bar</h3><div class="rows flush">`
  +(close.map(r=>mrow({key:keyOf(r),fig:`<span class="nz">${pctS(r.edge)}</span>`,sub:r.edge>0?'below the bar':'edge',nm:esc(r.pair),
     meta:`${esc(r.combo||'–')} · ${((me-r.edge)*100).toFixed(2)}¢ per $1 short`,act:venueLinks(r)})).join('')
   ||'<p class="none">nothing priced yet</p>')+`</div></div>`;}
function renderArb(){
 const opps=D.opportunities||[], cred=[], sus=[];
 for(const r of opps)(suspicion(r)?sus:cred).push(r);
 /* Ordered by when they appeared, not by edge: a new arrival lands below,
    never under the pointer of someone already clicking. */
 const bySince=(a,b)=>(a.since||'').localeCompare(b.since||'');
 cred.sort(bySince);sus.sort(bySince);
 const live=new Set(opps.map(keyOf));
 const gone=[...ended].filter(([k])=>!live.has(k));
 const priced=D.rows.filter(r=>r.edge!==null);
 paint(arbBox,[...cred,...sus].slice(0,4).map(ticket).join('')
  +gone.map(([k,e])=>endedTicket(k,e)).join('')
  +(cred.length?'':quietPanel(priced,sus.length)));
 const st=cred.length?'arb':sus.length?'suspect':'quiet';
 document.body.dataset.state=st;
 document.body.dataset.n=cred.length||sus.length;
 /* No percentage in the tab title: it is the one place no caveat fits. */
 document.title=st==='arb'?`● ${cred.length>1?cred.length+' arbs':'Arb'} live — ArbBot`:'Dashboard — ArbBot';}

/* ---------- the other lists, same row ---------- */
const dust=document.getElementById('dust'),q=document.getElementById('q');
const liquid=r=>![r.poly_yes,r.poly_no,r.kalshi_yes,r.kalshi_no].some(p=>p===null||p<0.02);
/* Search and the illiquid toggle sit above the list and filter only the list.
   Forecasts and directional bets always skip illiquid pairs: a forecast from a
   2-cent book means nothing. */
function visible(r){
 if(q.value&&!r.pair.toLowerCase().includes(q.value.toLowerCase()))return false;
 return !dust.checked||liquid(r);}
function renderFc(){
 const fc=D.rows.filter(r=>r.consensus!=null&&liquid(r)).sort((a,b)=>b.consensus-a.consensus).slice(0,12);
 paint(document.getElementById('fc'),fc.map(r=>{
  const p=r.poly_prob,k=r.kalshi_prob,dis=p!=null&&k!=null?Math.abs(p-k):0;
  return mrow({key:keyOf(r),fig:(r.consensus*100).toFixed(0)+'%',sub:'blended',nm:esc(r.pair),
   meta:[p!=null?`Polymarket <b>${(p*100).toFixed(0)}%</b>`:'',k!=null?`Kalshi <b>${(k*100).toFixed(0)}%</b>`:'',
    dis>0.15?`<span class="w">venues ${(dis*100).toFixed(0)} pts apart: may not be the same event</span>`:''].filter(Boolean).join(' · '),
   extra:`<div class="pbar" aria-hidden="true"><div class="fill" style="width:${(r.consensus*100).toFixed(1)}%"></div>`
    +(p!=null?`<span class="tick tp" style="left:${(p*100).toFixed(1)}%"></span>`:'')
    +(k!=null?`<span class="tick tk" style="left:${(k*100).toFixed(1)}%"></span>`:'')+`</div>`});}).join('')
  ||'<p class="none">no liquid pairs to forecast yet</p>');}
function renderEv(){
 const evs=D.rows.filter(r=>r.ev_bet&&liquid(r)).sort((a,b)=>b.ev_bet.ev-a.ev_bet.ev).slice(0,8);
 document.getElementById('ev-n').textContent=evs.length?'('+evs.length+')':'';
 paint(document.getElementById('ev'),evs.map(r=>{
  const b=r.ev_bet, url=b.platform==='Kalshi'?r.kalshi_url:r.poly_url, exp=stake/b.price*b.ev;
  return mrow({key:keyOf(r),fig:'+'+(b.ev*100).toFixed(1)+'¢',sub:'expected per contract',nm:esc(r.pair),
   meta:`Directional bet: buy <b>${esc(b.side)}</b> on ${esc(b.platform)} at $${b.price.toFixed(3)} · fair $${b.fair.toFixed(3)} · wins ${(b.fair*100).toFixed(0)}% of the time if fair is right · <b>+${usd(exp)}</b> expected on $${stake}, loses the full $${stake} when wrong`,
   act:`<a href="${href(url)}" target="_blank" rel="noopener">open ${esc(b.platform)} ↗</a>`});}).join('')
  ||`<p class="none">None clearing the bar right now (EV ≥ ${(D.config.ev_min*100).toFixed(0)}¢ per contract after fees, win probability ≥ ${(D.config.ev_min_prob*100).toFixed(0)}%). Even a ${(D.config.ev_min_prob*100).toFixed(0)}% bet loses ${(100-D.config.ev_min_prob*100).toFixed(0)}% of the time.</p>`);}
function renderLog(){
 const hist=D.history||[], g=groups();
 const gl=[...g.values()].sort((a,b)=>(b.live-a.live)||b.last.localeCompare(a.last)).slice(0,15);
 paint(document.getElementById('hist'),gl.length
  ?`<p class="cap">${hist.length} episodes across ${g.size} market${g.size>1?'s':''} in the retained history (newest first; the full record is in the CSV export).</p>`
   +gl.map(x=>{const lg=x.durs.length?x.durs[x.durs.length-1]:0,
     ling=lg>30*60e3&&(x.peak||0)>0.02, fl=x.n>=REPEAT_FLAG||(x.peak||0)>=SUSPECT_EDGE||ling;
    return mrow({key:x.pair,fig:x.peak==null?pct(null):fl?`<span class="w">${pctS(x.peak)}</span>`:pct(x.peak),
    sub:fl?'peak, likely mismatch':'peak edge',nm:esc(x.pair),
    meta:[x.n>1?`seen <b>${x.n} times</b>`:'seen once',x.med!=null?(x.med<5e3?'usually gone within a single scan':`typically lasts ${durTxt(x.med)}`):'',
     `last ${durTxt(Date.now()-Date.parse(x.last))} ago`,
     x.n>=REPEAT_FLAG?'<span class="w">repeat flicker: usually two markets that resolve differently</span>'
      :ling?`<span class="w">once sat for ${durTxt(lg)}: real arbs are gone in seconds</span>`:''].filter(Boolean).join(' · '),
    act:x.live?(fl?'<span class="w">● showing</span>':'<span class="pos">● live</span>'):'<span class="muted">ended</span>'});}).join('')
  :'<p class="none">No opportunities logged yet. They\\'ll appear here grouped by market, with how often each one recurs.</p>');}

/* sortable columns */
let sortKey='edge',sortAsc=false;
document.querySelectorAll('#watch th[data-k]').forEach(th=>{
 const apply=()=>{const k=th.dataset.k;
  if(sortKey===k)sortAsc=!sortAsc;else{sortKey=k;sortAsc=(k==='pair');}
  document.querySelectorAll('#watch th').forEach(t=>{t.classList.remove('sorted','asc');t.removeAttribute('aria-sort');});
  th.classList.add('sorted');if(sortAsc)th.classList.add('asc');
  th.setAttribute('aria-sort',sortAsc?'ascending':'descending');
  forceOrder=true;render();};
 th.querySelector('button').onclick=apply;});
function sortRows(rows){const nil=sortAsc?Infinity:-Infinity;
 return rows.slice().sort((a,b)=>{
  if(sortKey==='pair')return sortAsc?a.pair.localeCompare(b.pair):b.pair.localeCompare(a.pair);
  let va=a[sortKey],vb=b[sortKey];va=va==null?nil:+va;vb=vb==null?nil:+vb;
  return sortAsc?va-vb:vb-va;});}
function renderWatch(){
 const tb=document.querySelector('#watch tbody'), box=tb.closest('.tablebox');
 let rows=sortRows(D.rows.filter(visible));
 /* Hold the order still while the pointer or focus is in the table, so the
    link under the cursor can't turn into a different market's link. */
 if(!forceOrder&&(box.matches(':hover')||box.contains(document.activeElement))){
  const idx=new Map(watchOrder.map((k,i)=>[k,i]));
  rows.sort((a,b)=>(idx.get(keyOf(a))??1e9)-(idx.get(keyOf(b))??1e9));}
 forceOrder=false;watchOrder=rows.map(keyOf);
 document.getElementById('count').textContent=rows.length+' of '+D.rows.length+' pairs shown';
 paint(tb,rows.map(r=>{const k=keyOf(r);
  return `<tr data-key="${esc(k)}"><td class="q">${esc(r.pair)}</td>`
   +`<td class="match" data-l="match">${badge(r)}</td>`
   +`<td class="num py" data-l="poly yes">${f(r.poly_yes)}</td><td class="num pn" data-l="poly no">${f(r.poly_no)}</td>`
   +`<td class="num ky" data-l="kalshi yes">${f(r.kalshi_yes)}</td><td class="num kn" data-l="kalshi no">${f(r.kalshi_no)}</td>`
   +`<td class="combo" data-l="best combo">${esc(r.combo)||'–'}</td>`
   +`<td class="num cost" data-l="cost/$1">${f(r.cost)}</td><td class="num edge" data-l="edge">${pct(r.edge)}</td>`
   +`<td class="links"><a href="${href(r.poly_url)}" target="_blank" rel="noopener">poly</a> · `
   +`<a href="${href(r.kalshi_url)}" target="_blank" rel="noopener">kalshi</a></td></tr>`
   +(openV.has(k)?`<tr class="detail" data-key="${esc(k)}#d"><td colspan="10">${compare(r)}</td></tr>`:'');}).join('')
  ||'<tr><td colspan="10" class="muted">nothing matches the current filters</td></tr>');}

function render(){if(!D)return;renderArb();renderFc();renderEv();renderWatch();renderLog();tick();}

/* ---------- transitions: the only things worth announcing ---------- */
function notify(r){
 if(!('Notification' in window)||Notification.permission!=='granted')return;
 new Notification('Arb live: '+r.pair,{body:pctS(r.edge)+' after fees · '+r.combo
  +' · unverified match, check both rulebooks'});}
function ingest(d){
 D=d;const now=Date.now(), live=new Map((d.opportunities||[]).map(r=>[keyOf(r),r])), msgs=[];
 if(d.config){SUSPECT_EDGE=d.config.suspect_edge??SUSPECT_EDGE;REPEAT_FLAG=d.config.repeat_flag??REPEAT_FLAG;}
 if(prevLive){
  for(const [k,r] of live)if(!prevLive.has(k)){arrived.set(k,now);ended.delete(k);
   if(!suspicion(r)){msgs.push(`New arbitrage, ${pctS(r.edge)} after fees: ${sent(r.pair)}`);notify(r);}}
  for(const [k,r] of prevLive)if(!live.has(k)){
   ended.set(k,{r,at:now,lasted:r.since?now-Date.parse(r.since):null});
   if(!suspicion(r))msgs.push(`Arbitrage ended: ${sent(r.pair)}`);}}
 prevLive=live;
 for(const [k,e] of ended){
  const el=arbBox.querySelector(`[data-key="${CSS.escape(k)}"]`);
  const held=engaged.has(k)||(el&&(el.contains(document.activeElement)||el.matches(':hover')));
  if(!held&&now-e.at>GRACE)ended.delete(k);}
 for(const [k,t] of arrived)if(now-t>60e3)arrived.delete(k);
 for(const [k,t] of copied)if(now>t)copied.delete(k);
 for(const [k,t] of copyErr)if(now>t)copyErr.delete(k);
 const keys=new Set(d.rows.map(keyOf));
 for(const k of openV)if(!keys.has(k))openV.delete(k);
 if(msgs.length)say(msgs.join(' '));}

/* one delegated handler for every row's controls */
document.addEventListener('click',e=>{
 const t=e.target.closest('[data-act]');if(!t||!D)return;
 const host=t.closest('[data-key]');if(!host)return;
 const k=host.dataset.key.replace(/#d$/,''), act=t.dataset.act;
 if(act==='leg'){engaged.add(k);return;}
 if(act==='match'){openV.has(k)?openV.delete(k):openV.add(k);render();return;}
 if(act==='dismiss'){ended.delete(k);engaged.delete(k);render();
  document.getElementById('opps-h').focus();return;}
 if(act==='copy'){const r=(D.opportunities||[]).find(x=>keyOf(x)===k);if(!r)return;
  engaged.add(k);
  navigator.clipboard.writeText(planText(r)).then(()=>{
   copied.set(k,Date.now()+1600);render();setTimeout(render,1700);},
   ()=>{copyErr.set(k,Date.now()+2600);render();setTimeout(render,2700);});}});
function planText(r){const {n}=sizing(r);
 return [r.pair,...(r.legs||[]).map((l,i)=>`${i+1}. Buy ${n} ${l.side} on ${l.platform} at $${(+l.price).toFixed(3)}: ${l.url}`),
  `Cost $${f(r.cost)}/$1 after fees · edge ${pctS(r.edge)} · collect ${usd(n)} at resolution`,
  'Unverified match: check both rulebooks before trading.'].join('\\n');}

/* ---------- nav status: the glance answer ---------- */
function tick(){
 const box=document.getElementById('updated'),txt=document.getElementById('upd-text');
 if(lastScanMs===null){txt.textContent=warming?'scanner warming up…':'connecting…';return}
 const s=Math.max(0,Math.round((Date.now()-lastScanMs)/1000)), stale=lost||s>30;
 box.classList.toggle('stale',stale);
 const st=document.body.dataset.state, n=+document.body.dataset.n||0;
 const lead=st==='arb'?`<b class="pos">${n} arb${n>1?'s':''} live</b> · `
  :st==='suspect'?`<b class="w">${n} likely mismatch${n>1?'es':''}</b> · `:'scanning · ';
 txt.innerHTML=lost?`connection lost, retrying · last update <b>${s}s ago</b>`
  :stale?`stale · last update <b>${s}s ago</b> (${lastScanClock} UTC)`
  :`${lead}<span class="uw">updated </span><b>${s<2?'just now':s+'s ago'}</b><span class="clk"> · ${lastScanClock} UTC</span>`;
 document.querySelectorAll('[data-since]').forEach(el=>{
  el.textContent='live for '+durTxt(Date.now()-Date.parse(el.dataset.since))});
 const age=ageTxt();document.querySelectorAll('[data-age]').forEach(el=>{el.textContent=age});}
setInterval(tick,1000);

const nb=document.getElementById('notif-btn');
if(!('Notification' in window))nb.hidden=true;
else{if(Notification.permission==='granted')nb.textContent='notifications on';
 nb.onclick=async()=>{const p=await Notification.requestPermission();
  nb.textContent=p==='granted'?'notifications on':'blocked';};}

/* stake selector */
const seg=document.getElementById('seg'),stakeIn=document.getElementById('stakeIn');
function paintStake(){
 seg.querySelectorAll('button').forEach(b=>{const on=+b.dataset.s===stake;
  b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);});
 if(![10,25,100].includes(stake))stakeIn.value=stake;}
seg.querySelectorAll('button').forEach(b=>b.onclick=()=>{
 stake=+b.dataset.s;stakeIn.value='';localStorage.setItem('stake',stake);paintStake();render();});
stakeIn.oninput=()=>{const v=Math.max(1,Math.floor(+stakeIn.value||0));
 if(v>=1){stake=v;localStorage.setItem('stake',stake);paintStake();render();}};
paintStake();
dust.checked=(localStorage.getItem('dust')??'1')==='1';
const evbox=document.getElementById('evbox');
evbox.open=localStorage.getItem('evOpen')==='1';
evbox.ontoggle=()=>localStorage.setItem('evOpen',evbox.open?'1':'0');
dust.onchange=()=>{localStorage.setItem('dust',dust.checked?'1':'0');render()};
q.oninput=()=>render();

/* chart: best CREDIBLE edge per 10 minutes, from the server's sample book.
   Only scanning time is drawn: the line breaks at every gap rather than
   bridging it, and each run is labelled with its date. */
let SER=null;
async function loadSeries(){
 try{const r=await fetch('/api/series',{cache:'no-store'});if(r.ok){SER=await r.json();drawChart();}}
 catch(e){}}
const dayLbl=ms=>new Date(ms).toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'});
const timeLbl=ms=>dayLbl(ms)+', '+new Date(ms).toISOString().slice(11,16)+' UTC';
function drawChart(){
 if(!window.Chart||!SER)return;
 const me=+(SER.min_edge*100).toFixed(2), pts=[], when=[], marks=[];
 let prev=null, i=0, above=0, hi=null, runs=0;
 for(const p of SER.points){const t=Date.parse(p.t+'0:00Z'), y=+(p.edge*100).toFixed(2);
  const gap=prev===null||t-prev>30*60e3;
  if(gap){if(prev!==null){pts.push({x:i-.5,y:null});}runs++;marks.push(i);}
  else if(dayLbl(t)!==dayLbl(prev))marks.push(i);
  pts.push({x:i,y});when[i]=t;if(y>=me)above++;if(hi===null||y>hi)hi=y;prev=t;i++;}
 const cap=document.getElementById('chart-cap'), cv=document.getElementById('chart');
 if(!i){cap.textContent='No samples from well-matched, liquid pairs yet. The line appears after the first few minutes of scanning.';return}
 const minGap=Math.max(1,Math.round(i/8)), ticks=[];let lastL='',lastI=-1e9;
 for(const m of marks){const l=dayLbl(when[m]);
  if(l===lastL||m-lastI<minGap)continue;ticks.push(m);lastL=l;lastI=m;}
 cap.textContent=`${runs} scanning run${runs>1?'s':''} shown; breaks in the line are times the scanner was off. `
  +`Leaves out ${SER.excluded} pair${SER.excluded===1?'':'s'} the log marks as repeat flickers, lingering edges or mismatched deadlines, any edge of ${(SER.suspect_edge*100).toFixed(0)}% or more, and books under 2¢.`;
 cv.setAttribute('aria-label',`Best credible edge per 10 minutes of scanning: ${above} of ${i} windows cleared the ${me}% bar; the highest was ${hi>=0?'+':''}${hi}%.`);
 const line={data:[{x:-.5,y:me},{x:i-.5,y:me}],borderColor:'rgba(61,220,151,.75)',borderDash:[5,4],
  borderWidth:1.25,pointRadius:0,pointHitRadius:0,fill:false};
 if(chart){chart.data.datasets[0].data=pts;chart.data.datasets[1]=line;
  chart.options.scales.x.max=i-.5;chart.$ticks=ticks;chart.$when=when;chart.update('none');return}
 chart=new Chart(cv,{type:'line',
  data:{datasets:[{label:'best credible edge',data:pts,borderColor:'#5b9cf0',borderWidth:1.75,
   pointRadius:0,pointHitRadius:8,fill:false,tension:.25,spanGaps:false},line]},
  options:{maintainAspectRatio:false,animation:false,parsing:false,
   interaction:{mode:'nearest',axis:'x',intersect:false},
   scales:{x:{type:'linear',min:-.5,max:i-.5,grid:{display:false},border:{color:'rgba(255,255,255,.14)'},
     afterBuildTicks:a=>{a.ticks=(a.chart.$ticks||[]).map(v=>({value:v}))},
     ticks:{color:'#8496b3',font:{size:11},autoSkip:false,maxRotation:0,
      callback:v=>{const t=(chart&&chart.$when||when)[v];return t?dayLbl(t):''}}},
    y:{ticks:{color:'#8496b3',font:{size:11},callback:v=>v+'%'},
     grid:{color:'rgba(255,255,255,.05)'},border:{display:false}}},
   plugins:{legend:{display:false},
    tooltip:{backgroundColor:'#0d1526',borderColor:'rgba(255,255,255,.16)',borderWidth:1,
     titleColor:'#a9b7d0',bodyColor:'#eef3fb',padding:10,displayColors:false,
     filter:c=>c.datasetIndex===0&&c.parsed.y!=null,
     callbacks:{title:c=>{const t=(chart.$when||[])[Math.round(c[0].parsed.x)];return t?timeLbl(t):''},
      label:c=>'best credible edge '+(c.parsed.y>=0?'+':'')+c.parsed.y+'%'}}}}});
 chart.$ticks=ticks;chart.$when=when;chart.update('none');}
window.addEventListener('load',()=>{loadSeries();setInterval(loadSeries,60e3);});

async function refresh(){
 let d;
 try{const res=await fetch('/api/state',{cache:'no-store'});
  if(!res.ok)throw new Error('HTTP '+res.status);d=await res.json();}
 catch(e){if(!lost){lost=true;say('Lost connection to the scanner. Retrying every 5 seconds.');}
  document.getElementById('dot').className='dot err';tick();return}
 if(lost){lost=false;say('Reconnected to the scanner.');}
 document.getElementById('dot').className=d.status==='ok'?'dot':'dot err';
 if(d.last_scan){lastScanMs=Date.parse(d.last_scan);
  lastScanClock=d.last_scan.replace('T',' ').slice(11,19);warming=false}
 ingest(d);render();}
refresh();setInterval(refresh,5000);
</script></body></html>"""

MODELS = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Models — ArbBot</title>
""" + STYLE + """<style>
 .mgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(430px,100%),1fr));gap:16px}
 .mcard{padding:24px;display:flex;flex-direction:column;gap:12px}
 .mcard h3{margin:0;font-size:16px;font-weight:700;letter-spacing:-.01em}
 .mcard .src{font-size:12px;color:var(--ink3);line-height:1.5}
 .mcard .src a{color:var(--ink3);text-decoration:underline}
 .selRow{display:flex;gap:10px;align-items:center}
 .selRow label{font-size:12px;font-weight:650;color:var(--ink3);width:48px;flex:none}
 select.sel{flex:1;background:rgba(13,21,38,.8);border:1px solid var(--brd);border-radius:10px;
  padding:9px 12px;color:var(--ink);font-family:inherit;font-size:13px;outline:none;min-width:0}
 select.sel:focus{border-color:var(--accent)}
 .res{display:flex;flex-direction:column;gap:8px;min-height:96px}
 .rRow{display:flex;gap:12px;align-items:center}
 .rRow .nm{width:34%;font-size:12.5px;font-weight:600;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
 .rRow .pbar{flex:1;position:relative;height:10px;border-radius:99px;
  background:rgba(255,255,255,.06);border:1px solid var(--brd-soft)}
 .rRow .fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#2a5bbb,#5b9cf0)}
 /* The favourite is brighter, not green: green means profit elsewhere. */
 .rRow.win .fill{background:linear-gradient(90deg,#4f97ee,#a9d0ff)}
 .rRow.win .nm,.rRow.win .pc{color:var(--ink)}
 .rRow .pc{width:52px;text-align:right;font-weight:750;font-size:14px;
  font-variant-numeric:tabular-nums}
 .meth{font-size:12.5px;color:var(--ink3);line-height:1.55;border-top:1px solid var(--brd-soft);
  padding-top:10px}
 .mcard.dim{opacity:.65}
 .err{font-size:12.5px;color:var(--warn)}
 /* metric breakdown */
 .brk{border-top:1px solid var(--brd-soft);padding-top:8px;display:flex;
  flex-direction:column;gap:5px}
 .brk .cap{font-size:12px;font-weight:650;color:var(--ink3);padding-bottom:2px}
 /* metric breakdown rows (.mxr: not the shared .mrow) */
 .mxr{display:flex;align-items:center;gap:10px;font-size:12px;color:var(--ink2)}
 .mxr .mn{width:132px;flex:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .mxr .mv{flex:1;min-width:0;text-align:right;color:var(--ink3);
  font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .mxr .mbar{width:52px;height:5px;border-radius:99px;background:rgba(255,255,255,.07);
  overflow:hidden;flex:none}
 .mxr .mbar i{display:block;height:100%;background:linear-gradient(90deg,#2a5bbb,#5b9cf0)}
 .mxr .mp{width:34px;text-align:right;font-weight:650;font-variant-numeric:tabular-nums;flex:none}
 .mxr .mw{width:34px;text-align:right;color:var(--ink3);font-size:11px;flex:none}
 @media(max-width:700px){.mcard{padding:20px 16px}.mxr .mn{width:104px}}
</style></head><body data-state="warming">
<a class="skip" href="#main">Skip to content</a>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/">Home</a><a href="/dashboard">Dashboard</a><a href="/models" class="on" aria-current="page">Models</a></div>
 <div class="updated" id="updated"><span class="dot" id="dot"></span><span id="upd-text">connecting…</span></div>
</nav>
<main id="main">
<h1>Predictive models</h1>
<p class="sub">Published methods, live public inputs, every metric shown.</p>
<div class="caution">These are <b>documented baseline models with live public inputs</b>:
ratings and standings, no injuries, lineups or schedule context. Treat them as a
starting point, not an edge. Not betting advice.</div>

<h2 class="lead">Head-to-head predictors <small>— pick two teams, get win probabilities</small></h2>
<div class="mgrid">
 <div class="panel mcard" id="c-soccer">
  <h3>Club soccer</h3>
  <div class="src">live Elo ratings from <a href="http://clubelo.com" target="_blank">clubelo.com</a>
   · top 120 clubs worldwide</div>
  <div class="selRow"><label for="soccer-h">Home</label><select class="sel" id="soccer-h"></select></div>
  <div class="selRow"><label for="soccer-a">Away</label><select class="sel" id="soccer-a"></select></div>
  <div class="res" id="soccer-res" aria-live="polite"><span class="muted">loading ratings…</span></div>
  <div class="meth" id="soccer-meth">Elo win expectancy with +65 home advantage,
   blended with momentum, 1-year trajectory, peak form and division level;
   draw share from World Football Elo's empirical curve.</div>
 </div>
 <div class="panel mcard" id="c-mlb">
  <h3>Baseball · MLB</h3>
  <div class="src">standings from the official MLB StatsAPI · <span id="mlb-season">checking season…</span></div>
  <div class="selRow"><label for="mlb-h">Home</label><select class="sel" id="mlb-h"></select></div>
  <div class="selRow"><label for="mlb-a">Away</label><select class="sel" id="mlb-a"></select></div>
  <div class="res" id="mlb-res" aria-live="polite"><span class="muted">loading standings…</span></div>
  <div class="meth" id="mlb-meth">Bill James log5 head-to-head on current win%,
   home edge from the long-run 54% home win rate.</div>
 </div>
 <div class="panel mcard" id="c-nba">
  <h3>Basketball · NBA</h3>
  <div class="src">standings from ESPN's public API · <span id="nba-season">checking season…</span></div>
  <div class="selRow"><label for="nba-h">Home</label><select class="sel" id="nba-h"></select></div>
  <div class="selRow"><label for="nba-a">Away</label><select class="sel" id="nba-a"></select></div>
  <div class="res" id="nba-res" aria-live="polite"><span class="muted">loading standings…</span></div>
  <div class="meth" id="nba-meth">log5 on win%, home edge from the long-run
   ~57.5% home win rate.</div>
 </div>
 <div class="panel mcard">
  <h3>Politics &amp; everything else</h3>
  <div class="src">live from Polymarket + Kalshi order books</div>
  <div class="res" style="min-height:0"><p style="margin:6px 0;font-size:13.5px;color:var(--ink2);line-height:1.6">
   For elections and world events, the best available model <i>is</i> the market:
   the dashboard's Forecasts section blends both venues' implied probabilities into
   one consensus per event. When the two venues disagree by a lot, the pair may not be
   the same event, and the forecast says so.</p></div>
  <a class="cta sub" style="align-self:flex-start" href="/dashboard#forecasts-h">Open Forecasts →</a>
  <div class="meth">Mid-of-book implied probability per venue, liquidity-blind blend.</div>
 </div>
 <div class="panel mcard dim">
  <h3>Golf</h3>
  <div class="src">needs licensed data</div>
  <div class="res" style="min-height:0"><p style="margin:6px 0;font-size:13px;color:var(--ink2);line-height:1.6">
   Golf field modeling needs OWGR/strokes-gained data, which has no free
   machine-readable source (DataGolf licenses it). Rather than fake it,
   this stays off until real inputs exist.</p></div>
 </div>
</div>

</main>
<footer>Model quality note: these baselines are calibrated on public aggregates and
long-run constants. The arb data book this site collects is the raw material for a
properly validated custom model later — once markets it tracked resolve, forecasts
can be scored against reality.</footer>
</div>
<script>""" + COMMON_JS + """
const SRC={soccer:'ClubElo',mlb:'MLB StatsAPI',nba:'ESPN'};
function bars(el,labels,probs,metrics){
 const win=probs.indexOf(Math.max(...probs));
 let html=labels.map((l,i)=>`<div class="rRow${i===win?' win':''}">
  <span class="nm" title="${esc(l)}">${esc(l)}</span>
  <div class="pbar"><div class="fill" style="width:${(probs[i]*100).toFixed(1)}%"></div></div>
  <span class="pc">${(probs[i]*100).toFixed(0)}%</span></div>`).join('');
 if(metrics&&metrics.length){
  html+=`<div class="brk"><div class="cap">Metric breakdown: home win share · weight</div>`+
   metrics.map(m=>`<div class="mxr"><span class="mn" title="${esc(m.name)}">${esc(m.name)}</span>
    <span class="mv" title="${esc(m.home)} vs ${esc(m.away)}">${esc(m.home)} · ${esc(m.away)}</span>
    <div class="mbar"><i style="width:${(m.p*100).toFixed(0)}%"></i></div>
    <span class="mp">${(m.p*100).toFixed(0)}%</span>
    <span class="mw">×${m.w.toFixed(2).replace('0.','.')}</span></div>`).join('')+`</div>`;
 }
 el.innerHTML=html;
}
async function predict(sport){
 const h=document.getElementById(sport+'-h').value;
 const a=document.getElementById(sport+'-a').value;
 if(!h||!a)return;
 const res=document.getElementById(sport+'-res');
 if(h===a){res.innerHTML='<span class="muted">pick two different teams</span>';return}
 try{
  const d=await(await fetch(`/api/predict?sport=${sport}&home=${encodeURIComponent(h)}&away=${encodeURIComponent(a)}`)).json();
  if(d.error){res.innerHTML=`<span class="err">${esc(d.error)}</span>`;return}
  bars(res,d.labels,d.probs,d.metrics);
  document.getElementById(sport+'-meth').textContent=d.method;
 }catch(e){res.innerHTML=`<span class="err">${SRC[sport]} didn't answer in time. Pick the teams again to retry.</span>`}
}
function fill(sport,teams,d1,d2){
 for(const suf of ['h','a']){
  const sel=document.getElementById(sport+'-'+suf);
  sel.innerHTML=teams.map(t=>`<option value="${esc(t.name)}">${esc(t.name)} — ${esc(t.meta)}</option>`).join('');
  sel.onchange=()=>predict(sport);
 }
 document.getElementById(sport+'-h').value=teams[d1].name;
 document.getElementById(sport+'-a').value=teams[d2].name;
 predict(sport);
}
/* One request per card, each with its own timeout and retries, so a slow
   source never holds the other cards hostage. */
async function load(sport,tries=0){
 const res=document.getElementById(sport+'-res'),ctl=new AbortController(),
  t=setTimeout(()=>ctl.abort(),30e3);
 let d=null;
 try{const r=await fetch('/api/models?sport='+sport,{signal:ctl.signal});d=(await r.json())[sport];}
 catch(e){}finally{clearTimeout(t)}
 if(d&&d.teams&&d.teams.length>1){
  const sn=document.getElementById(sport+'-season');if(sn)sn.textContent=d.season||'';
  fill(sport,d.teams,0,1);return}
 const msg=d&&d.error?d.error:`${SRC[sport]} is slow to respond.`;
 if(tries<3){res.innerHTML=`<span class="err">${esc(msg)} Retrying in 20 seconds…</span>`;
  setTimeout(()=>load(sport,tries+1),20e3);}
 else res.innerHTML=`<span class="err">${esc(msg)} Reload the page to try again later.</span>`;}
for(const s of ['soccer','mlb','nba'])load(s);
startPill(15000);
</script></body></html>"""
