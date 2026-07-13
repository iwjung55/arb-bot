"""Main loop.

Usage:
  python -m arb_bot.main                 # scan/trade loop (dry-run unless live=true)
  python -m arb_bot.main --match-only    # just refresh candidates.yaml and exit
  python -m arb_bot.web                  # dashboard at http://127.0.0.1:8080

Each cycle: fetch all pair books CONCURRENTLY (speed), detect arbs +
positive-EV bets, alert, execute (or simulate), write snapshot.json for
the dashboard, append every action to trades.csv.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import yaml

from .alerts import Alerter
from .detector import find_opportunities
from .ev import find_ev_bets
from .executor import Executor
from .kalshi import KalshiData
from .ledger import Ledger
from .matcher import find_candidates, write_candidates
from .polymarket import PolymarketData

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("arb_bot")


def load_config(path: str = "config.yaml") -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def refresh_candidates(cfg: dict, poly: PolymarketData, kalshi: KalshiData):
    m = cfg.get("matcher", {})
    if not m.get("enabled", True):
        return
    log.info("Refreshing candidate pairs (fuzzy match)...")
    try:
        cands = find_candidates(poly.active_markets(), kalshi.matchable_markets(),
                                int(m.get("similarity_threshold", 87)))
        write_candidates(cands, m.get("candidates_file", "candidates.yaml"))
    except Exception:
        log.exception("Matcher refresh failed (continuing)")


def fetch_pair(poly: PolymarketData, kalshi: KalshiData, p: dict):
    pb = poly.book(p["poly_yes_token"], p["poly_no_token"])
    kb = kalshi.orderbook(p["kalshi_ticker"])
    return p, pb, kb


def pair_links(p: dict) -> dict:
    """Optional quick-trade links. Add poly_slug / kalshi_url to a pair in
    config.yaml to get clickable links in alerts and on the dashboard."""
    poly_url = (p.get("poly_url") or
                (f"https://polymarket.com/market/{p['poly_slug']}"
                 if p.get("poly_slug") else ""))
    kalshi_url = (p.get("kalshi_url") or
                  f"https://kalshi.com/markets/{p['kalshi_ticker'].split('-')[0].lower()}")
    return {"poly_url": poly_url, "kalshi_url": kalshi_url}


def write_snapshot(path: str, opps: list[dict]) -> None:
    with open(path, "w") as f:
        json.dump({"timestamp": dt.datetime.now(dt.timezone.utc)
                   .isoformat(timespec="seconds"),
                   "opportunities": opps}, f)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--match-only", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    poly, kalshi = PolymarketData(), KalshiData()

    if args.match_only:
        refresh_candidates(cfg, poly, kalshi)
        return

    pairs = cfg.get("pairs") or []
    if not pairs:
        log.warning("No confirmed pairs in config.yaml. Running matcher so you "
                    "can review candidates.yaml, then exiting.")
        refresh_candidates(cfg, poly, kalshi)
        sys.exit(0)

    det = cfg["detection"]
    evc = cfg.get("ev", {})
    ledger = Ledger(cfg.get("ledger", {}).get("csv", "trades.csv"))
    executor = Executor(cfg, pairs, ledger)
    alerter = Alerter(cfg)
    slip = float(cfg["execution"].get("slippage_buffer", 0.005))
    poll = float(det.get("poll_seconds", 2))
    snapshot_path = cfg.get("web", {}).get("snapshot", "snapshot.json")
    match_every = int(cfg.get("matcher", {}).get("refresh_minutes", 60)) * 60
    last_match = 0.0

    log.info("Monitoring %d pair(s) | %s | min_edge=%.1f%% | EV: %s "
             "(min_prob=%.0f%%, $%.2f stakes) | dashboard: python -m arb_bot.web",
             len(pairs), executor.mode, det["min_edge"] * 100,
             "on" if evc.get("enabled", True) else "off",
             float(evc.get("min_prob", 0.75)) * 100,
             float(evc.get("stake_usd", 2)))

    with ThreadPoolExecutor(max_workers=min(8, 2 * len(pairs))) as pool:
        while True:
            t0 = time.time()
            snap: list[dict] = []
            futures = [pool.submit(fetch_pair, poly, kalshi, p) for p in pairs]
            for fut in futures:
                try:
                    p, pb, kb = fut.result()
                except Exception:
                    log.exception("Fetch failed for a pair")
                    continue

                lk = pair_links(p)
                link_txt = "  ".join(v for v in lk.values() if v)
                for opp in find_opportunities(p["name"], pb, kb,
                                              float(det["min_edge"]), slip):
                    alerter.send(f'{p["name"]}|{opp.direction}',
                                 f"ARB: {opp.describe()}\n{link_txt}",
                                 subject=f"ARB {opp.edge*100:.1f}%: {opp.pair_name}")
                    executor.execute(opp)
                    snap.append({
                        "pair": opp.pair_name, "type": "arbitrage",
                        "detail": opp.direction,
                        "prices": f"{opp.poly_price:.3f} + {opp.kalshi_price:.2f}",
                        "difference": f"{1 - opp.cost_per_pair:+.3f}",
                        "edge_pct": round(opp.edge * 100, 2),
                        "win_prob_pct": 100, **lk})

                if evc.get("enabled", True):
                    for bet in find_ev_bets(
                            p["name"], pb, kb,
                            float(evc.get("min_prob", 0.75)),
                            float(evc.get("min_ev", 0.02)),
                            float(evc.get("stake_usd", 2))):
                        alerter.send(f'{p["name"]}|ev|{bet.platform}|{bet.side}',
                                     f"+EV: {bet.describe()}\n{link_txt}",
                                     subject=f"+EV bet: {bet.pair_name}")
                        executor.execute_ev(bet)
                        snap.append({
                            "pair": bet.pair_name, "type": "ev_bet",
                            "detail": f"buy {bet.side} on {bet.platform}",
                            "prices": f"{bet.price:.3f} vs fair {bet.fair_prob:.2f}",
                            "difference": f"{bet.difference:+.3f}",
                            "edge_pct": round(bet.ev_per_contract * 100, 2),
                            "win_prob_pct": round(bet.fair_prob * 100, 1), **lk})

            try:
                write_snapshot(snapshot_path, snap)
            except Exception:
                log.exception("Snapshot write failed")

            if time.time() - last_match > match_every:
                refresh_candidates(cfg, poly, kalshi)
                last_match = time.time()

            time.sleep(max(0.0, poll - (time.time() - t0)))


if __name__ == "__main__":
    main()
