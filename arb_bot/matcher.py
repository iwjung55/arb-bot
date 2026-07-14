"""Fuzzy matcher: surfaces CANDIDATE market pairs for manual review.

Candidates are written to candidates.yaml and are NEVER traded.
Verify resolution criteria/source/expiry on both platforms, then copy
the entry into config.yaml under `pairs`.
"""
from __future__ import annotations

import logging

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
