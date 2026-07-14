"""Predictive models: published methods fed by freely available live data.

Soccer — ClubElo ratings (api.clubelo.com, free CSV API) + the standard
    Elo win expectancy with +65 home advantage; draw share via the
    empirical bell curve used by World Football Elo (~28.6% for even
    teams, shrinking with rating gap).
MLB — official MLB StatsAPI standings; Bill James log5 head-to-head,
    home edge from the long-run 54% home win rate.
NBA — ESPN public standings; log5 with the long-run ~57.5% home edge.

These are real, documented baselines with live inputs — but baselines:
no injuries, lineups, rest days, or schedule context. Not betting advice.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import logging
import math
import threading
import time

import requests

log = logging.getLogger(__name__)
UA = {"User-Agent": "arbbot/1.0 (+https://github.com/iwjung55/arb-bot)"}

SOCCER_HOME_ELO = 65        # clubelo.com's published home-advantage points
MLB_HOME_ODDS = 0.54 / 0.46     # long-run MLB home win rate as odds factor
NBA_HOME_ODDS = 0.575 / 0.425   # long-run NBA home win rate as odds factor


class _Cache:
    def __init__(self, ttl_s: float):
        self.ttl, self.t, self.v = ttl_s, 0.0, None
        self.lock = threading.Lock()

    def get(self, fetch):
        with self.lock:
            if self.v is None or time.time() - self.t > self.ttl:
                self.v = fetch()
                self.t = time.time()
            return self.v


_soccer = _Cache(12 * 3600)
_mlb = _Cache(6 * 3600)
_nba = _Cache(6 * 3600)


def _fetch_clubelo() -> list[dict]:
    d = dt.date.today().isoformat()
    r = requests.get(f"http://api.clubelo.com/{d}", timeout=25, headers=UA)
    r.raise_for_status()
    rows = list(csv.DictReader(io.StringIO(r.text)))
    teams = [{"name": x["Club"], "meta": x["Country"],
              "rating": round(float(x["Elo"]), 1)}
             for x in rows if x.get("Club") and x.get("Elo")]
    teams.sort(key=lambda t: -t["rating"])
    return teams[:120]


def _fetch_mlb() -> list[dict]:
    r = requests.get("https://statsapi.mlb.com/api/v1/standings",
                     params={"leagueId": "103,104"}, timeout=25, headers=UA)
    r.raise_for_status()
    out = []
    for rec in r.json().get("records", []):
        for tr in rec.get("teamRecords", []):
            out.append({"name": tr["team"]["name"],
                        "meta": f'{tr.get("wins", 0)}-{tr.get("losses", 0)}',
                        "rating": float(tr.get("winningPercentage", 0.5))})
    out.sort(key=lambda t: -t["rating"])
    return out


def _fetch_nba() -> list[dict]:
    r = requests.get(
        "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings",
        timeout=25, headers=UA)
    r.raise_for_status()
    out = []
    for conf in r.json().get("children", []):
        for e in conf.get("standings", {}).get("entries", []):
            stats = {s.get("name"): s.get("value") for s in e.get("stats", [])}
            wins = stats.get("wins")
            losses = stats.get("losses")
            pct = stats.get("winPercent")
            if pct is None and wins is not None and losses is not None \
                    and wins + losses > 0:
                pct = wins / (wins + losses)
            if pct is None:
                continue
            out.append({"name": e["team"]["displayName"],
                        "meta": f"{int(wins or 0)}-{int(losses or 0)}",
                        "rating": round(float(pct), 3)})
    out.sort(key=lambda t: -t["rating"])
    return out


def soccer_teams() -> list[dict]:
    return _soccer.get(_fetch_clubelo)


def mlb_teams() -> list[dict]:
    return _mlb.get(_fetch_mlb)


def nba_teams() -> list[dict]:
    return _nba.get(_fetch_nba)


def _by_name(teams: list[dict], name: str) -> dict:
    for t in teams:
        if t["name"] == name:
            return t
    raise KeyError(name)


def predict_soccer(home: str, away: str) -> dict:
    teams = soccer_teams()
    h, a = _by_name(teams, home), _by_name(teams, away)
    dr = h["rating"] + SOCCER_HOME_ELO - a["rating"]
    we = 1 / (1 + 10 ** (-dr / 400))
    p_draw = 0.286 * math.exp(-(dr / 600.0) ** 2)
    return {
        "labels": [home, "Draw", away],
        "probs": [round(we * (1 - p_draw), 4), round(p_draw, 4),
                  round((1 - we) * (1 - p_draw), 4)],
        "inputs": f"Elo {h['rating']:.0f} vs {a['rating']:.0f} "
                  f"(+{SOCCER_HOME_ELO} home)",
        "method": "Elo win expectancy on clubelo.com ratings; draw share "
                  "from World Football Elo's empirical curve",
    }


def _log5(pa: float, pb: float) -> float:
    num = pa * (1 - pb)
    den = num + pb * (1 - pa)
    return num / den if den > 0 else 0.5


def predict_log5(sport: str, home: str, away: str) -> dict:
    teams = mlb_teams() if sport == "mlb" else nba_teams()
    h, a = _by_name(teams, home), _by_name(teams, away)
    # clamp: early-season 1.000/0.000 records break log5
    ph = min(0.95, max(0.05, h["rating"]))
    pa = min(0.95, max(0.05, a["rating"]))
    p = _log5(ph, pa)
    factor = MLB_HOME_ODDS if sport == "mlb" else NBA_HOME_ODDS
    odds = p / (1 - p) * factor
    p_home = odds / (1 + odds)
    hist = "54%" if sport == "mlb" else "57.5%"
    return {
        "labels": [home, away],
        "probs": [round(p_home, 4), round(1 - p_home, 4)],
        "inputs": f"win% {h['rating']:.3f} ({h['meta']}) vs "
                  f"{a['rating']:.3f} ({a['meta']})",
        "method": f"Bill James log5 on current standings, home edge from "
                  f"the long-run {hist} home win rate",
    }
