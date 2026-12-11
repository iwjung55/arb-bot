"""Fuzzy matcher: surfaces CANDIDATE market pairs for manual review.

Candidates are written to candidates.yaml and are NEVER traded.
Verify resolution criteria/source/expiry on both platforms, then copy
the entry into config.yaml under `pairs`.
"""
from __future__ import annotations

import calendar
import datetime as dt
import logging
import re

import yaml
from rapidfuzz import fuzz, process

log = logging.getLogger(__name__)


def _norm(s: str) -> str:
    return " ".join((s or "").lower().replace("?", "").split())


STOP_TOKENS = {"will", "the", "a", "an", "in", "of", "be", "to", "win",
               "wins", "winner", "next", "by", "before", "on", "at", "for"}


def _content_tokens(s: str) -> set[str]:
    return {w for w in _norm(s).split()
            if w not in STOP_TOKENS and len(w) > 1 and not w.isdigit()}


def title_conflict(a: str, b: str) -> bool:
    """True when both titles contain distinct content words with no fuzzy
    counterpart on the other side — e.g. two different people's names.
    Guards against high token_sort scores on 'Will X be PM of Israel' vs
    'Will Y be PM of Israel' (shared scaffolding, different subject)."""
    ta, tb = _content_tokens(a), _content_tokens(b)
    ra, rb = ta - tb, tb - ta
    if not ra or not rb:
        return False

    def same_word(x, y):
        # spelling variants (eizenkot/eisenkot) OR shared stem >= 5 chars
        # (nomination/nominee) — but not different names (benjamin/bennett)
        if fuzz.ratio(x, y) >= 80:
            return True
        n = 0
        for cx, cy in zip(x, y):
            if cx != cy:
                break
            n += 1
        return n >= 5

    def matched(x, pool):
        return any(same_word(x, y) for y in pool)

    return not (all(matched(x, rb) for x in ra)
                and all(matched(y, ra) for y in rb))


_MONTHS = ["january", "february", "march", "april", "may", "june", "july",
           "august", "september", "october", "november", "december"]
_MON_NUM = {**{m: i for i, m in enumerate(_MONTHS, 1)},
            **{m[:3]: i for i, m in enumerate(_MONTHS, 1)}, "sept": 9}
# Full month names before abbreviations, "sept" before "sep": regex
# alternation takes the first branch that fits.
_MON_RE = "|".join(_MONTHS + ["sept"] + [m[:3] for m in _MONTHS])
_DEADLINE_RE = re.compile(
    r"\b(?P<kw>by the end of|by end of|end of|before|by|until|through|in|on)\s+"
    r"(?:(?P<mon>" + _MON_RE + r")\.?\s+"
    r"(?:(?P<day>\d{1,2})(?:st|nd|rd|th)?,?\s+)?)?"
    r"(?P<year>20\d\d)\b")


def _deadline(title: str) -> tuple[dt.date, str | None] | None:
    """(last day the question can come true, soft-scope) or None.

    soft-scope is "year"/"month" for 'in 2026' / 'in September 2026': those
    usually name when an event is scheduled, not a cutoff, so they only
    contradict a date outside that year or month."""
    m = _DEADLINE_RE.search((title or "").lower())
    if not m:
        return None
    kw, y = m["kw"], int(m["year"])
    if m["mon"]:
        mon = _MON_NUM[m["mon"]]
        if m["day"]:
            try:
                d = dt.date(y, mon, int(m["day"]))
            except ValueError:
                return None
            return (d - dt.timedelta(days=1) if kw == "before" else d), None
        if kw == "before":
            return dt.date(y, mon, 1) - dt.timedelta(days=1), None
        end = dt.date(y, mon, calendar.monthrange(y, mon)[1])
        return end, ("month" if kw == "in" else None)
    if kw == "before":
        return dt.date(y - 1, 12, 31), None
    if kw in ("in", "end of", "by end of", "by the end of", "through", "until"):
        return dt.date(y, 12, 31), ("year" if kw == "in" else None)
    return None  # 'by 2027' could mean either side of New Year: not guessed


def stated_deadline(title: str) -> dt.date | None:
    """The last day a title's question can come true, when it says so
    plainly: 'by March 31, 2027' -> 2027-03-31, 'before 2027' -> 2026-12-31,
    'in 2026' -> 2026-12-31."""
    d = _deadline(title)
    return d[0] if d else None


def deadline_conflict(poly_title: str, kalshi_title: str) -> str | None:
    """A plain-English reason when the two titles state different deadlines.

    Title similarity cannot see this: 'factored by March 31, 2027' and
    'factored before 2027' score as near-identical, yet an event in Q1 2027
    resolves them opposite ways. title_conflict() drops digits and words
    like 'by'/'before', so this is the check that catches it."""
    pa, pb = _deadline(poly_title), _deadline(kalshi_title)
    if not pa or not pb:
        return None
    (a, sa), (b, sb) = pa, pb
    if abs((a - b).days) <= 1:
        return None
    for (soft_d, scope), other in (((a, sa), b), ((b, sb), a)):
        if scope == "year" and other.year == soft_d.year:
            return None
        if scope == "month" and (other.year, other.month) == (soft_d.year, soft_d.month):
            return None
    fmt = lambda d: f"{d:%b} {d.day}, {d.year}"  # noqa: E731
    lo, hi = sorted((a, b))
    return (f"The two questions name different deadlines: Polymarket's runs "
            f"to {fmt(a)}, Kalshi's to {fmt(b)}. If it happens between "
            f"{fmt(lo + dt.timedelta(days=1))} and {fmt(hi)}, they resolve "
            f"opposite ways, and depending on the sides you hold, both legs "
            f"can lose.")


def find_candidates(poly_markets: list[dict], kalshi_markets: list[dict],
                    threshold: int) -> list[dict]:
    # token_sort (not token_set): subset titles like "X wins" vs
    # "X qualifies for the runoff" must not score as equivalents.
    # Speed: token_sort_ratio(a, b) == ratio(sorted(a), sorted(b)), so sort
    # each title's tokens ONCE up front and run plain ratio in C via
    # process.extractOne — avoids re-sorting every title per comparison,
    # which matters on tiny cloud CPUs.
    def tsort(s: str) -> str:
        return " ".join(sorted(s.split()))

    kalshi_sorted = [tsort(_norm(m.get("title", ""))) for m in kalshi_markets]
    out = []
    for pm in poly_markets:
        q = _norm(pm.get("question", ""))
        if not q:
            continue
        hit = process.extractOne(tsort(q), kalshi_sorted,
                                 scorer=fuzz.ratio,
                                 score_cutoff=threshold)
        best_score, best_m = (hit[1], kalshi_markets[hit[2]]) if hit else (0, None)
        if best_m is not None:
            out.append({
                "similarity": round(best_score, 1),
                "poly_question": pm.get("question"),
                "poly_slug": pm.get("slug"),
                "poly_clob_token_ids": pm.get("clobTokenIds"),
                "kalshi_title": best_m.get("title"),
                "kalshi_ticker": best_m.get("ticker"),
                "poly_end": pm.get("endDate"),
                "kalshi_close": best_m.get("close_time"),
                "note": "VERIFY resolution criteria + source + expiry match before trading",
            })
    out.sort(key=lambda c: -c["similarity"])
    return out


def write_candidates(candidates: list[dict], path: str) -> None:
    with open(path, "w") as f:
        yaml.safe_dump({"candidates": candidates}, f, sort_keys=False,
                       allow_unicode=True, width=120)
    log.info("Wrote %d candidate pairs to %s (review manually!)",
             len(candidates), path)
