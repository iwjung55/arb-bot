"""Polymarket clients.

Public data: Gamma API (market discovery) + CLOB API (order books).
Trading: py-clob-client (only imported when live execution is enabled).
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass

import requests

log = logging.getLogger(__name__)

GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"


@dataclass
class BookLevel:
    price: float  # dollars, 0-1
    size: float   # shares


@dataclass
class Book:
    """Best asks for YES and NO sides of one binary market."""
    yes_asks: list[BookLevel]
    no_asks: list[BookLevel]

    def best_yes_ask(self) -> BookLevel | None:
        return self.yes_asks[0] if self.yes_asks else None

    def best_no_ask(self) -> BookLevel | None:
        return self.no_asks[0] if self.no_asks else None


class PolymarketData:
    def __init__(self, session: requests.Session | None = None):
        self.s = session or requests.Session()
        # Default python-requests UA gets deprioritized/challenged by some
        # CDNs, especially from datacenter IPs (cloud hosts).
        self.s.headers.update({"User-Agent":
            "arbbot/1.0 (+https://github.com/iwjung55/arb-bot)"})

    def active_markets(self, limit: int = 500) -> list[dict]:
        """Active binary markets from Gamma, for the fuzzy matcher.

        Ordered by 24h volume so the liquid markets (the ones most likely
        to exist on Kalshi too) come first.
        """
        out, offset = [], 0
        while len(out) < limit:
            try:
                r = self.s.get(
                    f"{GAMMA}/markets",
                    params={"active": "true", "closed": "false",
                            "order": "volume24hr", "ascending": "false",
                            "limit": 100, "offset": offset},
                    timeout=15,
                )
                if r.status_code == 422:  # Gamma rejects offsets past ~2000
                    break
                r.raise_for_status()
            except requests.RequestException as e:
                # Partial results beat an all-or-nothing failure loop on
                # hosts whose requests get throttled.
                log.warning("Gamma page failed at offset %d (%s) — "
                            "using %d markets", offset, e, len(out))
                break
            batch = r.json()
            if not batch:
                break
            out.extend(batch)
            offset += len(batch)
        return out[:limit]

    def _asks(self, token_id: str) -> list[BookLevel]:
        r = self.s.get(f"{CLOB}/book", params={"token_id": token_id}, timeout=15)
        r.raise_for_status()
        asks = r.json().get("asks", [])
        levels = [BookLevel(float(a["price"]), float(a["size"])) for a in asks]
        return sorted(levels, key=lambda l: l.price)

    def book(self, yes_token: str, no_token: str) -> Book:
        return Book(yes_asks=self._asks(yes_token), no_asks=self._asks(no_token))

    def asks_batch(self, token_ids: list[str]) -> dict[str, list[BookLevel]]:
        """Sorted asks for many tokens via one POST /books per 25 tokens.
        (Bigger chunks intermittently hit read timeouts on the CLOB.)"""
        out: dict[str, list[BookLevel]] = {}
        for i in range(0, len(token_ids), 25):
            chunk = token_ids[i:i + 25]
            r = self.s.post(f"{CLOB}/books",
                            json=[{"token_id": t} for t in chunk], timeout=30)
            r.raise_for_status()
            for b in r.json():
                levels = [BookLevel(float(a["price"]), float(a["size"]))
                          for a in b.get("asks") or []]
                out[b["asset_id"]] = sorted(levels, key=lambda l: l.price)
        return out

    @staticmethod
    def tokens_from_market(m: dict) -> tuple[str, str] | None:
        """(yes_token, no_token) from a Gamma market row."""
        raw = m.get("clobTokenIds")
        if not raw:
            return None
        ids = json.loads(raw) if isinstance(raw, str) else raw
        return (ids[0], ids[1]) if len(ids) == 2 else None


class PolymarketTrader:
    """Live order placement. Requires POLYMARKET_PRIVATE_KEY env var
    (Polygon wallet key) and `pip install py-clob-client`."""

    def __init__(self, private_key: str, funder: str | None = None):
        from py_clob_client.client import ClobClient  # deferred import
        from py_clob_client.clob_types import ApiCreds  # noqa: F401
        self.client = ClobClient(
            CLOB, key=private_key, chain_id=137,
            signature_type=1 if funder else 0, funder=funder,
        )
        self.client.set_api_creds(self.client.create_or_derive_api_creds())

    def buy_fok(self, token_id: str, price: float, size: float) -> dict:
        """Fill-or-kill limit buy: fills entirely at <= price or not at all."""
        from py_clob_client.clob_types import OrderArgs, OrderType
        from py_clob_client.order_builder.constants import BUY
        args = OrderArgs(token_id=token_id, price=round(price, 3),
                         size=round(size, 2), side=BUY)
        signed = self.client.create_order(args)
        resp = self.client.post_order(signed, OrderType.FOK)
        log.info("Polymarket FOK buy %s @%.3f x%.2f -> %s",
                 token_id[:10], price, size, resp)
        return resp
