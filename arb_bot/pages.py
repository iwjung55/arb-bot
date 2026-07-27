"""HTML for the ArbBot website: shared style, home page, dashboard.

Design: light "liquid glass" — translucent white-blue panels with
backdrop blur over a soft blue gradient. Chart blue #2a78d6 validated
for contrast/CVD on the light surface.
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
  td.links a,.leg a{display:inline-block;padding:12px 4px}
  .badge{min-height:36px;padding:9px 13px}
  input[type=checkbox]{width:22px;height:22px}
  .chk{gap:10px}
 }
 /* Compact the mobile nav: it was eating a fifth of the first screen. */
 @media (max-width:700px){
  nav{padding:10px 14px;gap:6px 14px;margin:14px 0 18px}
  nav .links{gap:6px;font-size:13.5px}
  .updated{margin-left:0;font-size:11.5px;padding:5px 11px}
  nav button.ghost{padding:8px 14px;font-size:11.5px;min-height:40px}
 }
 a.cta{display:inline-block;background:linear-gradient(180deg,#5aa2f7,#2f6fd4);color:#fff;
  font-weight:650;padding:12px 26px;border-radius:14px;text-decoration:none;font-size:15px;
  box-shadow:0 12px 32px rgba(63,130,230,.4), inset 0 1px 0 rgba(255,255,255,.25);
  transition:all .18s ease}
 a.cta:hover{transform:translateY(-1px);
  box-shadow:0 16px 40px rgba(63,130,230,.5), inset 0 1px 0 rgba(255,255,255,.25)}
 a.cta.sub{background:var(--glass-2);color:var(--accent);border:1px solid var(--brd);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
 .caution{font-size:12.5px;color:var(--warn);border:1px solid rgba(230,180,92,.28);
  border-radius:14px;padding:10px 16px;margin:0 0 8px;line-height:1.55;
  background:rgba(230,180,92,.07);backdrop-filter:blur(12px)}
 footer{color:var(--ink3);font-size:12.5px;line-height:1.7;margin-top:56px;
  border-top:1px solid var(--brd-soft);padding-top:18px}
</style>"""

HOME = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ArbBot — Polymarket ⇄ Kalshi Arbitrage Tracker</title>
""" + STYLE + """<style>
 .hero{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;margin-top:44px}
 .hero h1{font-size:clamp(30px,4.6vw,50px);line-height:1.08;letter-spacing:-.025em;margin:0 0 18px}
 .hero h1 em{font-style:normal;color:var(--accent)}
 .hero p{font-size:16.5px;color:var(--ink2);line-height:1.65;margin:0 0 26px;max-width:480px}
 .heroCard{padding:30px;text-align:center}
 .heroCard .lbl{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--ink3)}
 .heroCard .big{font-size:56px;font-weight:750;letter-spacing:-.03em;margin:8px 0 2px}
 .heroCard .big.pos{text-shadow:0 0 36px rgba(61,220,151,.4)}
 .heroCard .big.neg{text-shadow:0 0 36px rgba(255,138,147,.35)}
 .heroCard .mkt{font-size:13.5px;color:var(--ink2);line-height:1.5;min-height:40px}
 .steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
 .step{padding:24px}
 .step .n{width:30px;height:30px;border-radius:10px;background:var(--accent-soft);color:var(--accent);
  display:flex;align-items:center;justify-content:center;font-weight:750;margin-bottom:12px}
 .step b{display:block;font-size:15px;margin-bottom:6px}
 .step p{font-size:13.5px;color:var(--ink2);line-height:1.6;margin:0}
 .stats{display:flex;gap:0;flex-wrap:wrap;margin-top:36px;padding:8px 0}
 .stat{flex:1;min-width:130px;text-align:center;padding:16px 8px}
 .stat .v{font-size:26px;font-weight:750;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
 .stat .l{font-size:10.5px;color:var(--ink3);text-transform:uppercase;letter-spacing:.12em;margin-top:3px}
 @media(max-width:860px){.hero{grid-template-columns:1fr}}
</style></head><body>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/" class="on" aria-current="page">Home</a><a href="/dashboard">Dashboard</a><a href="/models">Models</a></div>
 <div class="updated" id="updated" role="status" aria-live="polite">
  <span class="dot" id="dot"></span><span id="upd-text">connecting…</span></div>
</nav>
<main>
<div class="hero">
 <div>
  <h1>The same bet.<br><em>Two different prices.</em></h1>
  <p>Polymarket and Kalshi often price identical events differently. ArbBot watches
   both order books in real time — politics, sports, crypto, weather, everything —
   nets out fees, and surfaces the moments the math says you can buy both sides
   for less than the guaranteed payout.</p>
  <a class="cta" href="/dashboard">Open the live dashboard</a>
  &nbsp; <a class="cta sub" href="#how">How it works</a>
 </div>
 <div class="panel heroCard">
  <div class="lbl">Best edge right now</div>
  <div class="big" id="best">–</div>
  <div class="mkt" id="best-mkt">warming up…</div>
  <a class="cta" style="margin-top:12px;font-size:13.5px;padding:10px 20px" href="/dashboard">View top 3 →</a>
 </div>
</div>

<h2 id="how">How it works</h2>
<div class="steps">
 <div class="panel step"><div class="n">1</div><b>Discover</b>
  <p>Every 30 minutes ArbBot fuzzy-matches thousands of active markets across both
   platforms — all categories — and tracks the strongest matches, plus any pairs
   you verify by hand.</p></div>
 <div class="panel step"><div class="n">2</div><b>Compare</b>
  <p>Every 5 seconds it pulls both order books, adds Kalshi's taker fee and a
   slippage buffer, and computes the true cost of buying YES on one side and NO
   on the other.</p></div>
 <div class="panel step"><div class="n">3</div><b>Act</b>
  <p>When both sides cost less than $1.00, that's an arbitrage edge. The dashboard
   shows the exact two-leg playbook with direct links and payouts for your stake —
   and can ping your Discord the moment one appears.</p></div>
</div>

<div class="panel stats" id="stats"></div>
</main>

<footer><b>Not verified, not advice.</b> Auto-matched pairs can have different
resolution rules on each platform — a “similar title” is not the same contract.
Real post-fee edges are rare, small, and disappear in seconds. ArbBot reads
public prices only; it never places orders.</footer>
</div>
<script>
let lastScanMs=null;
function tick(){
 if(lastScanMs===null)return;
 const s=Math.max(0,Math.round((Date.now()-lastScanMs)/1000));
 const box=document.getElementById('updated');
 box.classList.toggle('stale',s>30);
 document.getElementById('upd-text').innerHTML=s>30
  ?`stale — last update <b>${s}s ago</b>`:`live · updated <b>${s<2?'just now':s+'s ago'}</b>`;
}
setInterval(tick,1000);
async function refresh(){
 let d; try{d=await(await fetch('/api/state')).json()}catch(e){
  document.getElementById('upd-text').textContent='connection lost';
  document.getElementById('dot').className='dot err';return}
 if(d.last_scan)lastScanMs=Date.parse(d.last_scan); tick();
 const priced=d.rows.filter(r=>r.edge!==null);
 const best=priced.length?priced[0]:null;
 const el=document.getElementById('best');
 if(best){el.textContent=(best.edge>=0?'+':'')+(best.edge*100).toFixed(2)+'%';
  el.className='big '+(best.edge>=0?'pos':'neg');
  document.getElementById('best-mkt').textContent=best.pair;}
 document.getElementById('stats').innerHTML=[
  ['markets tracked',d.pairs_tracked],['live arbs now',d.opportunities.length],
  ['arbs found today',d.arbs_today],
  ['data points logged',(d.samples||0).toLocaleString()],
  ['scan interval',d.config.poll_seconds+'s']
 ].map(([l,v])=>`<div class="stat"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');
}
refresh();setInterval(refresh,10000);
</script></body></html>"""

DASHBOARD = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dashboard — ArbBot</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
""" + STYLE + """<style>
 .top3{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
 .op{padding:24px;position:relative;display:flex;flex-direction:column;gap:10px;
  transition:transform .25s ease, box-shadow .25s ease}
 .op:hover{transform:translateY(-3px);
  box-shadow:0 32px 70px rgba(2,6,16,.6), inset 0 1px 0 rgba(255,255,255,.10)}
 .op.first{border-color:rgba(121,184,255,.4);
  box-shadow:0 24px 60px rgba(41,98,192,.28), inset 0 1px 0 rgba(255,255,255,.14)}
 .op .rank{position:absolute;top:14px;right:20px;font-size:30px;font-weight:750;opacity:.10}
 .op .edgeRow{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
 .op .edge{font-size:38px;font-weight:750;letter-spacing:-.03em;line-height:1;
  text-shadow:0 0 28px rgba(61,220,151,.35)}
 .chip{font-size:11.5px;color:var(--ink3);font-variant-numeric:tabular-nums;
     border:1px solid var(--brd-soft);border-radius:99px;padding:2px 9px;background:var(--glass-2)}
 .chip.warn{color:var(--warn);border-color:rgba(230,180,92,.4)}
 .flag{font-size:11.5px;color:var(--warn);background:rgba(230,180,92,.07);
  border:1px solid rgba(230,180,92,.25);border-radius:10px;padding:6px 10px;line-height:1.5}
 .op .name{font-size:14px;line-height:1.45;font-weight:550;min-height:40px}
 .legs{display:flex;flex-direction:column;gap:6px}
 .leg{display:flex;align-items:center;gap:9px;background:var(--glass-2);
  border:1px solid var(--brd-soft);border-radius:11px;padding:8px 11px;font-size:13px}
 .leg .n{width:20px;height:20px;border-radius:7px;background:var(--accent-soft);color:var(--accent);
  display:flex;align-items:center;justify-content:center;font-weight:750;font-size:11.5px;flex:none}
 .leg a{margin-left:auto;font-weight:650;font-size:12.5px;text-decoration:none;white-space:nowrap}
 .leg b{font-variant-numeric:tabular-nums}
 .leg.payout{border-color:rgba(61,220,151,.3);background:rgba(61,220,151,.07)}
 .op .foot{font-size:12px;color:var(--ink2);display:flex;gap:10px;align-items:center;flex-wrap:wrap}
 /* Only the copy action is pushed right; the badge is now a <button> too. */
 .op .foot button.copy{margin-left:auto}
 .badge{font-size:10.5px;color:var(--ink2);border:1px solid var(--brd-soft);cursor:pointer;
  border-radius:99px;padding:3px 9px;background:var(--glass-2);white-space:nowrap;
  font-weight:600;font-family:inherit;line-height:1.4}
 .badge.ver{color:var(--pos);border-color:rgba(61,220,151,.3)}
 .badge:hover{border-color:var(--accent);color:var(--accent)}
 .vdetail{display:none;font-size:12px;line-height:1.6;background:var(--glass-2);
  border:1px solid var(--brd-soft);border-radius:11px;padding:10px 12px;color:var(--ink2)}
 .vdetail.open{display:block}
 .vdetail b{color:var(--ink)}
 .empty{padding:26px;font-size:14px;color:var(--ink2);line-height:1.7}
 .empty .closest{margin-top:10px;font-size:13px}
 .empty .closest div{padding:5px 0;border-top:1px solid var(--brd-soft)}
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
 .seg button.on{background:linear-gradient(180deg,#5aa2f7,#2f6fd4);color:#fff}
 .stakeIn{width:104px;background:var(--glass-2);border:1px solid var(--brd-soft);border-radius:99px;
  padding:7px 12px;font-size:12.5px;font-family:inherit;color:var(--ink);outline:none}
 .stakeIn:focus{border-color:var(--accent)}
 .lblc{font-size:12px;color:var(--ink3);font-weight:600}
 /* forecasts */
 .fcRow{display:flex;gap:16px;align-items:center;padding:10px 0;
  border-bottom:1px solid var(--brd-soft);flex-wrap:wrap}
 .fcRow:last-child{border-bottom:none}
 .fcName{flex:1;min-width:230px;font-size:13px;font-weight:550;line-height:1.4}
 .pbar{position:relative;flex:1.4;height:10px;border-radius:99px;min-width:170px;
  background:rgba(255,255,255,.06);border:1px solid var(--brd-soft)}
 .pbar .fill{height:100%;border-radius:99px;
  background:linear-gradient(90deg,#2f6fd4,#79b8ff);
  box-shadow:0 0 16px rgba(121,184,255,.35)}
 .pbar .tick{position:absolute;top:-4px;width:2.5px;height:17px;border-radius:2px}
 .tick.tp{background:#c48af7}
 .tick.tk{background:#3ddc97}
 .fcPct{width:56px;text-align:right;font-weight:750;font-size:15px;
  font-variant-numeric:tabular-nums}
 .fcLegend{font-size:11px;color:var(--ink3);display:flex;gap:14px;align-items:center;
  padding:2px 0 10px}
 .fcLegend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px}
 /* time to act */
 .ttaRow{display:flex;gap:14px;align-items:center;padding:11px 0;border-bottom:1px solid var(--brd-soft);
  font-size:13.5px;flex-wrap:wrap}
 .ttaRow:last-child{border-bottom:none}
 .ttaRow .e{font-weight:750;font-size:15px;font-variant-numeric:tabular-nums;min-width:72px}
 .ttaRow .nm{flex:1;min-width:200px;font-weight:550}
 .ttaRow .cl{color:var(--ink3);font-size:12px;white-space:nowrap}
 /* table */
 .tablebox{overflow-x:auto;padding:6px 18px 12px}
 table{width:100%;border-collapse:collapse;font-size:13px}
 th{font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase;letter-spacing:.1em;
  text-align:left;padding:12px 12px 9px 0;border-bottom:1px solid var(--brd);white-space:nowrap}
 th[data-k]{cursor:pointer;user-select:none}
 th[data-k]:hover,th[data-k]:focus-visible{color:var(--accent)}
 th.sorted::after{content:' ▾';color:var(--accent)}
 th.sorted.asc::after{content:' ▴'}
 td{padding:9px 12px 9px 0;border-bottom:1px solid var(--brd-soft);white-space:nowrap;
  color:var(--ink2);font-variant-numeric:tabular-nums}
 td.q{white-space:normal;min-width:220px;color:var(--ink);font-weight:550}
 td.num,th.num{text-align:right}
 tr:hover td{background:rgba(121,184,255,.05)}
 @keyframes flashbg{from{background:rgba(121,184,255,.14)}to{background:transparent}}
 tr.flash td{animation:flashbg 1.2s ease-out}
 .chartbox{height:210px;padding:18px}
 details{font-size:13.5px;color:var(--ink2);line-height:1.65;margin:14px 0 0}
 details summary{cursor:pointer;font-weight:600;color:var(--accent)}
 details .panel{padding:14px 18px;margin-top:8px}
 /* compact card layout for rows on narrow screens */
 @media(max-width:700px){
  .tablebox{padding:6px 16px 10px}
  table,tbody{display:block}
  thead{display:none}
  tr{display:grid;grid-template-columns:1fr 1fr;gap:3px 18px;padding:13px 2px;
     border-bottom:1px solid var(--brd)}
  td{display:flex;justify-content:space-between;border:none;padding:2px 0;white-space:normal}
  td::before{content:attr(data-l);font-size:10px;font-weight:700;color:var(--ink3);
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
 }
</style></head><body>
<a class="skip" href="#opps-h">Skip to opportunities</a>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/">Home</a><a href="/dashboard" class="on" aria-current="page">Dashboard</a><a href="/models">Models</a></div>
 <div class="updated" id="updated" role="status" aria-live="polite">
  <span class="dot" id="dot"></span><span id="upd-text">connecting…</span></div>
 <button class="ghost" id="notif-btn">notifications</button>
</nav>
<main>
<h1>Live arbitrage between Polymarket and Kalshi</h1>
<p class="sub">Both order books, priced after fees, refreshed every few seconds.</p>
<div class="caution">Pairs are auto-matched by title similarity and <b>not verified</b>:
click a match badge to compare exactly what each platform is asking. Verify both
rulebooks before trading. Not financial advice.</div>
<details><summary>How to read this dashboard</summary>
 <div class="panel">Buying YES on one platform and NO on the other pays exactly $1
 at resolution, <i>if both markets resolve identically</i>. “Cost/$1” is the all-in
 price of both legs including Kalshi's taker fee and a slippage buffer; anything
 under $1.000 is an <b>edge</b> (profit). “Depth” is how many contracts the thinner
 side can fill at that price, and “up to $X extractable” is depth × edge: the most
 the top of the book can actually pay you, which matters more than the percentage.
 Real edges are rare and vanish in seconds. The “live for” timer tells you how fresh
 one is, and a big edge that sits around for half an hour is usually a resolution
 mismatch wearing an arb costume, not free money.</div>
</details>

<h2 class="lead" id="opps-h" style="margin-bottom:8px">Money on the table right now</h2>
<div class="controls" style="margin:0 0 14px">
 <span class="lblc" id="stake-lbl">payouts shown for a stake of</span>
 <div class="seg" id="seg" role="group" aria-labelledby="stake-lbl">
  <button data-s="10">$10</button><button data-s="25">$25</button><button data-s="100">$100</button>
 </div>
 <input class="stakeIn" id="stakeIn" type="number" min="1" step="1"
  placeholder="custom" aria-label="Custom stake in dollars">
</div>
<div class="top3" id="top3" aria-live="polite" aria-labelledby="opps-h">
 <div class="panel empty">warming up…</div></div>

<h2>Closing soon <small>— profitable edges on markets that settle within 72 hours</small></h2>
<div class="panel" id="tta" style="padding:6px 18px"><div class="ttaRow muted">warming up…</div></div>

<h2>Forecasts <small>— market-implied probability, both venues blended · prediction
 markets are the sharpest forecasters available</small></h2>
<div class="panel" style="padding:12px 20px 8px">
 <div class="fcLegend"><span><i style="background:#c48af7"></i>Polymarket</span>
  <span><i style="background:#3ddc97"></i>Kalshi</span>
  <span class="muted">· bar = blended consensus</span></div>
 <div id="fc"><div class="fcRow muted">warming up…</div></div>
</div>

<h2>+EV value bets <small>— one venue priced below the other's implied fair value ·
 directional, NOT risk-free</small></h2>
<div class="panel tablebox"><table id="ev"><thead><tr>
 <th>Bet</th><th>Market</th><th class="num">Price</th><th class="num">Fair</th>
 <th class="num">EV / contract</th><th class="num">Expected on stake</th>
 <th class="num">Win prob</th><th></th></tr></thead><tbody></tbody></table></div>

<div class="controls">
 <input type="search" id="q" placeholder="search markets…">
 <label class="chk"><input type="checkbox" id="dust" checked>
  hide illiquid pairs (any side under 2¢)</label>
 <span class="muted" style="font-size:12px;margin-left:auto" id="count"></span>
 <a class="ghost" href="/export.csv">⤓ export data (CSV)</a>
</div>

<h2>The list <small>— every tracked pair · click a column to sort</small></h2>
<div class="panel tablebox"><table id="watch">
 <caption class="vh">Every tracked market pair with both venues' prices and the
  post-fee edge. Market, Match, Cost and Edge columns are sortable.</caption>
 <thead><tr>
 <th scope="col" data-k="pair" tabindex="0" role="button" title="Polymarket question">Market</th>
 <th scope="col" data-k="similarity" tabindex="0" role="button" title="Title similarity score; 'verified' = hand-confirmed">Match</th>
 <th scope="col" class="num" title="Cheapest ask for YES on Polymarket">Poly Y</th>
 <th scope="col" class="num" title="Cheapest ask for NO on Polymarket">Poly N</th>
 <th scope="col" class="num" title="Effective YES ask on Kalshi">Kalshi Y</th>
 <th scope="col" class="num" title="Effective NO ask on Kalshi">Kalshi N</th>
 <th scope="col" title="Cheapest YES+NO combination across both platforms">Best combo</th>
 <th scope="col" class="num" data-k="cost" tabindex="0" role="button" title="All-in cost per $1 payout, incl. Kalshi fee + slippage">Cost/$1</th>
 <th scope="col" class="num sorted" data-k="edge" tabindex="0" role="button" aria-sort="descending" title="Profit per $1 pair if both markets resolve identically">Edge</th>
 <th scope="col"><span class="vh">Links</span></th></tr></thead><tbody></tbody></table></div>

<h2>Best edge over time <small>— % per $1 pair after fees · one point per minute,
 kept across restarts</small></h2>
<div class="panel chartbox"><canvas id="chart"></canvas></div>

<h2>Opportunity log <small>— one row per episode: when it appeared, how good it got, how long it lasted</small></h2>
<div class="panel tablebox"><table id="hist"><thead><tr>
 <th>Started (UTC)</th><th>Market</th><th>Combo</th><th class="num">Peak edge</th>
 <th class="num">Lasted</th><th>Status</th></tr></thead><tbody></tbody></table></div>

</main>
<footer>ArbBot reads public prices only; it never places orders. Set the
<code>DISCORD_WEBHOOK_URL</code> environment variable to get a Discord ping the
moment a new arb appears.</footer>
</div>
<script>
let chart; const seen=new Set(); const prevCost=new Map(); const openV=new Set();
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pct=e=>e===null||e===undefined?'<span class="muted">–</span>'
 :`<span class="${e>=0?'pos':'neg'}">${e>=0?'+':''}${(e*100).toFixed(2)}%</span>`;
const f=v=>v===null||v===undefined?'–':(+v).toFixed(3);
const badge=r=>r.verified?'<span class="badge ver">verified</span>'
 :`<button type="button" class="badge" aria-expanded="${openV.has(r.pair)}"
    title="compare both platforms' titles">${esc(Math.round(r.similarity))}% match</button>`;
function durTxt(ms){const s=Math.max(0,Math.round(ms/1000));
 if(s<60)return s+'s';const m=Math.floor(s/60);
 if(m<60)return m+'m '+(s%60)+'s';
 const h=Math.floor(m/60);if(h<48)return h+'h '+(m%60)+'m';
 return Math.floor(h/24)+'d '+(h%24)+'h';}
function closesIn(r){if(!r.closes)return null;
 const ms=Date.parse(r.closes)-Date.now();return isNaN(ms)?null:ms;}

document.getElementById('notif-btn').onclick=async e=>{
 const p=await Notification.requestPermission();
 e.target.textContent=p==='granted'?'notifications on':'blocked';};
if('Notification' in window&&Notification.permission==='granted')
 document.getElementById('notif-btn').textContent='notifications on';
function notify(o){
 const key=o.pair+'|'+o.combo;
 if(seen.has(key))return;
 seen.add(key);setTimeout(()=>seen.delete(key),15*60*1000);
 if('Notification' in window&&Notification.permission==='granted')
  new Notification('Arb '+(o.edge*100).toFixed(2)+'%: '+o.pair,
   {body:o.combo+' — cost '+o.cost+'/$1'});}

let lastScanMs=null,lastScanClock='',warming=true;
function tick(){
 const box=document.getElementById('updated'),txt=document.getElementById('upd-text');
 if(lastScanMs===null){if(warming)txt.textContent='scanner warming up — first prices in a few seconds…';return}
 const s=Math.max(0,Math.round((Date.now()-lastScanMs)/1000));
 const stale=s>30;box.classList.toggle('stale',stale);
 txt.innerHTML=stale?`stale — last update <b>${s}s ago</b> (${lastScanClock} UTC)`
  :`live · updated <b>${s<2?'just now':s+'s ago'}</b> · ${lastScanClock} UTC`;
 document.querySelectorAll('[data-since]').forEach(el=>{
  el.textContent='live for '+durTxt(Date.now()-Date.parse(el.dataset.since))});
}
setInterval(tick,1000);

/* stake selector */
let stake=+(localStorage.getItem('stake')||10);
const seg=document.getElementById('seg'),stakeIn=document.getElementById('stakeIn');
function paintStake(){
 seg.querySelectorAll('button').forEach(b=>b.classList.toggle('on',+b.dataset.s===stake));
 if(![10,25,100].includes(stake))stakeIn.value=stake;}
seg.querySelectorAll('button').forEach(b=>b.onclick=()=>{
 stake=+b.dataset.s;stakeIn.value='';localStorage.setItem('stake',stake);paintStake();render();});
stakeIn.oninput=()=>{const v=Math.max(1,Math.floor(+stakeIn.value||0));
 if(v>=1){stake=v;localStorage.setItem('stake',stake);paintStake();render();}};
paintStake();

function legRow(l,i){return `<div class="leg"><span class="n">${i+1}</span>
 <span>Buy <b>${esc(l.side)}</b> on ${esc(l.platform)} @ <b>$${(+l.price).toFixed(3)}</b></span>
 <a href="${esc(l.url)}" target="_blank">open ↗</a></div>`;}

function payoutRow(r){
 const back=stake/r.cost, profit=back-stake;
 return `<div class="leg payout"><span class="n">$</span>
  <span>stake <b>$${stake}</b> → collect <b>$${back.toFixed(2)}</b> at resolution</span>
  <span class="pos" style="margin-left:auto;font-weight:700">+$${profit.toFixed(2)}</span></div>`;}

function planText(r){
 return r.pair+'\\n'+(r.legs||[]).map((l,i)=>
  `${i+1}. Buy ${l.side} on ${l.platform} @ $${(+l.price).toFixed(3)} — ${l.url}`).join('\\n')
  +`\\nCost $${f(r.cost)}/$1 · edge ${(r.edge*100).toFixed(2)}%`;}

function topCard(r,i){
 const ci=closesIn(r);
 const liveMs=r.since?Date.now()-Date.parse(r.since):0;
 const bookUsd=r.depth!==null&&r.cost!==null?r.depth*r.cost:null;
 const cap=r.depth!==null?r.depth*r.edge:null;
 const flags=[];
 if(bookUsd!==null&&bookUsd<25)flags.push(
  '⚠ thin book (~$'+bookUsd.toFixed(0)+' on the small side) — edges this size are usually stale quotes that vanish or fill you when you\\'re already wrong');
 if(liveMs>30*60*1000&&r.edge>0.02)flags.push(
  '⚠ this edge has sat unclaimed for '+durTxt(liveMs)+' — real mispricings get taken in seconds; double-check the two markets actually resolve identically');
 return `<div class="panel op${i===0?' first':''}" data-pair="${esc(r.pair)}"><div class="rank">${i+1}</div>
  <div class="edgeRow"><span class="edge pos">+${(r.edge*100).toFixed(2)}%</span>
   ${r.since?`<span class="chip" data-since="${esc(r.since)}">live</span>`:''}
   ${ci!==null?`<span class="chip${ci<3600e3?' warn':''}">closes in ${durTxt(ci)}${ci<3600e3?' ⚠':''}</span>`:''}</div>
  <div class="name">${esc(r.pair)}</div>
  <div class="legs">${(r.legs||[]).map(legRow).join('')}${payoutRow(r)}</div>
  ${flags.map(t=>`<div class="flag">${t}</div>`).join('')}
  <div class="foot">${badge(r)}
   · up to <b>$${cap===null?'–':cap.toFixed(2)}</b> extractable at top of book
   · cost $${f(r.cost)} <span class="muted">(incl. $${f(r.fee)} fee + $${f(D?.config?.slippage)} slip)</span>
   <button class="ghost copy" data-pair="${esc(r.pair)}">copy plan</button></div>
  <div class="vdetail${openV.has(r.pair)?' open':''}"><b>Polymarket asks:</b> ${esc(r.pair)}<br>
   <b>Kalshi asks:</b> ${esc(r.kalshi_title||'–')}<br>
   <b>Closes:</b> Poly ${esc((r.poly_end||'?').slice(0,10))} · Kalshi ${esc((r.kalshi_close||'?').slice(0,10))}
   — if these don't describe the same event, this is NOT an arb.</div></div>`;}

function emptyState(priced){
 const c=priced.slice(0,3).map(r=>
  `<div>${pct(r.edge)} — ${esc(r.pair)} <span class="muted">(${esc(r.combo)||'–'})</span></div>`).join('');
 return `<div class="panel empty" style="grid-column:1/-1">
  <b>No profitable arbs right now.</b> That's normal: real post-fee edges appear a
  few times a day and last seconds. You'll get a browser or Discord ping when one shows up.
  <div class="closest"><span class="muted">Closest to flipping positive:</span>${c||' none priced yet'}</div></div>`;}

document.getElementById('top3').addEventListener('click',e=>{
 const cp=e.target.closest('button.copy');
 if(cp){const r=(D?.rows||[]).find(x=>x.pair===cp.dataset.pair);
  if(r){navigator.clipboard.writeText(planText(r)).then(()=>{
   cp.textContent='copied ✓';setTimeout(()=>{cp.textContent='copy plan'},1500);});}
  return;}
 const b=e.target.closest('.badge');if(!b)return;
 const pair=b.closest('.op')?.dataset.pair;if(!pair)return;
 openV.has(pair)?openV.delete(pair):openV.add(pair);render();});

const dust=document.getElementById('dust'),q=document.getElementById('q');
dust.checked=(localStorage.getItem('dust')??'1')==='1';
dust.onchange=()=>{localStorage.setItem('dust',dust.checked?'1':'0');render()};
q.oninput=()=>render();
let D=null;

/* sortable columns */
let sortKey='edge',sortAsc=false;
document.querySelectorAll('#watch th[data-k]').forEach(th=>{
 const apply=()=>{
  const k=th.dataset.k;
  if(sortKey===k)sortAsc=!sortAsc;else{sortKey=k;sortAsc=(k==='pair');}
  document.querySelectorAll('#watch th').forEach(t=>{
   t.classList.remove('sorted','asc');t.removeAttribute('aria-sort');});
  th.classList.add('sorted');if(sortAsc)th.classList.add('asc');
  th.setAttribute('aria-sort',sortAsc?'ascending':'descending');
  render();};
 th.onclick=apply;
 th.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();apply();}};});

function visible(r){
 if(q.value&&!r.pair.toLowerCase().includes(q.value.toLowerCase()))return false;
 if(dust.checked){
  const ps=[r.poly_yes,r.poly_no,r.kalshi_yes,r.kalshi_no];
  if(ps.some(p=>p===null||p<0.02))return false;}
 return true;}

function sortRows(rows){
 const nil=sortAsc?Infinity:-Infinity;
 return rows.slice().sort((a,b)=>{
  let va=a[sortKey],vb=b[sortKey];
  if(sortKey==='pair')return sortAsc?a.pair.localeCompare(b.pair):b.pair.localeCompare(a.pair);
  va=va===null||va===undefined?nil:+va;vb=vb===null||vb===undefined?nil:+vb;
  return sortAsc?va-vb:vb-va;});}

function render(){
 if(!D)return;const d=D;
 const priced=d.rows.filter(r=>r.edge!==null);
 const pos=priced.filter(r=>r.edge>0);
 document.getElementById('top3').innerHTML=
  pos.length?pos.slice(0,3).map(topCard).join(''):emptyState(priced);

 /* Only profitable edges on genuinely soon-closing markets belong here.
    A negative edge is never something to act on, and a market 800 days out
    is not "closing soon" — both made this section actively misleading. */
 const SOON=72*3600e3;
 const tta=priced.filter(r=>{const ci=closesIn(r);
   return r.edge>0&&ci!==null&&ci>0&&ci<=SOON;}).slice(0,3);
 document.getElementById('tta').innerHTML=tta.length?tta.map(r=>{
  const ci=closesIn(r);
  return `<div class="ttaRow"><span class="e pos">+${(r.edge*100).toFixed(2)}%</span>
   <span class="nm">${esc(r.pair)}</span>
   <span class="cl">${esc(r.combo)||''} · settles in ${durTxt(ci)}</span>
   <span><a href="${esc(r.poly_url)}" target="_blank">poly</a> ·
    <a href="${esc(r.kalshi_url)}" target="_blank">kalshi</a></span></div>`;}).join('')
  :'<div class="ttaRow muted">nothing profitable settling in the next 72 hours</div>';

 /* forecasts: blended market-implied probabilities */
 const fc=d.rows.filter(r=>r.consensus!==null&&visible(r))
   .slice().sort((a,b)=>b.consensus-a.consensus).slice(0,12);
 document.getElementById('fc').innerHTML=fc.map(r=>{
  const dis=r.poly_prob!==null&&r.kalshi_prob!==null
    ?Math.abs(r.poly_prob-r.kalshi_prob):0;
  return `<div class="fcRow">
   <div class="fcName">${esc(r.pair)}${dis>0.15
     ?' <span class="chip warn" title="the venues disagree a lot — the pair may not be equivalent">venues disagree ⚠</span>':''}</div>
   <div class="pbar"><div class="fill" style="width:${(r.consensus*100).toFixed(1)}%"></div>
    ${r.poly_prob!==null?`<span class="tick tp" style="left:${(r.poly_prob*100).toFixed(1)}%" title="Polymarket ${(r.poly_prob*100).toFixed(0)}%"></span>`:''}
    ${r.kalshi_prob!==null?`<span class="tick tk" style="left:${(r.kalshi_prob*100).toFixed(1)}%" title="Kalshi ${(r.kalshi_prob*100).toFixed(0)}%"></span>`:''}</div>
   <div class="fcPct">${(r.consensus*100).toFixed(0)}%</div></div>`;}).join('')
  ||'<div class="fcRow muted">no liquid pairs to forecast yet</div>';

 /* +EV value bets */
 const evs=d.rows.filter(r=>r.ev_bet&&visible(r))
   .slice().sort((a,b)=>b.ev_bet.ev-a.ev_bet.ev).slice(0,8);
 document.querySelector('#ev tbody').innerHTML=evs.map(r=>{
  const b=r.ev_bet, url=b.platform==='Kalshi'?r.kalshi_url:r.poly_url;
  const contracts=stake/b.price, exp=contracts*b.ev;
  return `<tr><td data-l="bet">Buy <b>${esc(b.side)}</b> on ${esc(b.platform)}</td>
   <td class="q">${esc(r.pair)}</td>
   <td class="num" data-l="price">$${b.price.toFixed(3)}</td>
   <td class="num" data-l="fair">$${b.fair.toFixed(3)}</td>
   <td class="num pos" data-l="ev">+$${b.ev.toFixed(3)}</td>
   <td class="num pos" data-l="expected">+$${exp.toFixed(2)} on $${stake}</td>
   <td class="num" data-l="win prob">${(b.fair*100).toFixed(0)}%</td>
   <td><a href="${esc(url)}" target="_blank">open ↗</a></td></tr>`;}).join('')
  ||`<tr><td colspan="8" class="muted">none clearing the bar right now
    (EV ≥ ${(d.config.ev_min*100).toFixed(0)}¢/contract after fees, win prob ≥
    ${(d.config.ev_min_prob*100).toFixed(0)}%) — a ${(d.config.ev_min_prob*100).toFixed(0)}%
    bet still loses ${(100-d.config.ev_min_prob*100).toFixed(0)}% of the time</td></tr>`;

 const rows=sortRows(d.rows.filter(visible));
 document.getElementById('count').textContent=
  rows.length+' of '+d.rows.length+' pairs shown';
 document.querySelector('#watch tbody').innerHTML=rows.map(r=>{
  const changed=prevCost.has(r.pair)&&prevCost.get(r.pair)!==r.cost;
  prevCost.set(r.pair,r.cost);
  return `<tr${changed?' class="flash"':''}><td class="q">${esc(r.pair)}</td>
   <td class="match" data-l="match">${badge(r)}</td>
   <td class="num py" data-l="poly yes">${f(r.poly_yes)}</td>
   <td class="num pn" data-l="poly no">${f(r.poly_no)}</td>
   <td class="num ky" data-l="kalshi yes">${f(r.kalshi_yes)}</td>
   <td class="num kn" data-l="kalshi no">${f(r.kalshi_no)}</td>
   <td class="combo" data-l="best combo">${esc(r.combo)||'–'}</td>
   <td class="num cost" data-l="cost/$1">${f(r.cost)}</td>
   <td class="num edge" data-l="edge">${pct(r.edge)}</td>
   <td class="links"><a href="${esc(r.poly_url)}" target="_blank">poly</a> ·
    <a href="${esc(r.kalshi_url)}" target="_blank">kalshi</a></td></tr>`}).join('')
  ||'<tr><td colspan="10" class="muted">nothing matches the current filters</td></tr>';
 document.querySelector('#hist tbody').innerHTML=(d.history||[]).slice(0,30).map(h=>{
  const dur=Date.parse(h.last)-Date.parse(h.first);
  return `<tr><td data-l="started">${esc((h.first||'').replace('T',' ').slice(5,19))}</td>
   <td class="q">${esc(h.pair)}</td><td class="combo" data-l="combo">${esc(h.combo)}</td>
   <td class="num edge" data-l="peak edge">${pct(h.peak_edge)}</td>
   <td class="num cost" data-l="lasted">${h.live?durTxt(Date.now()-Date.parse(h.first)):durTxt(dur)}</td>
   <td class="match" data-l="status">${h.live?'<span class="pos">● live</span>':'<span class="muted">ended</span>'}</td></tr>`}).join('')
  ||'<tr><td colspan="6" class="muted">no opportunities logged yet — they\\'ll appear here with peak edge and duration</td></tr>';
 tick();
}

async function refresh(){
 let d;try{d=await(await fetch('/api/state')).json()}catch(e){
  document.getElementById('upd-text').textContent='connection lost';
  document.getElementById('updated').classList.add('stale');
  document.getElementById('dot').className='dot err';return}
 document.getElementById('dot').className=d.status==='ok'?'dot':'dot err';
 if(d.last_scan){lastScanMs=Date.parse(d.last_scan);
  lastScanClock=d.last_scan.replace('T',' ').slice(11,19);warming=false}
 tick();
 D=d;render();
 d.opportunities.forEach(notify);
 const pts=d.edge_series.map(p=>({x:p.t,y:p.edge}));
 if(!chart){chart=new Chart(document.getElementById('chart'),{type:'line',
  data:{datasets:[{label:'best edge',data:pts,borderColor:'#4f97ee',borderWidth:2,
   pointRadius:0,pointHitRadius:8,backgroundColor:'rgba(79,151,238,.10)',
   fill:true,tension:.35,spanGaps:true}]},
  options:{maintainAspectRatio:false,animation:false,
   parsing:{xAxisKey:'x',yAxisKey:'y'},interaction:{mode:'index',intersect:false},
   scales:{x:{ticks:{color:'#66748f',maxTicksLimit:10,font:{size:10}},grid:{display:false},
    border:{color:'rgba(255,255,255,.14)'}},
    y:{ticks:{color:'#66748f',font:{size:10},callback:v=>v+'%'},
     grid:{color:'rgba(255,255,255,.05)'},border:{display:false}}},
   plugins:{legend:{display:false},
    tooltip:{backgroundColor:'#0d1526',borderColor:'rgba(255,255,255,.16)',borderWidth:1,
     titleColor:'#a9b7d0',bodyColor:'#eef3fb',padding:10,displayColors:false,
     callbacks:{label:c=>'best edge '+c.parsed.y+'%'}}}}});}
 else{chart.data.datasets[0].data=pts;chart.update('none')}
}
refresh();setInterval(refresh,5000);
</script></body></html>"""

MODELS = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Models — ArbBot</title>
""" + STYLE + """<style>
 .mgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(430px,1fr));gap:16px}
 .mcard{padding:24px;display:flex;flex-direction:column;gap:12px}
 .mcard h3{margin:0;font-size:16px;font-weight:700;letter-spacing:-.01em}
 .mcard .src{font-size:11.5px;color:var(--ink3)}
 .mcard .src a{color:var(--ink3);text-decoration:underline}
 .selRow{display:flex;gap:10px;align-items:center}
 .selRow label{font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase;
  letter-spacing:.1em;width:44px;flex:none}
 select.sel{flex:1;background:rgba(13,21,38,.8);border:1px solid var(--brd);border-radius:10px;
  padding:9px 12px;color:var(--ink);font-family:inherit;font-size:13px;outline:none;min-width:0}
 select.sel:focus{border-color:var(--accent)}
 .res{display:flex;flex-direction:column;gap:8px;min-height:96px}
 .rRow{display:flex;gap:12px;align-items:center}
 .rRow .nm{width:34%;font-size:12.5px;font-weight:600;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
 .rRow .pbar{flex:1;position:relative;height:10px;border-radius:99px;
  background:rgba(255,255,255,.06);border:1px solid var(--brd-soft)}
 .rRow .fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#2f6fd4,#79b8ff);
  box-shadow:0 0 14px rgba(121,184,255,.3);transition:width .5s ease}
 .rRow.win .fill{background:linear-gradient(90deg,#1d9d6b,#3ddc97);
  box-shadow:0 0 14px rgba(61,220,151,.35)}
 .rRow .pc{width:52px;text-align:right;font-weight:750;font-size:14px;
  font-variant-numeric:tabular-nums}
 .meth{font-size:11.5px;color:var(--ink3);line-height:1.55;border-top:1px solid var(--brd-soft);
  padding-top:10px}
 .mcard.dim{opacity:.65}
 .err{font-size:12.5px;color:var(--warn)}
 /* metric breakdown */
 .brk{border-top:1px solid var(--brd-soft);padding-top:8px;display:flex;
  flex-direction:column;gap:5px}
 .brk .cap{font-size:10px;font-weight:700;color:var(--ink3);text-transform:uppercase;
  letter-spacing:.12em;padding-bottom:2px}
 .mrow{display:flex;align-items:center;gap:10px;font-size:11.5px;color:var(--ink2)}
 .mrow .mn{width:132px;flex:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .mrow .mv{flex:1;min-width:0;text-align:right;color:var(--ink3);
  font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .mrow .mbar{width:52px;height:5px;border-radius:99px;background:rgba(255,255,255,.07);
  overflow:hidden;flex:none}
 .mrow .mbar i{display:block;height:100%;background:linear-gradient(90deg,#2f6fd4,#79b8ff)}
 .mrow .mp{width:34px;text-align:right;font-weight:650;font-variant-numeric:tabular-nums;flex:none}
 .mrow .mw{width:32px;text-align:right;color:var(--ink3);font-size:10px;flex:none}
</style></head><body>
<div class="blob b1"></div><div class="blob b2"></div>
<div class="wrap">
<nav><a class="brand" href="/">arb<em>bot</em><small>poly ⇄ kalshi</small></a>
 <div class="links"><a href="/">Home</a><a href="/dashboard">Dashboard</a>
  <a href="/models" class="on" aria-current="page">Models</a></div>
</nav>
<main>
<h1>Predictive models</h1>
<p class="sub">Published methods, live public inputs, every metric shown.</p>
<div class="caution">These are <b>documented baseline models with live public inputs</b>:
ratings and standings, no injuries, lineups or schedule context. Treat them as a
starting point, not an edge. Not betting advice.</div>

<h2 class="lead">Head-to-head predictors <small>— pick two teams, get win probabilities</small></h2>
<div class="mgrid">
 <div class="panel mcard" id="c-soccer">
  <h3>⚽ Club Soccer</h3>
  <div class="src">live Elo ratings from <a href="http://clubelo.com" target="_blank">clubelo.com</a>
   · top 120 clubs worldwide</div>
  <div class="selRow"><label>home</label><select class="sel" id="soccer-h"></select></div>
  <div class="selRow"><label>away</label><select class="sel" id="soccer-a"></select></div>
  <div class="res" id="soccer-res"><span class="muted">loading ratings…</span></div>
  <div class="meth" id="soccer-meth">Elo win expectancy with +65 home advantage,
   blended with momentum, 1-year trajectory, peak form and division level;
   draw share from World Football Elo's empirical curve.</div>
 </div>
 <div class="panel mcard" id="c-mlb">
  <h3>⚾ Baseball (MLB)</h3>
  <div class="src">live standings from the official MLB StatsAPI</div>
  <div class="selRow"><label>home</label><select class="sel" id="mlb-h"></select></div>
  <div class="selRow"><label>away</label><select class="sel" id="mlb-a"></select></div>
  <div class="res" id="mlb-res"><span class="muted">loading standings…</span></div>
  <div class="meth" id="mlb-meth">Bill James log5 head-to-head on current win%,
   home edge from the long-run 54% home win rate.</div>
 </div>
 <div class="panel mcard" id="c-nba">
  <h3>🏀 Basketball (NBA)</h3>
  <div class="src">standings from ESPN's public API (off-season: last season's records)</div>
  <div class="selRow"><label>home</label><select class="sel" id="nba-h"></select></div>
  <div class="selRow"><label>away</label><select class="sel" id="nba-a"></select></div>
  <div class="res" id="nba-res"><span class="muted">loading standings…</span></div>
  <div class="meth" id="nba-meth">log5 on win%, home edge from the long-run
   ~57.5% home win rate.</div>
 </div>
 <div class="panel mcard">
  <h3>🗳 Politics &amp; everything else</h3>
  <div class="src">live from Polymarket + Kalshi order books</div>
  <div class="res" style="min-height:0"><p style="margin:6px 0;font-size:13.5px;color:var(--ink2);line-height:1.6">
   For elections and world events, the best available model <i>is</i> the market:
   the Forecasts section blends both venues' implied probabilities into one
   consensus per event — sharper than any single pundit or poll model.</p></div>
  <a class="cta sub" style="align-self:flex-start" href="/dashboard">Open Forecasts →</a>
  <div class="meth">Mid-of-book implied probability per venue, liquidity-blind blend.</div>
 </div>
 <div class="panel mcard dim">
  <h3>⛳ Golf</h3>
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
<script>
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function bars(el,labels,probs,metrics){
 const win=probs.indexOf(Math.max(...probs));
 let html=labels.map((l,i)=>`<div class="rRow${i===win?' win':''}">
  <span class="nm" title="${esc(l)}">${esc(l)}</span>
  <div class="pbar"><div class="fill" style="width:${(probs[i]*100).toFixed(1)}%"></div></div>
  <span class="pc">${(probs[i]*100).toFixed(0)}%</span></div>`).join('');
 if(metrics&&metrics.length){
  html+=`<div class="brk"><div class="cap">metric breakdown — home win share · weight</div>`+
   metrics.map(m=>`<div class="mrow"><span class="mn" title="${esc(m.name)}">${esc(m.name)}</span>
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
 }catch(e){res.innerHTML='<span class="err">prediction failed — try again</span>'}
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
(async()=>{
 let d;try{d=await(await fetch('/api/models')).json()}catch(e){
  for(const s of ['soccer','mlb','nba'])
   document.getElementById(s+'-res').innerHTML='<span class="err">could not load data sources</span>';
  return}
 for(const s of ['soccer','mlb','nba']){
  if(d[s]&&d[s].teams.length>1)fill(s,d[s].teams,0,1);
  else document.getElementById(s+'-res').innerHTML=
   `<span class="err">source unavailable${d[s]&&d[s].error?': '+esc(d[s].error):''}</span>`;
 }
})();
</script></body></html>"""
