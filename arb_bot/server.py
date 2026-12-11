"""Hostable tracker website: one process, no trading, no keys.

Auto-discovers equivalent Polymarket/Kalshi markets with the fuzzy
matcher, polls both order books (batched: ~3 requests per scan), and
serves a home page + live dashboard of pricing inefficiencies.

Run locally:   python -m arb_bot.server            # http://127.0.0.1:8080
Run hosted:    gunicorn -w 1 --threads 8 -b 0.0.0.0:$PORT arb_bot.server:app

All tunables are env vars (defaults in parentheses):
  ARB_POLL_SECONDS (5)        book poll interval
  ARB_DISCOVERY_MINUTES (30)  how often to re-run market discovery
  ARB_TOP_N (20)              max auto-matched pairs to track
  ARB_SIMILARITY (85)         min fuzzy-match score, 0-100
  ARB_MIN_EDGE (0.005)        edge threshold to log an opportunity
  ARB_SLIPPAGE_BUFFER (0.005) extra cost assumed per pair
  ARB_CONFIG (config.yaml)    optional; confirmed `pairs` are tracked too
  DISCORD_WEBHOOK_URL         optional; ping Discord when a new arb appears
"""
from __future__ import annotations

import datetime as dt
import gzip
import logging
import os
import threading
import time
from collections import deque

import requests
import yaml
from flask import Flask, Response, jsonify, request

from . import models as pmodels
from .kalshi import KalshiData, taker_fee
from .matcher import deadline_conflict, find_candidates, title_conflict
from .pages import DASHBOARD, HOME, MODELS
from .polymarket import PolymarketData
from .storage import Store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("arb_tracker")

POLL_SECONDS = float(os.environ.get("ARB_POLL_SECONDS", 5))
DISCOVERY_MINUTES = float(os.environ.get("ARB_DISCOVERY_MINUTES", 30))
TOP_N = int(os.environ.get("ARB_TOP_N", 40))
SIMILARITY = int(os.environ.get("ARB_SIMILARITY", 80))
MIN_EDGE = float(os.environ.get("ARB_MIN_EDGE", 0.005))
EV_MIN = float(os.environ.get("ARB_EV_MIN", 0.02))        # $/contract after fees
EV_MIN_PROB = float(os.environ.get("ARB_EV_MIN_PROB", 0.50))
SLIPPAGE = float(os.environ.get("ARB_SLIPPAGE_BUFFER", 0.005))
CONFIG_PATH = os.environ.get("ARB_CONFIG", "config.yaml")
# Discovery workload. Lower these on small cloud instances (0.1 vCPU):
# the fuzzy match is O(poly x kalshi) and can take minutes there.
POLY_LIMIT = int(os.environ.get("ARB_POLY_LIMIT", 2000))
KALSHI_LIMIT = int(os.environ.get("ARB_KALSHI_LIMIT", 8000))
HISTORY_MAX = int(os.environ.get("ARB_HISTORY_MAX", 300))
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
EPISODE_GAP = 300  # secs an edge may vanish before its episode is closed
# An apparent arb is "suspect" (shown, flagged, never alarmed on) when its
# edge is this large, or its pair has flashed this many times before.
SUSPECT_EDGE = float(os.environ.get("ARB_SUSPECT_EDGE", 0.05))
REPEAT_FLAG = int(os.environ.get("ARB_REPEAT_FLAG", 5))
# ...or when an edge this big has sat unclaimed this long: real mispricings
# are taken in seconds, so one that lingers is a mismatch or isn't worth it.
LINGER_EDGE = 0.02
LINGER_SECS = 30 * 60


def _dur(secs: float) -> str:
    m = int(secs // 60)
    return f"{m // 60}h {m % 60}m" if m >= 60 else f"{m}m"


def _iso_secs(ts: str | None) -> float | None:
    try:
        return dt.datetime.fromisoformat(str(ts)).timestamp()
    except (TypeError, ValueError):
        return None
# History DB: free hosted Postgres via DATABASE_URL (durable on Render),
# else a local SQLite file (durable on your own machine).
DB_URL = os.environ.get("DATABASE_URL") or os.environ.get("ARB_DB", "arbbot.db")


def _label(ts: str) -> str:
    """Chart x label: 'MM-DD HH:MM' — history now spans days."""
    return ts[5:16].replace("T", " ")


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _slugify(title: str) -> str:
    return "-".join("".join(c if c.isalnum() or c == " " else " "
                            for c in title.lower()).split())


def _confirmed_pairs() -> list[dict]:
    """Verified pairs from config.yaml, if the file is deployed with the app."""
    try:
        with open(CONFIG_PATH) as f:
            cfg = yaml.safe_load(f) or {}
    except OSError:
        return []
    out = []
    for p in cfg.get("pairs") or []:
        out.append({
            "name": p["name"], "verified": True, "similarity": None,
            "poly_yes_token": p["poly_yes_token"],
            "poly_no_token": p["poly_no_token"],
            "kalshi_ticker": p["kalshi_ticker"],
            "kalshi_title": p.get("kalshi_title"),
            "poly_end": None, "kalshi_close": None,
            "poly_url": p.get("poly_url") or (
                f"https://polymarket.com/market/{p['poly_slug']}"
                if p.get("poly_slug") else ""),
            "kalshi_url": p.get("kalshi_url") or "",
        })
    return out


class Tracker:
    """Background scanner. All published state lives behind self._lock."""

    def __init__(self):
        self.poly = PolymarketData()
        self.kalshi = KalshiData()
        self._lock = threading.Lock()
        self._started_pid: int | None = None
        self.pairs: list[dict] = []
        self.rows: list[dict] = []
        self.history: deque[dict] = deque(maxlen=HISTORY_MAX)
        self.edge_series: deque[dict] = deque(maxlen=500)
        self.scans = 0
        self.last_scan = ""
        self.last_discovery = 0.0
        self.discovery_at = ""
        self.status = "starting"
        self._episodes: dict[str, dict] = {}   # opp key -> live history entry
        self._series_slugs: dict[str, str] = {}
        self._discoveries = 0
        self.debug: dict = {}   # timings + last error, exposed on /healthz
        self._last_persist = 0.0
        self._dirty_eps: set[str] = set()
        self.samples = 0
        self.store: Store | None = None
        try:
            self.store = Store(DB_URL)
            for ts, edge in self.store.load_edge_series():
                self.edge_series.append({"t": _label(ts), "edge": edge})
            for ep in reversed(self.store.load_episodes(HISTORY_MAX)):
                self.history.appendleft(ep)
            self.samples = self.store.sample_count()
            log.info("Loaded history: %d chart points, %d episodes, "
                     "%d samples", len(self.edge_series), len(self.history),
                     self.samples)
        except Exception as e:
            log.exception("Store unavailable — running memory-only")
            self.debug["store_error"] = f"{e!r}"[:200]

    # ---------- discovery ----------

    def _kalshi_url(self, ticker: str) -> str:
        """Exact market page: /markets/<series>/<slug-of-series-title>.
        Falls back to the series page if the title lookup fails."""
        series = ticker.split("-")[0]
        if series not in self._series_slugs:
            try:
                title = self.kalshi.series_title(series)
            except Exception:
                title = None
            self._series_slugs[series] = _slugify(title) if title else ""
        base = f"https://kalshi.com/markets/{series.lower()}"
        slug = self._series_slugs[series]
        return f"{base}/{slug}" if slug else base

    @staticmethod
    def _dates_compatible(c: dict, days: float = 365.0) -> bool:
        """Reject matches whose close dates are more than ~a year apart —
        e.g. 'next PM' with a 2026 deadline vs an open-ended 2045 market.
        The window is wide because close_time is when TRADING stops, which
        can differ by months between platforms for the same event."""
        pe, kc = c.get("poly_end"), c.get("kalshi_close")
        if not pe or not kc:
            return True
        try:
            a = dt.datetime.fromisoformat(str(pe).replace("Z", "+00:00"))
            b = dt.datetime.fromisoformat(str(kc).replace("Z", "+00:00"))
        except ValueError:
            return True
        return abs((a - b).total_seconds()) <= days * 86400

    def discover(self) -> None:
        self.status = "discovering markets"
        # First pass small so a fresh boot has pairs within seconds; full
        # depth on subsequent refreshes.
        first = self._discoveries == 0
        poly_n = min(POLY_LIMIT, 500) if first else POLY_LIMIT
        kalshi_n = min(KALSHI_LIMIT, 2000) if first else KALSHI_LIMIT
        log.info("Discovery: fetching %dx%d markets...", poly_n, kalshi_n)
        t0 = time.time()
        poly_markets = self.poly.active_markets(poly_n)  # Gamma caps ~2000
        kalshi_markets = self.kalshi.matchable_markets(kalshi_n)
        t1 = time.time()
        cands = find_candidates(poly_markets, kalshi_markets, SIMILARITY)
        self.debug.update(fetch_s=round(t1 - t0, 1),
                          match_s=round(time.time() - t1, 1),
                          poly_n=len(poly_markets), kalshi_n=len(kalshi_markets))
        by_slug = {m.get("slug"): m for m in poly_markets}

        n_confirmed = len(_confirmed_pairs())
        pairs, seen = _confirmed_pairs(), set()
        per_series: dict[str, int] = {}   # keep variety: cap pairs per series
        for p in pairs:
            seen.add(p["kalshi_ticker"])
        for c in cands:
            if len(pairs) >= TOP_N + n_confirmed:
                break
            m = by_slug.get(c["poly_slug"])
            toks = PolymarketData.tokens_from_market(m) if m else None
            if not toks or c["kalshi_ticker"] in seen or c["poly_slug"] in seen:
                continue
            if not self._dates_compatible(c):
                continue
            if title_conflict(c["poly_question"], c["kalshi_title"]):
                continue
            series = c["kalshi_ticker"].split("-")[0]
            if per_series.get(series, 0) >= 4:
                continue
            per_series[series] = per_series.get(series, 0) + 1
            seen.add(c["kalshi_ticker"])
            seen.add(c["poly_slug"])
            pairs.append({
                "name": c["poly_question"], "verified": False,
                "similarity": c["similarity"],
                "kalshi_title": c.get("kalshi_title"),
                "poly_end": c.get("poly_end"),
                "kalshi_close": c.get("kalshi_close"),
                "poly_yes_token": toks[0], "poly_no_token": toks[1],
                "kalshi_ticker": c["kalshi_ticker"],
                "poly_url": f"https://polymarket.com/market/{c['poly_slug']}",
                "kalshi_url": "",
            })
        for p in pairs:
            if not p["kalshi_url"]:
                p["kalshi_url"] = self._kalshi_url(p["kalshi_ticker"])
        with self._lock:
            self.pairs = pairs
            self.last_discovery = time.time()
            self.discovery_at = _now()
            self._discoveries += 1
        log.info("Discovery: tracking %d pair(s)", len(pairs))

    # ---------- scanning ----------

    @staticmethod
    def _row(p: dict, asks: dict, quotes: dict) -> dict:
        """One watchlist row from batch-fetched books/quotes."""
        pys = asks.get(p["poly_yes_token"]) or []
        pns = asks.get(p["poly_no_token"]) or []
        py, pn = (pys[0] if pys else None), (pns[0] if pns else None)
        q = quotes.get(p["kalshi_ticker"]) or {}
        ky, kn = q.get("yes_ask"), q.get("no_ask")

        combos = []
        if py and kn:
            fee = taker_fee(kn[0], 1)
            combos.append({
                "name": "Poly YES + Kalshi NO",
                "cost": py.price + kn[0] + fee + SLIPPAGE,
                "fee": fee, "depth": int(py.size),
                "legs": [
                    {"platform": "Polymarket", "side": "YES",
                     "price": round(py.price, 3), "url": p["poly_url"]},
                    {"platform": "Kalshi", "side": "NO",
                     "price": round(kn[0], 3), "url": p["kalshi_url"]},
                ]})
        if pn and ky:
            fee = taker_fee(ky[0], 1)
            combos.append({
                "name": "Kalshi YES + Poly NO",
                "cost": pn.price + ky[0] + fee + SLIPPAGE,
                "fee": fee, "depth": int(pn.size),
                "legs": [
                    {"platform": "Kalshi", "side": "YES",
                     "price": round(ky[0], 3), "url": p["kalshi_url"]},
                    {"platform": "Polymarket", "side": "NO",
                     "price": round(pn.price, 3), "url": p["poly_url"]},
                ]})
        best = min(combos, key=lambda c: c["cost"]) if combos else None

        # Implied YES probability per venue (mid of yes_ask and 1-no_ask),
        # blended into a market-consensus forecast. Same convention as ev.py.
        poly_imp = ((py.price + (1 - pn.price)) / 2 if (py and pn)
                    else (py.price if py else (1 - pn.price if pn else None)))
        kalshi_imp = ((ky[0] + (1 - kn[0])) / 2 if (ky and kn)
                      else (ky[0] if ky else (1 - kn[0] if kn else None)))
        imps = [v for v in (poly_imp, kalshi_imp) if v is not None]
        consensus = sum(imps) / len(imps) if imps else None

        # Best single-sided +EV bet: buy where the OTHER venue's implied
        # probability says the price is too low. Directional, not risk-free.
        best_ev = None
        buys = []
        if kalshi_imp is not None:
            if py:
                buys.append(("Polymarket", "YES", py.price, kalshi_imp, 0.0))
            if pn:
                buys.append(("Polymarket", "NO", pn.price, 1 - kalshi_imp, 0.0))
        if poly_imp is not None:
            if ky:
                buys.append(("Kalshi", "YES", ky[0], poly_imp,
                             taker_fee(ky[0], 1)))
            if kn:
                buys.append(("Kalshi", "NO", kn[0], 1 - poly_imp,
                             taker_fee(kn[0], 1)))
        for platform, side, price, fair, fee in buys:
            if not 0.03 <= price <= 0.97:      # dust/extremes are never real
                continue
            ev = fair - price - fee
            if ev >= EV_MIN and fair >= EV_MIN_PROB and \
                    (best_ev is None or ev > best_ev["ev"]):
                best_ev = {"platform": platform, "side": side,
                           "price": round(price, 3), "fair": round(fair, 3),
                           "fee": round(fee, 3), "ev": round(ev, 4)}

        yes_gap = (py.price - ky[0]) if (py and ky) else None
        closes = min((c for c in (p.get("poly_end"), p.get("kalshi_close"))
                      if c), default=None)
        return {
            "closes": closes,
            "poly_prob": round(poly_imp, 3) if poly_imp is not None else None,
            "kalshi_prob": round(kalshi_imp, 3) if kalshi_imp is not None else None,
            "consensus": round(consensus, 3) if consensus is not None else None,
            "ev_bet": best_ev,
            "pair": p["name"], "verified": p["verified"],
            "similarity": p["similarity"],
            "kalshi_title": p.get("kalshi_title"),
            # Why the pair may not be one event, in words; None when the
            # titles give no contradicting deadline. Similarity can't see it.
            "mismatch": deadline_conflict(p["name"], p.get("kalshi_title") or ""),
            "poly_end": p.get("poly_end"),
            "kalshi_close": p.get("kalshi_close"),
            "poly_yes": round(py.price, 3) if py else None,
            "poly_no": round(pn.price, 3) if pn else None,
            "kalshi_yes": round(ky[0], 3) if ky else None,
            "kalshi_no": round(kn[0], 3) if kn else None,
            "yes_gap": round(yes_gap, 3) if yes_gap is not None else None,
            "combo": best["name"] if best else None,
            "cost": round(best["cost"], 3) if best else None,
            "edge": round(1 - best["cost"], 4) if best else None,
            "fee": round(best["fee"], 3) if best else None,
            "depth": best["depth"] if best else None,  # Poly-side top-of-book
            "legs": best["legs"] if best else [],
            "since": None,
            "poly_url": p["poly_url"], "kalshi_url": p["kalshi_url"],
        }

    def _discord_alert(self, r: dict) -> None:
        """One ping per new opportunity episode. Set DISCORD_WEBHOOK_URL.
        Silent for pairs whose questions name different deadlines: a ping
        is a claim the edge is real, and for those it isn't."""
        if not DISCORD_WEBHOOK or self.suspicion(r, self._episode_counts()):
            return
        legs = "\n".join(
            f"**{i + 1}.** Buy **{l['side']}** on {l['platform']} @ "
            f"${l['price']:.3f} — [open]({l['url']})"
            for i, l in enumerate(r.get("legs") or []))
        cap = (r["depth"] or 0) * r["edge"]
        payload = {"embeds": [{
            "title": f"Arb +{r['edge'] * 100:.2f}% — {r['pair'][:230]}",
            "description": f"{legs}\nCost **${r['cost']:.3f}** per $1 payout "
                           f"· depth {r['depth']} "
                           f"· up to **${cap:.2f}** extractable at top of book",
            "color": 0x2F7FE8,
        }]}
        try:
            requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
            log.info("Discord alert sent: %s", r["pair"])
        except Exception:
            log.warning("Discord alert failed", exc_info=True)

    def _track_episodes(self, rows: list[dict], ts: str) -> None:
        """Group detections into episodes: one history entry per stretch an
        edge stays live, carrying peak edge and duration."""
        now = time.time()
        active = set()
        for r in rows:
            if r["edge"] is None or r["edge"] < MIN_EDGE:
                continue
            key = f'{r["pair"]}|{r["combo"]}'
            active.add(key)
            ep = self._episodes.get(key)
            if ep and now - ep["_seen"] < EPISODE_GAP:
                ep.update(last=ts, _seen=now, live=True)
                if r["edge"] > ep["peak_edge"]:
                    ep.update(peak_edge=r["edge"], peak_cost=r["cost"])
                self._dirty_eps.add(key)
            else:
                ep = {"pair": r["pair"], "combo": r["combo"],
                      "first": ts, "last": ts, "_seen": now,
                      "peak_edge": r["edge"], "peak_cost": r["cost"],
                      "live": True}
                self._episodes[key] = ep
                self.history.appendleft(ep)
                self._dirty_eps.add(key)
                self._discord_alert(r)
            r["since"] = ep["first"]
        for key, ep in self._episodes.items():
            if key not in active and ep["live"]:
                ep["live"] = False
                self._dirty_eps.add(key)

    def scan(self) -> None:
        """One cycle = 2-3 HTTP requests total (both APIs support batching),
        so fast polling stays well inside public rate limits."""
        with self._lock:
            pairs = list(self.pairs)
        if not pairs:
            return
        tokens = [t for p in pairs
                  for t in (p["poly_yes_token"], p["poly_no_token"])]
        asks = self.poly.asks_batch(tokens)
        quotes = self.kalshi.quotes([p["kalshi_ticker"] for p in pairs])
        rows = [self._row(p, asks, quotes) for p in pairs]
        rows.sort(key=lambda r: r["edge"] if r["edge"] is not None else -9,
                  reverse=True)

        ts = _now()
        self._track_episodes(rows, ts)
        edges = [r["edge"] for r in rows if r["edge"] is not None]
        best = round(max(edges) * 100, 2) if edges else None
        with self._lock:
            self.rows = rows
            self.scans += 1
            self.last_scan = ts
            self.status = "ok"
        self._persist(ts, rows, best)

    def _persist(self, ts: str, rows: list[dict], best: float | None) -> None:
        """Once per minute: append a chart point, sample every pair to the
        data book, and flush changed episodes. Failures never stop scanning."""
        if time.time() - self._last_persist < 60:
            return
        self._last_persist = time.time()
        with self._lock:
            self.edge_series.append({"t": _label(ts), "edge": best})
        if not self.store:
            return
        try:
            self.store.save_edge(ts, best)
            self.store.save_samples(ts, rows)
            self.samples += len(rows)
            for key in list(self._dirty_eps):
                ep = self._episodes.get(key)
                if ep:
                    self.store.save_episode(ep)
            self._dirty_eps.clear()
            self.debug["db_samples"] = self.samples
        except Exception as e:
            log.warning("Persist failed: %s", e)
            self.debug["last_error"] = f"persist: {e!r}"[:300]

    # ---------- lifecycle ----------

    def loop(self) -> None:
        while True:
            retry = 60 if not self.pairs else DISCOVERY_MINUTES * 60
            try:
                if time.time() - self.last_discovery > retry:
                    self.discover()
            except Exception as e:
                log.exception("Discovery failed (retrying next cycle)")
                self.status = "discovery error (retrying)"
                self.debug["last_error"] = repr(e)[:300]
            t0 = time.time()
            try:
                self.scan()
            except Exception as e:
                log.exception("Scan failed")
                self.status = "scan error (retrying)"
                self.debug["last_error"] = repr(e)[:300]
            time.sleep(max(2.0, POLL_SECONDS - (time.time() - t0)))

    def start(self) -> None:
        """Idempotent per-process. PID-keyed so a gunicorn worker forked
        from a preloaded master starts its own thread instead of trusting
        the master's (threads don't survive fork)."""
        with self._lock:
            if self._started_pid == os.getpid():
                return
            self._started_pid = os.getpid()
        threading.Thread(target=self.loop, daemon=True,
                         name="tracker-loop").start()

    def _episode_counts(self) -> dict[str, tuple[int, bool]]:
        counts: dict[str, tuple[int, bool]] = {}
        for ep in list(self.history):
            n, live = counts.get(ep["pair"], (0, False))
            counts[ep["pair"]] = (n + 1, live or bool(ep.get("live")))
        return counts

    @staticmethod
    def suspicion(r: dict, counts: dict) -> list[str] | None:
        """Why an apparent arb is probably a mismatch, not money, in words.
        The one classification every page, the nav pill, browser
        notifications and Discord share; None means credible."""
        why = []
        if r.get("mismatch"):
            why.append(r["mismatch"])
        n, live = counts.get(r["pair"], (0, False))
        prior = n - (1 if live else 0)
        if prior >= REPEAT_FLAG:
            why.append(f"This pair has flashed an edge {prior} times in the "
                       "logged history. Repeat flickers are the signature of "
                       "two markets that don't resolve identically.")
        t0 = _iso_secs(r.get("since"))
        if t0 and (r.get("edge") or 0) > LINGER_EDGE \
                and time.time() - t0 > LINGER_SECS:
            why.append(f"This edge has sat unclaimed for "
                       f"{_dur(time.time() - t0)}. Real mispricings get taken "
                       "in seconds; one that lingers usually means the markets "
                       "don't resolve identically, or the return is too small "
                       "for how long the money is tied up.")
        if r.get("edge") is not None and r["edge"] >= SUSPECT_EDGE:
            tail = (", which points the same way." if why else
                    ". It almost always means the two markets don't resolve "
                    "identically.")
            why.append(f"An edge of +{r['edge'] * 100:.2f}% is far beyond "
                       f"what real arbs reach after fees{tail}")
        return why or None

    def credible_series(self, days: int = 365, max_points: int = 1000) -> dict:
        """Best edge per 10 minutes among pairs that look like real matches:
        liquid, not a repeat flicker, no contradicting deadlines, under the
        suspect-edge line. The raw best edge is mostly mismatch noise."""
        counts = self._episode_counts()
        excluded = {p for p, (n, _) in counts.items() if n >= REPEAT_FLAG}
        for ep in list(self.history):   # edges that lingered: not credible
            a, b = _iso_secs(ep.get("first")), _iso_secs(ep.get("last"))
            if a and b and b - a > LINGER_SECS \
                    and (ep.get("peak_edge") or 0) > LINGER_EDGE:
                excluded.add(ep["pair"])
        with self._lock:
            excluded |= {r["pair"] for r in self.rows if r.get("mismatch")}
        since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
                 ).isoformat(timespec="seconds")
        pts = (self.store.credible_series(since, SUSPECT_EDGE, sorted(excluded))
               if self.store else [])
        pts = pts[-max_points:]   # most recent running time, ~7 days at full uptime
        return {"points": [{"t": b, "edge": e} for b, e in pts],
                "excluded": len(excluded), "days": days, "bucket_min": 10,
                "min_edge": MIN_EDGE, "suspect_edge": SUSPECT_EDGE}

    def state(self) -> dict:
        counts = self._episode_counts()
        with self._lock:
            today = _now()[:10]
            history = [{k: v for k, v in ep.items() if not k.startswith("_")}
                       for ep in self.history]
            return {
                "status": self.status, "last_scan": self.last_scan,
                "scans": self.scans, "discovery_at": self.discovery_at,
                "pairs_tracked": len(self.pairs), "rows": self.rows,
                "opportunities": [dict(r, suspect=self.suspicion(r, counts))
                                  for r in self.rows
                                  if r["edge"] is not None
                                  and r["edge"] >= MIN_EDGE],
                "history": history,
                "arbs_today": sum(1 for ep in history
                                  if (ep.get("first") or "").startswith(today)),
                "samples": self.samples,
                "config": {"poll_seconds": POLL_SECONDS, "top_n": TOP_N,
                           "similarity": SIMILARITY,
                           "min_edge_pct": MIN_EDGE * 100,
                           "suspect_edge": SUSPECT_EDGE,
                           "repeat_flag": REPEAT_FLAG,
                           "slippage": SLIPPAGE,
                           "ev_min": EV_MIN, "ev_min_prob": EV_MIN_PROB,
                           "discord": bool(DISCORD_WEBHOOK)},
            }


TRACKER = Tracker()
app = Flask(__name__)


@app.route("/")
def home():
    return HOME


@app.route("/dashboard")
def dashboard():
    return DASHBOARD


_prewarmed = False


@app.route("/models")
def models_page():
    global _prewarmed
    if not _prewarmed:      # warm club-history cache on first visit
        _prewarmed = True
        pmodels.prewarm()
    return MODELS


_MODEL_SOURCES = {"soccer": ("ClubElo", pmodels.soccer_teams),
                  "mlb": ("MLB StatsAPI", pmodels.mlb_teams),
                  "nba": ("ESPN", pmodels.nba_teams)}
_SEASON_GAMES = {"mlb": 162, "nba": 82}


def _season_note(sport: str, teams: list[dict]) -> str | None:
    """Say which season the records are from, from the records themselves,
    instead of a hard-coded caveat that is wrong half the year."""
    full = _SEASON_GAMES.get(sport)
    if not full or not teams:
        return None
    played = 0
    for t in teams:
        try:
            w, l = (int(x) for x in str(t.get("meta", "")).split("-")[:2])
        except ValueError:
            continue
        played = max(played, w + l)
    if played == 0:
        return "season not started: no games played yet"
    if played >= full:
        return "off-season: last season's final records"
    return f"current season, up to {played} games played"


@app.route("/api/models")
def models_api():
    """?sport=soccer|mlb|nba fetches one source, so one slow source can't
    hold the other cards hostage. No sport = all three (old behaviour)."""
    want = request.args.get("sport")
    keys = [want] if want in _MODEL_SOURCES else list(_MODEL_SOURCES)
    out = {}
    for key in keys:
        name, fn = _MODEL_SOURCES[key]
        try:
            teams = fn()
            out[key] = {"teams": teams, "error": None,
                        "season": _season_note(key, teams)}
        except Exception as e:
            log.warning("model source %s failed: %s", key, e)
            # Visitors get the source's name, never a stack trace.
            out[key] = {"teams": [], "error": f"{name} didn't respond.",
                        "season": None}
    return jsonify(out)


_series_cache: dict = {"at": 0.0, "data": None}


@app.route("/api/series")
def series_api():
    """Chart feed, recomputed at most once a minute (samples land per minute)."""
    now = time.time()
    if _series_cache["data"] is None or now - _series_cache["at"] > 60:
        _series_cache.update(at=now, data=TRACKER.credible_series())
    return jsonify(_series_cache["data"])


@app.route("/api/predict")
def predict_api():
    sport = request.args.get("sport", "")
    home = request.args.get("home", "")
    away = request.args.get("away", "")
    try:
        if sport == "soccer":
            return jsonify(pmodels.predict_soccer(home, away))
        if sport in ("mlb", "nba"):
            return jsonify(pmodels.predict_log5(sport, home, away))
    except KeyError as e:
        return jsonify({"error": f"Unknown team: {e}."}), 400
    except Exception as e:
        log.warning("prediction %s failed: %s", sport, e)
        return jsonify({"error": "The ratings source didn't respond. "
                                 "Try again in a minute."}), 502
    return jsonify({"error": "unknown sport"}), 400


@app.route("/api/state")
def state():
    return jsonify(TRACKER.state())


@app.route("/export.csv")
def export_csv():
    """The data book: per-pair per-minute samples, last 30 days."""
    if not TRACKER.store:
        return Response("no store configured\n", status=503)
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)
             ).isoformat(timespec="seconds")

    def gen():
        yield "ts,pair,poly_yes,poly_no,kalshi_yes,kalshi_no,cost,edge\n"
        for row in TRACKER.store.sample_rows(since):
            pair = str(row[1]).replace('"', "'")
            rest = ",".join("" if v is None else str(v) for v in row[2:])
            yield f'{row[0]},"{pair}",{rest}\n'
    return Response(gen(), mimetype="text/csv",
                    headers={"Content-Disposition":
                             "attachment; filename=arbbot-data.csv"})


@app.route("/healthz")
def healthz():
    store = TRACKER.store
    return {"ok": True, "status": TRACKER.status, "scans": TRACKER.scans,
            "samples": TRACKER.samples,
            # Durable=false means history dies on the next deploy. Surfaced
            # here so a missing DATABASE_URL is visible, not silent.
            "store": store.status() if store else
                     {"backend": "none", "durable": False},
            "pairs": len(TRACKER.pairs), "last_scan": TRACKER.last_scan,
            "commit": os.environ.get("RENDER_GIT_COMMIT", "")[:7],
            "debug": TRACKER.debug}


TRACKER.start()


@app.before_request
def _ensure_tracker():
    TRACKER.start()   # no-op unless this process hasn't started one yet


_GZIP_TYPES = {"application/json", "text/html", "text/csv"}


@app.after_request
def _gzip(resp):
    """Compress HTML/JSON. /api/state is ~85 KB of repetitive JSON polled
    every 5 s; gzip makes it ~5 KB, which is the difference between a
    snappy page and 'connection lost' over a slow link or tunnel."""
    if (resp.status_code != 200 or resp.is_streamed or resp.direct_passthrough
            or resp.mimetype not in _GZIP_TYPES
            or "Content-Encoding" in resp.headers
            or "gzip" not in request.headers.get("Accept-Encoding", "")):
        return resp
    data = resp.get_data()
    if len(data) < 1024:
        return resp
    resp.set_data(gzip.compress(data, 5))
    resp.headers["Content-Encoding"] = "gzip"
    resp.vary.add("Accept-Encoding")
    return resp


def run(port: int | None = None):
    app.run(host="0.0.0.0", port=port or int(os.environ.get("PORT", 8080)))


if __name__ == "__main__":
    run()
