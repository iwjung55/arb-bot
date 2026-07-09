"""Execution with hard safety rails.

- Dry-run by default: logs + records to ledger what WOULD be traded.
- Live mode requires execution.live=true in config AND env vars:
    POLYMARKET_PRIVATE_KEY   (Polygon wallet key funding Polymarket)
    POLYMARKET_FUNDER        (optional proxy/funder address)
    KALSHI_API_KEY_ID
    KALSHI_PRIVATE_KEY_PATH  (PEM file from Kalshi API settings)
- Arb sizing (tiered, per user rule): edge < edge_tier_cents -> stake
  stake_small_edge dollars; otherwise stake_large_edge dollars.
- EV bets: fixed ev.stake_usd per bet (default $2).
- Tracks total exposure; stops at max_open_usd.
- LEG RISK: arb legs are placed sequentially. If leg 2's IOC/FOK order
  doesn't fill, you hold a one-sided position — the bot logs it loudly
  and does NOT auto-hedge. Handle manually.
"""
from __future__ import annotations

import logging
import os

from .detector import Opportunity
from .ev import EVBet
from .ledger import Ledger

log = logging.getLogger(__name__)


class Executor:
    def __init__(self, cfg: dict, pairs: list[dict], ledger: Ledger | None = None):
        ex = cfg["execution"]
        self.live = bool(ex.get("live", False))
        self.mode = "live" if self.live else "dry-run"
        # Tiered arb sizing: small edges get $3, larger edges get $2
        self.edge_tier = float(ex.get("edge_tier_cents", 3)) / 100
        self.stake_small = float(ex.get("stake_small_edge", 3))
        self.stake_large = float(ex.get("stake_large_edge", 2))
        self.max_open_usd = float(ex["max_open_usd"])
        self.open_usd = 0.0
        self.pairs = {p["name"]: p for p in pairs}
        self.ledger = ledger or Ledger()
        self.poly = None
        self.kalshi = None
        if self.live:
            self._init_live()

    def _init_live(self):
        from .kalshi import KalshiTrader
        from .polymarket import PolymarketTrader
        pk = os.environ.get("POLYMARKET_PRIVATE_KEY")
        kid = os.environ.get("KALSHI_API_KEY_ID")
        kpath = os.environ.get("KALSHI_PRIVATE_KEY_PATH")
        if not (pk and kid and kpath):
            raise SystemExit(
                "live=true but missing env vars: POLYMARKET_PRIVATE_KEY, "
                "KALSHI_API_KEY_ID, KALSHI_PRIVATE_KEY_PATH")
        self.poly = PolymarketTrader(pk, os.environ.get("POLYMARKET_FUNDER"))
        with open(kpath, "rb") as f:
            self.kalshi = KalshiTrader(kid, f.read())
        log.warning("LIVE EXECUTION ENABLED")

    # ---------- sizing ----------

    def arb_stake(self, opp: Opportunity) -> float:
        """User rule: diff < 3c -> $3 stake; diff >= 3c -> $2 stake."""
        return self.stake_small if opp.edge < self.edge_tier else self.stake_large

    def size_arb(self, opp: Opportunity) -> int:
        stake = self.arb_stake(opp)
        by_cash = int(stake // opp.cost_per_pair)
        by_exposure = int((self.max_open_usd - self.open_usd) // opp.cost_per_pair)
        return max(0, min(opp.max_contracts, by_cash, by_exposure))

    # ---------- arbitrage ----------

    def execute(self, opp: Opportunity) -> bool:
        n = self.size_arb(opp)
        if n <= 0:
            log.info("Skip %s: size 0 (exposure cap, stake too small for "
                     "price, or no depth)", opp.pair_name)
            return False
        cost, profit = n * opp.cost_per_pair, n * opp.edge

        if not self.live:
            log.info("[DRY-RUN] Would trade %d pairs: %s | cost $%.2f, "
                     "locked profit ~$%.2f", n, opp.describe(), cost, profit)
            self.ledger.record_arb(opp, n, self.mode, "simulated")
            return False

        pair = self.pairs[opp.pair_name]
        if opp.direction == "poly_yes+kalshi_no":
            poly_token, kalshi_side = pair["poly_yes_token"], "no"
        else:
            poly_token, kalshi_side = pair["poly_no_token"], "yes"

        # Leg 1: Kalshi IOC (fails cleanly if book moved)
        resp = self.kalshi.buy_ioc(pair["kalshi_ticker"], kalshi_side,
                                   opp.kalshi_price, n)
        filled = resp.get("order", {}).get("filled_count",
                 resp.get("order", {}).get("count", 0))
        if not filled:
            log.info("Kalshi leg did not fill; aborting arb (no exposure).")
            self.ledger.record_arb(opp, 0, self.mode, "kalshi_no_fill")
            return False

        # Leg 2: Polymarket FOK sized to actual Kalshi fill
        try:
            self.poly.buy_fok(poly_token, opp.poly_price, float(filled))
        except Exception:
            log.exception(
                "!!! LEG RISK: Kalshi filled %d but Polymarket leg FAILED for "
                "%s. You hold an unhedged position — resolve manually.",
                filled, opp.pair_name)
            self.ledger.record_arb(opp, filled, self.mode, "LEG_RISK_unhedged")
            return False

        self.open_usd += filled * opp.cost_per_pair
        self.ledger.record_arb(opp, filled, self.mode, "filled")
        log.info("Executed %d pairs on %s. Open exposure $%.2f",
                 filled, opp.pair_name, self.open_usd)
        return True

    # ---------- +EV single-sided bets ----------

    def execute_ev(self, bet: EVBet) -> bool:
        if self.open_usd + bet.stake_usd > self.max_open_usd:
            log.info("Skip EV bet %s: exposure cap", bet.pair_name)
            return False

        if not self.live:
            log.info("[DRY-RUN] Would bet: %s", bet.describe())
            self.ledger.record_ev(bet, self.mode, "simulated")
            return False

        pair = self.pairs[bet.pair_name]
        try:
            if bet.platform == "kalshi":
                self.kalshi.buy_ioc(pair["kalshi_ticker"], bet.side,
                                    bet.price, bet.contracts)
            else:
                token = pair["poly_yes_token"] if bet.side == "yes" \
                    else pair["poly_no_token"]
                self.poly.buy_fok(token, bet.price, float(bet.contracts))
        except Exception:
            log.exception("EV bet failed for %s", bet.pair_name)
            self.ledger.record_ev(bet, self.mode, "failed")
            return False

        self.open_usd += bet.stake_usd
        self.ledger.record_ev(bet, self.mode, "filled")
        log.info("EV bet placed: %s. Open exposure $%.2f",
                 bet.describe(), self.open_usd)
        return True
