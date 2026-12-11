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
<script defer src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
""" + STYLE + """<style>
 .w{color:var(--warn)}
 .updated b.pos{color:var(--pos)} .updated b.w{color:var(--warn)}
 body[data-state=arb] .updated{border-color:rgba(61,220,151,.42)}
 body[data-state=suspect] .updated{border-color:rgba(230,180,92,.38)}

 /* ── One row idiom ─────────────────────────────────────────────────────
    Every list on this page shares one anatomy:
        [figure]   [market name + one meta line]   [actions]
    A live arb is the same anatomy at ticket size, with its two legs below.
    One structure at two densities: read one row and you can read them all. */
 .rows{padding:2px 22px}
 .rows.flush{padding:0}
 .mrow{display:grid;grid-template-columns:6.25rem minmax(0,1fr) auto;gap:3px 18px;
  align-items:center;padding:13px 0;border-bottom:1px solid var(--brd-soft)}
 .rows>.mrow:last-child{border-bottom:none}
 .fig{font-size:17px;font-weight:750;letter-spacing:-.015em;line-height:1.1;
  font-variant-numeric:tabular-nums;white-space:nowrap}
 .fig small{display:block;font-size:11px;font-weight:600;color:var(--ink3);
  letter-spacing:0;margin-top:4px;white-space:normal;line-height:1.3}
 .nm{font-size:13.5px;font-weight:550;line-height:1.4;color:var(--ink);overflow-wrap:anywhere}
 .meta{font-size:12px;color:var(--ink3);line-height:1.55;margin-top:3px}
 .meta b{color:var(--ink2);font-weight:650}
 .act{display:flex;gap:14px;align-items:center;justify-content:flex-end;
  white-space:nowrap;font-size:12.5px}
 .act a{font-weight:650;text-decoration:none}
 .act a:hover{text-decoration:underline}
 .none{margin:0;padding:16px 0;font-size:13px;color:var(--ink2)}
 .cap{margin:12px 0 2px;font-size:12px;color:var(--ink3)}
 .mrow .pbar{position:relative;height:8px;border-radius:99px;margin-top:9px;max-width:440px;
  background:rgba(255,255,255,.06);border:1px solid var(--brd-soft)}
 .pbar .fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#2f6fd4,#79b8ff)}
 .pbar .tick{position:absolute;top:-4px;width:2.5px;height:14px;border-radius:2px}
 .tick.tp{background:#c48af7} .tick.tk{background:#3ddc97}
 .fcLegend{font-size:11.5px;color:var(--ink3);display:flex;gap:16px;align-items:center;
  padding:14px 22px 2px}
 .fcLegend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:6px}

 /* ── The arb slot: the same anatomy at ticket size ───────────────────
    Its height is reserved in every state so an arb arriving never pushes
    the rest of the page out from under a reader's cursor. */
 .tickets{display:flex;flex-direction:column;gap:14px;min-height:252px}
 .ticket{padding:22px 24px 18px;display:flex;flex-direction:column;gap:14px;
  border-color:rgba(61,220,151,.34);
  box-shadow:0 28px 70px rgba(2,6,16,.55),0 14px 40px rgba(24,140,96,.14),
   inset 0 1px 0 rgba(255,255,255,.12)}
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
 .badge{font-size:10.5px;color:var(--ink2);border:1px solid var(--brd-soft);cursor:pointer;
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
 .seg button.on{background:linear-gradient(180deg,#5aa2f7,#2f6fd4);color:#fff}
 .stakeIn{width:104px;background:var(--glass-2);border:1px solid var(--brd-soft);border-radius:99px;
  padding:7px 12px;font-size:12.5px;font-family:inherit;color:var(--ink);outline:none}
 .stakeIn:focus{border-color:var(--accent)}
 .lblc{font-size:12px;color:var(--ink3);font-weight:600}
 /* table: the one place many numbers need comparing side by side */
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
 tr.detail td{white-space:normal;font-size:12.5px;line-height:1.65;background:rgba(255,255,255,.03);
  padding:10px 12px}
 tr.detail b{color:var(--ink)}
 .chartbox{height:210px;padding:18px}
 details{font-size:13.5px;color:var(--ink2);line-height:1.65;margin:14px 0 0}
 details summary{cursor:pointer;font-weight:600;color:var(--accent)}
 details .panel{padding:14px 18px;margin-top:8px}
 @media(max-width:700px){
  .rows{padding:2px 16px}
  .mrow{grid-template-columns:4.75rem minmax(0,1fr);gap:2px 14px}
  .mrow>.act{grid-column:2;justify-content:flex-start;margin-top:6px}
  .mrow>.act:empty{display:none}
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
<div class="caution">Pairs are auto-matched by title similarity and <b>not verified</b>:
click a match badge to compare exactly what each platform is asking. Verify both
rulebooks before trading. Not financial advice.</div>
<details><summary>How to read this dashboard</summary>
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
 sounding the alarm.</div>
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

<h2>Forecasts <small>— market-implied probability, both venues blended · when the
 venues disagree, the pair may not be the same event</small></h2>
<div class="panel">
 <div class="fcLegend" aria-hidden="true"><span><i style="background:#c48af7"></i>Polymarket</span>
  <span><i style="background:#3ddc97"></i>Kalshi</span>
  <span>bar = blended consensus</span></div>
 <div class="rows" id="fc"><p class="none">warming up…</p></div>
</div>

<h2>+EV value bets <small>— one venue priced below the other's implied fair value ·
 directional, NOT risk-free · “fair” assumes the pair is the same event</small></h2>
<div class="panel"><div class="rows" id="ev"><p class="none">warming up…</p></div></div>

<div class="controls">
 <input type="search" id="q" placeholder="search markets…" aria-label="Search markets">
 <label class="chk"><input type="checkbox" id="dust" checked>
  hide illiquid pairs (any side under 2¢)</label>
 <span class="muted" style="font-size:12px;margin-left:auto" id="count"></span>
 <a class="ghost" href="/export.csv">⤓ export data (CSV)</a>
</div>

<h2>The list <small>— every tracked pair · click a column to sort · rows hold still
 while your pointer is over them</small></h2>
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
<div class="panel chartbox"><canvas id="chart" aria-label="Best edge per minute" role="img"></canvas></div>

<h2>Opportunity log <small>— every edge the scanner has caught, grouped by market ·
 a market that keeps reappearing is the tell of a pair that doesn't really match</small></h2>
<div class="panel"><div class="rows" id="hist"><p class="none">warming up…</p></div></div>

</main>
<footer>ArbBot reads public prices only; it never places orders. Set the
<code>DISCORD_WEBHOOK_URL</code> environment variable to get a Discord ping the
moment a new arb appears.</footer>
</div>
<script>
/* ---------- state ---------- */
let D=null, chart=null, chartSig='', G=null, GD=null;
const openV=new Set();     // keys whose match comparison is open
const copied=new Map();    // key -> ms until "copied ✓" reverts
const arrived=new Map();   // key -> ms the arb appeared (drives the one entrance)
const ended=new Map();     // key -> {r, at, lasted}: plan kept on screen after an arb closes
const engaged=new Set();   // keys the visitor acted on: their ended plan stays until dismissed
let prevLive=null, lost=false, forceOrder=false, watchOrder=[];
let lastScanMs=null, lastScanClock='', warming=true;
const GRACE=20e3;          // how long an ended ticket lingers if nobody touched it
const SUSPECT_EDGE=0.05;   // edges this large are almost never real after fees
const REPEAT_FLAG=5;       // prior appearances before a pair counts as a repeat flicker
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
function suspicion(r){
 const x=groups().get(r.pair), prior=x?x.n-(x.live?1:0):0, why=[];
 if(r.mismatch)why.push(r.mismatch);   /* server: titles name different deadlines */
 if(prior>=REPEAT_FLAG)why.push(`This pair has flashed an edge ${prior} times in the logged history. Repeat flickers are the signature of two markets that don't resolve identically.`);
 if(r.edge>=SUSPECT_EDGE)why.push(`An edge of ${pctS(r.edge)} is far beyond what real arbs reach after fees${why.length?", which points the same way":". It almost always means the two markets don't resolve identically"}.`);
 return why.length?why:null;}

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
 if(liveMs>30*60e3&&r.edge>0.02)flags.push(`This edge has sat unclaimed for ${durTxt(liveMs)}. Real mispricings get taken in seconds; check the two markets actually resolve identically.`);
 const meta=[r.since?`<span data-since="${esc(r.since)}">live for ${durTxt(liveMs)}</span>`:'',
  `<span data-age>${ageTxt()}</span>`,
  ci!==null?`<span${ci<3600e3?' class="w"':''}>settles in ${durTxt(ci)}</span>`:''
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
  +`<div class="act"><button type="button" class="ghost" data-act="copy">${(copied.get(k)||0)>now?'copied ✓':'copy plan'}</button></div></div>`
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
 const ctx=recent.length?` In the last 24 hours the scanner logged ${recent.length} brief edge${recent.length>1?'s':''} across ${mk} market${mk>1?'s':''}${med!=null?`, typically gone within ${durTxt(med)}`:''}${nFlick>recent.length/2?', most of them from markets that keep flickering':''}.`:'';
 return `<div class="panel quiet" data-key="~quiet">`
  +`<p class="say">${lead}${ctx} When a real one appears, this panel becomes a ticket with both orders sized to your stake, and this tab's title changes. Browsers slow down background tabs, so turn on notifications for the fastest ping.</p>`
  +(last?`<p class="say last">Last one that wasn't a repeat flicker peaked at ${pctS(last.peak_edge||0)} and lasted ${durTxt(Date.parse(last.last)-Date.parse(last.first))}, ${durTxt(Date.now()-Date.parse(last.first))} ago: ${esc(sent(last.pair))}</p>`:'')
  +`<h3>Closest to the ${(me*100).toFixed(1)}% bar</h3><div class="rows flush">`
  +(close.map(r=>mrow({key:keyOf(r),fig:pct(r.edge),sub:r.edge>0?'below the bar':'edge',nm:esc(r.pair),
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
function visible(r){
 if(q.value&&!r.pair.toLowerCase().includes(q.value.toLowerCase()))return false;
 if(dust.checked){const ps=[r.poly_yes,r.poly_no,r.kalshi_yes,r.kalshi_no];
  if(ps.some(p=>p===null||p<0.02))return false;}
 return true;}
function renderFc(){
 const fc=D.rows.filter(r=>r.consensus!=null&&visible(r)).sort((a,b)=>b.consensus-a.consensus).slice(0,12);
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
 const evs=D.rows.filter(r=>r.ev_bet&&visible(r)).sort((a,b)=>b.ev_bet.ev-a.ev_bet.ev).slice(0,8);
 paint(document.getElementById('ev'),evs.map(r=>{
  const b=r.ev_bet, url=b.platform==='Kalshi'?r.kalshi_url:r.poly_url, exp=stake/b.price*b.ev;
  return mrow({key:keyOf(r),fig:'+'+(b.ev*100).toFixed(1)+'¢',figCls:'pos',sub:'EV / contract',nm:esc(r.pair),
   meta:`Buy <b>${esc(b.side)}</b> on ${esc(b.platform)} at $${b.price.toFixed(3)} · fair $${b.fair.toFixed(3)} · wins ${(b.fair*100).toFixed(0)}% if fair is right · <span class="pos">+${usd(exp)}</span> expected on $${stake}`,
   act:`<a href="${href(url)}" target="_blank" rel="noopener">open ${esc(b.platform)} ↗</a>`});}).join('')
  ||`<p class="none">None clearing the bar right now (EV ≥ ${(D.config.ev_min*100).toFixed(0)}¢ per contract after fees, win probability ≥ ${(D.config.ev_min_prob*100).toFixed(0)}%). Even a ${(D.config.ev_min_prob*100).toFixed(0)}% bet loses ${(100-D.config.ev_min_prob*100).toFixed(0)}% of the time.</p>`);}
function renderLog(){
 const hist=D.history||[], g=groups();
 const gl=[...g.values()].sort((a,b)=>(b.live-a.live)||b.last.localeCompare(a.last)).slice(0,15);
 paint(document.getElementById('hist'),gl.length
  ?`<p class="cap">${hist.length} episodes across ${g.size} market${g.size>1?'s':''} in the retained history (newest first; the full record is in the CSV export).</p>`
   +gl.map(x=>mrow({key:x.pair,fig:pct(x.peak),sub:'peak edge',nm:esc(x.pair),
    meta:[x.n>1?`seen <b>${x.n} times</b>`:'seen once',x.med!=null?`typically lasts ${durTxt(x.med)}`:'',
     `last ${durTxt(Date.now()-Date.parse(x.last))} ago`,
     x.n>=REPEAT_FLAG?'<span class="w">repeat flicker: usually two markets that resolve differently</span>':''].filter(Boolean).join(' · '),
    act:x.live?'<span class="pos">● live</span>':'<span class="muted">ended</span>'})).join('')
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
 th.onclick=apply;
 th.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();apply();}};});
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
   copied.set(k,Date.now()+1600);render();setTimeout(render,1700);},()=>{});}});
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
  :`${lead}updated <b>${s<2?'just now':s+'s ago'}</b> · ${lastScanClock} UTC`;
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
 seg.querySelectorAll('button').forEach(b=>b.classList.toggle('on',+b.dataset.s===stake));
 if(![10,25,100].includes(stake))stakeIn.value=stake;}
seg.querySelectorAll('button').forEach(b=>b.onclick=()=>{
 stake=+b.dataset.s;stakeIn.value='';localStorage.setItem('stake',stake);paintStake();render();});
stakeIn.oninput=()=>{const v=Math.max(1,Math.floor(+stakeIn.value||0));
 if(v>=1){stake=v;localStorage.setItem('stake',stake);paintStake();render();}};
paintStake();
dust.checked=(localStorage.getItem('dust')??'1')==='1';
dust.onchange=()=>{localStorage.setItem('dust',dust.checked?'1':'0');render()};
q.oninput=()=>render();

/* chart: redrawn only when the per-minute series actually changes */
function drawChart(){
 if(!window.Chart||!D)return;
 const s=D.edge_series||[], z=s[s.length-1], sig=s.length+'|'+(z?z.t+'|'+z.edge:'');
 if(sig===chartSig)return;chartSig=sig;
 const pts=s.map(p=>({x:p.t,y:p.edge}));
 if(chart){chart.data.datasets[0].data=pts;chart.update('none');return}
 chart=new Chart(document.getElementById('chart'),{type:'line',
  data:{datasets:[{label:'best edge',data:pts,borderColor:'#4f97ee',borderWidth:2,
   pointRadius:0,pointHitRadius:8,backgroundColor:'rgba(79,151,238,.10)',
   fill:true,tension:.35,spanGaps:true}]},
  options:{maintainAspectRatio:false,animation:false,
   parsing:{xAxisKey:'x',yAxisKey:'y'},interaction:{mode:'index',intersect:false},
   scales:{x:{ticks:{color:'#8496b3',maxTicksLimit:10,font:{size:10}},grid:{display:false},
    border:{color:'rgba(255,255,255,.14)'}},
    y:{ticks:{color:'#8496b3',font:{size:10},callback:v=>v+'%'},
     grid:{color:'rgba(255,255,255,.05)'},border:{display:false}}},
   plugins:{legend:{display:false},
    tooltip:{backgroundColor:'#0d1526',borderColor:'rgba(255,255,255,.16)',borderWidth:1,
     titleColor:'#a9b7d0',bodyColor:'#eef3fb',padding:10,displayColors:false,
     callbacks:{label:c=>'best edge '+c.parsed.y+'%'}}}}});}
window.addEventListener('load',drawChart);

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
 ingest(d);render();drawChart();}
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
