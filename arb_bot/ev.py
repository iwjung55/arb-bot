"""Positive-EV single-sided bets.

Unlike the arb (risk-free if pairs resolve identically), these are
DIRECTIONAL bets: buy a side on one platform when the OTHER platform's
price implies it's underpriced. The other platform's implied probability
is used as the fair-value estimate.

Example: Kalshi implies 83% YES, but Polymarket YES asks $0.76
  -> fair 0.83, cost 0.76, EV per $1 contract = 0.83 - 0.76 = +$0.07
  -> passes min_prob 0.75 (83% likely to cash out per consensus)

These can and will lose individually — the edge is only statistical, and
only real if the fair-value platform is actually better-calibrated.
"""
from __future__ import annotations

from dataclasses import dataclass

from .kalshi import taker_fee


@dataclass
class EVBet:
    pair_name: str
    platform: str        # where we buy: "polymarket" | "kalshi"
    side: str            # "yes" | "no"
    price: float         # what we pay per contract
    fair_prob: float     # win prob implied by the other platform
    difference: float    # fair_prob - price (raw mispricing)
    ev_per_contract: float  # after fees
    stake_usd: float
    contracts: int

    def describe(self) -> str:
        return (f"[{self.pair_name}] +EV: buy {self.side.upper()} on "
                f"{self.platform} @{self.price:.3f}, fair={self.fair_prob:.2f} "
                f"(diff {self.difference:+.3f}, EV {self.ev_per_contract:+.3f}/contract, "
                f"win prob {self.fair_prob*100:.0f}%) stake ${self.stake_usd:.2f}")


def _kalshi_implied(kalshi_book: dict) -> float | None:
    """Mid-implied YES probability from Kalshi asks (yes_ask, 1 - no_ask)."""
    ya, na = kalshi_book.get("yes_ask"), kalshi_book.get("no_ask")
    if ya and na:
        return (ya[0] + (1 - na[0])) / 2
    return ya[0] if ya else (1 - na[0] if na else None)


def _poly_implied(poly_book) -> float | None:
    ya, na = poly_book.best_yes_ask(), poly_book.best_no_ask()
    if ya and na:
        return (ya.price + (1 - na.price)) / 2
    return ya.price if ya else (1 - na.price if na else None)


def find_ev_bets(pair_name: str, poly_book, kalshi_book: dict,
                 min_prob: float, min_ev: float, stake_usd: float) -> list[EVBet]:
    bets: list[EVBet] = []
    poly_fair = _poly_implied(poly_book)      # fair value for Kalshi buys
    kalshi_fair = _kalshi_implied(kalshi_book)  # fair value for Poly buys

    def add(platform, side, price, qty_avail, fair_win_prob, fee):
        if fair_win_prob is None or fair_win_prob < min_prob:
            return
        ev = fair_win_prob - price - fee
        if ev < min_ev:
            return
        contracts = max(1, int(stake_usd // price)) if price > 0 else 0
        contracts = min(contracts, int(qty_avail))
        if contracts < 1:
            return
        bets.append(EVBet(
            pair_name=pair_name, platform=platform, side=side, price=price,
            fair_prob=fair_win_prob, difference=fair_win_prob - price,
            ev_per_contract=ev, stake_usd=round(contracts * price, 2),
            contracts=contracts))

    # Buy on Polymarket (no fee), fair value from Kalshi
    if kalshi_fair is not None:
        ya, na = poly_book.best_yes_ask(), poly_book.best_no_ask()
        if ya:
            add("polymarket", "yes", ya.price, ya.size, kalshi_fair, 0.0)
        if na:
            add("polymarket", "no", na.price, na.size, 1 - kalshi_fair, 0.0)

    # Buy on Kalshi (taker fee), fair value from Polymarket
    if poly_fair is not None:
        ya, na = kalshi_book.get("yes_ask"), kalshi_book.get("no_ask")
        if ya:
            add("kalshi", "yes", ya[0], ya[1], poly_fair, taker_fee(ya[0], 1))
        if na:
            add("kalshi", "no", na[0], na[1], 1 - poly_fair, taker_fee(na[0], 1))

    return bets
