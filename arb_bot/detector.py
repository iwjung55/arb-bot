"""Arbitrage detection for one confirmed pair.

Strategy: buy YES on one platform + NO on the other. If total cost
(incl. fees + slippage buffer) < $1.00 per pair, resolution pays $1
whichever way the market settles — assuming both markets resolve
identically, which is why only manually confirmed pairs are traded.
"""
from __future__ import annotations

from dataclasses import dataclass

from .kalshi import taker_fee


@dataclass
class Opportunity:
    pair_name: str
    direction: str          # "poly_yes+kalshi_no" or "kalshi_yes+poly_no"
    poly_price: float
    kalshi_price: float
    kalshi_fee_per: float   # per contract, dollars
    edge: float             # profit per $1 pair, after fees
    max_contracts: int      # limited by top-of-book depth
    cost_per_pair: float

    def describe(self) -> str:
        return (f"[{self.pair_name}] {self.direction}: "
                f"poly@{self.poly_price:.3f} + kalshi@{self.kalshi_price:.2f} "
                f"(+fee {self.kalshi_fee_per:.3f}) = {self.cost_per_pair:.3f}/pair "
                f"-> edge {self.edge*100:.2f}%, depth {self.max_contracts}")


def find_opportunities(pair_name: str, poly_book, kalshi_book: dict,
                       min_edge: float, slippage_buffer: float) -> list[Opportunity]:
    opps = []

    def check(direction, poly_lvl, kalshi_side):
        if poly_lvl is None or kalshi_side is None:
            return
        k_price, k_qty = kalshi_side
        fee = taker_fee(k_price, 1)  # per-contract estimate
        cost = poly_lvl.price + k_price + fee + slippage_buffer
        edge = 1.0 - cost
        if edge >= min_edge:
            opps.append(Opportunity(
                pair_name=pair_name, direction=direction,
                poly_price=poly_lvl.price, kalshi_price=k_price,
                kalshi_fee_per=fee, edge=edge,
                max_contracts=int(min(poly_lvl.size, k_qty)),
                cost_per_pair=cost,
            ))

    check("poly_yes+kalshi_no", poly_book.best_yes_ask(), kalshi_book["no_ask"])
    check("kalshi_yes+poly_no", poly_book.best_no_ask(), kalshi_book["yes_ask"])
    return opps
