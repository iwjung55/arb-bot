"""Hostable tracker website: one process, no trading, no keys.

Auto-discovers equivalent Polymarket/Kalshi markets with the fuzzy
matcher, polls both order books, and serves a live dashboard of pricing
inefficiencies (cross-platform price gaps and post-fee arb edges).

Run locally:   python -m arb_bot.server            # http://127.0.0.1:8080
Run hosted:    gunicorn -w 1 --threads 8 -b 0.0.0.0:$PORT arb_bot.server:app

All tunables are env vars (defaults in parentheses):
  ARB_POLL_SECONDS (15)       book poll interval
  ARB_DISCOVERY_MINUTES (30)  how often to re-run market discovery
  ARB_TOP_N (20)              max auto-matched pairs to track
  ARB_SIMILARITY (90)         min fuzzy-match score, 0-100
  ARB_MIN_EDGE (0.005)        edge threshold to log an inefficiency
  ARB_SLIPPAGE_BUFFER (0.005) extra cost assumed per pair
  ARB_CONFIG (config.yaml)    optional; confirmed `pairs` are tracked too
"""
from __future__ import annotations

import datetime as dt
import logging
import os
import threading
import time
from collections import deque

import yaml
from flask import Flask, jsonify

from .kalshi import KalshiData, taker_fee
from .matcher import find_candidates
from .polymarket import PolymarketData

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("arb_tracker")

POLL_SECONDS = float(os.environ.get("ARB_POLL_SECONDS", 5))
DISCOVERY_MINUTES = float(os.environ.get("ARB_DISCOVERY_MINUTES", 30))
TOP_N = int(os.environ.get("ARB_TOP_N", 20))
SIMILARITY = int(os.environ.get("ARB_SIMILARITY", 85))
MIN_EDGE = float(os.environ.get("ARB_MIN_EDGE", 0.005))
SLIPPAGE = float(os.environ.get("ARB_SLIPPAGE_BUFFER", 0.005))
CONFIG_PATH = os.environ.get("ARB_CONFIG", "config.yaml")
HISTORY_MAX = int(os.environ.get("ARB_HISTORY_MAX", 300))


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _confirmed_pairs() -> list[dict]:
    """Verified pairs from config.yaml, if the file is deployed with the app."""
    try:
        with open(CONFIG_PATH) as f:
            cfg = yaml.safe_load(f) or {}
    except OSError:
        return []
    out = []
    for p in cfg.get("pairs") or []:
        out.append({
            "name": p["name"], "verified": True, "similarity": None,
            "poly_yes_token": p["poly_yes_token"],
            "poly_no_token": p["poly_no_token"],
            "kalshi_ticker": p["kalshi_ticker"],
            "poly_url": p.get("poly_url") or (
                f"https://polymarket.com/market/{p['poly_slug']}"
                if p.get("poly_slug") else ""),
            "kalshi_url": p.get("kalshi_url") or
                f"https://kalshi.com/markets/{p['kalshi_ticker'].split('-')[0].lower()}",
        })
    return out


class Tracker:
    """Background scanner. All published state lives behind self._lock."""

    def __init__(self):
        self.poly = PolymarketData()
        self.kalshi = KalshiData()
        self._lock = threading.Lock()
        self._started = False
        self.pairs: list[dict] = []
        self.rows: list[dict] = []
        self.history: deque[dict] = deque(maxlen=HISTORY_MAX)
        self.edge_series: deque[dict] = deque(maxlen=500)
        self.scans = 0
        self.last_scan = ""
        self.last_discovery = 0.0
        self.discovery_at = ""
        self.status = "starting"
        self._last_logged: dict[str, float] = {}

    # ---------- discovery ----------

    @staticmethod
    def _dates_compatible(c: dict, days: float = 14.0) -> bool:
        """Reject matches whose close dates are far apart — same-title
        markets about different dates are the classic false positive."""
        pe, kc = c.get("poly_end"), c.get("kalshi_close")
        if not pe or not kc:
            return True
        try:
            a = dt.datetime.fromisoformat(str(pe).replace("Z", "+00:00"))
            b = dt.datetime.fromisoformat(str(kc).replace("Z", "+00:00"))
        except ValueError:
            return True
        return abs((a - b).total_seconds()) <= days * 86400

    def discover(self) -> None:
        self.status = "discovering markets"
        log.info("Discovery: fetching active markets on both platforms...")
        poly_markets = self.poly.active_markets(500)
        kalshi_markets = self.kalshi.matchable_markets(2000)
        cands = find_candidates(poly_markets, kalshi_markets, SIMILARITY)
        by_slug = {m.get("slug"): m for m in poly_markets}

        n_confirmed = len(_confirmed_pairs())
        pairs, seen = _confirmed_pairs(), set()
        for p in pairs:
            seen.add(p["kalshi_ticker"])
        for c in cands:
            if len(pairs) >= TOP_N + n_confirmed:
                break
            m = by_slug.get(c["poly_slug"])
            toks = PolymarketData.tokens_from_market(m) if m else None
            if not toks or c["kalshi_ticker"] in seen or c["poly_slug"] in seen:
                continue
            if not self._dates_compatible(c):
                continue
            seen.add(c["kalshi_ticker"])
            seen.add(c["poly_slug"])
            pairs.append({
                "name": c["poly_question"], "verified": False,
                "similarity": c["similarity"],
                "poly_yes_token": toks[0], "poly_no_token": toks[1],
                "kalshi_ticker": c["kalshi_ticker"],
                "poly_url": f"https://polymarket.com/market/{c['poly_slug']}",
                "kalshi_url": "https://kalshi.com/markets/"
                              f"{c['kalshi_ticker'].split('-')[0].lower()}",
            })
        with self._lock:
            self.pairs = pairs
            self.last_discovery = time.time()
            self.discovery_at = _now()
        log.info("Discovery: tracking %d pair(s)", len(pairs))

    # ---------- scanning ----------

    @staticmethod
    def _row(p: dict, asks: dict, quotes: dict) -> dict:
        """One watchlist row from batch-fetched books/quotes."""
        pys = asks.get(p["poly_yes_token"]) or []
        pns = asks.get(p["poly_no_token"]) or []
        py, pn = (pys[0] if pys else None), (pns[0] if pns else None)
        q = quotes.get(p["kalshi_ticker"]) or {}
        ky, kn = q.get("yes_ask"), q.get("no_ask")

        combos = []
        if py and kn:
            fee = taker_fee(kn[0], 1)
            combos.append(("Poly YES + Kalshi NO",
                           py.price + kn[0] + fee + SLIPPAGE, fee,
                           int(py.size)))
        if pn and ky:
            fee = taker_fee(ky[0], 1)
            combos.append(("Kalshi YES + Poly NO",
                           pn.price + ky[0] + fee + SLIPPAGE, fee,
                           int(pn.size)))
        best = min(combos, key=lambda c: c[1]) if combos else None

        yes_gap = (py.price - ky[0]) if (py and ky) else None
        return {
            "pair": p["name"], "verified": p["verified"],
            "similarity": p["similarity"],
            "poly_yes": round(py.price, 3) if py else None,
            "poly_no": round(pn.price, 3) if pn else None,
            "kalshi_yes": round(ky[0], 3) if ky else None,
            "kalshi_no": round(kn[0], 3) if kn else None,
            "yes_gap": round(yes_gap, 3) if yes_gap is not None else None,
            "combo": best[0] if best else None,
            "cost": round(best[1], 3) if best else None,
            "edge": round(1 - best[1], 4) if best else None,
            "fee": round(best[2], 3) if best else None,
            "depth": best[3] if best else None,   # Poly-side top-of-book
            "poly_url": p["poly_url"], "kalshi_url": p["kalshi_url"],
        }

    def scan(self) -> None:
        """One cycle = 2-3 HTTP requests total (both APIs support batching),
        so fast polling stays well inside public rate limits."""
        with self._lock:
            pairs = list(self.pairs)
        if not pairs:
            return
        tokens = [t for p in pairs
                  for t in (p["poly_yes_token"], p["poly_no_token"])]
        asks = self.poly.asks_batch(tokens)
        quotes = self.kalshi.quotes([p["kalshi_ticker"] for p in pairs])
        rows = [self._row(p, asks, quotes) for p in pairs]
        rows.sort(key=lambda r: r["edge"] if r["edge"] is not None else -9,
                  reverse=True)

        ts = _now()
        edges = [r["edge"] for r in rows if r["edge"] is not None]
        for r in rows:
            if r["edge"] is not None and r["edge"] >= MIN_EDGE:
                key = f'{r["pair"]}|{r["combo"]}'
                if time.time() - self._last_logged.get(key, 0) > 300:
                    self._last_logged[key] = time.time()
                    self.history.appendleft({**r, "timestamp": ts})
        with self._lock:
            self.rows = rows
            self.scans += 1
            self.last_scan = ts
            self.status = "ok"
            self.edge_series.append(
                {"t": ts[11:19], "edge": round(max(edges) * 100, 2)
                 if edges else None})

    # ---------- lifecycle ----------

    def loop(self) -> None:
        while True:
            retry = 300 if not self.pairs else DISCOVERY_MINUTES * 60
            try:
                if time.time() - self.last_discovery > retry:
                    self.discover()
            except Exception:
                log.exception("Discovery failed (retrying next cycle)")
                self.status = "discovery error (retrying)"
            t0 = time.time()
            try:
                self.scan()
            except Exception:
                log.exception("Scan failed")
                self.status = "scan error (retrying)"
            time.sleep(max(2.0, POLL_SECONDS - (time.time() - t0)))

    def start(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True
        threading.Thread(target=self.loop, daemon=True,
                         name="tracker-loop").start()

    def state(self) -> dict:
        with self._lock:
            return {
                "status": self.status, "last_scan": self.last_scan,
                "scans": self.scans, "discovery_at": self.discovery_at,
                "pairs_tracked": len(self.pairs), "rows": self.rows,
                "opportunities": [r for r in self.rows
                                  if r["edge"] is not None
                                  and r["edge"] >= MIN_EDGE],
                "history": list(self.history),
                "edge_series": list(self.edge_series),
                "config": {"poll_seconds": POLL_SECONDS, "top_n": TOP_N,
                           "similarity": SIMILARITY,
                           "min_edge_pct": MIN_EDGE * 100},
            }


TRACKER = Tracker()
app = Flask(__name__)

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Poly ⇄ Kalshi — Inefficiency Tracker</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
 :root{
  --bg:#070b14; --line:rgba(255,255,255,.08); --line-2:rgba(255,255,255,.14);
  --ink:#f2f5fa; --ink-2:#96a0b5; --ink-3:#5a6478;
  --accent:#7ab8ff; --accent-deep:#4f97ee;
  --pos:#34d399; --neg:#f87171; --warn:#d9a23c;
 }
 *{box-sizing:border-box}
 body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;
      background:var(--bg);color:var(--ink);-webkit-font-smoothing:antialiased}
 .wrap{max-width:1100px;margin:0 auto;padding:0 28px 64px}
 header{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;padding:36px 0 8px}
 .brand{font-size:17px;font-weight:650;letter-spacing:-.01em}
 .brand em{font-style:normal;color:var(--accent)}
 .updated{font-size:12px;color:var(--ink-2);margin-left:auto;display:flex;align-items:center;
  gap:8px;border:1px solid var(--line-2);border-radius:99px;padding:6px 14px;
  font-variant-numeric:tabular-nums}
 .updated b{color:var(--ink);font-weight:600}
 .updated.stale{color:var(--warn);border-color:rgba(217,162,60,.4)}
 @keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
 .dot{width:7px;height:7px;border-radius:99px;background:var(--pos);
      animation:pulse 2s ease-in-out infinite;flex:none}
 .updated.stale .dot{background:var(--warn);animation:none}
 .dot.err{background:var(--neg);animation:none}
 button.notif{background:none;border:1px solid var(--line-2);color:var(--ink-2);
  border-radius:99px;padding:5px 14px;font-size:12px;cursor:pointer;font-family:inherit}
 button.notif:hover{border-color:var(--accent);color:var(--ink)}
 .caution{font-size:12px;color:var(--warn);border:1px solid rgba(217,162,60,.25);
  border-radius:10px;padding:9px 14px;margin:14px 0 34px;line-height:1.5}
 h2{font-size:11px;font-weight:600;color:var(--ink-3);text-transform:uppercase;
    letter-spacing:.14em;margin:44px 0 14px}
 h2 small{text-transform:none;letter-spacing:0;font-weight:400;color:var(--ink-3)}
 /* top 3 */
 .top3{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
 .op{border:1px solid var(--line);border-radius:14px;padding:20px 20px 16px;
     position:relative;background:transparent;display:flex;flex-direction:column;gap:8px}
 .op.first{border-color:rgba(122,184,255,.5)}
 .op .rank{position:absolute;top:14px;right:18px;font-size:26px;font-weight:700;
           color:var(--ink);opacity:.14}
 .op .edge{font-size:34px;font-weight:700;letter-spacing:-.02em;line-height:1}
 .op .edge.pos{color:var(--pos)} .op .edge.neg{color:var(--neg)}
 .op .name{font-size:13.5px;line-height:1.45;color:var(--ink);min-height:38px}
 .op .meta{font-size:12px;color:var(--ink-2);line-height:1.7}
 .op .meta b{color:var(--ink);font-weight:600}
 .btns{display:flex;gap:8px;margin-top:6px}
 a.mbtn{flex:1;text-align:center;border:1px solid var(--line-2);border-radius:9px;
  padding:7px 8px;font-size:12px;font-weight:600;color:var(--accent);white-space:nowrap}
 a.mbtn:hover{border-color:var(--accent);background:rgba(122,184,255,.08);text-decoration:none}
 .empty{border:1px dashed var(--line);border-radius:14px;padding:22px;
        color:var(--ink-3);font-size:13px}
 /* stats strip */
 .strip{display:flex;gap:36px;flex-wrap:wrap;margin-top:30px;padding:18px 0;
        border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
 .stat .v{font-size:19px;font-weight:650;font-variant-numeric:tabular-nums}
 .stat .l{font-size:10.5px;color:var(--ink-3);text-transform:uppercase;letter-spacing:.1em;margin-top:2px}
 /* tables */
 .tablebox{overflow-x:auto}
 table{width:100%;border-collapse:collapse;font-size:13px}
 th{font-size:10.5px;font-weight:600;color:var(--ink-3);text-transform:uppercase;
    letter-spacing:.1em;text-align:left;padding:0 12px 9px 0;border-bottom:1px solid var(--line-2);
    white-space:nowrap}
 td{padding:9px 12px 9px 0;border-bottom:1px solid var(--line);white-space:nowrap;
    color:var(--ink-2);font-variant-numeric:tabular-nums}
 td.q{white-space:normal;min-width:230px;color:var(--ink)}
 td.num,th.num{text-align:right}
 tr:hover td{background:rgba(255,255,255,.02)}
 .pos{color:var(--pos)} .neg{color:var(--neg)}
 .muted{color:var(--ink-3)}
 .badge{font-size:10.5px;color:var(--ink-3);border:1px solid var(--line);
        border-radius:99px;padding:1.5px 8px;white-space:nowrap}
 .badge.ver{color:var(--pos);border-color:rgba(52,211,153,.3)}
 a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline}
 .chartbox{height:200px;border:1px solid var(--line);border-radius:14px;padding:16px}
 footer{color:var(--ink-3);font-size:12px;line-height:1.7;margin-top:52px;
        border-top:1px solid var(--line);padding-top:18px}
</style></head><body><div class="wrap">
<header>
 <div class="brand">poly <em>⇄</em> kalshi <span style="color:var(--ink-3);font-weight:400">/ inefficiency tracker</span></div>
 <div class="updated" id="updated"><span class="dot" id="dot"></span>
  <span id="upd-text">connecting…</span></div>
 <button class="notif" id="notif-btn">notifications</button>
</header>
<div class="caution">Pairs are auto-matched by title similarity and <b>not verified</b> —
resolution rules may differ between platforms. Verify both rulebooks before acting.
Not financial advice.</div>

<h2>Top 3 money-makers right now</h2>
<div class="top3" id="top3"></div>

<div class="strip" id="strip"></div>

<h2>The list <small>— every tracked pair, best combo first</small></h2>
<div class="tablebox"><table id="watch"><thead><tr>
 <th>Market</th><th>Match</th><th class="num">Poly Y</th><th class="num">Poly N</th>
 <th class="num">Kalshi Y</th><th class="num">Kalshi N</th><th>Best combo</th>
 <th class="num">Cost/$1</th><th class="num">Edge</th><th></th></tr></thead>
 <tbody></tbody></table></div>

<h2>Best edge over time <small>— % per $1 pair, after fees</small></h2>
<div class="chartbox"><canvas id="chart"></canvas></div>

<h2>Recent inefficiencies logged</h2>
<div class="tablebox"><table id="hist"><thead><tr>
 <th>Time UTC</th><th>Market</th><th>Combo</th><th class="num">Cost/$1</th>
 <th class="num">Edge</th></tr></thead><tbody></tbody></table></div>

<footer>Buying YES on one platform and NO on the other pays $1 at resolution
<i>if both markets resolve identically</i>. Cost/$1 includes the Kalshi taker fee and a
slippage buffer; edge is profit per $1 pair. Real post-fee edges are rare and vanish in
seconds — treat this as research, not signals. This site only reads public prices; it
never places orders.</footer>
</div>
<script>
let chart; const seen = new Set();
const esc = s => String(s ?? '').replace(/[&<>"']/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pct = e => e === null || e === undefined ? '<span class="muted">–</span>'
 : `<span class="${e >= 0 ? 'pos' : 'neg'}">${e >= 0 ? '+' : ''}${(e*100).toFixed(2)}%</span>`;
const f = v => v === null || v === undefined ? '–' : (+v).toFixed(3);
const links = r => `<a href="${esc(r.poly_url)}" target="_blank">poly</a>&nbsp;·&nbsp;<a href="${esc(r.kalshi_url)}" target="_blank">kalshi</a>`;
const badge = r => r.verified ? '<span class="badge ver">verified</span>'
 : `<span class="badge">${esc(Math.round(r.similarity))}%</span>`;

document.getElementById('notif-btn').onclick = async (e) => {
 const p = await Notification.requestPermission();
 e.target.textContent = p === 'granted' ? 'notifications on' : 'blocked';
};
if ('Notification' in window && Notification.permission === 'granted')
 document.getElementById('notif-btn').textContent = 'notifications on';
function notify(o){
 const key = o.pair + '|' + o.combo;
 if (seen.has(key)) return;
 seen.add(key); setTimeout(() => seen.delete(key), 15*60*1000);
 if ('Notification' in window && Notification.permission === 'granted')
  new Notification('Arb ' + (o.edge*100).toFixed(2) + '%: ' + o.pair,
   {body: o.combo + ' — cost ' + o.cost + '/$1'});
}

function topCard(r, i){
 const cls = r.edge !== null && r.edge >= 0 ? 'pos' : 'neg';
 return `<div class="op${i === 0 ? ' first' : ''}">
  <div class="rank">${i+1}</div>
  <div class="edge ${cls}">${r.edge === null ? '–' : (r.edge >= 0 ? '+' : '') + (r.edge*100).toFixed(2) + '%'}</div>
  <div class="name">${esc(r.pair)}</div>
  <div class="meta"><b>${esc(r.combo) || '–'}</b> · cost ${f(r.cost)}/$1<br>
   depth ${r.depth ?? '–'} · ${badge(r)}</div>
  <div class="btns">
   <a class="mbtn" href="${esc(r.poly_url)}" target="_blank">Polymarket ↗</a>
   <a class="mbtn" href="${esc(r.kalshi_url)}" target="_blank">Kalshi ↗</a>
  </div></div>`;
}

let lastScanMs = null, lastScanClock = '';
function tick(){
 const box = document.getElementById('updated');
 const txt = document.getElementById('upd-text');
 if (lastScanMs === null) return;
 const s = Math.max(0, Math.round((Date.now() - lastScanMs) / 1000));
 const stale = s > 30;
 box.classList.toggle('stale', stale);
 txt.innerHTML = stale
  ? `stale — last update <b>${s}s ago</b> (${lastScanClock} UTC)`
  : `live · updated <b>${s < 2 ? 'just now' : s + 's ago'}</b> · ${lastScanClock} UTC`;
}
setInterval(tick, 1000);

async function refresh(){
 let d;
 try { d = await (await fetch('/api/state')).json(); }
 catch (e) {
  document.getElementById('upd-text').textContent = 'connection lost';
  document.getElementById('updated').classList.add('stale');
  document.getElementById('dot').className = 'dot err'; return;
 }
 document.getElementById('dot').className = d.status === 'ok' ? 'dot' : 'dot err';
 if (d.last_scan) {
  lastScanMs = Date.parse(d.last_scan);
  lastScanClock = d.last_scan.replace('T',' ').slice(11,19);
 }
 tick();

 const priced = d.rows.filter(r => r.edge !== null);
 document.getElementById('top3').innerHTML = priced.length
  ? priced.slice(0,3).map(topCard).join('')
  : '<div class="empty">discovering markets and pulling first prices…</div>';

 const best = priced.length ? priced[0].edge : null;
 document.getElementById('strip').innerHTML = [
  ['pairs tracked', d.pairs_tracked],
  ['live arbs', d.opportunities.length],
  ['best edge', best === null ? '–' : (best >= 0 ? '+' : '') + (best*100).toFixed(2) + '%'],
  ['logged', d.history.length], ['scans', d.scans],
  ['poll', d.config.poll_seconds + 's']
 ].map(([l,v])=>`<div class="stat"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');

 d.opportunities.forEach(notify);
 document.querySelector('#watch tbody').innerHTML = d.rows.map(r=>
  `<tr><td class="q">${esc(r.pair)}</td><td>${badge(r)}</td>
   <td class="num">${f(r.poly_yes)}</td><td class="num">${f(r.poly_no)}</td>
   <td class="num">${f(r.kalshi_yes)}</td><td class="num">${f(r.kalshi_no)}</td>
   <td>${esc(r.combo) || '–'}</td><td class="num">${f(r.cost)}</td>
   <td class="num">${pct(r.edge)}</td><td>${links(r)}</td></tr>`
 ).join('') || '<tr><td colspan="10" class="muted">discovering markets…</td></tr>';

 document.querySelector('#hist tbody').innerHTML = d.history.slice(0,30).map(r=>
  `<tr><td>${esc((r.timestamp||'').replace('T',' ').slice(5,19))}</td>
   <td class="q">${esc(r.pair)}</td><td>${esc(r.combo)}</td>
   <td class="num">${f(r.cost)}</td><td class="num">${pct(r.edge)}</td></tr>`
 ).join('') || '<tr><td colspan="5" class="muted">nothing yet — edges ≥ ' +
   d.config.min_edge_pct.toFixed(1) + '% get logged here</td></tr>';

 const pts = d.edge_series.map(p=>({x:p.t, y:p.edge}));
 if(!chart){
  chart = new Chart(document.getElementById('chart'), {type:'line',
   data:{datasets:[{label:'best edge', data:pts, borderColor:'#4f97ee',
    borderWidth:2, pointRadius:0, pointHitRadius:8,
    backgroundColor:'rgba(79,151,238,.09)', fill:true, tension:.35, spanGaps:true}]},
   options:{maintainAspectRatio:false, animation:false,
    parsing:{xAxisKey:'x', yAxisKey:'y'},
    interaction:{mode:'index', intersect:false},
    scales:{x:{ticks:{color:'#5a6478',maxTicksLimit:10,font:{size:10}},
               grid:{display:false}, border:{color:'rgba(255,255,255,.14)'}},
            y:{ticks:{color:'#5a6478',font:{size:10},callback:v=>v+'%'},
               grid:{color:'rgba(255,255,255,.05)'}, border:{display:false}}},
    plugins:{legend:{display:false},
     tooltip:{backgroundColor:'#111827', borderColor:'rgba(255,255,255,.14)',
      borderWidth:1, titleColor:'#96a0b5', bodyColor:'#f2f5fa', padding:10,
      displayColors:false, callbacks:{label:c=>'best edge ' + c.parsed.y + '%'}}}}});
 } else { chart.data.datasets[0].data = pts; chart.update('none'); }
}
refresh(); setInterval(refresh, 5000);
</script></body></html>"""


@app.route("/")
def index():
    return PAGE


@app.route("/api/state")
def state():
    return jsonify(TRACKER.state())


@app.route("/healthz")
def healthz():
    return {"ok": True, "status": TRACKER.status, "scans": TRACKER.scans}


TRACKER.start()


def run(port: int | None = None):
    app.run(host="0.0.0.0", port=port or int(os.environ.get("PORT", 8080)))


if __name__ == "__main__":
    run()
