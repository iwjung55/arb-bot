# Polymarket ↔ Kalshi Arbitrage Bot

Scans confirmed market pairs on both platforms and finds two kinds of edge:

1. **Arbitrage** — buy YES on one platform + NO on the other for < $1 total
   (e.g. Kalshi YES @ 83¢ + Polymarket NO @ 5¢ = 88¢ → $1 at resolution).
   Risk-free **only if both markets resolve identically**.
2. **+EV bets** — single-sided $2 bets where one platform's price implies
   the other is mispriced, restricted to ≥75% win probability. These are
   directional and can lose individually.

Every bet/transaction is logged to `trades.csv` (exportable to a formatted
`trades.xlsx`), and a local **web dashboard** shows live opportunities, all
trades, the price differences captured, and cumulative expected gains.

## Stake sizing rules

- Arb edge **< 3¢** per $1 pair → stake **$3**
- Arb edge **≥ 3¢** → stake **$2**
- EV bets → **$2** each
- Global cap: `max_open_usd` (default $500)

All tunable in `config.yaml`.

## Quick start

```bash
git clone https://github.com/iwjung55/arb-bot.git && cd arb-bot
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**1. Find candidate pairs** (no accounts needed):
```bash
python -m arb_bot.main --match-only
```
Review `candidates.yaml`. For each pair, verify on both sites: resolution
criteria, resolution source, close time, and that YES means the same thing.
Copy verified pairs into `config.yaml` → `pairs` (yes/no token ids come from
`poly_clob_token_ids`: first = YES, second = NO).

**2. Run the bot** (dry-run by default — simulates trades, logs everything):
```bash
python -m arb_bot.main
```

**3. Open the dashboard** (second terminal):
```bash
python -m arb_bot.web        # http://127.0.0.1:8080
```
Shows summary cards, live opportunities, every transaction with the price
difference and expected gain, a cumulative-gain chart, and a
"Download trades.xlsx" button.

**4. Go live** (only after days of clean dry-run results) — set
`execution.live: true` in `config.yaml`, then:
```bash
pip install py-clob-client
export POLYMARKET_PRIVATE_KEY=0x...        # Polygon wallet key (USDC funded)
export POLYMARKET_FUNDER=0x...             # optional proxy wallet address
export KALSHI_API_KEY_ID=...
export KALSHI_PRIVATE_KEY_PATH=./kalshi_key.pem
python -m arb_bot.main
```
Test against Kalshi's demo environment first (`KalshiData(base=DEMO_BASE)`).

## ArbBot — hostable tracker website

`arb_bot/server.py` is a separate, deployable web service: it auto-discovers
equivalent markets on both platforms (fuzzy title match), polls both order
books, and shows live price gaps + post-fee arb edges with a history and
chart. It is **tracker-only**: no keys, no orders, ever.

Run it yourself (Python 3.10+, no accounts or API keys needed):
```bash
git clone https://github.com/iwjung55/arb-bot.git && cd arb-bot
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m arb_bot.server         # then open http://localhost:8080/dashboard
```
The first prices appear within a few seconds; the full market scan takes
about a minute. History is saved to `arbbot.db` in the folder you run it
from, so charts and the opportunity log keep growing across restarts. Use
`PORT=8090 python -m arb_bot.server` if 8080 is already taken.

Deploy it (pick one):

- **Render** (easiest, free tier): push this repo to GitHub, then on
  dashboard.render.com → *New → Blueprint* → select the repo. `render.yaml`
  configures everything. Note: free instances sleep after ~15 min idle and
  wake on the next visit (scanning pauses while asleep).
- **Railway / Heroku**: the `Procfile` is picked up automatically.
- **Docker** (Fly.io, a VPS, anything): `docker build -t arb-tracker . &&
  docker run -p 8080:8080 arb-tracker`.

Scanning is free — both platforms' market-data APIs are public, no key or
credits. Each scan is only 2-3 HTTP requests total (batched books/quotes),
so the 5-second default poll stays well inside rate limits.

Tune with env vars: `ARB_POLL_SECONDS` (5), `ARB_TOP_N` pairs tracked (20),
`ARB_SIMILARITY` match threshold (85), `ARB_MIN_EDGE` (0.005),
`ARB_DISCOVERY_MINUTES` (30). Verified pairs in `config.yaml` → `pairs` are
always tracked too and shown with a “verified” badge.

Auto-matched pairs are **candidates, not verified equivalents** — the site
banner says so. Two similarly-titled markets can resolve differently.

## Pushing to GitHub

The repo is already initialized and committed. Create an empty repo on
github.com (no README), then:
```bash
cd arb-bot
git remote add origin https://github.com/<you>/arb-bot.git
git push -u origin main
```
`.gitignore` already excludes trade logs, keys (`*.pem`), and `.env`.
**Never commit your Polymarket private key or Kalshi PEM file.**

## Risk controls built in

Tiered stake caps + total exposure cap; IOC/FOK orders only (no resting
orders); Kalshi leg first, Polymarket leg sized to actual fill; loud logging
and ledger entry if a leg fails (leg risk is real — the bot will not
auto-hedge); EV bets filtered to ≥75% consensus win probability.

## Honest caveats

- **Fees/spread eat most "arbs".** Kalshi taker fee ≈ 0.07·P·(1−P) per
  contract; after fees + slippage, edges above 2% are rare and short-lived —
  sophisticated firms run this same strategy faster.
- **+EV bets are not arbitrage.** The "edge" assumes the other platform's
  price is the true probability. At 75% win probability, 1 in 4 of these
  loses the full stake; profit only shows up over many bets *if* the signal
  is real.
- **Resolution mismatch risk** dwarfs execution risk. Read both rulebooks.
- **Capital is split** across a crypto wallet (Polymarket, USDC on Polygon)
  and a brokerage-style account (Kalshi); rebalancing is slow.
- **Jurisdiction/eligibility:** confirm you can legally trade on both
  platforms where you live, and check each platform's API/bot terms.
- Not financial advice; trade at your own risk.
