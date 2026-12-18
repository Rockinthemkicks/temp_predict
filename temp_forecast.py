#!/usr/bin/env python3
"""
temp_forecast.py — Multi-method temperature forecasting tool

Implements the five forecasting strategies from ATMS-313 "Temperature
Forecasting Techniques", AND the course's final synthesis step (slide 38,
"How Do I Forecast?"): don't just average every method blindly -- figure out
whether the pattern is stagnant or changing, weight the methods that fit
that pattern more heavily, and treat highs and lows separately.

  1. Persistence            - tomorrow = today
  2. Delta Method           - tomorrow = today's actual + (model's day2-day1 delta)
  3. Analogous Thickness    - find an upstream point with matching 1000-500mb
                               thickness & MSLP 24h ago; use its temperature
  4. MOS Error Advection    - average today's MOS bias across one or more
                               upstream stations; apply it to tomorrow's MOS
  5. Dewpoint Method (lows) - tonight's low ~= today's afternoon dewpoint - (0-3F)

Synthesis (new): rather than a flat average, the tool
  - classifies the pattern as stagnant / moderate change / rapidly changing,
    from the Delta Method's day-over-day model change and the 500mb steering
    wind speed, and weights Persistence/Delta down (and Analogous Thickness/
    MOS Error Advection up) as the pattern gets less stagnant -- this is
    exactly the judgement call the course slides ask you to make manually;
  - discounts the Analogous Thickness point when its elevation differs a lot
    from the target's, per the course's explicit elevation caveat;
  - discounts the Dewpoint Method when tomorrow morning's forecast wind/cloud
    cover breaks its clear-sky, light-wind assumption;
  - averages MOS error across ALL upstream stations you give it, per the
    slide 28 instruction "don't just look at one station, want average."

Data sources:
  - Open-Meteo (api.open-meteo.com)            -> obs/forecast, pressure levels
  - Iowa Environmental Mesonet MOS API (IEM)    -> real NWS MOS bulletins
  - Iowa Environmental Mesonet ASOS API (IEM)   -> real station observations

No API key required for either service.

Usage:
    python3 temp_forecast.py --lat 41.98 --lon -87.90 --station KORD

    # average MOS error across several upstream stations (recommended):
    python3 temp_forecast.py --lat 41.98 --lon -87.90 --station KORD \\
        --upstream-station KOMA,KDSM,KFSD

    # run the built-in list of major US cities and print a compact table
    # of tomorrow's regime-weighted high/low for each (edit DEFAULT_CITIES
    # in this file to change the list):
    python3 temp_forecast.py --all-cities

macOS notes: run with `python3`, not `python`. If you installed Python from
python.org (not Homebrew) and get an SSL/certificate error, run
"/Applications/Python 3.x/Install Certificates.command" once, or
`pip3 install --upgrade certifi`.

See README.md for full option list and method-by-method explanation of the
assumptions baked into each forecast.
"""

import argparse
import contextlib
import io
import json
import math
import os
import re
import smtplib
import ssl
import sys
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None

import requests

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
IEM_MOS_URL = "https://mesonet.agron.iastate.edu/api/1/mos.json"
IEM_ASOS_URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"

VALID_MOS_MODELS = {"AVN", "GFS", "ETA", "NAM", "NBS", "NBE", "ECM", "LAV", "MEX"}

# Regime -> per-method confidence weight (0-1) used in the weighted synthesis.
# "analog" and "mos_error_advection" get MORE weight as the pattern becomes
# less stagnant; "persistence" gets LESS. This encodes the judgement call
# slide 38 asks the forecaster to make by hand.
REGIME_WEIGHTS = {
    "stagnant":          {"persistence": 1.0,  "delta": 1.0, "analog": 0.4,  "mos_error_advection": 0.5},
    "moderate change":   {"persistence": 0.4,  "delta": 1.0, "analog": 0.85, "mos_error_advection": 0.9},
    "rapidly changing":  {"persistence": 0.15, "delta": 0.6, "analog": 1.0,  "mos_error_advection": 1.0},
}

# Slide-derived alternative to REGIME_WEIGHTS (see backtest_accuracy.py's
# module docstring for the reasoning per method/regime). Never validated on
# held-out data -- kept here for comparison, not because it's known better.
REGIME_WEIGHTS_ALT = {
    "stagnant":          {"persistence": 1.0, "delta": 1.0,  "analog": 0.3, "mos_error_advection": 0.5},
    "moderate change":   {"persistence": 0.3, "delta": 1.0,  "analog": 1.0, "mos_error_advection": 0.8},
    "rapidly changing":  {"persistence": 0.1, "delta": 0.25, "analog": 0.5, "mos_error_advection": 1.0},
}

# Empirically fit via fit_regime_weights.py on 120 backtest days at KORD
# (Jun-Sep, GFS and NBS MOS models combined, upstream stations KRFD/KDVN/
# KMLI for MOS Error Advection), grid-searching every method's weight per
# regime -- including raw_mos, an optional 5th candidate outside the
# course's five specified methods (see method_raw_mos) -- to minimize MAE,
# then validated on a held-out slice those weights never trained on.
# Fitted MAE beat both tables above by 15-44% on that holdout, per regime:
#   moderate change: Delta 0.40 + Raw MOS 1.00 (dominant) + Analog 0.05 --
#     raw, uncorrected MOS outperformed its own bias-corrected version here.
#   rapidly changing: MOS Error Advection alone -- makes physical sense,
#     since advecting yesterday's error pattern into tomorrow is most
#     valuable exactly when the pattern is actively changing.
# "stagnant" had only 6 train days (below the 15-day reliability floor the
# fitting script uses), so it's left on REGIME_WEIGHTS unchanged rather
# than guessed at.
#
# CAUTION: single station, two MOS models, one (warm) season. This is
# real, validated evidence for KORD in summer -- it is not yet evidence
# this generalizes to other stations, terrain, or winter frontal patterns.
# Treat as an experiment to compare against, not a proven replacement,
# until backtested more broadly.
REGIME_WEIGHTS_FITTED = {
    "stagnant":          {"persistence": 1.0,  "delta": 1.0,  "analog": 0.4,  "mos_error_advection": 0.5,  "raw_mos": 0.0},
    "moderate change":   {"persistence": 0.00, "delta": 0.40, "analog": 0.05, "mos_error_advection": 0.00, "raw_mos": 1.0},
    "rapidly changing":  {"persistence": 0.00, "delta": 0.00, "analog": 0.00, "mos_error_advection": 1.0,  "raw_mos": 0.0},
}

# Fitted Nov 15 2026 from the scorecard: 40 city-days (Nov 11 + Nov 13,
# 20 cities) where every method's own number was saved and graded against
# the official NWS high/low. Each method on its own:
#                  HIGH MAE  bias     LOW MAE  bias
#   Raw MOS          2.5F   +0.4       3.6F   +3.3
#   Delta            2.7F   +0.3       3.0F   +2.2
#   Persistence      5.0F   +2.8       4.4F   +3.3
#   Analog           6.8F   -2.5       6.8F   -0.2
#   Dewpoint          --     --        6.4F   -3.0
#   old blend        3.7F              3.8F
# Analog was the least accurate method in every regime, yet "current" gave
# it the MOST weight on rapidly changing days; Raw MOS was the most
# accurate and "current" gave it zero. Grid search with each day held out
# in turn picked MOS + Delta for highs (2.4F) and MOS + Delta + a little
# Analog/Dewpoint for lows (2.8F; their opposite biases partly cancel).
# Too few days to fit each regime separately, so all three share one
# table. Keys ending in _high / _low apply to that side only.
REGIME_WEIGHTS_SCORECARD_ONE = {
    "raw_mos": 1.0,
    "delta_high": 0.75, "delta_low": 1.0,
    "persistence": 0.0,
    "analog_high": 0.1, "analog_low": 0.25,
    "mos_error_advection": 1.0,   # only runs with --upstream-station
    "dewpoint": 0.25,             # times the overnight wind/cloud confidence
}
REGIME_WEIGHTS_SCORECARD = {r: dict(REGIME_WEIGHTS_SCORECARD_ONE)
                            for r in ("stagnant", "moderate change", "rapidly changing")}

# Nov 27 2026 -- refit after the National Blend of Models (NBM) and GFS
# MOS's official max/min ("n_x") were recorded for a few nights. On the two
# graded days with them (Nov 24-25, 40 city-days), each on its own:
#                         HIGH MAE  bias    LOW MAE  bias
#   NBM                      1.8F   -0.1      1.4F   +0.3
#   GFS MOS official n_x     2.0F   +0.2      2.7F   +0.9
#   Raw MOS (3-hourly tmp)   3.0F   +0.4      3.4F   +2.5
#   Delta                    3.9F   +1.5      4.3F   +3.1
#   Nov 15 blend (emailed)   3.4F             2.8F
# NBM was best or tied for best on both days, highs and lows. Best blends,
# rounded the way the email rounds: highs = NBM + a little GFS n_x + a
# little Raw MOS (1.5F); lows = NBM + a little GFS n_x (1.4F). The older
# methods keep a token weight only so there's still a number if every MOS
# source is down. Two days is a small sample, so the previous table stays
# available as --regime-weights scorecard_nov15.
# Nov 28 2026 backtest: archived NBM + GFS MOS 00Z runs (what a midnight
# forecast uses) for Nov 2-27, graded against the official climate report,
# 500 city-days. Each alone: NBM high 1.74F / low 2.03F, GFS MOS official
# high 1.86F, Raw MOS high 2.18F / low 3.26F (+2.9 warm). Best mix:
#   highs = NBM 1 + GFS n_x 1 + Raw MOS 0.25 -> 1.46F (1.47F on held-out days;
#           the Nov 27 mix of NBM 1 + 0.25 + 0.25 scored 1.51F)
#   lows  = NBM; nothing added to it helped (2.03F). The GFS 00Z run has no
#           official low for the day it starts, so at midnight lows are NBM.
REGIME_WEIGHTS_NBM_ONE = {
    "nbm": 1.0,
    "mos_gfs_nx_high": 1.0, "mos_gfs_nx_low": 0.0,   # Dec 5: GFS lows ran +1.6F warm
    "raw_mos_high": 0.25, "raw_mos_low": 0.0,
    "delta": 0.02, "persistence": 0.0,
    "analog": 0.02, "dewpoint": 0.0,
    "mos_error_advection": 0.0,
}
REGIME_WEIGHTS_NBM = {r: dict(REGIME_WEIGHTS_NBM_ONE)
                      for r in ("stagnant", "moderate change", "rapidly changing")}

DEFAULT_REGIME_WEIGHTS = "scorecard"

REGIME_WEIGHTS_TABLES = {
    "scorecard": REGIME_WEIGHTS_NBM,
    "scorecard_nov15": REGIME_WEIGHTS_SCORECARD,
    "current": REGIME_WEIGHTS,
    "alt": REGIME_WEIGHTS_ALT,
    "fitted": REGIME_WEIGHTS_FITTED,
}

# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------


# ----------------------------------------------------------------------
# "Today" anchoring
# ----------------------------------------------------------------------
# The methods below treat "today" as a UTC day (00Z-24Z). That's fine when the
# tool runs before 00Z, but a run in the local evening (e.g. 7 PM Denver =
# 01Z the NEXT UTC day) would see a brand-new, nearly empty UTC day and
# forecast the wrong "tomorrow". effective_now() fixes this: if the UTC date
# has already rolled past the user's local calendar date, it returns 23:59Z
# of the local date instead, so "today" is the just-finished UTC day (which
# covers the full local afternoon) and "tomorrow" is the correct next day.
# Override the zone with the TEMP_FORECAST_TZ environment variable.
LOCAL_TZ_NAME = os.environ.get("TEMP_FORECAST_TZ", "America/Denver")


# A run that starts after local midnight (e.g. GitHub's scheduler delayed a
# 7 PM job by 5 hours) still belongs to the previous evening: before this
# local hour, "today" is treated as yesterday's date.
LATE_RUN_CUTOFF_HOUR = int(os.environ.get("TEMP_FORECAST_LATE_CUTOFF", "6"))


def local_today():
    """The calendar date this run belongs to, in the user's zone (default
    America/Denver). Runs between local midnight and LATE_RUN_CUTOFF_HOUR
    count as the previous day's evening run."""
    now_utc = datetime.now(timezone.utc)
    try:
        tz = ZoneInfo(LOCAL_TZ_NAME)
    except Exception:
        tz = timezone(timedelta(hours=-7))  # fixed-offset fallback (MST)
    local = now_utc.astimezone(tz)
    d = local.date()
    if local.hour < LATE_RUN_CUTOFF_HOUR:
        d -= timedelta(days=1)
    return d


def effective_now():
    """Timezone-aware UTC 'now', held back to 23:59Z of the local date when
    the UTC date has already moved ahead of it (see comment above)."""
    now_utc = datetime.now(timezone.utc)
    ldate = local_today()
    if now_utc.date() > ldate:
        return datetime.combine(ldate, datetime.min.time(), tzinfo=timezone.utc) \
            + timedelta(hours=23, minutes=59)
    return now_utc


def c_to_f(c):
    if c is None:
        return None
    return c * 9.0 / 5.0 + 32.0


def kmh_to_mph(v):
    if v is None:
        return None
    return v * 0.621371


def destination_point(lat, lon, bearing_deg, distance_km):
    """Given a start point, a bearing (degrees, meteorological convention:
    direction the wind is blowing FROM), and a distance, return the lat/lon
    of the point that lies in that direction. This is how we build
    'upstream' search candidates for the analogous-thickness technique."""
    R = 6371.0088
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)
    brng = math.radians(bearing_deg)
    d_r = distance_km / R
    lat2 = math.asin(
        math.sin(lat1) * math.cos(d_r) + math.cos(lat1) * math.sin(d_r) * math.cos(brng)
    )
    lon2 = lon1 + math.atan2(
        math.sin(brng) * math.sin(d_r) * math.cos(lat1),
        math.cos(d_r) - math.sin(lat1) * math.sin(lat2),
    )
    return math.degrees(lat2), math.degrees(lon2)


def local_hour_to_utc(local_solar_hour, lon):
    """UTC hour at which a place at longitude `lon` reaches the given local
    solar hour (15 = mid-afternoon, near the daily high; 6 = around dawn,
    near the daily low)."""
    return int(round(local_solar_hour - lon / 15.0)) % 24


# Added Nov 2026: Analogous Thickness used to sample 18Z for the high and
# 12Z for the low in EVERY city. 18Z is 1 PM in New York but only 10 AM in
# Los Angeles, so in the West it read a mid-morning temperature as the day's
# high. The scorecard showed exactly that: highs ran ~4F too cold overall,
# 6-9F too cold in LA/Phoenix/Las Vegas/Denver, and worst on "rapidly
# changing" days, when this method gets the most weight. "auto" now picks
# each city's own local mid-afternoon and dawn hours.
ANALOG_HIGH_LOCAL_HOUR = 15
ANALOG_LOW_LOCAL_HOUR = 6


def resolve_valid_hours(valid_hour, low_valid_hour, lon):
    hi = local_hour_to_utc(ANALOG_HIGH_LOCAL_HOUR, lon) if valid_hour in (None, "auto") else int(valid_hour)
    lo = local_hour_to_utc(ANALOG_LOW_LOCAL_HOUR, lon) if low_valid_hour in (None, "auto") else int(low_valid_hour)
    return hi, lo


def nearest_index(times, target_dt):
    """Index into an hourly ISO-8601 time list closest to target_dt.

    Open-Meteo returns naive timestamps (e.g. '2026-09-03T00:00') that
    represent the requested timezone (UTC in this tool), so target_dt must
    also be a naive UTC datetime -- never timezone-aware -- or the
    subtraction below raises TypeError."""
    best_i, best_diff = 0, None
    for i, t in enumerate(times):
        tt = datetime.fromisoformat(t)
        diff = abs((tt - target_dt).total_seconds())
        if best_diff is None or diff < best_diff:
            best_diff = diff
            best_i = i
    return best_i


# ----------------------------------------------------------------------
# HTTP with retries
# ----------------------------------------------------------------------
# Added Nov 2026 after the scorecard showed ~11% of highs coming back n/a:
# Iowa Mesonet answered "429 Too Many Requests" (the batch was hitting it
# several times per city within seconds) and Open-Meteo occasionally timed
# out. Every request now goes through http_get(), which spaces out calls to
# Iowa Mesonet and retries 429/5xx/timeouts with growing waits.

import time as _time

_IEM_MIN_INTERVAL_S = float(os.environ.get("TEMP_FORECAST_IEM_INTERVAL", "1.2"))
_last_iem_call = [0.0]

# Nov 15 2026: the Nov 11 run was cancelled at GitHub's 25-minute limit
# because a slow server made each affected city wait ~3 minutes through
# retries. Retries now draw from one shared budget for the whole run; once
# it's spent, a failing call fails at once (that method shows n/a) so the
# email still goes out on time.
RETRY_BUDGET_S = float(os.environ.get("TEMP_FORECAST_RETRY_BUDGET", "240"))
_retry_spent = [0.0]


_host_failures = {}
_host_paused_until = {}
HOST_FAILURE_LIMIT = 4   # consecutive failed calls before a host is paused
HOST_PAUSE_S = 90        # how long to leave it alone before trying again
# Nov 23 2026: this used to skip a failing host for the REST of the run. On
# nights when Open-Meteo stalled for a couple of minutes, every city after
# the stall lost Delta and Analog (11 of 20 cities on Nov 20 and Nov 21),
# and those city-days missed by ~0.2F more. Open-Meteo usually recovers
# within a minute or two, so the host is now paused briefly instead, and
# run_all_cities() makes a second pass for any city still missing them.


def http_get(url, params, timeout=20, retries=3):
    from urllib.parse import urlparse
    host = urlparse(url).netloc
    if _time.monotonic() < _host_paused_until.get(host, 0.0):
        raise RuntimeError(f"{host} kept failing just now; paused for {HOST_PAUSE_S:.0f}s")
    try:
        r = _http_get_with_retries(url, params, timeout, retries)
    except Exception:
        _host_failures[host] = _host_failures.get(host, 0) + 1
        if _host_failures[host] >= HOST_FAILURE_LIMIT:
            _host_paused_until[host] = _time.monotonic() + HOST_PAUSE_S
            _host_failures[host] = 0
        raise
    _host_failures[host] = 0
    return r


def _http_get_with_retries(url, params, timeout, retries):
    is_iem = "iastate.edu" in url
    wait = 3.0
    for attempt in range(retries):
        if attempt > 0 and _retry_spent[0] >= RETRY_BUDGET_S:
            raise RuntimeError(f"retry time budget used up; skipped retrying {url}")
        t0 = _time.monotonic()
        if is_iem:
            gap = _time.monotonic() - _last_iem_call[0]
            if gap < _IEM_MIN_INTERVAL_S:
                _time.sleep(_IEM_MIN_INTERVAL_S - gap)
            _last_iem_call[0] = _time.monotonic()
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                retry_after = r.headers.get("Retry-After", "")
                _time.sleep(min(float(retry_after), 30) if retry_after.isdigit() else wait)
                wait *= 2
                _retry_spent[0] += _time.monotonic() - t0
                continue
            r.raise_for_status()
            return r
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if attempt < retries - 1:
                _time.sleep(wait)
                wait *= 2
                _retry_spent[0] += _time.monotonic() - t0
                continue
            raise


# ----------------------------------------------------------------------
# Open-Meteo access
# ----------------------------------------------------------------------


def fetch_open_meteo(lat, lon, hourly_vars, past_days=2, forecast_days=3,
                      model=None, timezone_mode="UTC"):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(hourly_vars),
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": timezone_mode,
    }
    if model:
        params["models"] = model
    r = http_get(OPEN_METEO_URL, params, timeout=25)
    r.raise_for_status()
    return r.json()


def fetch_open_meteo_multi(lat_list, lon_list, hourly_vars, past_days=1,
                            forecast_days=2, timezone_mode="UTC"):
    """Batch request: Open-Meteo accepts comma-separated lat/lon lists and
    returns one result object per location (a list if >1 location)."""
    params = {
        "latitude": ",".join(f"{v:.4f}" for v in lat_list),
        "longitude": ",".join(f"{v:.4f}" for v in lon_list),
        "hourly": ",".join(hourly_vars),
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": timezone_mode,
    }
    r = http_get(OPEN_METEO_URL, params, timeout=40)
    r.raise_for_status()
    data = r.json()
    if isinstance(data, dict):
        data = [data]
    return data


def fetch_daily_maxmin(lat, lon, model=None):
    """Today's and tomorrow's model-forecast daily high/low, from the same
    run -- used by the Delta Method."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min",
        "past_days": 1,
        "forecast_days": 3,
        "timezone": "auto",
    }
    if model:
        params["models"] = model
    r = http_get(OPEN_METEO_URL, params, timeout=25)
    r.raise_for_status()
    return r.json()["daily"]


def fetch_overnight_conditions(lat, lon):
    """Rough proxy for tonight's radiative-cooling conditions, used to weight
    the Dewpoint Method: average wind speed & cloud cover over a fixed UTC
    window (03Z-12Z tomorrow) that covers early-morning hours for most of the
    continental US. This is a coarse stand-in for the station's actual local
    pre-dawn window, in keeping with the rest of the tool's UTC-based
    simplification (see nearest_index docstring)."""
    data = fetch_open_meteo(lat, lon, ["wind_speed_10m", "cloud_cover"],
                             past_days=0, forecast_days=2, timezone_mode="UTC")
    h = data["hourly"]
    now = effective_now().replace(tzinfo=None)
    tomorrow = now.date() + timedelta(days=1)
    win_start = datetime.combine(tomorrow, datetime.min.time()) + timedelta(hours=3)
    win_end = datetime.combine(tomorrow, datetime.min.time()) + timedelta(hours=12)
    winds, clouds = [], []
    for i, t in enumerate(h["time"]):
        tt = datetime.fromisoformat(t)
        if win_start <= tt <= win_end:
            if h["wind_speed_10m"][i] is not None:
                winds.append(h["wind_speed_10m"][i])
            if h["cloud_cover"][i] is not None:
                clouds.append(h["cloud_cover"][i])
    if not winds or not clouds:
        return None
    avg_wind_kmh = sum(winds) / len(winds)
    avg_cloud_pct = sum(clouds) / len(clouds)
    return {
        "avg_wind_speed_mph": round(kmh_to_mph(avg_wind_kmh), 1),
        "avg_cloud_cover_pct": round(avg_cloud_pct, 0),
        "window_utc": f"{win_start.isoformat()}Z - {win_end.isoformat()}Z",
    }


# ----------------------------------------------------------------------
# IEM ASOS (real station observations) access
# ----------------------------------------------------------------------


_ASOS_CACHE = {}


def fetch_asos_today(station, tz_offset_hours=0):
    """Cached wrapper: Persistence, Delta, Dewpoint and MOS Error Advection
    all need the same obs, so fetch each station once per run."""
    key = (station, effective_now().strftime("%Y-%m-%dT%H"))
    if key not in _ASOS_CACHE:
        _ASOS_CACHE[key] = _fetch_asos_today_uncached(station)
    return _ASOS_CACHE[key]


def _fetch_asos_today_uncached(station):
    """Pull today's raw hourly temperature/dewpoint obs for a station so we
    can compute an actual (not model-analysis) high/low and afternoon
    dewpoint. tz_offset_hours lets you request 'local day' instead of UTC
    day; left at 0 (UTC day) by default since that's unambiguous."""
    now = effective_now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    params = {
        "station": station,
        "data": "tmpf,dwpf",
        "year1": start.year, "month1": start.month, "day1": start.day,
        "hour1": 0, "minute1": 0,
        "year2": now.year, "month2": now.month, "day2": now.day,
        "hour2": now.hour, "minute2": now.minute,
        "tz": "UTC",
        "format": "onlycomma",
        "latlon": "no",
        "missing": "M",
        "trace": "T",
    }
    r = http_get(IEM_ASOS_URL, params, timeout=25)
    lines = [ln for ln in r.text.strip().splitlines()
             if ln and not ln.startswith("station") and not ln.startswith("#")]
    temps, dewpoints = [], []
    for ln in lines:
        parts = ln.split(",")
        if len(parts) < 4:
            continue
        _, valid, tmpf, dwpf = parts[0], parts[1], parts[2], parts[3]
        try:
            if tmpf not in ("M", ""):
                temps.append((valid, float(tmpf)))
        except ValueError:
            pass
        try:
            if dwpf not in ("M", ""):
                dewpoints.append((valid, float(dwpf)))
        except ValueError:
            pass
    return temps, dewpoints


def todays_actual_high_low(station):
    temps, _ = fetch_asos_today(station)
    if not temps:
        return None, None
    vals = [t[1] for t in temps]
    return max(vals), min(vals)


def afternoon_dewpoint(station):
    """Max dewpoint between 15Z-21Z today, a reasonable proxy for the
    afternoon max dewpoint used in the dewpoint/low-temperature method."""
    _, dewpoints = fetch_asos_today(station)
    afternoon = []
    for valid, val in dewpoints:
        try:
            hour = int(valid.split(" ")[1].split(":")[0])
        except (IndexError, ValueError):
            continue
        if 15 <= hour <= 21:
            afternoon.append(val)
    if afternoon:
        return max(afternoon)
    # fall back to the day's max dewpoint if nothing in the afternoon window
    return max((v for _, v in dewpoints), default=None)


# ----------------------------------------------------------------------
# IEM MOS access
# ----------------------------------------------------------------------


_MOS_CACHE = {}


def fetch_mos(station, model="GFS", runtime=None):
    if model.upper() not in VALID_MOS_MODELS:
        raise ValueError(f"MOS model must be one of {sorted(VALID_MOS_MODELS)}")
    params = {"station": station, "model": model.upper()}
    if runtime:
        params["runtime"] = runtime
    key = (station, model.upper(), runtime)
    if key not in _MOS_CACHE:
        _MOS_CACHE[key] = http_get(IEM_MOS_URL, params, timeout=25).json()
    return _MOS_CACHE[key]


def mos_tmax_tmin_for_date(mos_json, date_str):
    """Pull the MOS tmp/n_x max & min style fields for a given local date
    (YYYY-MM-DD) out of an IEM mos.json payload. IEM stores raw MOS fields;
    'tmp' is the hourly temperature guidance, so day max/min is derived
    across that date's rows."""
    rows = [r for r in mos_json.get("data", []) if r.get("ftime", "").startswith(date_str)]
    temps = [r["tmp"] for r in rows if r.get("tmp") is not None]
    if not temps:
        return None, None
    return max(temps), min(temps)


# ----------------------------------------------------------------------
# Method 1: Persistence
# ----------------------------------------------------------------------


def method_persistence(station):
    hi, lo = todays_actual_high_low(station)
    return {
        "method": "Persistence",
        "forecast_high_f": hi,
        "forecast_low_f": lo,
        "basis": "Today's actual high/low so far, carried unchanged to tomorrow.",
        "caveat": ("Only appropriate for a stagnant pattern: negligible temperature "
                   "advection, similar cloud/snow cover expected tomorrow. If today's "
                   "obs are incomplete (run before end of day), the high/low shown may "
                   "still rise/fall further."),
    }


# ----------------------------------------------------------------------
# Method 2: Delta Method
# ----------------------------------------------------------------------


def method_delta(lat, lon, station, model=None):
    daily = fetch_daily_maxmin(lat, lon, model=model)
    if len(daily["time"]) < 2:
        raise RuntimeError("Not enough model days returned for delta method")
    # Pick "today" by date (not by position) so a late-running job still
    # compares the right two days.
    anchor = effective_now().date().isoformat()
    i = daily["time"].index(anchor) if anchor in daily["time"] else 0
    if i + 1 >= len(daily["time"]):
        i = 0
    today_model_hi, tomorrow_model_hi = daily["temperature_2m_max"][i], daily["temperature_2m_max"][i + 1]
    today_model_lo, tomorrow_model_lo = daily["temperature_2m_min"][i], daily["temperature_2m_min"][i + 1]
    delta_hi = tomorrow_model_hi - today_model_hi
    delta_lo = tomorrow_model_lo - today_model_lo

    actual_hi, actual_lo = todays_actual_high_low(station)
    forecast_hi = forecast_lo = None
    if actual_hi is not None:
        forecast_hi = actual_hi + delta_hi
    if actual_lo is not None:
        forecast_lo = actual_lo + delta_lo

    return {
        "method": "Delta Method",
        "model": model or "best-match (Open-Meteo default blend)",
        "model_delta_high_f": round(delta_hi, 1),
        "model_delta_low_f": round(delta_lo, 1),
        "todays_actual_high_f": actual_hi,
        "todays_actual_low_f": actual_lo,
        "forecast_high_f": round(forecast_hi, 1) if forecast_hi is not None else None,
        "forecast_low_f": round(forecast_lo, 1) if forecast_lo is not None else None,
        "basis": ("Same model run's forecast change from today->tomorrow, applied to "
                   "today's ACTUAL high/low (not the model's forecast for today)."),
        "caveat": ("Only valid if weather conditions are reasonably similar today vs. "
                   "tomorrow (same regime, cloud cover, snow cover). Avoid across "
                   "frontal passages or big airmass changes."),
    }


# ----------------------------------------------------------------------
# Method 3: Analogous Thickness
# ----------------------------------------------------------------------

THICKNESS_VARS = [
    "geopotential_height_1000hPa",
    "geopotential_height_500hPa",
    "pressure_msl",
    "wind_direction_500hPa",
    "wind_speed_500hPa",
    "temperature_2m",
]


def find_upstream_analog(lat, lon, valid_hour_utc, search_distances_km=(150, 300, 450, 600, 800, 1000, 1300)):
    """
    Core of the Analogous Thickness Technique:
      1. Get target's FORECAST 1000-500mb thickness & MSLP at tomorrow's
         valid_hour_utc, and the steering (500mb) wind direction/speed right now.
      2. Walk upstream along that wind direction at several distances.
      3. At each candidate point, get today's (24h earlier) thickness/MSLP
         at the same hour, plus its elevation.
      4. Whichever candidate's (thickness, MSLP) most closely matches the
         target's forecast tomorrow is the analog point -- its temperature
         today at that hour becomes the analog forecast for the target
         tomorrow.
    Elevation and steering wind speed are carried back so the caller can
    discount the result per the course's explicit "not well suited for
    different elevations" caveat, and so the synthesis step can gauge
    advection strength for the pattern-regime classification.
    """
    # All datetimes here are naive-UTC on purpose (see nearest_index docstring).
    now = effective_now().replace(tzinfo=None)
    target_date = now.date()
    tomorrow_valid = datetime.combine(target_date, datetime.min.time()) \
        + timedelta(days=1, hours=valid_hour_utc)
    today_same_hour = tomorrow_valid - timedelta(days=1)

    home = fetch_open_meteo(lat, lon, THICKNESS_VARS, past_days=1, forecast_days=2,
                             timezone_mode="UTC")
    h = home["hourly"]
    home_elevation = home.get("elevation")
    idx_tomorrow = nearest_index(h["time"], tomorrow_valid)
    idx_now = nearest_index(h["time"], now)

    target_thick = h["geopotential_height_500hPa"][idx_tomorrow] - h["geopotential_height_1000hPa"][idx_tomorrow]
    target_mslp = h["pressure_msl"][idx_tomorrow]
    steering_dir = h["wind_direction_500hPa"][idx_now]  # direction wind is FROM, right now
    steering_speed = h["wind_speed_500hPa"][idx_now]    # km/h, Open-Meteo default unit

    if target_thick is None or target_mslp is None or steering_dir is None:
        raise RuntimeError("Open-Meteo did not return complete pressure-level data for this location/model.")

    cand_lats, cand_lons, cand_dists = [], [], []
    for dist in search_distances_km:
        clat, clon = destination_point(lat, lon, steering_dir, dist)
        cand_lats.append(clat)
        cand_lons.append(clon)
        cand_dists.append(dist)

    batch = fetch_open_meteo_multi(cand_lats, cand_lons, THICKNESS_VARS,
                                    past_days=1, forecast_days=1, timezone_mode="UTC")

    best = None
    for i, loc in enumerate(batch):
        hh = loc["hourly"]
        idx = nearest_index(hh["time"], today_same_hour)
        thick = hh["geopotential_height_500hPa"][idx] - hh["geopotential_height_1000hPa"][idx]
        mslp = hh["pressure_msl"][idx]
        temp = hh["temperature_2m"][idx]
        if thick is None or mslp is None or temp is None:
            continue
        # Normalize the two error terms roughly onto the same scale before
        # combining: ~1 dam of thickness and ~1 hPa of MSLP are comparable
        # in significance for this purpose.
        score = abs(thick - target_thick) + abs(mslp - target_mslp)
        record = {
            "distance_km": cand_dists[i],
            "lat": round(cand_lats[i], 3),
            "lon": round(cand_lons[i], 3),
            "elevation_m": loc.get("elevation"),
            "thickness_gpm": round(thick, 1),
            "mslp_hpa": round(mslp, 1),
            "temp_f": round(c_to_f(temp), 1),
            "score": round(score, 2),
        }
        if best is None or score < best["score"]:
            best = record

    return {
        "target_forecast_thickness_gpm": round(target_thick, 1),
        "target_forecast_mslp_hpa": round(target_mslp, 1),
        "steering_direction_from_deg": round(steering_dir, 0),
        "steering_speed_kmh": round(steering_speed, 1) if steering_speed is not None else None,
        "home_elevation_m": home_elevation,
        "tomorrow_valid_utc": tomorrow_valid.isoformat() + "Z",
        "today_analog_valid_utc": today_same_hour.isoformat() + "Z",
        "best_analog": best,
    }


# Confidence discount for how far upstream the search had to go to find a
# match. Added after backtesting (30 days, KORD) found Analog's error
# growing with pick distance even on days where elevation was well-matched:
#   <=450 km:  mean error -1.9F, MAE 3.9F   (roughly half the search's picks)
#   600-800km: mean error -3.8F, MAE 4.3F
#   >=1000km:  mean error -5.8F, MAE 5.8F
# The mechanism wasn't pinned down (tested and ruled out: search maxing out
# the distance grid; tested but inconclusive either way: urban/rural land
# cover via reverse geocoding, which mostly returned uninformative county-
# level labels rather than real land-use data) -- but the distance
# correlation itself held up across two independent backtest runs with
# real sample size, so it's used here as an empirical discount regardless
# of cause. Thresholds follow the search grid's own distance steps (see
# DEFAULT_ANALOG_DISTANCES_KM-equivalent search_distances_km above).
DISTANCE_CONFIDENCE_NEAR_KM = 450
DISTANCE_CONFIDENCE_MID_KM = 800


def method_analogous_thickness(lat, lon, valid_hour_utc=18, role="high"):
    result = find_upstream_analog(lat, lon, valid_hour_utc)
    best = result["best_analog"]

    elevation_diff = None
    elev_confidence_mult = 1.0
    elev_note = None
    if best and result.get("home_elevation_m") is not None and best.get("elevation_m") is not None:
        elevation_diff = abs(result["home_elevation_m"] - best["elevation_m"])
        if elevation_diff > 600:
            elev_confidence_mult = 0.25
            elev_note = (f"Analog point is {round(elevation_diff)} m different in elevation -- "
                         "the course explicitly flags this technique as unreliable across large "
                         "elevation differences, so this result is heavily discounted.")
        elif elevation_diff > 300:
            elev_confidence_mult = 0.5
            elev_note = (f"Analog point is {round(elevation_diff)} m different in elevation -- "
                         "moderately discounted per the technique's elevation caveat.")
        else:
            elev_note = f"Analog point elevation is close to target ({round(elevation_diff)} m diff) -- no discount applied."

    distance_confidence_mult = 1.0
    distance_note = None
    if best and best.get("distance_km") is not None:
        dist = best["distance_km"]
        if dist > DISTANCE_CONFIDENCE_MID_KM:
            distance_confidence_mult = 0.25
            distance_note = (f"Analog point is {dist} km upstream -- backtesting found accuracy "
                             "degrades substantially past ~800 km, so this result is heavily discounted.")
        elif dist > DISTANCE_CONFIDENCE_NEAR_KM:
            distance_confidence_mult = 0.5
            distance_note = (f"Analog point is {dist} km upstream -- backtesting found accuracy "
                             "degrading noticeably beyond ~450 km, so this result is moderately discounted.")
        else:
            distance_note = f"Analog point is {dist} km upstream -- within the range backtesting found reliable, no discount applied."

    confidence_mult = elev_confidence_mult * distance_confidence_mult

    label = "Analogous Thickness (High, ~18Z)" if role == "high" else "Analogous Thickness (Low, ~12Z)"

    return {
        "method": label,
        "role": role,
        "valid_time_utc": result["tomorrow_valid_utc"],
        "target_forecast_thickness_gpm": result["target_forecast_thickness_gpm"],
        "target_forecast_mslp_hpa": result["target_forecast_mslp_hpa"],
        "steering_wind_from_deg": result["steering_direction_from_deg"],
        "steering_wind_speed_kmh": result["steering_speed_kmh"],
        "analog_point": best,
        "elevation_diff_m": round(elevation_diff) if elevation_diff is not None else None,
        "elevation_confidence_multiplier": elev_confidence_mult,
        "elevation_note": elev_note,
        "distance_confidence_multiplier": distance_confidence_mult,
        "distance_note": distance_note,
        "confidence_multiplier": confidence_mult,
        "forecast_temp_f": best["temp_f"] if best else None,
        "basis": ("Upstream point (along current 500mb steering flow) whose thickness "
                   "and MSLP today most closely match the target's forecast thickness/"
                   "MSLP at the same clock hour tomorrow; that point's current "
                   "temperature is used as the analog forecast. Run at ~18Z for the "
                   "high and ~12Z for the low, per the course's guidance on which "
                   "check-time to use for each (slide 26)."),
        "caveat": ("Approximate: assumes similar cloud/snow cover, and only searches "
                   "along a single bearing at coarse distance steps. Best in moderate, "
                   "steady advection regimes -- avoid near rapidly strengthening/"
                   "weakening systems. Elevation mismatch (see elevation_note) and pick "
                   "distance (see distance_note) are both now factored into the "
                   "confidence weighting used in the final synthesis."),
    }


# ----------------------------------------------------------------------
# Method 4a: Raw MOS (NOT one of the course's five specified methods)
# ----------------------------------------------------------------------


def method_raw_mos(station, model="GFS", target_date=None):
    """Uncorrected MOS guidance for the target station -- no upstream
    stations, no bias correction, just the model's own MOS bulletin.

    This is NOT one of the course's five specified methods. It's included
    as an optional 5th synthesis contributor after backtesting (120 days
    across two MOS models at KORD, see fit_regime_weights.py --include-raw-
    mos) found it earning real, holdout-validated weight in some pattern
    regimes -- including regimes where it beat its own bias-corrected
    version (MOS Error Advection). It only affects the synthesis when the
    active REGIME_WEIGHTS table gives it nonzero weight for the current
    regime; REGIME_WEIGHTS and REGIME_WEIGHTS_ALT both omit it entirely
    (defaulting to 0 -- see synthesize_forecast's w_for), so this changes
    nothing unless --regime-weights fitted is selected."""
    tomorrow = effective_now().date() + timedelta(days=1)
    if target_date is None:
        target_date = tomorrow.isoformat()

    try:
        mos = fetch_mos(station, model=model)
        hi, lo = mos_tmax_tmin_for_date(mos, target_date)
    except Exception as e:
        return {"method": "Raw MOS", "model": model, "error": str(e)}

    if hi is None:
        return {"method": "Raw MOS", "model": model,
                "error": f"No {model} MOS data available for {target_date}."}

    return {
        "method": "Raw MOS", "model": model,
        "forecast_high_f": hi, "forecast_low_f": lo,
        "basis": f"Uncorrected {model} MOS guidance for {target_date}, taken directly with no "
                 "bias correction and no upstream-station comparison.",
        "caveat": ("Not one of the course's five specified methods -- included only because "
                   "backtesting found it earns real weight in some pattern regimes, sometimes "
                   "outperforming its own bias-corrected version (MOS Error Advection). Has no "
                   "effect unless the active regime-weights table gives it nonzero weight."),
    }


# ----------------------------------------------------------------------
# Shadow methods (recorded for the scorecard, NOT used in the blend yet)
# ----------------------------------------------------------------------
# Nov 23 2026: Raw MOS above takes the max/min of MOS's 3-hourly "tmp"
# values over the UTC calendar day. Sampling every 3 hours misses the true
# peak and bottom of the day, which fits the scorecard: Raw MOS lows run
# ~3F warm. MOS also publishes an official max/min ("n_x"; "txn" in the
# National Blend of Models) for the local daytime (7 AM-7 PM) and overnight
# (7 PM-8 AM) periods, in the rows valid at 00Z (max) and 12Z (min).
# These are saved nightly so the next tune-up can grade them against the
# official NWS numbers before giving them any weight.

# Nov 27 2026: graded and promoted into the blend (see REGIME_WEIGHTS_NBM).
# NAM MOS returned no data from IEM on any night, so it was dropped.
SHADOW_MOS_MODELS = {"mos_gfs_nx": "GFS", "nbm": "NBS"}
_logged_mos_fields = set()


def _pick(row, *names):
    for n in names:
        for k in (n, n.upper()):
            v = row.get(k)
            if v not in (None, "", "M"):
                try:
                    return float(v)
                except (TypeError, ValueError):
                    pass
    return None


def _maxmin_from_rows(data, target):
    max_ftime = f"{target + timedelta(days=1)} 00:00"
    min_ftime = f"{target} 12:00"
    hi = lo = None
    for r in data:
        ft = str(r.get("ftime", "")).replace("T", " ")[:16]
        if ft == max_ftime:
            hi = _pick(r, "n_x", "txn", "x_n", "tmax")
        elif ft == min_ftime:
            lo = _pick(r, "n_x", "txn", "x_n", "tmin")
    return hi, lo


def _fallback_runtimes(model, target):
    """Earlier model runs that still contain the target day's overnight low.
    Dec 5 2026: at midnight the newest NBM run on IEM often starts AFTER the
    overnight low period began, so it leaves the low out (the Blend's low
    was missing on 81 of 140 city-days Nov 29-Dec 4, and lows fell back to
    weaker methods: 3.5F average miss instead of ~2.0F). The GFS 00Z run
    never has it. The run from 00Z on the target day (NBM) or 18Z the day
    before (GFS) does."""
    base = datetime(target.year, target.month, target.day, tzinfo=timezone.utc)
    hours = (0, -6, -12) if model.upper() == "NBS" else (-6, -12)
    return [(base + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%MZ") for h in hours]


def method_mos_official_maxmin(station, model="GFS", target_date=None):
    label = f"{model} MOS official max/min"
    target = (datetime.strptime(target_date, "%Y-%m-%d").date() if target_date
              else effective_now().date() + timedelta(days=1))
    mos = fetch_mos(station, model=model)
    data = mos.get("data", [])
    if data and model not in _logged_mos_fields:
        _logged_mos_fields.add(model)
        print(f"[{model} MOS fields] {sorted(data[0].keys())}", file=sys.stderr, flush=True)
    hi, lo = _maxmin_from_rows(data, target)
    used = {"high": "latest" if hi is not None else None, "low": "latest" if lo is not None else None}
    if hi is None or lo is None:
        for rt in _fallback_runtimes(model, target):
            try:
                fhi, flo = _maxmin_from_rows(fetch_mos(station, model=model, runtime=rt).get("data", []), target)
            except Exception:
                continue
            if hi is None and fhi is not None:
                hi, used["high"] = fhi, rt
            if lo is None and flo is not None:
                lo, used["low"] = flo, rt
            if hi is not None and lo is not None:
                break
    if hi is None and lo is None:
        return {"method": label, "error": f"no max/min rows for {target}"}
    if model.upper() == "NBS":
        label = "National Blend of Models"
    # Tonight's overnight minimum (the period ending 12Z the NEXT day), from
    # the same run. Dec 8 2026: when a cold front arrives in the evening the
    # official low comes just before midnight, not in the morning; the
    # morning-only minimum then runs ~5F warm. See LATE_LOW below.
    try:
        next_lo = _maxmin_from_rows(data, target + timedelta(days=1))[1]
    except Exception:
        next_lo = None
    return {"method": label, "forecast_high_f": hi, "forecast_low_f": lo, "runs_used": used,
            "next_low_f": next_lo}


# ----------------------------------------------------------------------
# Precipitation (added Nov 27 2026)
# ----------------------------------------------------------------------
# Forecasts tomorrow's total precipitation (inches, liquid equivalent --
# melted snow counts) and the chance of measurable precipitation (0.01"+),
# for the same calendar day the official NWS Daily Climate Report uses:
# midnight to midnight LOCAL STANDARD TIME, all year.
#
# Three sources, all already used elsewhere in this script:
#   - National Blend of Models (IEM "NBS"): 6-hour amounts in hundredths of
#     an inch (q06 = 46 means 0.46") and 6/12-hour chances (p06, p12).
#   - GFS MOS: 6-hour amounts as CATEGORIES (q06 = 0 none, 1 = 0.01-0.09",
#     2 = 0.10-0.24", 3 = 0.25-0.49", 4 = 0.50-0.99", 5 = 1.00-1.99",
#     6 = 2.00"+) and 6/12-hour chances.
#   - Open-Meteo: daily precipitation_sum and precipitation_probability_max.
# MOS 6-hour periods end at 00/06/12/18Z, which don't line up exactly with
# local midnight, so each period's amount is counted in proportion to how
# much of it falls inside the local day.
#
# Starting weights favor NBM (the source that won on temperature); they're
# meant to be refit from the scorecard once enough wet days are graded.

# Hours behind UTC in local STANDARD time (what the climate report uses).
CITY_STD_UTC_OFFSET = {
    "KLAX": 8, "KSFO": 8, "KSEA": 8, "KLAS": 8, "KPHX": 7, "KDEN": 7,
    "KDFW": 6, "KAUS": 6, "KIAH": 6, "KSAT": 6, "KOKC": 6, "KMSP": 6,
    "KORD": 6, "KMSY": 6, "KMDW": 6, "KHOU": 6,
    "KNYC": 5, "KEWR": 5, "KPHL": 5, "KDCA": 5, "KBOS": 5, "KATL": 5, "KMIA": 5,
}

GFS_QPF_CATEGORY_INCHES = {0: 0.0, 1: 0.04, 2: 0.17, 3: 0.37, 4: 0.72, 5: 1.4, 6: 2.5}

# Nov 28 2026 backtest (494 city-days, 129 wet, Nov 2-27, 00Z runs):
#   NBM:     rain/no-rain right 90%, amount miss 0.074" (wet days 0.26"), but
#            its total ran 22% under what fell (mostly a few big storms)
#   GFS MOS: rain/no-rain right 92%, better-calibrated chances, amount miss
#            0.092" (wet days 0.34")
# Best: amounts = NBM + a little GFS (0.073"); chances = NBM + GFS equally
# (Brier 0.057 vs 0.066 for NBM alone). Scaling amounts up to match the
# total made everyday misses worse, so amounts are not scaled. Open-Meteo
# couldn't be backtested (no archive of its forecasts at this lead time),
# so it gets a small weight until the scorecard has graded it.
PRECIP_WEIGHTS = {
    "amount": {"nbm": 1.0, "gfs_mos": 0.25, "open_meteo": 0.25},
    "chance": {"nbm": 1.0, "gfs_mos": 0.5, "open_meteo": 2.0},
}
# Dec 5 2026 (first live week, 133 graded city-days, 36 wet): Open-Meteo's
# chance was the best calibrated (Brier 0.057 vs 0.097 NBM, 0.095 GFS), so
# chance now leans on it: Brier 0.082 -> 0.056, rain/no-rain right 119 -> 126
# of 133. Amount weights unchanged (refits did worse on held-out days).


def std_offset_hours(station, lon):
    return CITY_STD_UTC_OFFSET.get(station, int(round(-lon / 15.0)))


def _local_day_window_utc(target, offset_h):
    start = datetime(target.year, target.month, target.day, tzinfo=timezone.utc) + timedelta(hours=offset_h)
    return start, start + timedelta(days=1)


def _mos_precip_for_day(rows, target, offset_h, amount_from_row):
    """Sum 6-hour MOS amounts over the local day (pro-rated at the edges)
    and take the highest 12-hour chance that overlaps it."""
    win_start, win_end = _local_day_window_utc(target, offset_h)
    total, covered, chances = 0.0, 0.0, []
    for r in rows:
        try:
            end = datetime.strptime(str(r.get("ftime"))[:16].replace("T", " "), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        for hours, chance_key in ((6, "p06"), (12, "p12")):
            start = end - timedelta(hours=hours)
            overlap = (min(end, win_end) - max(start, win_start)).total_seconds() / 3600.0
            if overlap <= 0:
                continue
            if hours == 6:
                amt = amount_from_row(r)
                if amt is not None:
                    total += amt * overlap / 6.0
                    covered += overlap
            c = _pick(r, chance_key)
            if c is not None:
                chances.append(c)
    if covered < 18:  # less than 3/4 of the day has 6-hour amounts
        return None, (max(chances) if chances else None)
    return round(total * 24.0 / covered, 3), (max(chances) if chances else None)


def method_precip_nbm(station, lon, target):
    rows = fetch_mos(station, model="NBS").get("data", [])
    def amt(r):
        q = _pick(r, "q06")
        return None if q is None else q / 100.0
    a, c = _mos_precip_for_day(rows, target, std_offset_hours(station, lon), amt)
    if a is None and c is None:
        return {"method": "National Blend of Models (precip)", "error": f"no 6-hour periods for {target}"}
    return {"method": "National Blend of Models (precip)", "amount_in": a, "chance_pct": c}


def method_precip_gfs_mos(station, lon, target):
    rows = fetch_mos(station, model="GFS").get("data", [])
    def amt(r):
        q = _pick(r, "q06")
        return None if q is None else GFS_QPF_CATEGORY_INCHES.get(int(q), 0.0)
    a, c = _mos_precip_for_day(rows, target, std_offset_hours(station, lon), amt)
    if a is None and c is None:
        return {"method": "GFS MOS (precip)", "error": f"no 6-hour periods for {target}"}
    return {"method": "GFS MOS (precip)", "amount_in": a, "chance_pct": c}


def method_precip_open_meteo(station, lat, lon, target):
    params = {
        "latitude": lat, "longitude": lon,
        "daily": "precipitation_sum,precipitation_probability_max",
        "precipitation_unit": "inch",
        # Etc/GMT+N means N hours BEHIND UTC (the sign is inverted on purpose).
        "timezone": f"Etc/GMT+{std_offset_hours(station, lon)}",
        "forecast_days": 3,
    }
    daily = http_get(OPEN_METEO_URL, params, timeout=20).json().get("daily", {})
    times = daily.get("time", [])
    if target.isoformat() not in times:
        return {"method": "Open-Meteo (precip)", "error": f"{target} not in Open-Meteo daily output"}
    i = times.index(target.isoformat())
    a = (daily.get("precipitation_sum") or [None] * len(times))[i]
    c = (daily.get("precipitation_probability_max") or [None] * len(times))[i]
    return {"method": "Open-Meteo (precip)", "amount_in": a, "chance_pct": c}


def synthesize_precip(methods, weights=None):
    weights = weights or PRECIP_WEIGHTS
    out = {}
    for field, wkey in (("amount_in", "amount"), ("chance_pct", "chance")):
        num = den = 0.0
        used = []
        for key, d in methods.items():
            v = d.get(field) if not d.get("error") else None
            w = weights[wkey].get(key, 0.0)
            if v is None or w <= 0:
                continue
            num += float(v) * w
            den += w
            used.append(key)
        out[field] = round(num / den, 3 if field == "amount_in" else 0) if den else None
        out[field.split("_")[0] + "_sources"] = used
    return out


def build_precip(station, lat, lon, target=None):
    target = target or (effective_now().date() + timedelta(days=1))
    methods = {}
    for key, fn in (("nbm", lambda: method_precip_nbm(station, lon, target)),
                    ("gfs_mos", lambda: method_precip_gfs_mos(station, lon, target)),
                    ("open_meteo", lambda: method_precip_open_meteo(station, lat, lon, target))):
        try:
            methods[key] = fn()
        except Exception as e:
            methods[key] = {"method": key, "error": str(e)}
    return {"target_date": target.isoformat(), "methods": methods, "synthesis": synthesize_precip(methods)}


def format_precip(p):
    """'0.25" 70%' style text for the email."""
    syn = (p or {}).get("synthesis") or {}
    a, c = syn.get("amount_in"), syn.get("chance_pct")
    if a is None and c is None:
        return "n/a"
    a_txt = "0" if a is not None and a < 0.005 else (f'{a:.2f}"' if a is not None else "?")
    return f"{a_txt} {c:.0f}%" if c is not None else a_txt


# ----------------------------------------------------------------------
# Method 4: MOS Error Advection
# ----------------------------------------------------------------------


def method_mos_error_advection(station, upstream_stations, model="GFS", target_date=None):
    if not upstream_stations:
        return {
            "method": "MOS Error Advection",
            "skipped": True,
            "reason": ("Requires one or more --upstream-station entries (comma-separated), "
                       "ICAO MOS sites upstream of the target, in the direction the airmass "
                       "is coming from. Run the Analogous Thickness method first to find a "
                       "candidate lat/lon, then look up the nearest MOS-reporting station(s) "
                       "to that point. The course recommends averaging several stations "
                       "rather than using just one."),
        }

    today = effective_now().date()
    tomorrow = today + timedelta(days=1)
    if target_date is None:
        target_date = tomorrow.isoformat()
    today_str = today.isoformat()

    target_mos = fetch_mos(station, model=model)
    target_mos_hi, target_mos_lo = mos_tmax_tmin_for_date(target_mos, target_date)

    station_results = []
    errors_hi, errors_lo = [], []
    for up in upstream_stations:
        try:
            up_mos = fetch_mos(up, model=model)
            up_mos_hi, up_mos_lo = mos_tmax_tmin_for_date(up_mos, today_str)
            up_actual_hi, up_actual_lo = todays_actual_high_low(up)
            if up_mos_hi is None or up_actual_hi is None:
                station_results.append({"station": up, "error": "Missing MOS or observation data for today."})
                continue
            err_hi = up_actual_hi - up_mos_hi
            err_lo = (up_actual_lo - up_mos_lo) if (up_actual_lo is not None and up_mos_lo is not None) else None
            station_results.append({
                "station": up,
                "mos_high_f": up_mos_hi,
                "actual_high_f": up_actual_hi,
                "error_high_f": round(err_hi, 1),
                "error_low_f": round(err_lo, 1) if err_lo is not None else None,
            })
            errors_hi.append(err_hi)
            if err_lo is not None:
                errors_lo.append(err_lo)
        except Exception as e:
            station_results.append({"station": up, "error": str(e)})

    if not errors_hi or target_mos_hi is None:
        return {
            "method": "MOS Error Advection",
            "skipped": True,
            "reason": "No usable upstream station errors, or missing target MOS forecast.",
            "station_results": station_results,
        }

    avg_error_hi = sum(errors_hi) / len(errors_hi)
    avg_error_lo = sum(errors_lo) / len(errors_lo) if errors_lo else None

    forecast_hi = target_mos_hi + avg_error_hi
    forecast_lo = (target_mos_lo + avg_error_lo) if (target_mos_lo is not None and avg_error_lo is not None) else None

    return {
        "method": "MOS Error Advection",
        "model": model,
        "upstream_stations": upstream_stations,
        "station_results": station_results,
        "avg_upstream_error_high_f": round(avg_error_hi, 1),
        "avg_upstream_error_low_f": round(avg_error_lo, 1) if avg_error_lo is not None else None,
        "error_spread_high_f": round(max(errors_hi) - min(errors_hi), 1) if len(errors_hi) > 1 else 0.0,
        "target_mos_high_f": target_mos_hi,
        "target_mos_low_f": target_mos_lo,
        "forecast_high_f": round(forecast_hi, 1),
        "forecast_low_f": round(forecast_lo, 1) if forecast_lo is not None else None,
        "basis": (f"Average of today's {model} MOS error (actual - MOS) across "
                  f"{len(errors_hi)} upstream station(s), applied as a correction to "
                  "tomorrow's MOS forecast at the target station."),
        "caveat": ("Only valid if upstream and target regions have similar cloud cover, "
                   "precipitation, snow cover, and elevation. Errors are averaged across "
                   "all upstream stations you supply -- pass several (comma-separated) "
                   "for a more reliable areal average, per the course's guidance."),
    }


# ----------------------------------------------------------------------
# Method 5: Dewpoint method for lows
# ----------------------------------------------------------------------


def method_dewpoint_low(station, lat, lon, subtract_f=2.0):
    dp = afternoon_dewpoint(station)
    if dp is None:
        return {"method": "Dewpoint Method", "skipped": True, "reason": "No dewpoint obs available."}

    confidence_weight = 1.0
    confidence_note = "Overnight wind/cloud forecast unavailable -- assuming favorable conditions."
    overnight = None
    try:
        overnight = fetch_overnight_conditions(lat, lon)
    except Exception:
        overnight = None

    if overnight:
        wind = overnight["avg_wind_speed_mph"]
        cloud = overnight["avg_cloud_cover_pct"]
        if wind < 8 and cloud < 40:
            confidence_weight = 1.0
            confidence_note = (f"Favorable: light wind ({wind} mph), mostly clear ({cloud}% cloud) "
                                "-- the method's assumptions likely hold.")
        elif wind < 15 and cloud < 70:
            confidence_weight = 0.6
            confidence_note = (f"Marginal: wind {wind} mph, cloud cover {cloud}% -- some "
                                "radiative-cooling loss expected; moderately discounted.")
        else:
            confidence_weight = 0.2
            confidence_note = (f"Unfavorable: wind {wind} mph and/or cloud cover {cloud}% -- "
                                "the method's clear-sky/light-wind assumption is violated; "
                                "heavily discounted in the synthesis.")

    return {
        "method": "Dewpoint Method",
        "afternoon_dewpoint_f": round(dp, 1),
        "subtracted_f": subtract_f,
        "forecast_low_f": round(dp - subtract_f, 1),
        "overnight_conditions": overnight,
        "confidence_weight": confidence_weight,
        "confidence_note": confidence_note,
        "basis": "Tonight's low ~= today's afternoon dewpoint minus 0-3F (default 2F).",
        "caveat": ("Assumes good radiative cooling (clear skies, light wind), roughly "
                   "constant dewpoint overnight, and minimal temperature advection. Not "
                   "valid on windy, cloudy, or frontal nights -- see confidence_note."),
    }


# ----------------------------------------------------------------------
# Pattern regime assessment (drives the weighted synthesis)
# ----------------------------------------------------------------------


def assess_pattern_regime(model_delta_hi_f, model_delta_lo_f, steering_speed_kmh):
    """Classify today->tomorrow as stagnant / moderate change / rapidly
    changing, using two signals the course explicitly calls out as
    indicators that persistence/delta-style methods start breaking down:
    the SIZE of the model's own day-over-day temperature change, and the
    speed of the 500mb steering flow (fast flow = more advection)."""

    def severity_from_delta(d):
        if d is None:
            return 0
        d = abs(d)
        if d < 3:
            return 0
        if d <= 7:
            return 1
        return 2

    def severity_from_wind(w):
        if w is None:
            return 0
        if w < 30:   # ~<19 mph: fairly slack steering flow
            return 0
        if w <= 60:  # ~19-37 mph: moderate flow
            return 1
        return 2     # >~37 mph: strong flow, likely active pattern

    sev = max(
        severity_from_delta(model_delta_hi_f),
        severity_from_delta(model_delta_lo_f),
        severity_from_wind(steering_speed_kmh),
    )
    label = {0: "stagnant", 1: "moderate change", 2: "rapidly changing"}[sev]

    return {
        "regime": label,
        "severity": sev,
        "model_delta_high_f": model_delta_hi_f,
        "model_delta_low_f": model_delta_lo_f,
        "steering_wind_speed_kmh": steering_speed_kmh,
        "steering_wind_speed_mph": round(kmh_to_mph(steering_speed_kmh), 1) if steering_speed_kmh is not None else None,
        "basis": ("Classified from the Delta Method's day-over-day model temperature "
                  "change and the current 500mb steering wind speed -- larger changes in "
                  "either signal a less-stagnant pattern (frontal passage/advection), per "
                  "the course's persistence/delta caveats."),
    }


# ----------------------------------------------------------------------
# Report / CLI
# ----------------------------------------------------------------------


# Methods a weights table must name explicitly to use (older tables that
# predate them give them 0 weight rather than the default 1).
OPTIONAL_METHODS = {"raw_mos", "nbm", "mos_gfs_nx"}


def synthesize_forecast(report, weights_table=None):
    """Combine whichever methods produced usable numbers into a single
    weighted best-estimate high/low. Unlike a plain average, each method's
    contribution is weighted by:
      - how well it fits the assessed pattern regime (persistence/delta vs.
        analog/MOS-error-advection -- see REGIME_WEIGHTS, or pass
        weights_table to use REGIME_WEIGHTS_ALT / REGIME_WEIGHTS_FITTED /
        a custom table instead), and
      - method-specific confidence adjustments (elevation mismatch for
        Analogous Thickness; overnight wind/cloud for the Dewpoint Method).
    This mirrors the course's own instruction to reason about which methods
    actually apply today rather than trusting all of them equally."""

    if weights_table is None:
        weights_table = REGIME_WEIGHTS
    regime_info = report.get("pattern_regime") or {}
    weights = weights_table.get(regime_info.get("regime"), {})

    def w_for(key, side=None):
        # A "<key>_high" / "<key>_low" entry overrides "<key>" for that side.
        # Fall back to equal weighting (old behavior) if regime is unknown --
        # except raw_mos, which defaults to 0 (excluded) when a table has no
        # opinion on it, since it's an optional 5th contributor outside the
        # course's five specified methods, not one of the original four.
        if side and f"{key}_{side}" in weights:
            return weights[f"{key}_{side}"]
        return weights.get(key, 0.0 if key in OPTIONAL_METHODS else 1.0)

    high_contributors = []
    low_contributors = []

    for key in ["persistence", "delta", "mos_error_advection", "raw_mos", "nbm", "mos_gfs_nx"]:
        d = report.get(key, {})
        if d.get("error") or d.get("skipped"):
            continue
        hi = d.get("forecast_high_f")
        lo = d.get("forecast_low_f")
        w_hi, w_lo = w_for(key, "high"), w_for(key, "low")
        if hi is not None and w_hi > 0:
            high_contributors.append((d.get("method", key), hi, w_hi))
        if lo is not None and w_lo > 0:
            low_contributors.append((d.get("method", key), lo, w_lo))

    # Analogous Thickness now runs twice: once at ~18Z for the high, once at
    # ~12Z for the low (per the course's own guidance on which check-time to
    # use for each), so each contributes directly to its matching bucket
    # rather than being guessed from the valid hour.
    at_hi = report.get("analogous_thickness", {})
    if not (at_hi.get("error") or at_hi.get("skipped")):
        t = at_hi.get("forecast_temp_f")
        # confidence_multiplier combines the elevation-mismatch discount with
        # the pick-distance discount (both computed in method_analogous_thickness).
        weight = w_for("analog", "high") * at_hi.get("confidence_multiplier", 1.0)
        if t is not None and weight > 0:
            high_contributors.append((at_hi.get("method", "analogous_thickness"), t, weight))

    at_lo = report.get("analogous_thickness_low", {})
    if not (at_lo.get("error") or at_lo.get("skipped")):
        t = at_lo.get("forecast_temp_f")
        weight = w_for("analog", "low") * at_lo.get("confidence_multiplier", 1.0)
        if t is not None and weight > 0:
            low_contributors.append((at_lo.get("method", "analogous_thickness_low"), t, weight))

    dp = report.get("dewpoint_low", {})
    if not (dp.get("error") or dp.get("skipped")):
        lo = dp.get("forecast_low_f")
        weight = dp.get("confidence_weight", 1.0) * weights.get("dewpoint", 1.0)
        if lo is not None and weight > 0:
            low_contributors.append((dp.get("method", "dewpoint_low"), lo, weight))

    def summarize(contributors):
        if not contributors:
            return None
        vals = [v for _, v, _ in contributors]
        ws = [w for _, _, w in contributors]
        weighted_val = sum(v * w for v, w in zip(vals, ws)) / sum(ws)
        return {
            "value_f": round(weighted_val, 1),
            "n_methods": len(vals),
            "methods": [f"{name} (weight {w:.2f})" for name, _, w in contributors],
            "range_f": [round(min(vals), 1), round(max(vals), 1)],
            "spread_f": round(max(vals) - min(vals), 1),
        }

    return {
        "high": summarize(high_contributors),
        "low": summarize(low_contributors),
        "weights_used": weights or "equal (regime unknown -- delta/analog data unavailable)",
    }


def build_report(args):
    report = {"generated_utc": datetime.now(timezone.utc).isoformat(), "station": args.station,
              "lat": args.lat, "lon": args.lon}

    hi_hour, lo_hour = resolve_valid_hours(getattr(args, "valid_hour", None),
                                           getattr(args, "low_valid_hour", None), args.lon)

    try:
        report["persistence"] = method_persistence(args.station)
    except Exception as e:
        report["persistence"] = {"method": "Persistence", "error": str(e)}

    try:
        report["delta"] = method_delta(args.lat, args.lon, args.station, model=args.model)
    except Exception as e:
        report["delta"] = {"method": "Delta Method", "error": str(e)}

    try:
        report["analogous_thickness"] = method_analogous_thickness(args.lat, args.lon, hi_hour, role="high")
    except Exception as e:
        report["analogous_thickness"] = {"method": "Analogous Thickness (High)", "error": str(e)}

    try:
        report["analogous_thickness_low"] = method_analogous_thickness(
            args.lat, args.lon, lo_hour, role="low")
    except Exception as e:
        report["analogous_thickness_low"] = {"method": "Analogous Thickness (Low)", "error": str(e)}

    upstream_stations = [s.strip() for s in args.upstream_station.split(",") if s.strip()] \
        if args.upstream_station else []
    try:
        report["mos_error_advection"] = method_mos_error_advection(
            args.station, upstream_stations, model=args.mos_model)
    except Exception as e:
        report["mos_error_advection"] = {"method": "MOS Error Advection", "error": str(e)}

    try:
        report["raw_mos"] = method_raw_mos(args.station, model=args.mos_model)
    except Exception as e:
        report["raw_mos"] = {"method": "Raw MOS", "error": str(e)}

    for key, mdl in SHADOW_MOS_MODELS.items():
        try:
            report[key] = method_mos_official_maxmin(args.station, model=mdl)
        except Exception as e:
            report[key] = {"method": f"{mdl} MOS official max/min", "error": str(e)}

    try:
        report["dewpoint_low"] = method_dewpoint_low(
            args.station, args.lat, args.lon, subtract_f=args.dewpoint_subtract)
    except Exception as e:
        report["dewpoint_low"] = {"method": "Dewpoint Method", "error": str(e)}

    delta_d = report.get("delta", {})
    analog_d = report.get("analogous_thickness", {})
    report["pattern_regime"] = assess_pattern_regime(
        delta_d.get("model_delta_high_f"),
        delta_d.get("model_delta_low_f"),
        analog_d.get("steering_wind_speed_kmh"),
    )

    weights_name = getattr(args, "regime_weights", None) or DEFAULT_REGIME_WEIGHTS
    weights_table = REGIME_WEIGHTS_TABLES.get(weights_name, REGIME_WEIGHTS)
    report["synthesis"] = synthesize_forecast(report, weights_table=weights_table)
    report["regime_weights_used"] = weights_name

    try:
        report["precip"] = build_precip(args.station, args.lat, args.lon)
    except Exception as e:
        report["precip"] = {"error": str(e)}

    return report


# ----------------------------------------------------------------------
# Batch mode: run the same forecast across a list of cities
# ----------------------------------------------------------------------

# Built-in city list -- edit freely, or pass your own via --cities-json.
DEFAULT_CITIES = [
    {"name": "Los Angeles, CA",    "lat": 34.0522, "lon": -118.2437, "station": "KLAX"},
    {"name": "New York City, NY",  "lat": 40.7128, "lon": -74.0060,  "station": "KNYC"},
    {"name": "Miami, FL",          "lat": 25.7617, "lon": -80.1918,  "station": "KMIA"},
    {"name": "Chicago, IL",        "lat": 41.8781, "lon": -87.6298,  "station": "KORD"},
    {"name": "Dallas, TX",         "lat": 32.7767, "lon": -96.7970,  "station": "KDFW"},
    {"name": "Austin, TX",         "lat": 30.2672, "lon": -97.7431,  "station": "KAUS"},
    {"name": "Philadelphia, PA",   "lat": 39.9526, "lon": -75.1652,  "station": "KPHL"},
    {"name": "Houston, TX",        "lat": 29.7604, "lon": -95.3698,  "station": "KIAH"},
    {"name": "Denver, CO",         "lat": 39.7392, "lon": -104.9903, "station": "KDEN"},
    {"name": "Phoenix, AZ",        "lat": 33.4484, "lon": -112.0740, "station": "KPHX"},
    {"name": "Atlanta, GA",        "lat": 33.7490, "lon": -84.3880,  "station": "KATL"},
    {"name": "San Francisco, CA",  "lat": 37.7749, "lon": -122.4194, "station": "KSFO"},
    {"name": "Minneapolis, MN",    "lat": 44.9778, "lon": -93.2650,  "station": "KMSP"},
    {"name": "Washington, DC",     "lat": 38.9072, "lon": -77.0369,  "station": "KDCA"},
    {"name": "Oklahoma City, OK",  "lat": 35.4676, "lon": -97.5164,  "station": "KOKC"},
    {"name": "Seattle, WA",        "lat": 47.6062, "lon": -122.3321, "station": "KSEA"},
    {"name": "Las Vegas, NV",      "lat": 36.1699, "lon": -115.1398, "station": "KLAS"},
    {"name": "Boston, MA",         "lat": 42.3601, "lon": -71.0589,  "station": "KBOS"},
    {"name": "New Orleans, LA",    "lat": 29.9511, "lon": -90.0715,  "station": "KMSY"},
    {"name": "San Antonio, TX",    "lat": 29.4241, "lon": -98.4936,  "station": "KSAT"},
    {"name": "Newark, NJ",         "lat": 40.6895, "lon": -74.1745,  "station": "KEWR"},
    {"name": "Chicago Midway, IL", "lat": 41.7861, "lon": -87.7524,  "station": "KMDW"},
    {"name": "Houston Hobby, TX",  "lat": 29.6375, "lon": -95.2825,  "station": "KHOU"},
]


_RUN_STARTED = _time.monotonic()
SECOND_PASS_DEADLINE_S = 15 * 60


def run_all_cities(cities=None, model=None, mos_model="GFS", valid_hour="auto", low_valid_hour="auto",
                    dewpoint_subtract=2.0, upstream_station=None, regime_weights=None):
    """Run build_report() for each city in the list and return a list of
    {name, station, lat, lon, report} dicts. Network/API failures for one
    city never abort the rest -- they show up as an 'error' key on that
    city's report and print as n/a in the summary table."""
    cities = cities if cities is not None else DEFAULT_CITIES
    results = []
    for city in cities:
        ns = argparse.Namespace(
            lat=city["lat"], lon=city["lon"], station=city["station"],
            model=model, mos_model=mos_model, valid_hour=valid_hour, low_valid_hour=low_valid_hour,
            dewpoint_subtract=dewpoint_subtract, upstream_station=upstream_station,
            regime_weights=regime_weights or DEFAULT_REGIME_WEIGHTS,
        )
        try:
            print(f"Starting {city['name']}...", file=sys.stderr, flush=True)
            report = build_report(ns)
            print(f"  finished {city['name']}", file=sys.stderr, flush=True)
        except Exception as e:
            report = {"error": str(e)}
        results.append({
            "name": city["name"], "station": city["station"],
            "lat": city["lat"], "lon": city["lon"], "report": report,
            "_ns": ns,
        })

    # Second pass: retry cities whose Open-Meteo methods (Delta, Analog)
    # failed, as long as the run is still young. ASOS and MOS are cached,
    # so this only re-asks Open-Meteo.
    def missing_om(rep):
        return rep.get("error") or any(
            (rep.get(k) or {}).get("error") for k in ("delta", "analogous_thickness", "analogous_thickness_low"))

    for r in results:
        if not missing_om(r["report"]):
            continue
        if _time.monotonic() - _RUN_STARTED > SECOND_PASS_DEADLINE_S:
            print("Skipping second pass: run is already long.", file=sys.stderr, flush=True)
            break
        _host_paused_until.clear()
        _host_failures.clear()
        try:
            print(f"Retrying {r['name']} (missing Delta/Analog)...", file=sys.stderr, flush=True)
            again = build_report(r["_ns"])
            if not missing_om(again) or (r["report"].get("error") and not again.get("error")):
                r["report"] = again
                print(f"  recovered {r['name']}", file=sys.stderr, flush=True)
        except Exception as e:
            print(f"  retry failed for {r['name']}: {e}", file=sys.stderr, flush=True)
    for r in results:
        r.pop("_ns", None)
    return results


def print_batch_summary(results):
    weights_name = next((r["report"].get("regime_weights_used") for r in results
                         if not r["report"].get("error")), "current")
    print("=" * 78)
    print(f"TOMORROW'S MOST LIKELY HIGH / LOW  (generated {datetime.now(timezone.utc).isoformat()})")
    print(f"{len(results)} cities -- each value is the regime-weighted combination of every")
    print("method that produced a usable number for that city (see README for how the")
    print(f"weighting works). regime_weights: {weights_name}. Run the tool for a single "
          "city to see the full breakdown.")
    print("=" * 78)
    print(f"{'City':<22}{'Station':<9}{'High':>7}{'Low':>7}   {'Pattern'}")
    print("-" * 78)
    for r in results:
        rep = r["report"]
        if rep.get("error"):
            print(f"{r['name']:<22}{r['station']:<9}{'n/a':>7}{'n/a':>7}   ERROR: {rep['error']}")
            continue
        syn = rep.get("synthesis", {})
        high, low = syn.get("high"), syn.get("low")
        regime = rep.get("pattern_regime", {}).get("regime", "n/a")
        hi_str = f"{high['value_f']:.0f}\u00b0F" if high else "n/a"
        lo_str = f"{low['value_f']:.0f}\u00b0F" if low else "n/a"
        print(f"{r['name']:<22}{r['station']:<9}{hi_str:>7}{lo_str:>7}   {regime}")
    print("=" * 78)


# ----------------------------------------------------------------------
# Post-processing: consistency guard + bias correction learned from the
# morning scorecard (added Nov 2026)
# ----------------------------------------------------------------------
# The scorecard (score_forecasts.py) grades every forecast against the
# official NWS high/low and stores the results in scores/history.csv. Each
# night, before emailing, the forecast now looks back at how far off its OWN
# uncorrected numbers have been for each city over the last few weeks and
# nudges tonight's numbers by that amount.
#
# It is deliberately cautious:
#   - learns only from "raw" (uncorrected) forecasts, so it never chases
#     its own corrections;
#   - starts from zero: forecasts saved before this feature (no raw_high
#     column) are ignored, because the analog-timing fix above already
#     removes most of the old cold bias and re-applying it would overshoot;
#   - waits for MIN_DAYS graded days per city, shrinks small samples toward
#     the all-city average, and never moves a number by more than MAX_SHIFT.

import csv as _csv
from pathlib import Path as _Path

# Nov 28 2026: OFF by default. Replaying Nov 2-27 day by day with the NBM
# blend, every variant of this correction (per-city or all-city, 7-21 day
# windows, light or heavy shrinking) made the forecast slightly WORSE
# (highs 1.43F -> 1.45-1.47F, lows 2.06F -> 2.07-2.15F): NBM already removes
# the local biases this was built to catch for the old methods. Set
# TEMP_FORECAST_BIAS_CORRECTION=1 to turn it back on.
BIAS_CORRECTION_ENABLED = os.environ.get("TEMP_FORECAST_BIAS_CORRECTION", "") == "1"

BIAS_WINDOW_DAYS = 21
BIAS_MIN_DAYS = 3
BIAS_SHRINK_GLOBAL = 10   # pseudo-samples pulling the all-city bias toward 0
BIAS_SHRINK_CITY = 7      # pseudo-samples pulling a city's bias toward the all-city bias
BIAS_MAX_SHIFT_F = 6.0
MIN_HIGH_LOW_GAP_F = 2.0


def _to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def blend_saved_row(row, side, weights_table=None):
    """Re-create the uncorrected forecast for one saved CSV row from its
    per-method numbers, using TODAY's weights. Lets the bias learner judge
    the current blend on past days even after the weights change."""
    table = weights_table or REGIME_WEIGHTS_TABLES[DEFAULT_REGIME_WEIGHTS]
    weights = table.get(row.get("pattern"), {})
    if not weights:
        return None

    def w_for(key):
        if f"{key}_{side}" in weights:
            return weights[f"{key}_{side}"]
        return weights.get(key, 0.0 if key in OPTIONAL_METHODS else 1.0)

    # A row saved before a weighted method was recorded can't show how
    # today's blend would have done, so it's skipped.
    for key, col in (("nbm", "nbm_high"), ("mos_gfs_nx", "mos_gfs_nx_high")):
        if w_for(key) > 0 and col not in row:
            return None

    parts = [
        (row.get(f"nbm_{side}"), w_for("nbm")),
        (row.get(f"mos_gfs_nx_{side}"), w_for("mos_gfs_nx")),
        (row.get(f"persistence_{side}"), w_for("persistence")),
        (row.get(f"delta_{side}"), w_for("delta")),
        (row.get(f"mos_error_adv_{side}"), w_for("mos_error_advection")),
        (row.get(f"raw_mos_{side}"), w_for("raw_mos")),
        (row.get(f"analog_{side}"), w_for("analog") * (_to_float(row.get(f"analog_{side}_conf")) or 1.0)),
    ]
    if side == "low":
        parts.append((row.get("dewpoint_low"),
                      (_to_float(row.get("dewpoint_conf")) or 1.0) * weights.get("dewpoint", 1.0)))
    num = den = 0.0
    for v, w in parts:
        v = _to_float(v)
        if v is None or not w:
            continue
        num += v * w
        den += w
    return num / den if den else None


def learn_bias_corrections(repo_dir=None, today=None):
    """Return {station: {"high": shift_f, "low": shift_f, "n_high": n, "n_low": n}}
    -- the amount to ADD to tonight's raw forecast -- from saved raw forecasts
    (forecasts/*.csv) joined with official actuals (scores/history.csv)."""
    repo = _Path(repo_dir) if repo_dir else _Path(__file__).resolve().parent
    hist_path = repo / "scores" / "history.csv"
    fc_dir = repo / "forecasts"
    if not hist_path.exists() or not fc_dir.exists():
        return {}
    today = today or local_today()
    start = today - timedelta(days=BIAS_WINDOW_DAYS)

    actual = {}
    with open(hist_path, newline="") as f:
        for h in _csv.DictReader(f):
            actual[(h["target_date"], h["station"])] = (_to_float(h.get("act_high")), _to_float(h.get("act_low")))

    errs = {"high": {}, "low": {}}
    for path in sorted(fc_dir.glob("*.csv")):
        with open(path, newline="") as f:
            for r in _csv.DictReader(f):
                if "raw_high" not in r:
                    break  # saved before raw values were recorded
                try:
                    d = datetime.strptime(r["target_date"], "%Y-%m-%d").date()
                except (KeyError, ValueError):
                    continue
                if d < start or d > today:
                    continue
                act = actual.get((r["target_date"], r["station"]))
                if not act:
                    continue
                for i, k in enumerate(("high", "low")):
                    raw = blend_saved_row(r, k) if "delta_" + k in r else _to_float(r.get("raw_" + k))
                    a = act[i]
                    if raw is not None and a is not None:
                        errs[k].setdefault(r["station"], []).append(raw - a)

    out = {}
    for k in ("high", "low"):
        all_e = [e for v in errs[k].values() for e in v]
        if not all_e:
            continue
        g_raw = sum(all_e) / len(all_e)
        g = g_raw * len(all_e) / (len(all_e) + BIAS_SHRINK_GLOBAL)
        for st, v in errs[k].items():
            if len(v) < BIAS_MIN_DAYS:
                continue
            m = sum(v) / len(v)
            bias = g + (m - g) * len(v) / (len(v) + BIAS_SHRINK_CITY)
            shift = max(-BIAS_MAX_SHIFT_F, min(BIAS_MAX_SHIFT_F, -bias))
            out.setdefault(st, {})[k] = round(shift, 1)
            out[st]["n_" + k] = len(v)
    return out


def postprocess_results(results, corrections=None):
    """Apply learned bias corrections and the high>=low guard to every
    city's synthesis in place. Keeps the uncorrected numbers as raw_high /
    raw_low so the next round of learning stays honest."""
    corrections = corrections or {}
    for r in results:
        rep = r["report"]
        if rep.get("error"):
            continue
        syn = rep.get("synthesis") or {}
        notes = []
        for k in ("high", "low"):
            part = syn.get(k)
            syn["raw_" + k] = part["value_f"] if part else None
            shift = corrections.get(r["station"], {}).get(k)
            if part and shift:
                part["value_f"] = round(part["value_f"] + shift, 1)
                syn["correction_" + k] = shift
        # Evening cold front: the day's official low can come just before
        # midnight. If tonight's Blend minimum (+ a learned offset for the
        # warmer hours before midnight) is below the morning-based low, use it.
        # Only on when learn.py has shown it beats the forecast without it.
        ll = LEARNED.get("late_low") or {}
        nxt = (rep.get("nbm") or {}).get("next_low_f")
        lo = syn.get("low")
        if ll.get("enabled") and lo and nxt is not None:
            cand = round(float(nxt) + float(ll.get("offset", 6.0)), 1)
            if cand < lo["value_f"]:
                syn["late_low_from"] = lo["value_f"]
                lo["value_f"] = cand
                notes.append(f"low lowered for an evening cold front (tonight's Blend low {nxt:.0f}F)")
        hi, lo = syn.get("high"), syn.get("low")
        if hi and lo and hi["value_f"] < lo["value_f"] + MIN_HIGH_LOW_GAP_F:
            # Impossible pair (e.g. Dallas 48/54 on Nov 4). Fall back to the
            # warmest high and coolest low any method produced, and if they
            # still cross, meet in the middle.
            hi["value_f"] = max(hi["value_f"], hi["range_f"][1])
            lo["value_f"] = min(lo["value_f"], lo["range_f"][0])
            if hi["value_f"] < lo["value_f"] + MIN_HIGH_LOW_GAP_F:
                mid = (hi["value_f"] + lo["value_f"]) / 2
                hi["value_f"] = round(mid + MIN_HIGH_LOW_GAP_F / 2, 1)
                lo["value_f"] = round(mid - MIN_HIGH_LOW_GAP_F / 2, 1)
            notes.append("high/low adjusted (methods disagreed)")
        syn["notes"] = notes
    return results


def _method_values(rep):
    """Per-method numbers, saved so method weights can be re-fit from real
    results later."""
    def g(key, field):
        d = rep.get(key) or {}
        if d.get("error") or d.get("skipped"):
            return None
        return d.get(field)
    return {
        "persistence_high": g("persistence", "forecast_high_f"),
        "persistence_low": g("persistence", "forecast_low_f"),
        "delta_high": g("delta", "forecast_high_f"),
        "delta_low": g("delta", "forecast_low_f"),
        "analog_high": g("analogous_thickness", "forecast_temp_f"),
        "analog_high_conf": g("analogous_thickness", "confidence_multiplier"),
        "analog_low": g("analogous_thickness_low", "forecast_temp_f"),
        "analog_low_conf": g("analogous_thickness_low", "confidence_multiplier"),
        "mos_error_adv_high": g("mos_error_advection", "forecast_high_f"),
        "mos_error_adv_low": g("mos_error_advection", "forecast_low_f"),
        "raw_mos_high": g("raw_mos", "forecast_high_f"),
        "raw_mos_low": g("raw_mos", "forecast_low_f"),
        "dewpoint_low": g("dewpoint_low", "forecast_low_f"),
        "dewpoint_conf": g("dewpoint_low", "confidence_weight"),
        "mos_gfs_nx_high": g("mos_gfs_nx", "forecast_high_f"),
        "mos_gfs_nx_low": g("mos_gfs_nx", "forecast_low_f"),
        "nbm_high": g("nbm", "forecast_high_f"),
        "nbm_low": g("nbm", "forecast_low_f"),
        **_precip_values(rep),
        "nbm_next_low": g("nbm", "next_low_f"),
    }


def _precip_values(rep):
    p = rep.get("precip") or {}
    syn = p.get("synthesis") or {}
    m = p.get("methods") or {}
    def g(key, field):
        d = m.get(key) or {}
        return None if d.get("error") else d.get(field)
    return {
        "fc_precip": syn.get("amount_in"), "fc_pop": syn.get("chance_pct"),
        "nbm_precip": g("nbm", "amount_in"), "nbm_pop": g("nbm", "chance_pct"),
        "gfs_precip": g("gfs_mos", "amount_in"), "gfs_pop": g("gfs_mos", "chance_pct"),
        "om_precip": g("open_meteo", "amount_in"), "om_pop": g("open_meteo", "chance_pct"),
    }


def save_batch_forecast_csv(results, out_dir):
    """Write tonight's batch forecast to <out_dir>/<target date>.csv so
    score_forecasts.py can grade it against the official NWS numbers once
    the day is over. The target date is the day after local_today()."""
    import csv
    target = local_today() + timedelta(days=1)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{target.isoformat()}.csv")
    generated = datetime.now(timezone.utc).isoformat()
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        method_cols = list(_method_values({}).keys())
        w.writerow(["target_date", "generated_utc", "city", "station", "fc_high", "fc_low", "pattern",
                    "raw_high", "raw_low", "correction_high", "correction_low"] + method_cols)
        def fmt(v):
            if v is None:
                return ""
            if isinstance(v, float):
                return f"{v:.3f}".rstrip("0").rstrip(".") or "0"
            return str(v)
        for r in results:
            rep = r["report"]
            syn = {} if rep.get("error") else rep.get("synthesis", {})
            high, low = syn.get("high"), syn.get("low")
            regime = "error" if rep.get("error") else rep.get("pattern_regime", {}).get("regime", "")
            mv = _method_values(rep)
            w.writerow([
                target.isoformat(), generated, r["name"], r["station"],
                f"{high['value_f']:.0f}" if high else "",
                f"{low['value_f']:.0f}" if low else "",
                regime,
                fmt(syn.get("raw_high")), fmt(syn.get("raw_low")),
                fmt(syn.get("correction_high")), fmt(syn.get("correction_low")),
            ] + [fmt(mv[c]) for c in method_cols])
    print(f"Saved forecast for {target} to {path}", file=sys.stderr)
    return path


def print_human_report(report):
    def line(*a):
        print(*a)

    line("=" * 70)
    line(f"TEMPERATURE FORECAST REPORT  (generated {report['generated_utc']})")
    line(f"Station: {report['station']}   Lat/Lon: {report['lat']}, {report['lon']}")
    line("=" * 70)

    for key in ["persistence", "delta", "analogous_thickness", "analogous_thickness_low",
                "mos_error_advection", "raw_mos", "nbm", "mos_gfs_nx", "dewpoint_low"]:
        d = report.get(key, {})
        line()
        line(f"--- {d.get('method', key)} ---")
        if d.get("error"):
            line(f"  ERROR: {d['error']}")
            continue
        if d.get("skipped"):
            line(f"  SKIPPED: {d['reason']}")
            continue
        for k, v in d.items():
            if k in ("method",):
                continue
            line(f"  {k}: {v}")

    regime = report.get("pattern_regime", {})
    line()
    line("=" * 70)
    line("PATTERN REGIME ASSESSMENT")
    line("=" * 70)
    line(f"  Regime: {regime.get('regime', 'unknown')}")
    line(f"  Model day-over-day delta (high/low): "
         f"{regime.get('model_delta_high_f')}\u00b0F / {regime.get('model_delta_low_f')}\u00b0F")
    line(f"  500mb steering wind speed: {regime.get('steering_wind_speed_mph')} mph")
    line(f"  {regime.get('basis', '')}")

    syn = report.get("synthesis", {})
    high, low = syn.get("high"), syn.get("low")

    line()
    line("=" * 70)
    weights_name = report.get("regime_weights_used", "current")
    line(f"MOST LIKELY FORECAST (weighted by pattern regime, elevation, and overnight "
         f"conditions -- regime_weights: {weights_name})")
    line("=" * 70)
    if high:
        line(f"  High: {high['value_f']}\u00b0F  "
             f"(weighted from {high['n_methods']} method(s): {', '.join(high['methods'])}; "
             f"range {high['range_f'][0]}-{high['range_f'][1]}\u00b0F)")
    else:
        line("  High: no methods produced a usable number -- check the errors above.")
    if low:
        line(f"  Low:  {low['value_f']}\u00b0F  "
             f"(weighted from {low['n_methods']} method(s): {', '.join(low['methods'])}; "
             f"range {low['range_f'][0]}-{low['range_f'][1]}\u00b0F)")
    else:
        line("  Low:  no methods produced a usable number -- check the errors above.")

    if (high and high["spread_f"] >= 5) or (low and low["spread_f"] >= 5):
        line()
        line("  NOTE: methods disagree by 5\u00b0F or more even after weighting -- that's a sign")
        line("  worth double-checking the regime call above against the actual synoptic")
        line("  picture (maps, satellite, radar) rather than trusting the number blindly.")

    line()
    line("This is a regime-weighted combination, not a plain average: methods that fit")
    line("today's pattern (see PATTERN REGIME ASSESSMENT) count more; Analogous Thickness")
    line("is discounted if its analog point's elevation differs a lot from the target's;")
    line("the Dewpoint Method is discounted if tomorrow morning looks windy or cloudy.")
    line("It's still a starting point, not gospel -- per the course's own process, check")
    line("MOS against this, and reason about whether your first guess or MOS is more")
    line("likely wrong today.")
    line("=" * 70)


# ----------------------------------------------------------------------
# Timing check: is now a good time to run the forecast?
# ----------------------------------------------------------------------

MODEL_CYCLES_UTC = [0, 6, 12, 18]
CYCLE_AVAILABILITY_BUFFER_HOURS = 4  # rough wait after a cycle time before guidance is fully posted
DEWPOINT_WINDOW_START_UTC = 15
DEWPOINT_WINDOW_END_UTC = 21


def timing_assessment(lat=None, lon=None, station=None, cities=None, now=None):
    """Assess whether right now is a good time to run the tool, based on:
      - freshness of the most recent GFS/NAM-style model cycle (00/06/12/18Z)
        vs. the ~4h it typically takes Open-Meteo/IEM to post it,
      - whether the tool's fixed 15Z-21Z 'afternoon dewpoint' window (used by
        the Dewpoint Method) has started/finished yet today, and
      - a rough, longitude-based estimate of whether each target's local
        afternoon has happened yet (Persistence/Delta read today's actual
        high, which isn't final until the local afternoon peak has passed).
    This is deliberately approximate -- civil time zones don't track
    longitude exactly -- but it's enough to flag "too early" runs."""
    now = now or datetime.now(timezone.utc)
    info, warnings = [], []

    # --- Model cycle freshness ---
    past_cycles = [c for c in MODEL_CYCLES_UTC if c <= now.hour]
    if past_cycles:
        last_cycle = max(past_cycles)
        hours_since_cycle = (now.hour - last_cycle) + now.minute / 60.0
    else:
        last_cycle = MODEL_CYCLES_UTC[-1]  # yesterday's 18Z
        hours_since_cycle = (now.hour + 24 - last_cycle) + now.minute / 60.0
    hours_since_cycle = round(hours_since_cycle, 1)
    cycle_fresh = hours_since_cycle >= CYCLE_AVAILABILITY_BUFFER_HOURS

    info.append(f"Current time: {now.strftime('%H:%M UTC')} on {now.date().isoformat()}")
    info.append(f"Most recent model cycle: {last_cycle:02d}Z ({hours_since_cycle}h ago)")
    if cycle_fresh:
        info.append(f"That's past the ~{CYCLE_AVAILABILITY_BUFFER_HOURS}h buffer -- this cycle's "
                     "guidance should be fully posted to Open-Meteo/IEM by now.")
    else:
        warnings.append(f"Only {hours_since_cycle}h since the {last_cycle:02d}Z model cycle -- "
                         f"Open-Meteo/IEM may still be ingesting it. Consider waiting until "
                         f"~{CYCLE_AVAILABILITY_BUFFER_HOURS}h after a cycle time "
                         "(00Z/06Z/12Z/18Z) for fresher data.")

    # --- Fixed UTC dewpoint window used by the Dewpoint Method ---
    if now.hour < DEWPOINT_WINDOW_START_UTC:
        warnings.append(f"It's before {DEWPOINT_WINDOW_START_UTC}Z -- today's "
                         f"{DEWPOINT_WINDOW_START_UTC}Z-{DEWPOINT_WINDOW_END_UTC}Z afternoon-dewpoint "
                         "window hasn't started, so the Dewpoint Method will have no reading yet for "
                         "any station whose local afternoon falls in that window.")
    elif now.hour < DEWPOINT_WINDOW_END_UTC:
        warnings.append(f"The {DEWPOINT_WINDOW_START_UTC}Z-{DEWPOINT_WINDOW_END_UTC}Z afternoon-dewpoint "
                         "window is still in progress -- the Dewpoint Method may be using a partial "
                         "reading if you run right now.")
    else:
        info.append(f"The {DEWPOINT_WINDOW_START_UTC}Z-{DEWPOINT_WINDOW_END_UTC}Z afternoon-dewpoint "
                     "window has already completed for today.")
    info.append(f"Note: this window is a FIXED UTC range, not adjusted per station -- for "
                 "Mountain/Pacific stations it actually falls in their late morning, not their "
                 "afternoon, so the Dewpoint Method is structurally weaker for western stations "
                 "regardless of when you run the tool.")

    # --- Rough per-location local-afternoon completeness (for Persistence/Delta) ---
    # IMPORTANT: the tool's ASOS pull only covers the CURRENT UTC calendar day
    # (00Z of today through now) -- see fetch_asos_today. So what matters isn't
    # "what does the local clock read right now" (that's always answerable and
    # doesn't tell you what's in today's UTC-dated data), it's "has enough of
    # TODAY's UTC calendar day elapsed to include the local ~3pm afternoon peak
    # at this longitude." For continental US longitudes, local 3pm maps to a
    # UTC hour-of-day between roughly 19 and 23, comfortably below 24, so this
    # threshold never has to wrap into a second day -- comparing now's elapsed
    # UTC hours directly against it (no modulo) is the correct check. Using a
    # mod-24 "local clock time" comparison instead silently gives a false
    # "complete" reading in the hours right after a fresh UTC day starts (e.g.
    # US evenings), because the local clock reads "evening" while the actual
    # afternoon peak it's describing occurred under YESTERDAY's UTC date --
    # outside the window the tool actually queries.
    targets = []
    if cities:
        targets = [(c["name"], c["lon"]) for c in cities]
    elif lon is not None:
        targets = [(station or "target location", lon)]

    now_elapsed_hours = now.hour + now.minute / 60.0
    incomplete = []
    for name, lon_v in targets:
        threshold_utc_hour = 15.0 - (lon_v / 15.0)  # UTC hour-of-day for local ~3pm
        if now_elapsed_hours < threshold_utc_hour:
            incomplete.append((name, round(threshold_utc_hour, 1)))

    if targets:
        if incomplete:
            names = ", ".join(f"{n} (needs {h}Z)" for n, h in incomplete[:8])
            more = f" and {len(incomplete) - 8} more" if len(incomplete) > 8 else ""
            warnings.append("Today's UTC calendar day hasn't yet reached these locations' local "
                             "~3pm-equivalent UTC hour, so Persistence/Delta's 'today's actual high' "
                             f"isn't in the data yet for: {names}{more}.")
        else:
            info.append("Today's UTC calendar day has already passed all target location(s)' "
                         "local ~3pm-equivalent UTC hour -- today's actual high should be in the data.")

    good_time = cycle_fresh and now.hour >= DEWPOINT_WINDOW_END_UTC and not incomplete

    return {
        "now_utc": now.isoformat(),
        "last_cycle_utc": last_cycle,
        "hours_since_cycle": hours_since_cycle,
        "cycle_fresh": cycle_fresh,
        "dewpoint_window_state": (
            "not_started" if now.hour < DEWPOINT_WINDOW_START_UTC
            else "in_progress" if now.hour < DEWPOINT_WINDOW_END_UTC
            else "complete"
        ),
        "incomplete_local_afternoon": incomplete,
        "good_time_to_run": good_time,
        "info": info,
        "warnings": warnings,
    }


def print_timing_report(assessment):
    print("=" * 70)
    print("TIMING CHECK -- is now a good time to run the forecast?")
    print("=" * 70)
    for line in assessment["info"]:
        print(f"  {line}")
    print()
    if assessment["warnings"]:
        print("  WARNINGS:")
        for w in assessment["warnings"]:
            print(f"  - {w}")
    else:
        print("  No timing concerns detected.")
    print()
    if assessment["good_time_to_run"]:
        print("  VERDICT: good time to run -- model cycle is fresh, the dewpoint window has")
        print("  completed, and today's UTC date has already passed target location(s)'")
        print("  local ~3pm-equivalent hour.")
    else:
        print("  VERDICT: you can still run now, but expect some methods to be less reliable")
        print("  (see warnings above). Because the tool resets its 'today' data at UTC")
        print("  midnight, there's a genuinely narrow nightly window where EVERY continental")
        print("  US city's local afternoon has landed in today's UTC-dated data but that data")
        print("  hasn't rolled over yet: roughly 23:10-23:59 UTC (~7-8pm Eastern during EDT,")
        print("  ~6-7pm Eastern during EST -- Seattle/San Francisco set the limiting threshold).")
        print("  For a single, more easterly city that window opens earlier -- see this")
        print("  city's/these cities' own threshold(s) above.")
    print("=" * 70)


# ----------------------------------------------------------------------
# Email delivery (for scheduled/unattended runs, e.g. via cron)
# ----------------------------------------------------------------------

# Personal default recipient -- override any time with --email-to.
DEFAULT_EMAIL_TO = "megan.christina.geyer@gmail.com"


def render_human_report_to_string(report):
    """Capture print_human_report()'s output as a string, for use as an
    email body, without duplicating its formatting logic."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        print_human_report(report)
    return buf.getvalue()


def format_batch_email_body(results):
    lines = []
    target = local_today() + timedelta(days=1)
    try:
        gen_local = datetime.now(timezone.utc).astimezone(ZoneInfo(LOCAL_TZ_NAME)).strftime("%a %b %d %I:%M %p")
    except Exception:
        gen_local = datetime.now(timezone.utc).isoformat()
    lines.append(f"Forecast for {target:%A %b %d}: most likely high/low and precipitation")
    lines.append(f"(generated {gen_local} Mountain time)")
    lines.append(f"{len(results)} cities -- regime-weighted combination of every method that")
    lines.append("produced a usable number for that city.")
    lines.append("")
    lines.append(f"{'City':<22}{'Station':<9}{'High':>7}{'Low':>7}  {'Precip':<11}Pattern")
    lines.append("-" * 70)
    for r in results:
        rep = r["report"]
        if rep.get("error"):
            lines.append(f"{r['name']:<22}{r['station']:<9}{'n/a':>7}{'n/a':>7}  {'n/a':<11}ERROR: {rep['error']}")
            continue
        syn = rep.get("synthesis", {})
        high, low = syn.get("high"), syn.get("low")
        regime = rep.get("pattern_regime", {}).get("regime", "n/a")
        hi_str = f"{high['value_f']:.0f}F" if high else "n/a"
        lo_str = f"{low['value_f']:.0f}F" if low else "n/a"
        flag = " *" if syn.get("notes") else ""
        pr = format_precip(rep.get("precip"))
        lines.append(f"{r['name']:<22}{r['station']:<9}{hi_str:>7}{lo_str:>7}  {pr:<11}{regime}{flag}")
    lines.append("-" * 70)
    lines.append('Precip = expected total in inches (rain + melted snow), then the chance of')
    lines.append('at least 0.01". "0" means none expected.')
    if any((r["report"].get("synthesis") or {}).get("notes") for r in results):
        lines.append("* methods disagreed so much the high came out below the low; adjusted.")
    shifted = [(r["name"], (r["report"].get("synthesis") or {}).get("correction_high"),
                (r["report"].get("synthesis") or {}).get("correction_low"))
               for r in results if not r["report"].get("error")]
    shifted = [s for s in shifted if s[1] or s[2]]
    if shifted:
        lines.append("Learned bias corrections applied (from the scorecard): " + "; ".join(
            f"{n.split(',')[0]} hi {h:+.0f}/lo {l:+.0f}" if h and l else
            (f"{n.split(',')[0]} hi {h:+.0f}" if h else f"{n.split(',')[0]} lo {l:+.0f}")
            for n, h, l in shifted))

    # Diagnostics: for any city with an n/a high or low, list which methods
    # failed and why, so the cause is visible without digging through logs.
    method_keys = ["persistence", "delta", "analogous_thickness", "analogous_thickness_low",
                   "mos_error_advection", "raw_mos", "nbm", "mos_gfs_nx", "dewpoint_low"]
    diag = []
    for r in results:
        rep = r["report"]
        if rep.get("error"):
            continue
        syn = rep.get("synthesis", {})
        if syn.get("high") and syn.get("low"):
            continue
        problems = []
        for k in method_keys:
            d = rep.get(k, {})
            if d.get("error"):
                problems.append(f"    {d.get('method', k)}: {str(d['error'])[:160]}")
        if problems:
            diag.append(f"  {r['name']} ({r['station']}):")
            diag.extend(problems)
    if diag:
        lines.append("")
        lines.append("DIAGNOSTICS (methods that failed for cities with an n/a):")
        lines.extend(diag)

    lines.append("")
    lines.append("Run with --check-timing to see whether this run happened at a reliable time")
    lines.append("of day for the Persistence/Delta/Dewpoint methods (they depend on today's")
    lines.append("actual observations being complete; Analogous Thickness does not).")
    return "\n".join(lines)


def _check_ascii_credential(name, value):
    """Catch a common macOS gotcha before it becomes a cryptic
    UnicodeEncodeError deep inside smtplib: pasting a password (or the
    quotes around it) from an app with 'smart quotes' enabled (Notes,
    TextEdit, Pages, etc.) silently swaps straight quotes (" ') for curly
    ones (\u201c \u201d \u2018 \u2019), which then get treated as literal
    characters INSIDE the value by the shell -- corrupting it. (The other
    common culprit, non-breaking spaces copied from Google's App Passwords
    page, is already stripped out before this check runs -- see
    send_email.)"""
    for i, ch in enumerate(value):
        if ord(ch) > 127:
            raise RuntimeError(
                f"{name} contains a non-standard character ({ch!r} at position {i}) that's "
                "not valid here. This usually means a curly/smart quote ended up inside the "
                "value -- typically from pasting a password (or the quotes around it) out of "
                "Notes, TextEdit, Pages, or similar, which silently swaps straight quotes for "
                "curly ones. Fix: retype the export/crontab line directly in Terminal, and "
                "either skip quotes entirely around the password (App Passwords have no "
                "spaces or punctuation, so quotes aren't needed) or type the quote characters "
                "yourself in Terminal rather than pasting them."
            )


def send_email(subject, body, to_addr, from_addr=None, app_password=None):
    """Send a plain-text email via Gmail's SMTP relay. Requires a Gmail App
    Password (NOT the account's normal login password) -- generate one at
    https://myaccount.google.com/apppasswords after enabling 2-Step
    Verification. Never hardcode the password in this file; it's read from
    the GMAIL_APP_PASSWORD environment variable (or the app_password
    argument, for programmatic use)."""
    from_addr = from_addr or os.environ.get("GMAIL_ADDRESS") or to_addr
    app_password = app_password or os.environ.get("GMAIL_APP_PASSWORD")
    if not app_password:
        raise RuntimeError(
            "No Gmail App Password found. Set the GMAIL_APP_PASSWORD environment variable "
            "to an App Password generated at https://myaccount.google.com/apppasswords "
            "(requires 2-Step Verification to be enabled on that Google account)."
        )
    # Google's App Passwords page displays the password with spaces every 4
    # characters purely for readability (the real value has none). Copying
    # directly off that page often carries those "spaces" over as non-
    # breaking spaces (U+00A0) rather than regular ones, which end up
    # embedded in the value. Strip ALL whitespace (regular and otherwise)
    # before use -- this is always safe since a real App Password never
    # contains whitespace.
    app_password = re.sub(r"\s+", "", app_password)
    _check_ascii_credential("GMAIL_APP_PASSWORD", app_password)
    _check_ascii_credential("--email-from / GMAIL_ADDRESS", from_addr)
    _check_ascii_credential("--email-to", to_addr)

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = to_addr

    # Prefer certifi's CA bundle when available: on macOS, Python installed
    # from python.org doesn't wire itself up to the system's trusted roots,
    # which otherwise surfaces as ssl.SSLCertVerificationError here. certifi
    # ships its own bundle and sidesteps that regardless of how Python was
    # installed; fall back to the system default if certifi isn't present.
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(from_addr, app_password)
        server.sendmail(from_addr, [to_addr], msg.as_string())


# ----------------------------------------------------------------------
# Learned settings (model/weights.json, written each morning by learn.py)
# ----------------------------------------------------------------------
LEARNED = {"loaded": False, "city_shift": {"high": {}, "low": {}}}


def apply_learned_model(path=None):
    """Load the mix weights and corrections learn.py adopted. Anything
    missing, malformed or out of range is ignored, so the hand-set values
    above stay in charge."""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "model", "weights.json")
    try:
        with open(path) as f:
            w = json.load(f)
    except (OSError, ValueError):
        return False

    def ok(v):
        return isinstance(v, (int, float)) and 0 <= v <= 5

    try:
        for side in ("high", "low"):
            t = (w.get("temp") or {}).get(side) or {}
            for regime in REGIME_WEIGHTS_NBM.values():
                if ok(t.get("nbm")):
                    regime[f"nbm_{side}"] = float(t["nbm"])
                if ok(t.get("gfs")):
                    regime[f"mos_gfs_nx_{side}"] = float(t["gfs"])
                if ok(t.get("raw_mos")):
                    regime[f"raw_mos_{side}"] = float(t["raw_mos"])
        names = {"nbm": "nbm", "gfs": "gfs_mos", "om": "open_meteo"}
        for kind in ("amount", "chance"):
            pw = (w.get("precip") or {}).get(kind) or {}
            vals = {names[k]: float(v) for k, v in pw.items() if k in names and ok(v)}
            if vals and sum(vals.values()) > 0:
                PRECIP_WEIGHTS[kind] = vals
        for side in ("high", "low"):
            cb = (w.get("city_bias") or {}).get(side) or {}
            if cb.get("enabled"):
                LEARNED["city_shift"][side] = {k: max(-4.0, min(4.0, float(v)))
                                              for k, v in (cb.get("shift") or {}).items()}
        LEARNED["live_bias"] = w.get("live_bias") or {}
        ll = w.get("late_low") or {}
        off = ll.get("offset")
        if isinstance(off, (int, float)) and 0 <= off <= 15:
            LEARNED["late_low"] = {"enabled": bool(ll.get("enabled")), "offset": float(off)}
        LEARNED["loaded"] = True
    except Exception as e:
        print(f"Ignoring learned settings: {e}", file=sys.stderr)
        return False
    return True


def learned_city_corrections():
    out = {}
    for side in ("high", "low"):
        for stn, v in LEARNED["city_shift"].get(side, {}).items():
            out.setdefault(stn, {})[side] = v
    return out


def main():
    p = argparse.ArgumentParser(description="Multi-method temperature forecasting tool")
    p.add_argument("--lat", type=float, default=None, help="Target latitude")
    p.add_argument("--lon", type=float, default=None, help="Target longitude")
    p.add_argument("--station", default=None, help="Target ICAO station id (e.g. KORD) for obs/MOS")
    p.add_argument("--all-cities", action="store_true",
                    help="Ignore --lat/--lon/--station and instead run the forecast for the "
                         "built-in list of major US cities (see DEFAULT_CITIES in the script), "
                         "printing a compact high/low table for tomorrow instead of a full report.")
    p.add_argument("--check-timing", action="store_true",
                    help="Print guidance on whether right now is a good time to run the forecast "
                         "(model-cycle freshness, dewpoint-window completeness, local-afternoon "
                         "completeness), then exit without fetching any forecast data. Combine "
                         "with --all-cities to check across the whole city list, or with "
                         "--lat/--lon for a single location.")
    p.add_argument("--model", default=None,
                    help="Open-Meteo model id for the Delta Method, e.g. gfs_seamless, "
                         "nam_conus, icon_seamless (default: Open-Meteo's best-match blend)")
    p.add_argument("--mos-model", default="GFS", choices=sorted(VALID_MOS_MODELS),
                    help="MOS model for MOS Error Advection (default GFS)")
    p.add_argument("--upstream-station", default=None,
                    help="One or more ICAO MOS stations upstream of the target, comma-separated "
                         "(e.g. KOMA,KDSM,KFSD). Errors are averaged across all of them, per the "
                         "course's guidance not to rely on a single station. Run without this "
                         "first, use the Analogous Thickness output's analog lat/lon to pick "
                         "candidates, then re-run.")
    p.add_argument("--valid-hour", default="auto",
                    help="UTC hour tomorrow for Analogous Thickness's HIGH estimate, or 'auto' "
                         "(default) for each city's local ~3 PM")
    p.add_argument("--low-valid-hour", default="auto",
                    help="UTC hour tomorrow morning for Analogous Thickness's LOW estimate, or "
                         "'auto' (default) for each city's local ~6 AM")
    p.add_argument("--dewpoint-subtract", type=float, default=2.0,
                    help="Degrees F to subtract from afternoon dewpoint for low forecast (0-3, default 2)")
    p.add_argument("--regime-weights", default=DEFAULT_REGIME_WEIGHTS, choices=sorted(REGIME_WEIGHTS_TABLES),
                    help="Which REGIME_WEIGHTS table drives the final synthesis: 'scorecard' (default, "
                         "fit from the morning scorecard's graded results), 'current' (the original "
                         "hand-derived table), 'alt' (slide-derived, unvalidated), or 'fitted' (empirically "
                         "fit + holdout-validated on 90 days at KORD, Jun-Sep only -- see "
                         "REGIME_WEIGHTS_FITTED's comment for caveats before using this elsewhere).")
    p.add_argument("--json", action="store_true", help="Output raw JSON instead of a formatted report")
    p.add_argument("--save-forecasts", default=None, metavar="DIR",
                   help="With --all-cities: also save the forecast to DIR/<target date>.csv "
                        "so score_forecasts.py can grade it later")
    p.add_argument("--email", action="store_true",
                    help="Email the results (in addition to printing them) via Gmail's SMTP relay. "
                         "Requires the GMAIL_APP_PASSWORD environment variable to be set to a Gmail "
                         "App Password (see README.md for setup). Intended for unattended/cron runs.")
    p.add_argument("--email-to", default=os.environ.get("TEMP_FORECAST_EMAIL_TO", DEFAULT_EMAIL_TO),
                    help=f"Recipient address for --email (default: {DEFAULT_EMAIL_TO}, or "
                         "$TEMP_FORECAST_EMAIL_TO if set)")
    p.add_argument("--email-from", default=os.environ.get("GMAIL_ADDRESS"),
                    help="Sending Gmail address for --email (default: $GMAIL_ADDRESS env var, "
                         "falling back to --email-to if unset -- i.e. sending to yourself)")
    args = p.parse_args()

    if args.check_timing:
        cities = DEFAULT_CITIES if args.all_cities else None
        assessment = timing_assessment(lat=args.lat, lon=args.lon, station=args.station, cities=cities)
        if args.json:
            print(json.dumps(assessment, indent=2, default=str))
        else:
            print_timing_report(assessment)
        return

    if not args.all_cities and (args.lat is None or args.lon is None or not args.station):
        p.error("--lat, --lon, and --station are required unless --all-cities is given")

    try:
        if args.all_cities:
            results = run_all_cities(
                model=args.model, mos_model=args.mos_model, valid_hour=args.valid_hour,
                low_valid_hour=args.low_valid_hour, dewpoint_subtract=args.dewpoint_subtract,
                upstream_station=args.upstream_station, regime_weights=args.regime_weights,
            )
            corrections = learned_city_corrections()
            if BIAS_CORRECTION_ENABLED and not os.environ.get("TEMP_FORECAST_NO_CORRECTION"):
                try:
                    corrections = learn_bias_corrections()
                except Exception as e:
                    print(f"Could not learn bias corrections: {e}", file=sys.stderr)
            postprocess_results(results, corrections)
            if args.json:
                print(json.dumps(results, indent=2, default=str))
            else:
                print_batch_summary(results)
            if args.save_forecasts:
                try:
                    save_batch_forecast_csv(results, args.save_forecasts)
                except Exception as e:  # never let saving block the email
                    print(f"Could not save forecast CSV: {e}", file=sys.stderr)
                    print(f"[report] blocked: could not save the forecast CSV: {e}")
            if args.email:
                today = local_today().isoformat()
                send_email(
                    subject=f"Forecast for {local_today() + timedelta(days=1):%a %b %d} -- {len(results)} cities",
                    body=format_batch_email_body(results),
                    to_addr=args.email_to, from_addr=args.email_from,
                )
                print(f"[report] did: emailed the forecast for {len(results)} cities")
        else:
            report = build_report(args)
            if args.json:
                print(json.dumps(report, indent=2, default=str))
            else:
                print_human_report(report)
            if args.email:
                today = local_today().isoformat()
                send_email(
                    subject=f"Tomorrow's forecast for {report['station']} ({today})",
                    body=render_human_report_to_string(report),
                    to_addr=args.email_to, from_addr=args.email_from,
                )
    except requests.exceptions.SSLError:
        print("SSL certificate error while contacting the weather APIs.", file=sys.stderr)
        print("On macOS with a python.org install, this usually means Python's own CA bundle", file=sys.stderr)
        print("was never set up. Fix with one of:", file=sys.stderr)
        print('  open "/Applications/Python 3.x/Install Certificates.command"', file=sys.stderr)
        print("  pip3 install --upgrade certifi", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.ConnectionError as e:
        print(f"Network error contacting the weather APIs: {e}", file=sys.stderr)
        print("Check your internet connection, or that a firewall/VPN isn't blocking", file=sys.stderr)
        print("api.open-meteo.com or mesonet.agron.iastate.edu.", file=sys.stderr)
        sys.exit(1)
    except ssl.SSLCertVerificationError:
        print("SSL certificate error while connecting to Gmail's SMTP server.", file=sys.stderr)
        print("On macOS with a python.org install, this usually means Python's own CA bundle", file=sys.stderr)
        print("was never set up. Fix with one of:", file=sys.stderr)
        print('  open "/Applications/Python 3.x/Install Certificates.command"', file=sys.stderr)
        print("  pip3 install --upgrade certifi", file=sys.stderr)
        sys.exit(1)
    except smtplib.SMTPAuthenticationError:
        print("Gmail rejected the login. Make sure GMAIL_APP_PASSWORD is a 16-character App", file=sys.stderr)
        print("Password (not your normal Gmail password) generated at", file=sys.stderr)
        print("https://myaccount.google.com/apppasswords, and that GMAIL_ADDRESS/--email-from", file=sys.stderr)
        print("matches the Google account that password belongs to.", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)


apply_learned_model()

if __name__ == "__main__":
    main()
