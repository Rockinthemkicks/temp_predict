#!/usr/bin/env python3
"""
learn.py -- the forecast's self-improvement step. Runs every morning
(.github/workflows/score.yml) just before the scorecard is emailed.

It re-grades every forecast source against the official NWS climate reports
and re-tunes, from the last LEARN_WINDOW_DAYS days:

  1. how the sources are mixed for highs and lows (NBM, GFS MOS official
     max/min, Raw MOS)
  2. how they're mixed for precipitation amount and chance (NBM, GFS MOS,
     Open-Meteo)
  3. per-city temperature corrections (only switched on if they help)
  4. the live hourly forecast's lean by time of day (e.g. the 8 AM update
     running 1F cold), from the prediction log on the live-log branch
  5. bracket probabilities: how spread out the misses are, per city, so the
     forecast can say how likely each 2F bracket is (brackets.py); checked
     for calibration by walk-forward replay, written to model/calibration.md

The rule for every change: a candidate is adopted only if it beats the
current setting on days it was NOT fitted on (leave-one-day-out, or a
day-by-day replay for corrections), by a meaningful margin. Otherwise the
current setting stays. Results go to:

  model/weights.json        what the forecasts use (read by temp_forecast.py
                            and live_forecast.py at start-up)
  model/learning_log.md     a dated record of every check and change
  model/learning_summary.txt today's short summary, added to the scorecard email
"""

import csv
import glob
import itertools
import json
import os
import statistics as st
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

import brackets

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(ROOT, "model")
WEIGHTS = os.path.join(MODEL_DIR, "weights.json")
LOG_MD = os.path.join(MODEL_DIR, "learning_log.md")
SUMMARY = os.path.join(MODEL_DIR, "learning_summary.txt")
LIVE_LOG = os.path.join(ROOT, "live_log.csv")

LEARN_WINDOW_DAYS = 60
MIN_DAYS = 5               # graded days needed before anything is changed
MIN_WET = 15               # wet city-days needed before precip weights change
TEMP_MARGIN_F = 0.10       # an improvement smaller than this is treated as noise (owner-approved rule, 2026-12-09)
PRECIP_BRIER_MARGIN = 0.002
PRECIP_AMOUNT_MARGIN = 0.002
CITY_BIAS_WINDOW, CITY_BIAS_SHRINK, CITY_BIAS_CAP = 21, 7, 4.0
CITY_GATE_MIN_DAYS = 7
CITY_GATE_MARGIN_F = 0.25
LIVE_BUCKETS = [(18, 25, "18-24 h left"), (12, 18, "12-18 h left"), (6, 12, "6-12 h left"), (0, 6, "0-6 h left")]
LIVE_SHRINK, LIVE_CAP = 30, 3.0

DEFAULTS = {
    "temp": {"high": {"nbm": 1.0, "gfs": 1.0, "raw_mos": 0.25},
             "low": {"nbm": 1.0, "gfs": 0.0, "raw_mos": 0.0}},
    "precip": {"amount": {"nbm": 1.0, "gfs": 0.25, "om": 0.25},
               "chance": {"nbm": 1.0, "gfs": 0.5, "om": 2.0}},
    "city_bias": {"high": {"enabled": False, "shift": {}}, "low": {"enabled": False, "shift": {}}},
    "live_bias": {"high": {"enabled": False, "shift": {}}, "low": {"enabled": False, "shift": {}}},
    "late_low": {"enabled": False, "offset": 6.0},
}
TEMP_COLS = {"nbm": "nbm_{s}", "gfs": "mos_gfs_nx_{s}", "raw_mos": "raw_mos_{s}"}
PRECIP_COLS = {"amount": {"nbm": "nbm_precip", "gfs": "gfs_precip", "om": "om_precip"},
               "chance": {"nbm": "nbm_pop", "gfs": "gfs_pop", "om": "om_pop"}}


def num(v):
    if v in (None, "", "M", "None"):
        return None
    if v == "T":
        return 0.001
    try:
        return float(v)
    except ValueError:
        return None


def load_weights():
    try:
        with open(WEIGHTS) as f:
            w = json.load(f)
    except (FileNotFoundError, ValueError):
        w = {}
    out = json.loads(json.dumps(DEFAULTS))
    for k, v in w.items():
        if k in out and isinstance(v, dict):
            out[k].update(v)
    return out


# ----------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------
def load_rows(today):
    actual = {}
    with open(os.path.join(ROOT, "scores", "history.csv"), newline="") as f:
        for h in csv.DictReader(f):
            actual[(h["target_date"], h["station"])] = h
    start = today - timedelta(days=LEARN_WINDOW_DAYS)
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "forecasts", "*.csv"))):
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                if "nbm_high" not in r:
                    break
                d = r["target_date"]
                if not (start <= date.fromisoformat(d) < today):
                    continue
                h = actual.get((d, r["station"]))
                if h:
                    r = dict(r)
                    r["act_high"], r["act_low"], r["act_precip"] = num(h.get("act_high")), num(h.get("act_low")), num(h.get("act_precip"))
                    rows.append(r)
    return rows, actual


def days_of(rows):
    return sorted({r["target_date"] for r in rows})


# ----------------------------------------------------------------------
# 1. Temperature mix
# ----------------------------------------------------------------------
def temp_blend(r, side, w):
    numr = den = 0.0
    for k, wt in w.items():
        v = num(r.get(TEMP_COLS[k].format(s=side)))
        if v is None or wt <= 0:
            continue
        numr += v * wt
        den += wt
    return numr / den if den else None


def temp_mae(rows, side, w):
    e = []
    for r in rows:
        v, a = temp_blend(r, side, w), r[f"act_{side}"]
        if v is not None and a is not None:
            e.append(abs(round(v) - a))
    return st.mean(e) if e else None


def loo(rows, cands, score):
    """Leave-one-day-out: fit on the other days, score the held-out day."""
    tot = n = 0.0
    for d in days_of(rows):
        tr = [r for r in rows if r["target_date"] != d]
        te = [r for r in rows if r["target_date"] == d]
        best = min(cands, key=lambda c: score(tr, c) if score(tr, c) is not None else 1e9)
        s = score(te, best)
        if s is not None:
            tot += s * len(te)
            n += len(te)
    return tot / n if n else None


def learn_temp(rows, cur, notes):
    grid = {"nbm": [1.0], "gfs": [0, 0.25, 0.5, 1.0, 1.5], "raw_mos": [0, 0.1, 0.25, 0.5]}
    cands = [dict(zip(grid, v)) for v in itertools.product(*grid.values())]
    new = dict(cur)
    for side in ("high", "low"):
        rs = [r for r in rows if num(r.get(f"nbm_{side}")) is not None and r[f"act_{side}"] is not None]
        if len(days_of(rs)) < MIN_DAYS:
            notes.append(f"{side.title()}s: only {len(days_of(rs))} graded days with the Blend; keeping the current mix.")
            continue
        now_score = temp_mae(rs, side, cur[side])
        best = min(cands, key=lambda c: temp_mae(rs, side, c))
        cv = loo(rs, cands, lambda x, c: temp_mae(x, side, c))
        if cv is not None and cv < now_score - TEMP_MARGIN_F and best != cur[side]:
            new[side] = best
            notes.append(f"{side.title()}s: switched mix to {fmt_w(best)} -- held-out miss {cv:.2f}F vs {now_score:.2f}F now "
                         f"({len(rs)} city-days).")
        else:
            notes.append(f"{side.title()}s: current mix {fmt_w(cur[side])} still best ({now_score:.2f}F average miss, "
                         f"{len(rs)} city-days; best alternative {cv:.2f}F on held-out days).")
    return new


def fmt_w(w):
    names = {"nbm": "Blend", "gfs": "GFS MOS", "raw_mos": "Raw MOS", "om": "Open-Meteo"}
    return ", ".join(f"{names.get(k, k)} {v:g}" for k, v in w.items() if v > 0) or "none"


# ----------------------------------------------------------------------
# 2. Precipitation mix
# ----------------------------------------------------------------------
def precip_score(rows, kind, w):
    cols = PRECIP_COLS[kind]
    out = []
    for r in rows:
        a = r["act_precip"]
        vals = [(num(r.get(cols[k])), wt) for k, wt in w.items() if wt > 0]
        vals = [(v, wt) for v, wt in vals if v is not None]
        if a is None or not vals:
            continue
        v = sum(x * wt for x, wt in vals) / sum(wt for _, wt in vals)
        wet = a >= 0.01
        out.append((v / 100.0 - wet) ** 2 if kind == "chance" else abs(v - (a if wet else 0.0)))
    return st.mean(out) if out else None


def learn_precip(rows, cur, notes):
    rs = [r for r in rows if r["act_precip"] is not None and all(num(r.get(c)) is not None
          for c in list(PRECIP_COLS["chance"].values()) + list(PRECIP_COLS["amount"].values()))]
    wet = sum(1 for r in rs if r["act_precip"] >= 0.01)
    new = dict(cur)
    if wet < MIN_WET or len(days_of(rs)) < MIN_DAYS:
        notes.append(f"Precipitation: {wet} wet city-days so far; waiting for {MIN_WET} before re-tuning.")
        return new
    grids = {"chance": {"nbm": [0, 0.5, 1.0], "gfs": [0, 0.5, 1.0], "om": [0, 0.5, 1.0, 2.0]},
             "amount": {"nbm": [0.5, 1.0], "gfs": [0, 0.25, 0.5, 1.0], "om": [0, 0.25, 0.5]}}
    margins = {"chance": PRECIP_BRIER_MARGIN, "amount": PRECIP_AMOUNT_MARGIN}
    for kind, g in grids.items():
        cands = [dict(zip(g, v)) for v in itertools.product(*g.values()) if sum(v) > 0]
        now_score = precip_score(rs, kind, cur[kind])
        best = min(cands, key=lambda c: precip_score(rs, kind, c))
        cv = loo(rs, cands, lambda x, c: precip_score(x, kind, c))
        unit = "" if kind == "chance" else '"'
        label = "chance (Brier score, lower is better)" if kind == "chance" else "amount (average miss)"
        if cv is not None and cv < now_score - margins[kind] and best != cur[kind]:
            new[kind] = best
            notes.append(f"Precip {label}: switched to {fmt_w(best)} -- held-out {cv:.3f}{unit} vs {now_score:.3f}{unit} now.")
        else:
            notes.append(f"Precip {label}: current {fmt_w(cur[kind])} still best ({now_score:.3f}{unit}; "
                         f"alternative {cv:.3f}{unit} held out; {len(rs)} city-days, {wet} wet).")
    return new


# ----------------------------------------------------------------------
# 3. Per-city corrections (replayed day by day)
# ----------------------------------------------------------------------
def city_offsets(rows, side, w, upto, window):
    errs = defaultdict(list)
    for r in rows:
        d = date.fromisoformat(r["target_date"])
        if upto - timedelta(days=window) <= d <= upto:
            v, a = temp_blend(r, side, w), r[f"act_{side}"]
            if v is not None and a is not None:
                errs[r["station"]].append(v - a)
    out = {}
    for stn, e in errs.items():
        if len(e) >= 3:
            b = st.mean(e) * len(e) / (len(e) + CITY_BIAS_SHRINK)
            out[stn] = round(max(-CITY_BIAS_CAP, min(CITY_BIAS_CAP, -b)), 1)
    return out


def learn_city_bias(rows, temp_w, today, notes):
    res = {}
    for side in ("high", "low"):
        rs = [r for r in rows if r[f"act_{side}"] is not None and temp_blend(r, side, temp_w[side]) is not None]
        ds = days_of(rs)
        if len(ds) < MIN_DAYS + 3:
            res[side] = {"enabled": False, "shift": {}}
            notes.append(f"City corrections for {side}s: off (only {len(ds)} graded days).")
            continue
        plain, corr = defaultdict(list), defaultdict(list)
        for d in ds[3:]:
            dd = date.fromisoformat(d)
            offs = city_offsets(rs, side, temp_w[side], dd - timedelta(days=2), CITY_BIAS_WINDOW)
            for r in rs:
                if r["target_date"] != d:
                    continue
                stn = r["station"]
                v, a = temp_blend(r, side, temp_w[side]), r[f"act_{side}"]
                plain[stn].append(abs(round(v) - a))
                corr[stn].append(abs(round(v + offs.get(stn, 0.0)) - a))
        latest = city_offsets(rs, side, temp_w[side], today - timedelta(days=1), CITY_BIAS_WINDOW)
        shift, passed = {}, []
        for stn in sorted(plain):
            if len(plain[stn]) < CITY_GATE_MIN_DAYS:
                continue
            p, c = st.mean(plain[stn]), st.mean(corr[stn])
            off = latest.get(stn, 0.0)
            if c < p - CITY_GATE_MARGIN_F and off != 0.0:
                shift[stn] = off
                passed.append(f"{stn} {off:+.1f}F ({c:.2f}F vs {p:.2f}F)")
        all_plain = [x for v in plain.values() for x in v]
        all_mixed = [x for stn in plain for x in (corr[stn] if stn in shift else plain[stn])]
        p_all, c_all = st.mean(all_plain), st.mean(all_mixed)
        on = bool(shift)
        res[side] = {"enabled": on, "shift": shift}
        notes.append(
            f"City corrections for {side}s: "
            + (f"ON for {len(shift)} of {len(plain)} cities -- " + "; ".join(passed)
               if on else f"off for every city (none beat no correction by {CITY_GATE_MARGIN_F:.2f}F)")
            + f". All cities: {c_all:.2f}F vs {p_all:.2f}F without (replay)."
        )
    return res


def biggest(shift):
    top = sorted(shift.items(), key=lambda kv: -abs(kv[1]))[:3]
    return ", ".join(f"{k} {v:+.1f}F" for k, v in top)


# ----------------------------------------------------------------------
# 4. Live forecast lean by time of day
# ----------------------------------------------------------------------
def bucket(hours_left):
    for lo, hi, name in LIVE_BUCKETS:
        if lo <= hours_left < hi:
            return name
    return None


def live_rows(actual, today):
    rows = []
    if not os.path.exists(LIVE_LOG):
        return rows
    with open(LIVE_LOG, newline="") as f:
        for r in csv.DictReader(f):
            d = r.get("target_date")
            h = actual.get((d, r.get("station")))
            hl = num(r.get("hours_left"))
            if not h or hl is None or not d or date.fromisoformat(d) >= today:
                continue
            rows.append({"target_date": d, "b": bucket(hl), "station": r["station"],
                         "pred_high": num(r.get("pred_high")), "pred_low": num(r.get("pred_low")),
                         "act_high": num(h.get("act_high")), "act_low": num(h.get("act_low"))})
    return rows


def learn_live(actual, today, notes):
    if not os.path.exists(LIVE_LOG):
        notes.append("Live forecast: no prediction log yet.")
        return {"high": {"enabled": False, "shift": {}}, "low": {"enabled": False, "shift": {}}}
    rows = live_rows(actual, today)
    res = {}
    for side in ("high", "low"):
        rs = [r for r in rows if r[f"pred_{side}"] is not None and r[f"act_{side}"] is not None and r["b"]]
        ds = days_of(rs)
        if len(ds) < MIN_DAYS:
            res[side] = {"enabled": False, "shift": {}}
            notes.append(f"Live {side}s: {len(ds)} graded days of hourly updates so far; learning starts at {MIN_DAYS}.")
            continue

        def shifts(sub):
            by = defaultdict(list)
            for r in sub:
                by[r["b"]].append(r[f"pred_{side}"] - r[f"act_{side}"])
            return {b: round(max(-LIVE_CAP, min(LIVE_CAP, -st.mean(e) * len(e) / (len(e) + LIVE_SHRINK))), 1)
                    for b, e in by.items()}
        plain, corr = [], []
        for d in ds:
            sh = shifts([r for r in rs if r["target_date"] != d])
            for r in rs:
                if r["target_date"] == d:
                    plain.append(abs(round(r[f"pred_{side}"]) - r[f"act_{side}"]))
                    corr.append(abs(round(r[f"pred_{side}"] + sh.get(r["b"], 0.0)) - r[f"act_{side}"]))
        p, c = st.mean(plain), st.mean(corr)
        on = c < p - TEMP_MARGIN_F
        res[side] = {"enabled": on, "shift": shifts(rs) if on else {}}
        by_b = defaultdict(list)
        for r in rs:
            by_b[r["b"]].append(abs(r[f"pred_{side}"] - r[f"act_{side}"]))
        detail = "; ".join(f"{name} {st.mean(by_b[name]):.1f}F" for _, _, name in LIVE_BUCKETS if by_b.get(name))
        notes.append(f"Live {side}s ({len(ds)} days): average miss by time left in the day: {detail}. "
                     f"Time-of-day correction {'ON' if on else 'off'} ({c:.2f}F with vs {p:.2f}F without).")
    return res


# ----------------------------------------------------------------------
# 6. Evening cold fronts: low = min(usual low, tonight's Blend low + offset)
# ----------------------------------------------------------------------
LATE_LOW_OFFSETS = [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0]


def learn_late_low(rows, temp_w, cur, notes):
    """Tonight's Blend minimum comes from the forecast's own nbm_next_low
    column (saved from Dec 9 2026). For older days it falls back to the next
    day's saved Blend low, which came from a run 24 h later -- slightly
    better information than the midnight run had, so the test is a little
    generous until enough days carry their own column."""
    by_key = {(r["target_date"], r["station"]): r for r in rows}
    data, own = [], 0
    for r in rows:
        base, act = temp_blend(r, "low", temp_w["low"]), r["act_low"]
        nxt = num(r.get("nbm_next_low"))
        if nxt is not None:
            own += 1
        else:
            nd = (date.fromisoformat(r["target_date"]) + timedelta(days=1)).isoformat()
            nr = by_key.get((nd, r["station"]))
            nxt = num(nr.get("nbm_low")) if nr else None
        if base is not None and act is not None and nxt is not None:
            data.append({"target_date": r["target_date"], "base": base, "nxt": nxt, "act": act})
    if len(days_of(data)) < MIN_DAYS:
        notes.append(f"Evening cold-front lows: only {len(days_of(data))} usable days; off.")
        return {"enabled": False, "offset": cur.get("offset", 6.0)}

    def mae(sub, k):
        if k is None:
            return st.mean(abs(round(x["base"]) - x["act"]) for x in sub)
        return st.mean(abs(round(min(x["base"], x["nxt"] + k)) - x["act"]) for x in sub)
    cands = [None] + LATE_LOW_OFFSETS
    off_score = mae(data, None)
    cv = loo(data, cands, mae)
    best = min(LATE_LOW_OFFSETS, key=lambda k: mae(data, k))
    on = cv is not None and cv < off_score - TEMP_MARGIN_F and mae(data, best) < off_score
    notes.append(f"Evening cold-front lows: {'ON' if on else 'off'} -- held-out miss {cv:.2f}F vs {off_score:.2f}F without "
                 f"(offset {best:+.0f}F; {len(data)} city-days, {own} with tonight's low saved from the same run).")
    return {"enabled": bool(on), "offset": best if on else cur.get("offset", 6.0)}


# ----------------------------------------------------------------------
# 5. How wide the live page's "likely range" should be
# ----------------------------------------------------------------------
LIVE_SPREAD_MIN_N = 20       # graded hourly predictions needed in a time-of-day bucket
LIVE_SPREAD_FLOOR = 0.8      # never claim more certainty than this (F)


def learn_live_spread(actual, today, live_bias, notes):
    """Typical miss (root-mean-square, F) of the live high/low by time left in
    the day, after the learned time-of-day lean. This only sets how wide the
    app's likely ranges are; it never changes a forecast number. Buckets with
    too little graded data are left out and the app uses its built-in values."""
    rows = live_rows(actual, today)
    out = {}
    for side in ("high", "low"):
        sh = (live_bias.get(side) or {}).get("shift", {}) if (live_bias.get(side) or {}).get("enabled") else {}
        by = defaultdict(list)
        for r in rows:
            if r["b"] and r[f"pred_{side}"] is not None and r[f"act_{side}"] is not None:
                by[r["b"]].append(r[f"pred_{side}"] + sh.get(r["b"], 0.0) - r[f"act_{side}"])
        out[side] = {b: round(max(LIVE_SPREAD_FLOOR, (sum(e * e for e in es) / len(es)) ** 0.5), 2)
                     for b, es in by.items() if len(es) >= LIVE_SPREAD_MIN_N}
        detail = ", ".join(f"{name} ±{out[side][name]:.1f}F" for _, _, name in LIVE_BUCKETS if name in out[side])
        notes.append(f"Live {side} likely-range width: " + (detail or f"not enough graded updates yet (need {LIVE_SPREAD_MIN_N} per time slot)") + ".")
    return out


# ----------------------------------------------------------------------
def main():
    today = datetime.now(timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo("America/Denver")).date()
    os.makedirs(MODEL_DIR, exist_ok=True)
    try:
        with open(SUMMARY) as f:
            if f.readline().strip() == today.isoformat():
                print("Already learned today; nothing to do.")
                return
    except OSError:
        pass
    cur = load_weights()
    rows, actual = load_rows(today)
    notes = []
    new = json.loads(json.dumps(cur))
    new["temp"] = learn_temp(rows, cur["temp"], notes)
    new["precip"] = learn_precip(rows, cur["precip"], notes)
    new["city_bias"] = learn_city_bias(rows, new["temp"], today, notes)
    new["live_bias"] = learn_live(actual, today, notes)
    new["late_low"] = learn_late_low(rows, new["temp"], cur.get("late_low", {}), notes)
    new["live_spread"] = learn_live_spread(actual, today, new["live_bias"], notes)
    new["brackets"] = brackets.learn_brackets(rows, new, today, notes, temp_blend, num)

    changed = {k for k in ("temp", "precip", "city_bias", "live_bias", "late_low") if new[k] != cur[k]}
    new["updated"] = today.isoformat()
    new["graded_days_used"] = len(days_of(rows))
    with open(WEIGHTS, "w") as f:
        json.dump(new, f, indent=1, sort_keys=True)

    head = (f"WHAT THE FORECAST LEARNED ({today:%b %-d})\n" +
            ("  Changed: " + ", ".join(sorted(changed)) + "\n" if changed else
             "  No changes today: the current settings are still the best on held-out days.\n"))
    body = "\n".join("  - " + n for n in notes)
    with open(SUMMARY, "w") as f:
        f.write(today.isoformat() + "\n" + head + body + "\n")
    with open(LOG_MD, "a") as f:
        f.write(f"\n## {today}\n" + ("Changed: " + ", ".join(sorted(changed)) if changed else "No changes.") +
                "\n\n" + "\n".join("- " + n for n in notes) + "\n")
    print(head + body)
    print(f"[report] did: learned from {new['graded_days_used']} graded days; "
          + ("changed " + ", ".join(sorted(changed)) if changed else "kept the current settings (still best)"))
    for n in notes[:3]:
        print(f"[report] finding: {n[:200]}")


if __name__ == "__main__":
    main()
