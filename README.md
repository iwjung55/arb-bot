# Polymarket ↔ Kalshi Arbitrage Bot

Scans confirmed market pairs on both platforms, detects cross-platform
arbitrage (buy YES on one + NO on the other for < $1 total), alerts via
Telegram/Discord, and can execute automatically.

## How the arb works

If Polymarket YES asks $0.44 and Kalshi NO asks $0.52, buying both costs
$0.96 + Kalshi fee. At resolution exactly one side pays $1.00 — locked
profit — **if and only if both markets resolve identically**. Mismatched
resolution criteria is the #1 way this strategy loses money, which is why
only manually confirmed pairs are traded.

## Setup

```bash
cd arb-bot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Workflow

1. **Discover candidates** (no keys needed):
   ```bash
   python -m arb_bot.main --match-only
   ```
   Review `candidates.yaml`. For each pair you want to trade, verify on both
   sites: resolution criteria, resolution source, expiry/close time, and
   that YES means the same thing. Then copy it into `config.yaml` → `pairs`,
   filling `poly_yes_token` / `poly_no_token` from `poly_clob_token_ids`
   (first id = YES, second = NO).

2. **Dry-run** (default — strongly recommended for days before going live):
   ```bash
   python -m arb_bot.main
   ```
   Logs every opportunity and what it *would* trade. Wire up alerts in
   `config.yaml` to get pinged.

3. **Live execution** — set `execution.live: true` and:
   ```bash
   pip install py-clob-client
   export POLYMARKET_PRIVATE_KEY=0x...        # Polygon wallet key (USDC funded)
   export POLYMARKET_FUNDER=0x...             # optional proxy wallet address
   export KALSHI_API_KEY_ID=...
   export KALSHI_PRIVATE_KEY_PATH=./kalshi_key.pem
   python -m arb_bot.main
   ```
   Test against Kalshi's demo env first (`KalshiData(base=DEMO_BASE)`).

## Risk controls built in

`max_usd_per_arb` and `max_open_usd` caps; IOC/FOK orders only (no resting
orders); Kalshi leg first, Polymarket leg sized to actual fill; loud logging
if a leg fails (leg risk is real — the bot will not auto-hedge).

## Honest caveats

- **Fees/spread eat most "arbs".** Kalshi taker fee ≈ 0.07·P·(1−P) per
  contract; after fees + slippage, true edges above 2% are rare and
  short-lived — sophisticated firms run this same strategy faster.
- **Resolution mismatch risk** dwarfs execution risk. Read both rulebooks.
- **Capital is split** across a crypto wallet (Polymarket, USDC on Polygon)
  and a brokerage-style account (Kalshi); rebalancing between them is slow.
- **Jurisdiction/eligibility:** confirm you can legally trade on both
  platforms where you live, and check each platform's API/bot terms.
- Not financial advice; trade at your own risk.
