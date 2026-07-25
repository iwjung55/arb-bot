"""Predictive models: multi-metric ensembles on freely available live data.

Every model blends several documented signals in log-odds space with
fixed, disclosed weights — and the API returns the per-metric breakdown
so the UI can show exactly why the number is what it is.

Soccer (ClubElo, free CSV API — 4 whole-league snapshots):
    Elo win expectancy (+65 home)          x .50
    60-day Elo momentum                    x .15
    1-year Elo trajectory                  x .15
    Proximity to 1-year peak (form ceiling) x .10
    Division level                         x .10
    draw share via World Football Elo's empirical curve

MLB (official MLB StatsAPI):
    Pythagorean expectation, runs^1.83     x .35   (Bill James)
    Season win% (log5)                     x .30
    Venue splits: home rec vs road rec     x .15
    Last-10 form                           x .15
    Streak                                 x .05
    long-run 54% home edge on non-venue metrics

NBA (ESPN public standings):
    Pythagorean, points^13.91              x .35   (Morey exponent)
    Season win%                            x .30
    Venue splits                           x .15
    Last-10 form                           x .15
    Streak                                 x .05
    long-run ~57.5% home edge on non-venue metrics

Real methods, live inputs — still baselines: no injuries, lineups,
pitchers, or rest context. Not betting advice.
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

SOCCER_HOME_ELO = 65
MLB_HOME_ODDS = 0.54 / 0.46
NBA_HOME_ODDS = 0.575 / 0.425
PYTH_MLB = 1.83     # Bill James run exponent
PYTH_NBA = 13.91    # Morey points exponent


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


# ---------- shared math ----------

def _clamp(p: float, lo: float = 0.05, hi: float = 0.95) -> float:
    return min(hi, max(lo, p))


def _log5(pa: float, pb: float) -> float:
    pa, pb = _clamp(pa), _clamp(pb)
    num = pa * (1 - pb)
    return num / (num + pb * (1 - pa))


def _with_home(p: float, odds_factor: float) -> float:
    p = _clamp(p, 0.02, 0.98)
    o = p / (1 - p) * odds_factor
    return o / (1 + o)


def _blend_logodds(metrics: list[dict]) -> float:
    """Weighted average in log-odds space of each metric's home-win prob."""
    total_w = sum(m["w"] for m in metrics)
    L = sum(m["w"] * math.log(_clamp(m["p"], 0.02, 0.98)
                              / (1 - _clamp(m["p"], 0.02, 0.98)))
            for m in metrics) / total_w
    return 1 / (1 + math.exp(-L))


def _rec_pct(rec: str) -> float | None:
    """'35-15' -> 0.70"""
    try:
        w, l = rec.split("-")
        w, l = int(w), int(l)
        return w / (w + l) if w + l > 0 else None
    except (ValueError, AttributeError):
        return None


def _streak_pseudo(code: str) -> float:
    """'W3' -> 0.575, 'L2' -> 0.45 — a deliberately weak signal."""
    if not code or len(code) < 2:
        return 0.5
    try:
        n = min(6, int(code[1:]))
    except ValueError:
        return 0.5
    return 0.5 + (0.025 * n if code[0] == "W" else -0.025 * n)


def _pyth(scored: float, allowed: float, exp: float) -> float:
    if scored <= 0 or allowed <= 0:
        return 0.5
    s, a = scored ** exp, allowed ** exp
    return s / (s + a)


# ---------- data fetchers ----------

def _fetch_clubelo() -> list[dict]:
    """Whole-league Elo snapshots at 0/60/180/365 days back.

    Four requests total cover every club and every time-based signal —
    versus one heavy request per club, which ClubElo throttles.
    """
    def day(d):
        r = requests.get(f"http://api.clubelo.com/{d.isoformat()}",
                         timeout=25, headers=UA)
        r.raise_for_status()
        return {x["Club"]: x for x in csv.DictReader(io.StringIO(r.text))
                if x.get("Club") and x.get("Elo")}

    today = dt.date.today()
    now = day(today)
    past = {}
    for days in (60, 180, 365):
        try:
            past[days] = {k: float(v["Elo"])
                          for k, v in day(today - dt.timedelta(days=days)).items()}
        except Exception as e:
            log.debug("clubelo snapshot -%dd failed: %s", days, e)
            past[days] = {}

    teams = []
    for name, row in now.items():
        elo = float(row["Elo"])
        hist = [p[name] for p in past.values() if name in p]
        try:
            level = int(row.get("Level") or 1)
        except ValueError:
            level = 1
        teams.append({
            "name": name, "meta": row.get("Country", ""),
            "rating": round(elo, 1),
            "mom": round(elo - past[60][name], 1) if name in past[60] else 0.0,
            "yr_delta": (round(elo - past[365][name], 1)
                         if name in past[365] else 0.0),
            "peak_gap": round(elo - max(hist + [elo]), 1) if hist else 0.0,
            "level": level,
        })
    teams.sort(key=lambda t: -t["rating"])
    return teams[:120]


def _fetch_mlb() -> list[dict]:
    r = requests.get("https://statsapi.mlb.com/api/v1/standings",
                     params={"leagueId": "103,104"}, timeout=25, headers=UA)
    r.raise_for_status()
    out = []
    for rec in r.json().get("records", []):
        for tr in rec.get("teamRecords", []):
            splits = {s.get("type"): f'{s.get("wins")}-{s.get("losses")}'
                      for s in tr.get("records", {}).get("splitRecords", [])}
            out.append({
                "name": tr["team"]["name"],
                "meta": f'{tr.get("wins", 0)}-{tr.get("losses", 0)}',
                "rating": float(tr.get("winningPercentage", 0.5)),
                "rs": tr.get("runsScored", 0),
                "ra": tr.get("runsAllowed", 0),
                "home": splits.get("home", ""),
                "away": splits.get("away", ""),
                "last10": splits.get("lastTen", ""),
                "streak": tr.get("streak", {}).get("streakCode", ""),
            })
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
            stats = {s.get("name"): s for s in e.get("stats", [])}

            def val(name, default=None):
                s = stats.get(name)
                return s.get("value", default) if s else default

            def disp(name):
                s = stats.get(name)
                return s.get("displayValue", "") if s else ""

            wins, losses = val("wins"), val("losses")
            pct = val("winPercent")
            if pct is None and wins is not None and losses is not None \
                    and wins + losses > 0:
                pct = wins / (wins + losses)
            if pct is None:
                continue
            streak_n = val("streak", 0) or 0
            streak = disp("streak") or \
                f'{"W" if streak_n >= 0 else "L"}{abs(int(streak_n))}'
            out.append({
                "name": e["team"]["displayName"],
                "meta": f"{int(wins or 0)}-{int(losses or 0)}",
                "rating": round(float(pct), 3),
                "ppg": val("avgPointsFor", 0) or 0,
                "papg": val("avgPointsAgainst", 0) or 0,
                "home": disp("Home"),
                "away": disp("Road"),
                "last10": disp("Last Ten Games"),
                "streak": streak,
            })
    out.sort(key=lambda t: -t["rating"])
    return out


def prewarm() -> None:
    """Warm all three data caches in the background so the first prediction
    on the Models page is instant."""
    def run():
        for fn in (soccer_teams, mlb_teams, nba_teams):
            try:
                fn()
            except Exception:
                log.debug("prewarm %s failed", fn.__name__, exc_info=True)
    threading.Thread(target=run, daemon=True, name="model-prewarm").start()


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


# ---------- predictors ----------

def predict_soccer(home: str, away: str) -> dict:
    teams = soccer_teams()
    h, a = _by_name(teams, home), _by_name(teams, away)

    def we(dr):
        return 1 / (1 + 10 ** (-dr / 400))

    dr = h["rating"] + SOCCER_HOME_ELO - a["rating"]
    metrics = [
        {"name": "Elo rating", "w": 0.50,
         "home": f'{h["rating"]:.0f}', "away": f'{a["rating"]:.0f}',
         "p": we(dr)},
        {"name": "60-day momentum", "w": 0.15,
         "home": f'{h["mom"]:+.0f}', "away": f'{a["mom"]:+.0f}',
         "p": we(dr + 2 * (h["mom"] - a["mom"]))},
        {"name": "1-year trajectory", "w": 0.15,
         "home": f'{h["yr_delta"]:+.0f}', "away": f'{a["yr_delta"]:+.0f}',
         "p": we(dr + 0.5 * (h["yr_delta"] - a["yr_delta"]))},
        {"name": "Form vs 1-yr peak", "w": 0.10,
         "home": f'{h["peak_gap"]:+.0f}', "away": f'{a["peak_gap"]:+.0f}',
         "p": we(dr + (h["peak_gap"] - a["peak_gap"]))},
        {"name": "Division level", "w": 0.10,
         "home": f'tier {h["level"]}', "away": f'tier {a["level"]}',
         "p": we(dr + 60 * (a["level"] - h["level"]))},
    ]
    blend = _blend_logodds(metrics)
    # effective rating gap back from the blended expectancy -> draw curve
    dr_eff = -400 * math.log10(1 / _clamp(blend, 0.02, 0.98) - 1)
    p_draw = 0.286 * math.exp(-(dr_eff / 600.0) ** 2)
    return {
        "labels": [home, "Draw", away],
        "probs": [round(blend * (1 - p_draw), 4), round(p_draw, 4),
                  round((1 - blend) * (1 - p_draw), 4)],
        "metrics": [{**m, "p": round(m["p"], 3)} for m in metrics],
        "method": f"{len(metrics)}-metric ensemble on clubelo.com ratings "
                  f"(today / 60d / 180d / 1yr snapshots) · +{SOCCER_HOME_ELO} "
                  f"home · log-odds blend · empirical draw curve",
    }


def _predict_ensemble(sport: str, home: str, away: str) -> dict:
    if sport == "mlb":
        teams, pyth_exp, odds = mlb_teams(), PYTH_MLB, MLB_HOME_ODDS
        h, a = _by_name(teams, home), _by_name(teams, away)
        pyth_h = _pyth(h["rs"], h["ra"], pyth_exp)
        pyth_a = _pyth(a["rs"], a["ra"], pyth_exp)
        pyth_disp = (f'{h["rs"]}↑ {h["ra"]}↓', f'{a["rs"]}↑ {a["ra"]}↓')
        hist = "54%"
    else:
        teams, pyth_exp, odds = nba_teams(), PYTH_NBA, NBA_HOME_ODDS
        h, a = _by_name(teams, home), _by_name(teams, away)
        pyth_h = _pyth(h["ppg"], h["papg"], pyth_exp)
        pyth_a = _pyth(a["ppg"], a["papg"], pyth_exp)
        pyth_disp = (f'{h["ppg"]:.1f}↑ {h["papg"]:.1f}↓',
                     f'{a["ppg"]:.1f}↑ {a["papg"]:.1f}↓')
        hist = "57.5%"

    venue_h = _rec_pct(h["home"])
    venue_a = _rec_pct(a["away"])
    l10_h, l10_a = _rec_pct(h["last10"]), _rec_pct(a["last10"])

    metrics = [
        {"name": f"Pythagorean ^{pyth_exp}", "w": 0.35,
         "home": pyth_disp[0], "away": pyth_disp[1],
         "p": _with_home(_log5(pyth_h, pyth_a), odds)},
        {"name": "Season win%", "w": 0.30,
         "home": h["meta"], "away": a["meta"],
         "p": _with_home(_log5(h["rating"], a["rating"]), odds)},
    ]
    if venue_h is not None and venue_a is not None:
        metrics.append({"name": "Venue splits (home/road)", "w": 0.15,
                        "home": h["home"], "away": a["away"],
                        "p": _log5(venue_h, venue_a)})
    if l10_h is not None and l10_a is not None:
        metrics.append({"name": "Last-10 form", "w": 0.15,
                        "home": h["last10"], "away": a["last10"],
                        "p": _with_home(_log5(l10_h, l10_a), odds)})
    metrics.append({"name": "Streak", "w": 0.05,
                    "home": h["streak"] or "–", "away": a["streak"] or "–",
                    "p": _with_home(_log5(_streak_pseudo(h["streak"]),
                                          _streak_pseudo(a["streak"])), odds)})

    blend = _blend_logodds(metrics)
    return {
        "labels": [home, away],
        "probs": [round(blend, 4), round(1 - blend, 4)],
        "metrics": [{**m, "p": round(m["p"], 3)} for m in metrics],
        "method": f"{len(metrics)}-metric ensemble blended in log-odds · "
                  f"long-run {hist} home edge on non-venue metrics",
    }


def predict_log5(sport: str, home: str, away: str) -> dict:
    return _predict_ensemble(sport, home, away)
