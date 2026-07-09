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

    def orderbook(self, ticker: str) -> dict:
        """Returns effective best asks in dollars for YES and NO.

        Kalshi's book lists resting BIDS on each side; the ask for YES is
        implied by the best NO bid: yes_ask = 1 - best_no_bid.
        Returns {"yes_ask": (price, qty) | None, "no_ask": (price, qty) | None}
        """
        r = self.s.get(f"{self.base}/markets/{ticker}/orderbook", timeout=15)
        r.raise_for_status()
        ob = r.json().get("orderbook", {}) or {}
        yes_bids = ob.get("yes") or []   # [[price_cents, qty], ...]
        no_bids = ob.get("no") or []

        def best(bids):
            return max(bids, key=lambda x: x[0]) if bids else None

        by, bn = best(yes_bids), best(no_bids)
        return {
            "yes_ask": ((100 - bn[0]) / 100, bn[1]) if bn else None,
            "no_ask": ((100 - by[0]) / 100, by[1]) if by else None,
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
