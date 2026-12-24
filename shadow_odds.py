"""Shadow bracket odds for HIGHS: logged and scored next to the current odds, never used for bets or forecasts.

Two differences from brackets.py's current choice for highs:
  * centred on the unrounded forecast (76.4F, not 76F)
  * the actual shape of past misses, lightly smoothed, instead of a bell curve
Replay before launch (Nov-Dec 2026, 462 city-days, walk-forward): log score 2.174 vs 2.202 for the
current odds, better on 15 of 22 days. This module is the live test of that. The rule is fixed: don't
retune it on the results it is being judged on; start a new column instead.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import brackets
import learn

BANDWIDTH = 0.8     # smoothing of the miss shape, F
SUPPORT = 20        # degrees either side of the forecast
MIN_CITY_DAYS = 100


def fit_errors(today, rows=None):
    """Past misses (actual minus unrounded forecast) for highs, from days whose results were known by the
    night before `today` (target date at least 2 days earlier). None if there's too little history."""
    if rows is None:
        rows, _ = learn.load_rows(today)
    w = learn.load_weights()
    cutoff = (today - timedelta(days=2)).isoformat()
    errs = []
    for r in rows:
        v = brackets.point_forecast(r, "high", w, learn.temp_blend, learn.num)
        if r["target_date"] <= cutoff and v is not None and r["act_high"] is not None:
            errs.append(r["act_high"] - v)
    return errs if len(errs) >= MIN_CITY_DAYS else None


def centre(fcrow):
    """The unrounded published high. Falls back to the whole-degree value if the two disagree by more
    than rounding (e.g. a correction was added after raw_high was saved)."""
    fc, raw = learn.num(fcrow.get("fc_high")), learn.num(fcrow.get("raw_high"))
    if fc is None:
        return None
    return raw if raw is not None and abs(raw - fc) <= 0.6 else fc


def degree_probs(errs, c):
    k0 = int(round(c))
    p = {}
    for k in range(k0 - SUPPORT, k0 + SUPPORT + 1):
        p[k] = max(brackets.P_FLOOR, sum(
            brackets.phi((k + 0.5 - c - e) / BANDWIDTH) - brackets.phi((k - 0.5 - c - e) / BANDWIDTH)
            for e in errs) / len(errs))
    tot = sum(p.values())
    return {k: v / tot for k, v in p.items()}


class ShadowHighs:
    """prob() returns None instead of raising, so the test can never stop a paper snapshot."""

    def __init__(self, today=None):
        self.cache, self.errs, self.problem = {}, None, ""
        try:
            self.errs = fit_errors(today or datetime.now(ZoneInfo("America/Denver")).date())
            if self.errs is None:
                self.problem = "not enough graded days"
        except Exception as e:
            self.problem = f"{type(e).__name__}: {e}"

    def prob(self, fcrow, lo, hi):
        if not self.errs:
            return None
        try:
            c = centre(fcrow)
            if c is None:
                return None
            if c not in self.cache:
                self.cache[c] = degree_probs(self.errs, c)
            return brackets.range_prob(self.cache[c], lo, hi)
        except Exception as e:
            self.problem = f"{type(e).__name__}: {e}"
            return None
