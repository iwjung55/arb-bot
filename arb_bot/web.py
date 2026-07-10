"""Local web dashboard (Flask). Run alongside the bot:

    python -m arb_bot.web          # http://127.0.0.1:8080

Reads trades.csv (ledger) and snapshot.json (written each scan loop).
Also serves /export to download trades.xlsx.
"""
from __future__ import annotations

import json
import os

from flask import Flask, jsonify, send_file

from .ledger import Ledger

app = Flask(__name__)
LEDGER = Ledger(os.environ.get("ARB_TRADES_CSV", "trades.csv"))
SNAPSHOT = os.environ.get("ARB_SNAPSHOT", "snapshot.json")

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<title>Prediction Market Arb Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
 body{font-family:-apple-system,Segoe UI,sans-serif;margin:0;background:#0f172a;color:#e2e8f0}
 header{padding:16px 24px;background:#1e293b;font-size:20px;font-weight:600}
 header span{color:#38bdf8}
 .wrap{padding:24px;max-width:1200px;margin:auto}
 .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
 .card{background:#1e293b;border-radius:10px;padding:16px}
 .card .v{font-size:26px;font-weight:700;color:#38bdf8}.card .l{font-size:12px;color:#94a3b8;text-transform:uppercase}
 h2{margin:28px 0 10px;font-size:15px;color:#94a3b8;text-transform:uppercase;letter-spacing:.05em}
 table{width:100%;border-collapse:collapse;background:#1e293b;border-radius:10px;overflow:hidden;font-size:13px}
 th,td{padding:8px 10px;text-align:left;border-bottom:1px solid #334155}
 th{background:#334155;color:#cbd5e1;font-size:11px;text-transform:uppercase}
 .pos{color:#4ade80}.neg{color:#f87171}
 .tag{padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600}
 .arb{background:#14532d;color:#4ade80}.ev{background:#1e3a8a;color:#93c5fd}
 .dry{background:#78350f;color:#fbbf24}.live{background:#7f1d1d;color:#fca5a5}
 .chartbox{background:#1e293b;border-radius:10px;padding:16px;height:280px}
 a.btn{float:right;background:#38bdf8;color:#0f172a;padding:6px 14px;border-radius:8px;
       text-decoration:none;font-size:13px;font-weight:600;margin-top:-4px}
 .muted{color:#64748b;font-size:12px}
</style></head><body>
<header>Prediction Market <span>Arb Dashboard</span>
 <a class="btn" href="/export">Download trades.xlsx</a>
 <a class="btn" href="#" id="notif-btn" style="background:#4ade80">Enable notifications</a></header>
<div class="wrap">
 <div class="cards" id="cards"></div>
 <h2>Live opportunities (last scan <span id="scan-ts" class="muted"></span>)</h2>
 <table id="opps"><thead><tr><th>Pair</th><th>Type</th><th>Detail</th>
  <th>Prices</th><th>Diff</th><th>Edge</th><th>Win prob</th><th>Trade</th></tr></thead><tbody></tbody></table>
 <h2>Expected cumulative gain</h2><div class="chartbox"><canvas id="chart"></canvas></div>
 <h2>All bets &amp; transactions</h2>
 <table id="trades"><thead><tr><th>Time</th><th>Type</th><th>Pair</th><th>Detail</th>
  <th>Price A</th><th>Price B</th><th>Diff</th><th>Qty</th><th>Stake</th>
  <th>Exp. gain</th><th>Win prob</th><th>Mode</th></tr></thead><tbody></tbody></table>
</div>
<script>
let chart;
const seen = new Set();

document.getElementById('notif-btn').onclick = async (e) => {
 e.preventDefault();
 const p = await Notification.requestPermission();
 e.target.textContent = p === 'granted' ? 'Notifications on' : 'Notifications blocked';
};
if ('Notification' in window && Notification.permission === 'granted')
 document.getElementById('notif-btn').textContent = 'Notifications on';

function notify(o){
 const key = o.pair + '|' + o.type + '|' + o.detail;
 if (seen.has(key)) return;
 seen.add(key);
 setTimeout(() => seen.delete(key), 15*60*1000);  // re-notify after 15 min
 if ('Notification' in window && Notification.permission === 'granted')
  new Notification(`${o.type === 'arbitrage' ? 'ARB' : '+EV'}: ${o.pair}`,
   {body: `${o.detail} | ${o.prices} | edge ${o.edge_pct}% | win ${o.win_prob_pct}%`});
}

function links(o){
 const a = [];
 if (o.poly_url) a.push(`<a href="${o.poly_url}" target="_blank" style="color:#38bdf8">Poly</a>`);
 if (o.kalshi_url) a.push(`<a href="${o.kalshi_url}" target="_blank" style="color:#38bdf8">Kalshi</a>`);
 return a.join(' · ') || '—';
}

async function refresh(){
 const d = await (await fetch('/api/data')).json();
 const s = d.summary;
 document.getElementById('cards').innerHTML = [
  ['Total trades', s.total_trades], ['Arb trades', s.arb_trades],
  ['EV bets', s.ev_bets], ['Total staked', '$'+s.total_staked.toFixed(2)],
  ['Expected gain', '$'+s.expected_gain.toFixed(2)]
 ].map(([l,v])=>`<div class="card"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');

 document.getElementById('scan-ts').textContent = d.snapshot.timestamp || 'n/a';
 const opps = d.snapshot.opportunities||[];
 opps.forEach(notify);
 document.querySelector('#opps tbody').innerHTML = opps.map(o=>
  `<tr><td>${o.pair}</td><td><span class="tag ${o.type=='arbitrage'?'arb':'ev'}">${o.type}</span></td>
   <td>${o.detail}</td><td>${o.prices}</td><td>${o.difference}</td>
   <td class="pos">${o.edge_pct}%</td><td>${o.win_prob_pct}%</td><td>${links(o)}</td></tr>`
 ).join('') || '<tr><td colspan="8" class="muted">none right now</td></tr>';

 const rows = d.trades;
 document.querySelector('#trades tbody').innerHTML = rows.slice().reverse().map(r=>
  `<tr><td>${(r.timestamp||'').replace('T',' ').slice(0,19)}</td>
   <td><span class="tag ${r.type=='arbitrage'?'arb':'ev'}">${r.type}</span></td>
   <td>${r.pair}</td><td>${r.detail}</td><td>${r.price_a}</td><td>${r.price_b}</td>
   <td>${r.difference}</td><td>${r.contracts}</td><td>$${(+r.stake_usd||0).toFixed(2)}</td>
   <td class="${+r.expected_gain_usd>=0?'pos':'neg'}">$${(+r.expected_gain_usd||0).toFixed(2)}</td>
   <td>${r.win_prob_pct}%</td>
   <td><span class="tag ${r.mode=='live'?'live':'dry'}">${r.mode}</span></td></tr>`).join('');

 let cum=0; const pts=rows.map(r=>({x:(r.timestamp||'').slice(5,16).replace('T',' '),
   y:(cum+=(+r.expected_gain_usd||0)).toFixed(2)}));
 if(!chart){chart=new Chart(document.getElementById('chart'),{type:'line',
  data:{datasets:[{label:'Expected cumulative gain ($)',data:pts,borderColor:'#38bdf8',
   backgroundColor:'rgba(56,189,248,.15)',fill:true,tension:.3}]},
  options:{maintainAspectRatio:false,parsing:{xAxisKey:'x',yAxisKey:'y'},
   scales:{x:{ticks:{color:'#94a3b8'}},y:{ticks:{color:'#94a3b8'}}},
   plugins:{legend:{labels:{color:'#e2e8f0'}}}}});}
 else{chart.data.datasets[0].data=pts;chart.update('none');}
}
refresh(); setInterval(refresh, 5000);
</script></body></html>"""


@app.route("/")
def index():
    return PAGE


@app.route("/api/data")
def data():
    snapshot = {}
    if os.path.exists(SNAPSHOT):
        try:
            with open(SNAPSHOT) as f:
                snapshot = json.load(f)
        except Exception:
            pass
    return jsonify({"summary": LEDGER.summary(), "trades": LEDGER.rows(),
                    "snapshot": snapshot})


@app.route("/export")
def export():
    path = os.path.abspath("trades.xlsx")
    LEDGER.export_xlsx(path)
    return send_file(path, as_attachment=True)


def run(port: int = 8080):
    app.run(host="127.0.0.1", port=port, debug=False)


if __name__ == "__main__":
    run()
