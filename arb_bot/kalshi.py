"""Kalshi client: public market data + RSA-PSS-signed trading endpoints.

Prod base: https://api.elections.kalshi.com/trade-api/v2
Demo base: https://demo-api.kalshi.co/trade-api/v2 (use this to test live mode!)
"""
from __future__ import annotations

import base64
import datetime as dt
import logging
import math
import uuid

import requests

log = logging.getLogger(__name__)

PROD_BASE = "https://api.elections.kalshi.com"
DEMO_BASE = "https://demo-api.kalshi.co"
API_PREFIX = "/trade-api/v2"


def taker_fee(price: float, contracts: int) -> float:
    """Kalshi taker fee, dollars: ceil(0.07 * C * P * (1-P)) rounded up to cent."""
    return math.ceil(0.07 * contracts * price * (1 - price) * 100) / 100


class KalshiData:
    def __init__(self, base: str = PROD_BASE,
                 session: requests.Session | None = None):
        self.base = base + API_PREFIX
        self.s = session or requests.Session()
        self.s.headers.update({"User-Agent":
            "arbbot/1.0 (+https://github.com/iwjung55/arb-bot)"})

    def active_markets(self, limit: int = 1000) -> list[dict]:
        out, cursor = [], None
        while len(out) < limit:
            params = {"status": "open", "limit": 200}
            if cursor:
                params["cursor"] = cursor
            r = self.s.get(f"{self.base}/markets", params=params, timeout=15)
            r.raise_for_status()
            data = r.json()
            out.extend(data.get("markets", []))
            cursor = data.get("cursor")
            if not cursor:
                break
        return out[:limit]

    def matchable_markets(self, limit: int = 1000) -> list[dict]:
        """Flattened per-market rows with human titles, for the fuzzy matcher.

        The /markets endpoint's titles are unreliable; event titles are the
        real market names, so fetch /events with nested markets and compose
        `title` per market (appending yes_sub_title for multi-outcome events).
        """
        out, cursor = [], None
        while len(out) < limit:
            params = {"status": "open", "with_nested_markets": "true",
                      "limit": 200}
            if cursor:
                params["cursor"] = cursor
            try:
                r = self.s.get(f"{self.base}/events", params=params,
                               timeout=15)
                r.raise_for_status()
            except requests.RequestException as e:
                log.warning("Kalshi events page failed (%s) — using %d "
                            "markets", e, len(out))
                break
            data = r.json()
            for ev in data.get("events", []):
                ev_title = ev.get("title") or ""
                for m in ev.get("markets") or []:
                    title = m.get("title") or ev_title
                    if title == ev_title and m.get("yes_sub_title"):
                        title = f"{ev_title} {m['yes_sub_title']}"
                    out.append({"title": title, "ticker": m.get("ticker"),
                                "close_time": m.get("close_time")})
            cursor = data.get("cursor")
            if not cursor:
                break
        return out[:limit]

    def series_title(self, series_ticker: str) -> str | None:
        """Series title, used to build exact kalshi.com market URLs
        (/markets/<series_lower>/<slugified series title>)."""
        r = self.s.get(f"{self.base}/series/{series_ticker}", timeout=15)
        if r.status_code != 200:
            return None
        return (r.json().get("series") or {}).get("title")

    def quotes(self, tickers: list[str]) -> dict[str, dict]:
        """Best asks for many tickers in one /markets call per 100 tickers.

        Cheap bulk polling: no depth (use orderbook() for that). Returns
        {ticker: {"yes_ask": (price, None) | None, "no_ask": ...}}.
        """
        out: dict[str, dict] = {}
        for i in range(0, len(tickers), 100):
            chunk = tickers[i:i + 100]
            r = self.s.get(f"{self.base}/markets",
                           params={"tickers": ",".join(chunk),
                                   "limit": len(chunk)}, timeout=15)
            r.raise_for_status()
            for m in r.json().get("markets", []):
                def ask(dollars_key, cents_key):
                    v = m.get(dollars_key)
                    p = float(v) if v not in (None, "") else (
                        m[cents_key] / 100 if m.get(cents_key) else None)
                    return (p, None) if p and 0 < p <= 1 else None
                out[m["ticker"]] = {
                    "yes_ask": ask("yes_ask_dollars", "yes_ask"),
                    "no_ask": ask("no_ask_dollars", "no_ask"),
                }
        return out

    def orderbook(self, ticker: str) -> dict:
        """Returns effective best asks in dollars for YES and NO.

        Kalshi's book lists resting BIDS on each side; the ask for YES is
        implied by the best NO bid: yes_ask = 1 - best_no_bid.
        Returns {"yes_ask": (price, qty) | None, "no_ask": (price, qty) | None}
        """
        r = self.s.get(f"{self.base}/markets/{ticker}/orderbook", timeout=15)
        r.raise_for_status()
        data = r.json()
        fp = data.get("orderbook_fp") or {}
        if fp:  # newer format: [["0.0100", "1600450.00"], ...] dollars
            yes_bids = [(float(p), float(q)) for p, q in fp.get("yes_dollars") or []]
            no_bids = [(float(p), float(q)) for p, q in fp.get("no_dollars") or []]
        else:   # legacy format: [[price_cents, qty], ...]
            ob = data.get("orderbook") or {}
            yes_bids = [(c / 100, q) for c, q in ob.get("yes") or []]
            no_bids = [(c / 100, q) for c, q in ob.get("no") or []]

        def best(bids):
            return max(bids, key=lambda x: x[0]) if bids else None

        by, bn = best(yes_bids), best(no_bids)
        return {
            "yes_ask": (round(1 - bn[0], 4), bn[1]) if bn else None,
            "no_ask": (round(1 - by[0], 4), by[1]) if by else None,
        }


class KalshiTrader(KalshiData):
    """Signed requests. Needs API key id + RSA private key PEM
    (Kalshi account settings -> API keys)."""

    def __init__(self, key_id: str, private_key_pem: bytes, base: str = PROD_BASE):
        super().__init__(base)
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        self.key_id = key_id
        self.pk = load_pem_private_key(private_key_pem, password=None)

    def _headers(self, method: str, path: str) -> dict:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        ts = str(int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000))
        msg = f"{ts}{method}{API_PREFIX}{path}".encode()
        sig = self.pk.sign(
            msg,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=hashes.SHA256().digest_size),
            hashes.SHA256(),
        )
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": base64.b64encode(sig).decode(),
        }

    def buy_ioc(self, ticker: str, side: str, price: float, contracts: int) -> dict:
        """Immediate-or-cancel limit buy. side: 'yes'|'no'; price in dollars."""
        path = "/portfolio/orders"
        body = {
            "ticker": ticker,
            "client_order_id": str(uuid.uuid4()),
            "action": "buy",
            "side": side,
            "type": "limit",
            "count": contracts,
            "time_in_force": "immediate_or_cancel",
            f"{side}_price": round(price * 100),
        }
        r = self.s.post(f"{self.base}{path}", json=body,
                        headers=self._headers("POST", path), timeout=15)
        r.raise_for_status()
        resp = r.json()
        log.info("Kalshi IOC buy %s %s @%.2f x%d -> %s",
                 ticker, side, price, contracts, resp.get("order", {}).get("status"))
        return resp
