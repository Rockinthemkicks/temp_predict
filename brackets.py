#!/usr/bin/env python3
"""
brackets.py -- turn the point forecast into probabilities for each degree
and each temperature bracket (the 2F ranges prediction markets trade), and
check that those probabilities are honest (calibrated).

How it works
  * The point forecast is what temp_forecast.py publishes: the learned source
    mix, plus the per-city correction, plus the evening cold-front rule for
    lows. learn.py replays that recipe over every graded day.
  * The misses (actual minus forecast, whole degrees) give the spread.
    Several spread models are tried and scored WALK-FORWARD: each day is
    predicted using only days whose results were known by the night before
    (target date at least 2 days earlier), exactly as the live system would
    have done. The simplest model is kept unless another beats it on that
    replay by BRACKET_MARGIN_LOG (log score, lower is better).
  * The chosen model is saved under "brackets" in model/weights.json; the
    calibration check is written to model/calibration.md.

Use
  python3 brackets.py                       # latest forecasts/<date>.csv, every city
  python3 brackets.py --date 2026-12-18
  python3 brackets.py --station KNYC --side high --range 56 57
  python3 brackets.py --station KNYC --side high --range 60 -   # 60F or above
  python3 brackets.py --grid-start odd      # brackets like 57-58 instead of 56-57

Check the market's own rules for the exact bracket edges and the station
it settles on; this tool only knows the stations in temp_forecast.py.
"""
import argparse
import csv
import glob
import json
import math
import os
import statistics as st
from collections import defaultdict
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.abspath(__file__))
WEIGHTS = os.path.join(ROOT, "model", "weights.json")
CALIBRATION_MD = os.path.join(ROOT, "model", "calibration.md")

BRACKET_MIN_TRAIN_DAYS = 7    # days of history before a walk-forward day is scored
BRACKET_SHRINK_DAYS = 10      # per-city spread is pulled toward the all-city spread by this many days
BRACKET_MARGIN_LOG = 0.02     # a model must beat the simplest one by this much log score to be used
KDE_BANDWIDTH = 0.8           # smoothing of the miss-shape model, in F
P_FLOOR = 1e-4                # no degree is ever given less than this
SUPPORT = 30                  # probabilities are computed for forecast +/- this many degrees
MODELS = ("normal_pooled", "normal_city", "shape_pooled", "shape_city")   # simplest first
MODEL_TEXT = {
    "normal_pooled": "bell curve, one spread for all cities",
    "normal_city": "bell curve, spread per city",
    "shape_pooled": "shape of past misses (fat tails), one spread for all cities",
    "shape_city": "shape of past misses (fat tails), spread per city",
}


def phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


# ----------------------------------------------------------------------
# Replaying the forecast recipe
# ----------------------------------------------------------------------
def point_forecast(r, side, w, blend, num):
    """What temp_forecast.py publishes for this row with the settings in w:
    source mix, then the per-city shift, then (lows) the cold-front rule.
    `blend` and `num` are learn.temp_blend and learn.num."""
    v = blend(r, side, w["temp"][side])
    if v is None:
        return None
    cb = w.get("city_bias", {}).get(side) or {}
    if cb.get("enabled"):
        v += float((cb.get("shift") or {}).get(r["station"], 0.0))
    ll = w.get("late_low") or {}
    if side == "low" and ll.get("enabled"):
        nxt = num(r.get("nbm_next_low"))
        if nxt is not None:
            v = min(v, nxt + float(ll.get("offset", 6.0)))
    return v


def misses(rows, w, blend, num):
    """[(target_date, station, side, forecast_int, actual_int)]"""
    out = []
    for r in rows:
        for side in ("high", "low"):
            a = r.get(f"act_{side}")
            v = point_forecast(r, side, w, blend, num)
            if a is None or v is None:
                continue
            out.append((r["target_date"], r["station"], side, int(round(v)), int(round(a))))
    return out


# ----------------------------------------------------------------------
# Spread models
# ----------------------------------------------------------------------
def fit(train, side, kind):
    """train: [(date, station, side, fc, act)]. Returns a JSON-able model."""
    errs = [a - f for d, s, sd, f, a in train if sd == side]
    if len(errs) < 20:
        return None
    mu = st.mean(errs)
    var = st.pvariance(errs, mu)
    sigma = math.sqrt(max(var, 0.25))
    m = {"kind": kind, "mu": round(mu, 3), "sigma": round(sigma, 3), "n": len(errs), "city_sigma": {}}
    if kind in ("normal_city", "shape_city"):
        by = defaultdict(list)
        for d, s, sd, f, a in train:
            if sd == side:
                by[s].append(a - f - mu)
        for s, e in by.items():
            v = (sum(x * x for x in e) + BRACKET_SHRINK_DAYS * var) / (len(e) + BRACKET_SHRINK_DAYS)
            m["city_sigma"][s] = round(math.sqrt(max(v, 0.25)), 3)
    if kind in ("shape_pooled", "shape_city"):
        # standardized misses, rounded to keep weights.json small
        m["shape"] = sorted(round((x - mu) / sigma, 2) for x in errs)
    return m


def degree_probs(model, fc, station):
    """{actual degree: probability} for a whole-degree forecast fc."""
    mu = model["mu"]
    sig = model["city_sigma"].get(station, model["sigma"])
    ks = range(-SUPPORT, SUPPORT + 1)
    if model.get("shape"):
        z = model["shape"]
        h = KDE_BANDWIDTH
        raw = []
        for k in ks:
            raw.append(sum(phi((k + 0.5 - mu - sig * zi) / h) - phi((k - 0.5 - mu - sig * zi) / h) for zi in z) / len(z))
    else:
        raw = [phi((k + 0.5 - mu) / sig) - phi((k - 0.5 - mu) / sig) for k in ks]
    raw = [max(p, P_FLOOR) for p in raw]
    tot = sum(raw)
    return {fc + k: p / tot for k, p in zip(ks, raw)}


def range_prob(probs, lo=None, hi=None):
    """P(lo <= actual <= hi); None means open-ended."""
    return sum(p for t, p in probs.items() if (lo is None or t >= lo) and (hi is None or t <= hi))


def central_interval(probs, mass):
    """Smallest-tail central range holding at least `mass` probability."""
    ts = sorted(probs)
    tail = (1 - mass) / 2
    c, lo = 0.0, ts[0]
    for t in ts:
        c += probs[t]
        if c > tail:
            lo = t
            break
    c, hi = 0.0, ts[-1]
    for t in reversed(ts):
        c += probs[t]
        if c > tail:
            hi = t
            break
    return lo, hi


def grid_brackets(probs, start_parity=0, width=2, min_p=0.03):
    """2F brackets aligned so each starts on an even (0) or odd (1) degree,
    plus open tails, keeping only brackets with at least min_p."""
    ts = sorted(t for t, p in probs.items() if p >= 0.002)
    lo0, hi0 = ts[0], ts[-1]
    first = lo0 - ((lo0 - start_parity) % width)
    out = []
    b = first
    while b <= hi0:
        p = range_prob(probs, b, b + width - 1)
        if p >= min_p:
            out.append((b, b + width - 1, p))
        b += width
    return out


# ----------------------------------------------------------------------
# Walk-forward replay and calibration
# ----------------------------------------------------------------------
def walk_forward(data, side, kind):
    """Score each day using a model fitted only on days >= 2 days earlier.
    Returns [(station, fc, act, probs)]."""
    days = sorted({d for d, s, sd, f, a in data if sd == side})
    out = []
    for i, d in enumerate(days):
        if i < BRACKET_MIN_TRAIN_DAYS:
            continue
        cutoff = (date.fromisoformat(d) - timedelta(days=2)).isoformat()
        train = [x for x in data if x[0] <= cutoff]
        m = fit(train, side, kind)
        if m is None:
            continue
        for dd, s, sd, f, a in data:
            if dd == d and sd == side:
                out.append((s, f, a, degree_probs(m, f, s)))
    return out


def log_score(preds):
    return st.mean(-math.log(max(p.get(a, P_FLOOR), P_FLOOR)) for s, f, a, p in preds)


def brier_2f(preds):
    """Average Brier score over every 2F bracket (both alignments) near the forecast."""
    tot, n = 0.0, 0
    for s, f, a, p in preds:
        for b in range(f - 12, f + 12):
            q = p.get(b, 0) + p.get(b + 1, 0)
            o = 1.0 if a in (b, b + 1) else 0.0
            tot += (q - o) ** 2
            n += 1
    return tot / n


def calibration(preds):
    """Reliability of every 2F bracket probability, plus interval coverage."""
    bins = [[0, 0.0, 0] for _ in range(10)]          # count, sum predicted, hits
    for s, f, a, p in preds:
        for b in range(f - 12, f + 12):
            q = p.get(b, 0) + p.get(b + 1, 0)
            if q < 0.005:
                continue
            i = min(9, int(q * 10))
            bins[i][0] += 1
            bins[i][1] += q
            bins[i][2] += 1 if a in (b, b + 1) else 0
    # Whole degrees can't split exactly at 50%, so each range really holds a
    # bit more than its name; compare with the probability it actually held.
    cover = {}
    for mass in (0.5, 0.8, 0.9):
        hit, said = 0, 0.0
        for s, f, a, p in preds:
            lo, hi = central_interval(p, mass)
            hit += lo <= a <= hi
            said += range_prob(p, lo, hi)
        cover[mass] = (said / len(preds), hit / len(preds))
    top = []
    for s, f, a, p in preds:
        best = max(((b, p.get(b, 0) + p.get(b + 1, 0)) for b in range(f - 6, f + 6)), key=lambda x: x[1])
        top.append((best[1], 1.0 if a in (best[0], best[0] + 1) else 0.0))
    return bins, cover, top


def learn_brackets(rows, w, today, notes, blend, num):
    """Called from learn.py. Returns the weights.json "brackets" block and
    writes model/calibration.md."""
    data = misses(rows, w, blend, num)
    res, md = {}, [f"# Bracket probability calibration ({today})", "",
                   "Walk-forward replay: every day is predicted using only results known by the night before.",
                   "Brackets are every 2F range (both even and odd starts). A calibrated model's "
                   "'happened' column matches its 'predicted' column.", ""]
    for side in ("high", "low"):
        scored = {}
        for kind in MODELS:
            preds = walk_forward(data, side, kind)
            if len(preds) >= 100:
                scored[kind] = (log_score(preds), brier_2f(preds), preds)
        final = fit(data, side, "normal_pooled")
        if "normal_pooled" not in scored or final is None:
            res[side] = None
            notes.append(f"Bracket odds for {side}s: not enough graded days yet.")
            continue
        # Simplest first; a more complex model replaces the current pick only
        # if it beats it by the margin.
        chosen = "normal_pooled"
        for kind in MODELS[1:]:
            if kind in scored and scored[kind][0] < scored[chosen][0] - BRACKET_MARGIN_LOG:
                chosen = kind
        res[side] = fit(data, side, chosen)
        ls, br, preds = scored[chosen]
        bins, cover, top = calibration(preds)
        n_days = len({x[0] for x in data if x[2] == side})
        top_p = st.mean(t[0] for t in top)
        top_hit = st.mean(t[1] for t in top)
        notes.append(
            f"Bracket odds for {side}s: using '{MODEL_TEXT[chosen]}' (walk-forward log score {ls:.3f}; "
            + "; ".join(f"{k} {v[0]:.3f}" for k, v in scored.items())
            + f"). Most likely 2F bracket: said {top_p:.0%}, happened {top_hit:.0%}. "
            f"80% range (really {cover[0.8][0]:.0%}) held the actual {cover[0.8][1]:.0%} of the time ({len(preds)} city-days replayed).")
        md += [f"## {side.capitalize()}s", "",
               f"Chosen: **{MODEL_TEXT[chosen]}** — fitted on {res[side]['n']} city-days "
               f"over {n_days} days; average spread {res[side]['sigma']:.2f}F, average lean {res[side]['mu']:+.2f}F "
               "(actual minus forecast).", "",
               "| Model | Log score (lower is better) | 2F bracket Brier |", "|---|---|---|"]
        md += [f"| {MODEL_TEXT[k]}{' (chosen)' if k == chosen else ''} | {v[0]:.3f} | {v[1]:.4f} |" for k, v in scored.items()]
        md += ["", f"Replayed {len(preds)} city-days.", "",
               "| Predicted | Brackets | Avg predicted | Happened |", "|---|---|---|---|"]
        for i, (c, sp, h) in enumerate(bins):
            if c:
                md.append(f"| {i * 10}-{i * 10 + 10}% | {c} | {sp / c:.0%} | {h / c:.0%} |")
        md += ["", "| Range | Probability it held (whole degrees) | Actually held |", "|---|---|---|"]
        md += [f"| Central {int(m * 100)}% | {v[0]:.0%} | {v[1]:.0%} |" for m, v in cover.items()]
        md += ["", f"Most likely 2F bracket each day: predicted {top_p:.0%} on average, happened {top_hit:.0%}.", ""]
    with open(CALIBRATION_MD, "w") as f:
        f.write("\n".join(md) + "\n")
    return res


# ----------------------------------------------------------------------
# Command line: bracket odds for a saved forecast
# ----------------------------------------------------------------------
def load_models():
    with open(WEIGHTS) as f:
        return (json.load(f).get("brackets") or {})


def latest_forecast_file():
    files = sorted(glob.glob(os.path.join(ROOT, "forecasts", "*.csv")))
    return files[-1] if files else None


def main():
    ap = argparse.ArgumentParser(description="Bracket probabilities from the saved forecast")
    ap.add_argument("--date", help="target date (default: latest forecast file)")
    ap.add_argument("--station", help="only this station, e.g. KNYC")
    ap.add_argument("--side", choices=("high", "low"), help="only highs or lows")
    ap.add_argument("--range", nargs=2, metavar=("LO", "HI"), help="probability actual is in LO..HI (use - for open)")
    ap.add_argument("--grid-start", choices=("even", "odd"), default="even", help="2F brackets start on even or odd degrees")
    ap.add_argument("--min", type=float, default=0.03, help="hide brackets below this probability")
    a = ap.parse_args()

    models = load_models()
    path = os.path.join(ROOT, "forecasts", f"{a.date}.csv") if a.date else latest_forecast_file()
    if not path or not os.path.exists(path):
        raise SystemExit(f"No forecast file {path}")
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    sides = [a.side] if a.side else ["high", "low"]
    print(f"Bracket odds for {os.path.basename(path)[:-4]} (from {os.path.relpath(path, ROOT)})\n")
    for r in rows:
        if a.station and r["station"] != a.station.upper():
            continue
        for side in sides:
            m = models.get(side)
            v = r.get(f"fc_{side}")
            if not m or v in ("", None):
                continue
            fc = int(round(float(v)))
            p = degree_probs(m, fc, r["station"])
            if a.range:
                lo = None if a.range[0] == "-" else int(a.range[0])
                hi = None if a.range[1] == "-" else int(a.range[1])
                txt = f"{'' if lo is None else lo}..{'' if hi is None else hi}"
                print(f"{r['station']} {side} {fc}F: P({txt}) = {range_prob(p, lo, hi):.1%}")
                continue
            lo80, hi80 = central_interval(p, 0.8)
            br = grid_brackets(p, 0 if a.grid_start == "even" else 1, 2, a.min)
            cells = "  ".join(f"{b}-{c}:{q:.0%}" for b, c, q in br)
            print(f"{r['city'][:18]:<19}{r['station']} {side:<4} {fc:>4}F  80%: {lo80}-{hi80}  | {cells}")


if __name__ == "__main__":
    main()
