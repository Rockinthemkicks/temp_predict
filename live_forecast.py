#!/usr/bin/env python3
"""
live_forecast.py -- hourly-updating high/low/precip for today and tomorrow.

Run every hour by .github/workflows/live.yml, which publishes the result as
a small web page (GitHub Pages). For each city it combines:

  1. What has ALREADY happened today: the highest and lowest temperature and
     the precipitation reported since midnight. "Today" is the official NWS
     climate day: midnight to midnight LOCAL STANDARD TIME, all year -- the
     same day the scorecard grades.
  2. An hourly forecast for the rest of the day (Open-Meteo), raised or
     lowered so its daily high/low match the National Blend of Models (the
     most accurate source in the scorecard and the Nov 2026 backtest).
  3. A "nowcast" nudge: if it is currently 4F warmer than that forecast
     path, the next few hours are assumed to run warm too, fading out over
     about 6 hours (NOWCAST_DECAY_H).

  predicted high = max(high reached so far, warmest expected hour still ahead)
  predicted low  = min(low reached so far,  coldest expected hour still ahead)

Tomorrow uses the nightly method (NBM + GFS MOS official max for highs, NBM
for lows; precip from temp_forecast.build_precip) with the newest model runs.

Every run also appends its predictions to a log, so later tune-ups can grade
how accurate each hour's update was.
"""

import argparse
import csv
import json
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import temp_forecast as tf
from learn import bucket as hours_left_bucket

NOWCAST_DECAY_H = 6.0     # e-folding time of the observed-minus-forecast gap
MAX_ANCHOR_SHIFT_F = 8.0  # largest NBM-anchoring shift applied to the hourly path

# Dec 23 2026: 11 hourly runs were cancelled at GitHub's 20-minute limit because
# the weather servers were slow (about a minute per city), and a cancelled run
# saves nothing. No new city is started after this many seconds, so whatever is
# finished still gets logged and published.
TIME_BUDGET_S = float(os.environ.get("LIVE_TIME_BUDGET", "840"))
HOURLY_RETRY_WAIT_S = 60  # Open-Meteo's short-term rate limit is per minute

# Real (daylight-saving aware) time zone, for showing local times only.
DISPLAY_TZ = {
    "KLAX": "America/Los_Angeles", "KSFO": "America/Los_Angeles", "KSEA": "America/Los_Angeles",
    "KLAS": "America/Los_Angeles", "KPHX": "America/Phoenix", "KDEN": "America/Denver",
    "KDFW": "America/Chicago", "KAUS": "America/Chicago", "KIAH": "America/Chicago",
    "KSAT": "America/Chicago", "KOKC": "America/Chicago", "KMSP": "America/Chicago",
    "KORD": "America/Chicago", "KMSY": "America/Chicago", "KMDW": "America/Chicago", "KHOU": "America/Chicago",
    "KNYC": "America/New_York", "KEWR": "America/New_York", "KPHL": "America/New_York", "KDCA": "America/New_York",
    "KBOS": "America/New_York", "KATL": "America/New_York", "KMIA": "America/New_York",
}


# ----------------------------------------------------------------------
# Observations so far today
# ----------------------------------------------------------------------
def _num(v):
    if v in (None, "", "M"):
        return None
    if v == "T":
        return 0.0001
    try:
        return float(v)
    except ValueError:
        return None


def fetch_obs(station, start_utc, now_utc):
    """All reports from start_utc to now: [(time, tmpf, p01i, max6, min6)]."""
    base = {
        "station": station,
        "year1": start_utc.year, "month1": start_utc.month, "day1": start_utc.day,
        "hour1": start_utc.hour, "minute1": 0,
        "year2": now_utc.year, "month2": now_utc.month, "day2": now_utc.day,
        "hour2": now_utc.hour, "minute2": now_utc.minute,
        "tz": "UTC", "format": "onlycomma", "latlon": "no", "missing": "M", "trace": "T",
    }
    fields_options = ("tmpf,p01i,max_tmpf_6hr,min_tmpf_6hr", "tmpf,p01i")
    last_err = None
    for fields in fields_options:
        try:
            text = tf.http_get(tf.IEM_ASOS_URL, dict(base, data=fields), timeout=25).text
        except Exception as e:  # e.g. a field name this server doesn't know
            last_err = e
            continue
        rows = []
        reader = csv.reader(ln for ln in text.splitlines() if ln and not ln.startswith("#"))
        header = None
        for parts in reader:
            if header is None:
                header = parts
                continue
            rec = dict(zip(header, parts))
            try:
                t = datetime.strptime(rec.get("valid", ""), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            rows.append((t, _num(rec.get("tmpf")), _num(rec.get("p01i")),
                         _num(rec.get("max_tmpf_6hr")), _num(rec.get("min_tmpf_6hr"))))
        if header and "tmpf" in header:
            return rows
    raise RuntimeError(f"no observations for {station}: {last_err}")


def summarize_obs(rows, start_utc):
    temps = [(t, x) for t, x, *_ in rows if x is not None]
    hi = max((x for _, x in temps), default=None)
    lo = min((x for _, x in temps), default=None)
    # 6-hour max/min groups (reported at 00/06/12/18Z) catch peaks between
    # hourly reports, but only count the ones whose 6 hours lie inside today.
    for t, _, _, mx, mn in rows:
        if t - timedelta(hours=6) >= start_utc - timedelta(minutes=10):
            if mx is not None:
                hi = mx if hi is None else max(hi, mx)
            if mn is not None:
                lo = mn if lo is None else min(lo, mn)
    # Precip: each routine report's p01i covers the past hour; specials
    # in between report the running total, so take the largest per hour.
    per_hour = {}
    for t, _, p, *_ in rows:
        if p is None:
            continue
        key = (t + timedelta(minutes=10)).replace(minute=0, second=0)
        per_hour[key] = max(per_hour.get(key, 0.0), p)
    precip = round(sum(per_hour.values()), 3) if per_hour else None
    last = temps[-1] if temps else (None, None)
    return {"high_so_far": hi, "low_so_far": lo, "precip_so_far": precip,
            "current_temp": last[1], "current_time": last[0]}


# ----------------------------------------------------------------------
# Hourly forecast path (one Open-Meteo call for every city)
# ----------------------------------------------------------------------
def fetch_hourly_all(cities):
    params = {
        "latitude": ",".join(str(c["lat"]) for c in cities),
        "longitude": ",".join(str(c["lon"]) for c in cities),
        "hourly": "temperature_2m,precipitation,precipitation_probability",
        "temperature_unit": "fahrenheit", "precipitation_unit": "inch",
        "timezone": "GMT", "past_days": 1, "forecast_days": 3,
    }
    data = tf.http_get(tf.OPEN_METEO_URL, params, timeout=30).json()
    data = data if isinstance(data, list) else [data]
    out = []
    for d in data:
        h = d.get("hourly", {})
        times = [datetime.strptime(t, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc) for t in h.get("time", [])]
        out.append({"time": times, "temp": h.get("temperature_2m", []),
                    "precip": h.get("precipitation", []), "pop": h.get("precipitation_probability", [])})
    return out


def fetch_hourly_with_retry(cities):
    """Every city's today forecast hangs on this one call, so if it fails
    (e.g. 429 Too Many Requests) wait a minute and try once more."""
    try:
        return fetch_hourly_all(cities)
    except Exception as e:
        print(f"Hourly forecast failed, trying again in {HOURLY_RETRY_WAIT_S}s: {e}", file=sys.stderr, flush=True)
        time.sleep(HOURLY_RETRY_WAIT_S)
        return fetch_hourly_all(cities)


def rotated(items, now):
    """Start half a list further along each hour, so when time runs out it
    isn't always the same cities that miss out."""
    if not items:
        return []
    k = int(now.timestamp() // 3600) * max(1, len(items) // 2) % len(items)
    return items[k:] + items[:k]


def _path(series, start, end):
    return [(t, v) for t, v in zip(series["time"], series["temp"]) if start <= t < end and v is not None]


def predict_extreme(kind, series, day_start, day_end, now, obs, anchors):
    """kind 'high' or 'low'. anchors: [(start, end, value)] -- the National
    Blend's max or min for the period it covers. Each one sets the level of
    the hourly path only inside its own period (NBM's max covers about 7 AM
    to 7 PM local; its min covers 7 PM to 8 AM), so tonight's hours follow
    TOMORROW's overnight low rather than this morning's."""
    pick = max if kind == "high" else min
    hours = [(t, v) for t, v in zip(series["time"], series["temp"]) if v is not None]
    full = [(t, v) for t, v in hours if day_start <= t < day_end]
    if not full:
        return None, {"note": "no hourly forecast"}
    shifts = []
    for a_start, a_end, value in anchors:
        seg = [v for t, v in hours if a_start <= t < a_end]
        if value is None or not seg:
            continue
        shifts.append((a_start, a_end, max(-MAX_ANCHOR_SHIFT_F, min(MAX_ANCHOR_SHIFT_F, value - pick(seg)))))

    def shift_at(t):
        for a_start, a_end, sh in shifts:
            if a_start <= t < a_end:
                return sh
        return 0.0

    gap, gap_time = 0.0, now
    if obs["current_temp"] is not None and obs["current_time"] is not None:
        t_obs = obs["current_time"]
        near = min(hours, key=lambda tv: abs((tv[0] - t_obs).total_seconds()))
        if abs((near[0] - t_obs).total_seconds()) <= 2 * 3600:
            gap, gap_time = obs["current_temp"] - (near[1] + shift_at(near[0])), t_obs
    ahead = [(t, v + shift_at(t) + gap * math.exp(-max(0.0, (t - gap_time).total_seconds() / 3600) / NOWCAST_DECAY_H))
             for t, v in full if t > now]
    so_far = obs["high_so_far"] if kind == "high" else obs["low_so_far"]
    candidates = [v for _, v in ahead] + ([so_far] if so_far is not None else [])
    if not candidates:
        return None, {}
    return round(pick(candidates), 1), {
        "anchors": [(a.isoformat(), b.isoformat(), round(sh, 1)) for a, b, sh in shifts],
        "gap_now": round(gap, 1),
        "expected_ahead": round(pick(v for _, v in ahead), 1) if ahead else None}


def rest_of_day_precip(series, now, day_end):
    amt = sum(p for t, p in zip(series["time"], series["precip"]) if now < t <= day_end and p is not None)
    pops = [p for t, p in zip(series["time"], series["pop"]) if now < t <= day_end and p is not None]
    return round(amt, 3), (max(pops) if pops else None)


# ----------------------------------------------------------------------
# One city
# ----------------------------------------------------------------------
def nbm_gfs(station, target):
    """National Blend and GFS MOS official high/low for a date (with the
    earlier-run fallback for the overnight low)."""
    out = {}
    for key, model in (("nbm", "NBS"), ("gfs", "GFS")):
        try:
            r = tf.method_mos_official_maxmin(station, model=model, target_date=target.isoformat())
            out[key] = r if not r.get("error") else {}
        except Exception:
            out[key] = {}
    return out


def blend_tomorrow(src):
    """Same weights as the nightly forecast's 'scorecard' table."""
    w = tf.REGIME_WEIGHTS_TABLES[tf.DEFAULT_REGIME_WEIGHTS]["stagnant"]
    res = {}
    for side in ("high", "low"):
        num = den = 0.0
        for key, wkey in (("nbm", "nbm"), ("gfs", "mos_gfs_nx")):
            v = (src.get(key) or {}).get(f"forecast_{side}_f")
            wt = w.get(f"{wkey}_{side}", w.get(wkey, 0.0))
            if v is not None and wt > 0:
                num += v * wt
                den += wt
        res[side] = round(num / den, 1) if den else None
    return res


def midnight_forecast(target):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "forecasts", f"{target.isoformat()}.csv")
    try:
        with open(path, newline="") as f:
            return {r["station"]: r for r in csv.DictReader(f)}
    except FileNotFoundError:
        return {}


def run_city(city, series, now, midnight_rows):
    st = city["station"]
    off = tf.std_offset_hours(st, city["lon"])
    local_std_now = now - timedelta(hours=off)
    today = local_std_now.date()
    tomorrow = today + timedelta(days=1)
    day_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc) + timedelta(hours=off)
    day_end = day_start + timedelta(days=1)

    obs = {"high_so_far": None, "low_so_far": None, "precip_so_far": None,
           "current_temp": None, "current_time": None}
    errors = []
    try:
        obs = summarize_obs(fetch_obs(st, day_start, now), day_start)
    except Exception as e:
        errors.append(f"observations: {e}")

    src_today = nbm_gfs(st, today)
    tmr_src = nbm_gfs(st, tomorrow)
    cshift = tf.LEARNED["city_shift"]
    def anchored(src, side):
        v = (src.get("nbm") or {}).get(f"forecast_{side}_f")
        return None if v is None else v + cshift.get(side, {}).get(st, 0.0)
    H = lambda h: day_start + timedelta(hours=h)   # local standard clock hour on the climate day
    hi_raw, hi_d = predict_extreme("high", series, day_start, day_end, now, obs,
                                   [(H(7), H(19), anchored(src_today, "high"))])
    lo_raw, lo_d = predict_extreme("low", series, day_start, day_end, now, obs,
                                   [(H(-5), H(8), anchored(src_today, "low")),
                                    (H(19), H(32), anchored(tmr_src, "low"))])
    # Learned lean by time of day (learn.py), never contradicting what has
    # already been observed. The raw values are what gets logged.
    hours_left = (day_end - now).total_seconds() / 3600
    b = hours_left_bucket(hours_left)
    lb = tf.LEARNED.get("live_bias") or {}
    def lean(side, v, so_far):
        if v is None:
            return None
        cfg = lb.get(side) or {}
        if cfg.get("enabled"):
            v = v + float((cfg.get("shift") or {}).get(b, 0.0))
        if so_far is not None:
            v = max(v, so_far) if side == "high" else min(v, so_far)
        return round(v, 1)
    hi = lean("high", hi_raw, obs["high_so_far"])
    lo = lean("low", lo_raw, obs["low_so_far"])
    rest_amt, rest_pop = rest_of_day_precip(series, now, day_end)
    so_far_p = obs["precip_so_far"] or 0.0

    tmr = blend_tomorrow(tmr_src)
    for side in ("high", "low"):
        if tmr[side] is not None:
            tmr[side] = round(tmr[side] + cshift.get(side, {}).get(st, 0.0), 1)
    try:
        tmr_p = tf.build_precip(st, city["lat"], city["lon"], target=tomorrow)["synthesis"]
    except Exception as e:
        tmr_p, _ = {}, errors.append(f"tomorrow precip: {e}")

    mid = midnight_rows.get(st, {})
    local_tz = ZoneInfo(DISPLAY_TZ.get(st, "UTC"))
    return {
        "city": city["name"], "station": st,
        "local_time": now.astimezone(local_tz).strftime("%-I:%M %p"),
        "hours_left": round((day_end - now).total_seconds() / 3600, 1),
        "today": {
            "date": today.isoformat(),
            "high": hi, "low": lo, "raw_high": hi_raw, "raw_low": lo_raw,
            "high_so_far": obs["high_so_far"], "low_so_far": obs["low_so_far"],
            "current_temp": obs["current_temp"],
            "current_time": obs["current_time"].astimezone(local_tz).strftime("%-I:%M %p") if obs["current_time"] else None,
            "precip_so_far": obs["precip_so_far"],
            "precip_expected": round(so_far_p + rest_amt, 2),
            "precip_chance_rest": rest_pop,
            "midnight_high": tf._to_float(mid.get("fc_high")), "midnight_low": tf._to_float(mid.get("fc_low")),
            "nbm_high": (src_today.get("nbm") or {}).get("forecast_high_f"),
            "nbm_low": (src_today.get("nbm") or {}).get("forecast_low_f"),
            "detail": {"high": hi_d, "low": lo_d},
        },
        "tomorrow": {
            "date": tomorrow.isoformat(), "high": tmr["high"], "low": tmr["low"],
            "precip": tmr_p.get("amount_in"), "precip_chance": tmr_p.get("chance_pct"),
        },
        "errors": errors,
    }


def main():
    ap = argparse.ArgumentParser(description="Hourly-updating forecast for today and tomorrow.")
    ap.add_argument("--out", default="site/latest.json")
    ap.add_argument("--log", default=None, help="append this run's predictions to a CSV")
    args = ap.parse_args()

    started = time.monotonic()
    now = datetime.now(timezone.utc)
    cities = tf.DEFAULT_CITIES
    try:
        hourly = fetch_hourly_with_retry(cities)
    except Exception as e:
        print(f"Hourly forecast unavailable: {e}", file=sys.stderr)
        hourly = [{"time": [], "temp": [], "precip": [], "pop": []} for _ in cities]

    done = {}
    for city, series in rotated(list(zip(cities, hourly)), now):
        if done and time.monotonic() - started > TIME_BUDGET_S:
            break
        off = tf.std_offset_hours(city["station"], city["lon"])
        today = (now - timedelta(hours=off)).date()
        try:
            done[city["station"]] = run_city(city, series, now, midnight_forecast(today))
        except Exception as e:
            done[city["station"]] = {"city": city["name"], "station": city["station"], "errors": [str(e)]}
        print(f"{city['name']}: done", file=sys.stderr, flush=True)
    skipped = [c for c in cities if c["station"] not in done]
    if skipped:
        print(f"::warning::Live forecast ran out of time: {len(done)} of {len(cities)} cities updated; "
              f"skipped {', '.join(c['name'] for c in skipped)}", flush=True)
    results = [done.get(c["station"]) or {"city": c["name"], "station": c["station"], "skipped": True,
                                          "errors": ["skipped: the weather servers were slow this hour"]}
               for c in cities]

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    payload = {"generated_utc": now.isoformat(timespec="seconds"),
               "generated_mt": now.astimezone(ZoneInfo("America/Denver")).strftime("%a %b %-d, %-I:%M %p MT"),
               "cities": results}
    with open(args.out, "w") as f:
        json.dump(payload, f, indent=1, default=str)

    if args.log:
        new = not os.path.exists(args.log)
        with open(args.log, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["generated_utc", "station", "target_date", "hours_left", "pred_high", "pred_low",
                        "shown_high", "shown_low",
                            "high_so_far", "low_so_far", "current_temp", "nbm_high", "nbm_low",
                            "precip_so_far", "precip_expected", "precip_chance_rest",
                            "tomorrow_high", "tomorrow_low", "tomorrow_precip", "tomorrow_chance"])
            for r in results:
                if r.get("skipped"):
                    continue
                t = r.get("today") or {}
                d = t.get("detail") or {}
                m = r.get("tomorrow") or {}
                w.writerow([payload["generated_utc"], r["station"], t.get("date"), r.get("hours_left"),
                            t.get("raw_high"), t.get("raw_low"), t.get("high"), t.get("low"),
                            t.get("high_so_far"), t.get("low_so_far"),
                            t.get("current_temp"), t.get("nbm_high"), t.get("nbm_low"),
                            t.get("precip_so_far"), t.get("precip_expected"), t.get("precip_chance_rest"),
                            m.get("high"), m.get("low"), m.get("precip"), m.get("precip_chance")])
    print(f"Wrote {args.out} ({len(done)} of {len(cities)} cities)", file=sys.stderr)


if __name__ == "__main__":
    main()
