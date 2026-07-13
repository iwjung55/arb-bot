"""Fuzzy matcher: surfaces CANDIDATE market pairs for manual review.

Candidates are written to candidates.yaml and are NEVER traded.
Verify resolution criteria/source/expiry on both platforms, then copy
the entry into config.yaml under `pairs`.
"""
from __future__ import annotations

import logging

import yaml
from rapidfuzz import fuzz

log = logging.getLogger(__name__)


def _norm(s: str) -> str:
    return " ".join((s or "").lower().replace("?", "").split())


def find_candidates(poly_markets: list[dict], kalshi_markets: list[dict],
                    threshold: int) -> list[dict]:
    kalshi_titles = [(_norm(m.get("title", "")), m) for m in kalshi_markets]
    out = []
    for pm in poly_markets:
        q = _norm(pm.get("question", ""))
        if not q:
            continue
        best_score, best_m = 0, None
        for kt, km in kalshi_titles:
            # token_sort (not token_set): subset titles like "X wins" vs
            # "X qualifies for the runoff" must not score as equivalents.
            score = fuzz.token_sort_ratio(q, kt)
            if score > best_score:
                best_score, best_m = score, km
        if best_m is not None and best_score >= threshold:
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
