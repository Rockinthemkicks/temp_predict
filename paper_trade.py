#!/usr/bin/env python3
"""
paper_trade.py -- test the bracket odds against real Kalshi prices without
spending anything. NO REAL ORDERS: this only reads public market data.

  python3 paper_trade.py snapshot   price every open temperature bracket with
                                    our odds; log it; record a paper bet (1
                                    contract) where our edge after fees is
                                    at least EDGE_MIN
  python3 paper_trade.py settle     fill in Kalshi's own result for settled
                                    brackets, and the paper profit or loss
  python3 paper_trade.py report     how it is going (also printed as [report]
                                    lines for the team log)

The log is paper_log.csv (kept on the paper-log branch by
.github/workflows/paper.yml). One row per bracket per snapshot.

What the report answers
  1. Are our probabilities more accurate than the market's prices?
     (Brier score on settled brackets, ours vs the market's mid price, using
     each bracket's first snapshot.) If not, there is no edge, whatever the
     paper profit says.
  2. Paper profit after fees, per bet and in total.
  3. Did the price move our way after we bet? (market mid at the last snapshot
     before the trading cutoff vs at entry; consistently positive is the best
     sign of real edge. close_price is the last trade once the result was
     known, so it is not used for this.)
  4. Does Kalshi's result agree with the official number we grade against?
     Disagreements mean the market settles on a different station or rule.

The bracket odds come from the day-ahead (midnight) forecast. Later in the
day the market knows the observations so far and our day-ahead odds do not,
so only morning snapshots are traded.
"""
import argparse
import csv
import math
import os
import re
import statistics as st
import sys
import time
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import requests

import brackets
from paper_shadow import new_highs_report, price_moves, shadow_report
from shadow_odds import ShadowHighs
from live_forecast import DISPLAY_TZ

ROOT = os.path.dirname(os.path.abspath(__file__))
API = "https://api.elections.kalshi.com/trade-api/v2"
LOG = os.path.join(ROOT, "paper_log.csv")
HISTORY = os.path.join(ROOT, "scores", "history.csv")

EDGE_MIN = 0.05          # paper-bet only when our probability beats the price + fee by 5 cents
FEE_RATE = 0.07          # Kalshi taker fee: ceil(FEE_RATE * P * (1 - P) * 100) cents per contract (check current fee schedule)
MAX_SPREAD = 0.10        # skip brackets whose bid/ask spread is wider than 10 cents (price is not meaningful)
# The day-ahead odds know nothing about today's observations, and the market
# does. Only paper-bet before the event can have started: lows (usually near
# dawn) before 3 AM local, highs before 9 AM local, on the target day.
TRADE_BEFORE_LOCAL_HOUR = {"low": 3, "high": 9}
PRICE_RANGE = (0.03, 0.97)   # a 1-2 cent price means the market already knows; skip

# Kalshi series -> the station we forecast. settles_on is the station the
# market's rules name (checked 2026-12-18: "maximum temperature recorded at
# Chicago (CLIMDW) ... according to The Weather Company"). Chicago settles on
# Midway and Houston on Hobby, which we forecast since 2026-12-18 (KMDW, KHOU).
# When settles_on is not our station, brackets are logged, never bet.
SERIES = {
    "KXHIGHTATL": {"station": "KATL", "side": "high", "settles_on": "KATL"},
    "KXLOWTATL": {"station": "KATL", "side": "low", "settles_on": "KATL"},
    "KXHIGHAUS": {"station": "KAUS", "side": "high", "settles_on": "KAUS"},
    "KXLOWTAUS": {"station": "KAUS", "side": "low", "settles_on": "KAUS"},
    "KXHIGHTBOS": {"station": "KBOS", "side": "high", "settles_on": "KBOS"},
    "KXLOWTBOS": {"station": "KBOS", "side": "low", "settles_on": "KBOS"},
    "KXHIGHTDC": {"station": "KDCA", "side": "high", "settles_on": "KDCA"},
    "KXLOWTDC": {"station": "KDCA", "side": "low", "settles_on": "KDCA"},
    "KXHIGHDEN": {"station": "KDEN", "side": "high", "settles_on": "KDEN"},
    "KXLOWTDEN": {"station": "KDEN", "side": "low", "settles_on": "KDEN"},
    "KXHIGHTDAL": {"station": "KDFW", "side": "high", "settles_on": "KDFW"},
    "KXLOWTDAL": {"station": "KDFW", "side": "low", "settles_on": "KDFW"},
    "KXHIGHTEWR": {"station": "KEWR", "side": "high", "settles_on": "KEWR"},
    "KXLOWTEWR": {"station": "KEWR", "side": "low", "settles_on": "KEWR"},
    "KXHIGHTHOU": {"station": "KHOU", "side": "high", "settles_on": "KHOU"},
    "KXLOWTHOU": {"station": "KHOU", "side": "low", "settles_on": "KHOU"},
    "KXHIGHTLV": {"station": "KLAS", "side": "high", "settles_on": "KLAS"},
    "KXLOWTLV": {"station": "KLAS", "side": "low", "settles_on": "KLAS"},
    "KXHIGHLAX": {"station": "KLAX", "side": "high", "settles_on": "KLAX"},
    "KXLOWTLAX": {"station": "KLAX", "side": "low", "settles_on": "KLAX"},
    "KXHIGHMIA": {"station": "KMIA", "side": "high", "settles_on": "KMIA"},
    "KXLOWTMIA": {"station": "KMIA", "side": "low", "settles_on": "KMIA"},
    "KXHIGHTMIN": {"station": "KMSP", "side": "high", "settles_on": "KMSP"},
    "KXLOWTMIN": {"station": "KMSP", "side": "low", "settles_on": "KMSP"},
    "KXHIGHTNOLA": {"station": "KMSY", "side": "high", "settles_on": "KMSY"},
    "KXLOWTNOLA": {"station": "KMSY", "side": "low", "settles_on": "KMSY"},
    "KXHIGHNY": {"station": "KNYC", "side": "high", "settles_on": "KNYC"},
    "KXLOWTNYC": {"station": "KNYC", "side": "low", "settles_on": "KNYC"},
    "KXHIGHTOKC": {"station": "KOKC", "side": "high", "settles_on": "KOKC"},
    "KXLOWTOKC": {"station": "KOKC", "side": "low", "settles_on": "KOKC"},
    "KXHIGHCHI": {"station": "KMDW", "side": "high", "settles_on": "KMDW"},
    "KXLOWTCHI": {"station": "KMDW", "side": "low", "settles_on": "KMDW"},
    "KXHIGHPHIL": {"station": "KPHL", "side": "high", "settles_on": "KPHL"},
    "KXLOWTPHIL": {"station": "KPHL", "side": "low", "settles_on": "KPHL"},
    "KXHIGHTPHX": {"station": "KPHX", "side": "high", "settles_on": "KPHX"},
    "KXLOWTPHX": {"station": "KPHX", "side": "low", "settles_on": "KPHX"},
    "KXHIGHTSATX": {"station": "KSAT", "side": "high", "settles_on": "KSAT"},
    "KXLOWTSATX": {"station": "KSAT", "side": "low", "settles_on": "KSAT"},
    "KXHIGHTSEA": {"station": "KSEA", "side": "high", "settles_on": "KSEA"},
    "KXLOWTSEA": {"station": "KSEA", "side": "low", "settles_on": "KSEA"},
    "KXHIGHTSFO": {"station": "KSFO", "side": "high", "settles_on": "KSFO"},
    "KXLOWTSFO": {"station": "KSFO", "side": "low", "settles_on": "KSFO"},
}
COLUMNS = ["snap_utc", "target_date", "series", "ticker", "station", "side", "lo", "hi", "fc", "our_p",
           "yes_bid", "yes_ask", "no_bid", "no_ask", "last_price", "volume", "bet", "entry", "fee", "edge",
           "result", "kalshi_value", "close_price", "pnl",
           "shadow_p"]   # shadow_p: test odds for highs (shadow_odds.py), never used for bets


# ----------------------------------------------------------------------
# Kalshi public market data (no account, no keys)
# ----------------------------------------------------------------------
def get(path, params=None):
    for i in range(4):
        try:
            r = requests.get(API + path, params=params or {}, timeout=30)
            if r.status_code == 429:
                time.sleep(2 * (i + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if i == 3:
                raise
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"Kalshi API kept refusing {path}")


def markets(series, status=None):
    out, cursor = [], None
    while True:
        p = {"series_ticker": series, "limit": 200}
        if status:
            p["status"] = status
        if cursor:
            p["cursor"] = cursor
        j = get("/markets", p)
        out += j.get("markets") or []
        cursor = j.get("cursor")
        if not cursor:
            return out


def cents(m, key):
    """Price in dollars (0-1) from either the *_dollars string or the cents field."""
    v = m.get(f"{key}_dollars")
    if v not in (None, ""):
        return float(v)
    v = m.get(key)
    return None if v is None else float(v) / 100.0


def bracket_of(m):
    """Inclusive whole-degree range (lo, hi); None = open-ended."""
    t = m.get("strike_type")
    lo, hi = m.get("floor_strike"), m.get("cap_strike")
    if t == "between":
        return int(round(lo)), int(round(hi))
    if t in ("greater", "greater_or_equal"):
        return (int(math.floor(lo)) + 1 if t == "greater" else int(math.ceil(lo))), None
    if t in ("less", "less_or_equal"):
        return None, (int(math.ceil(hi)) - 1 if t == "less" else int(math.floor(hi)))
    return None


MONTHS = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def event_date(m):
    g = re.search(r"-(\d{2})([A-Z]{3})(\d{2})(?:-|$)", m.get("event_ticker") or m.get("ticker", ""))
    return date(2000 + int(g.group(1)), MONTHS[g.group(2)], int(g.group(3))) if g else None


def fee(p):
    return math.ceil(round(FEE_RATE * p * (1 - p) * 100, 6)) / 100.0


# ----------------------------------------------------------------------
# Log
# ----------------------------------------------------------------------
def read_log():
    if not os.path.exists(LOG):
        return []
    with open(LOG, newline="") as f:
        return list(csv.DictReader(f))


def write_log(rows):
    with open(LOG, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})


def fnum(v):
    return None if v in (None, "") else float(v)


# ----------------------------------------------------------------------
# Snapshot
# ----------------------------------------------------------------------
def forecast_for(target):
    p = os.path.join(ROOT, "forecasts", f"{target.isoformat()}.csv")
    if not os.path.exists(p):
        return {}
    with open(p, newline="") as f:
        return {r["station"]: r for r in csv.DictReader(f)}


def snapshot():
    models = brackets.load_models()
    shadow = ShadowHighs()
    log = read_log()
    bet_on = {(r["target_date"], r["series"]) for r in log if r["bet"]}   # one bet per city, side and day
    best = {}
    now = datetime.now(timezone.utc)
    rows, bets, skipped = [], 0, []
    for series, cfg in SERIES.items():
        try:
            ms = markets(series, "open")
        except Exception as e:
            skipped.append(f"{series}: {e}")
            continue
        for m in ms:
            target, br = event_date(m), bracket_of(m)
            if target is None or br is None:
                continue
            fcrow = forecast_for(target).get(cfg["station"])
            model = models.get(cfg["side"])
            v = (fcrow or {}).get(f"fc_{cfg['side']}")
            if not model or v in (None, ""):
                continue
            fc = int(round(float(v)))
            p = brackets.range_prob(brackets.degree_probs(model, fc, cfg["station"]), *br)
            yb, ya, nb, na = (cents(m, k) for k in ("yes_bid", "yes_ask", "no_bid", "no_ask"))
            row = {"snap_utc": now.isoformat(timespec="minutes"), "target_date": target.isoformat(),
                   "series": series, "ticker": m["ticker"], "station": cfg["station"], "side": cfg["side"],
                   "lo": "" if br[0] is None else br[0], "hi": "" if br[1] is None else br[1],
                   "fc": fc, "our_p": f"{p:.4f}", "yes_bid": yb, "yes_ask": ya, "no_bid": nb, "no_ask": na,
                   "last_price": cents(m, "last_price"), "volume": m.get("volume_fp", m.get("volume", ""))}
            sp = shadow.prob(fcrow, *br) if cfg["side"] == "high" else None
            row["shadow_p"] = "" if sp is None else f"{sp:.4f}"
            local = now.astimezone(ZoneInfo(DISPLAY_TZ.get(cfg["station"], "America/New_York")))
            event = (row["target_date"], series)
            tradeable = (cfg["settles_on"] == cfg["station"] and event not in bet_on
                         and (local.date() < target or
                              (local.date() == target and local.hour < TRADE_BEFORE_LOCAL_HOUR[cfg["side"]])))
            if tradeable and ya is not None and yb is not None and ya - yb <= MAX_SPREAD:
                for side, price, prob in (("YES", ya, p), ("NO", na, 1 - p)):
                    if price is None or not PRICE_RANGE[0] <= price <= PRICE_RANGE[1]:
                        continue
                    f = fee(price)
                    edge = prob - price - f
                    if edge >= EDGE_MIN and edge > best.get(event, (0, None, None))[0]:
                        best[event] = (edge, row, (side, price, f))
            rows.append(row)
    for event, (edge, row, (side, price, f)) in best.items():
        row.update(bet=side, entry=price, fee=f, edge=f"{edge:.3f}")
        bets += 1
    write_log(log + rows)
    print(f"[report] did: paper snapshot of {len(rows)} brackets, {bets} paper bets (edge >= {EDGE_MIN:.2f} after fees)")
    if shadow.problem:
        print(f"[report] finding: new highs odds not logged: {shadow.problem}")
    for s in skipped:
        print(f"[report] finding: could not read {s}")
    return rows


# ----------------------------------------------------------------------
# Settle
# ----------------------------------------------------------------------
def settle():
    log = read_log()
    open_tickers = sorted({r["ticker"] for r in log if not r["result"]})
    done = {}
    for t in open_tickers:
        try:
            m = get(f"/markets/{t}").get("market") or {}
        except Exception as e:
            print(f"could not read {t}: {e}", file=sys.stderr)
            continue
        res = (m.get("result") or "").lower()
        if res in ("yes", "no") and m.get("status") in ("settled", "finalized", "determined"):
            done[t] = (res, cents(m, "last_price"), m.get("expiration_value") or "")
    n = 0
    for r in log:
        if r["ticker"] in done and not r["result"]:
            res, close, value = done[r["ticker"]]
            r["result"], r["kalshi_value"] = res, value
            r["close_price"] = "" if close is None else close
            if r["bet"]:
                won = (r["bet"] == "YES") == (res == "yes")
                r["pnl"] = f"{(1.0 if won else 0.0) - float(r['entry']) - float(r['fee']):.2f}"
                n += 1
    write_log(log)
    print(f"[report] did: settled {len(done)} brackets ({n} paper bets)")


# ----------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------
def official_actuals():
    out = {}
    if os.path.exists(HISTORY):
        with open(HISTORY, newline="") as f:
            for h in csv.DictReader(f):
                for side in ("high", "low"):
                    v = fnum(h.get(f"act_{side}"))
                    if v is not None:
                        out[(h["target_date"], h["station"], side)] = int(round(v))
    return out


def report():
    log = read_log()
    settled = [r for r in log if r["result"]]
    lines = []
    first = {}
    for r in settled:
        first.setdefault(r["ticker"], r)
    pairs = []
    for r in first.values():
        yb, ya = fnum(r["yes_bid"]), fnum(r["yes_ask"])
        if yb is None or ya is None or ya - yb > MAX_SPREAD:
            continue
        o = 1.0 if r["result"] == "yes" else 0.0
        pairs.append(((float(r["our_p"]) - o) ** 2, ((yb + ya) / 2 - o) ** 2))
    if pairs:
        ours, mkt = st.mean(p[0] for p in pairs), st.mean(p[1] for p in pairs)
        lines.append(f"Accuracy on {len(pairs)} settled brackets (Brier, lower is better): ours {ours:.4f}, "
                     f"market price {mkt:.4f} -> {'we are MORE accurate' if ours < mkt else 'the market is more accurate'}.")
    else:
        lines.append("No settled brackets yet.")
    bets = [r for r in log if r["bet"]]
    graded = [r for r in bets if r["pnl"] != ""]
    if graded:
        pnl = sum(float(r["pnl"]) for r in graded)
        risk = sum(float(r["entry"]) + float(r["fee"]) for r in graded)
        wins = sum(float(r["pnl"]) > 0 for r in graded)
        claimed = st.mean(float(r["edge"]) for r in graded)
        lines.append(f"Paper bets: {len(graded)} settled ({len(bets) - len(graded)} open), won {wins}; "
                     f"profit {pnl:+.2f} dollars on {risk:.2f} risked ({pnl / risk:+.0%}); "
                     f"edge we claimed {claimed:.3f}/contract, got {pnl / len(graded):+.3f}.")
    else:
        lines.append(f"Paper bets: {len(bets)} placed, none settled yet.")
    moves = price_moves(log, DISPLAY_TZ, MAX_SPREAD)
    if moves:
        lines.append(f"Price moved our way after entry, before the cutoff, on {sum(m > 0 for m in moves)} of {len(moves)} "
                     f"bets with a later snapshot (average {st.mean(moves):+.3f}).")
    elif bets:
        lines.append("Price moves after entry: no bet has a second snapshot before its cutoff yet.")
    # Kalshi's settled value vs the official number we grade against (one per
    # city, side and day). Differences mean another station or data source.
    act = official_actuals()
    seen, agree, bad = set(), 0, {}
    for r in first.values():
        key = (r["target_date"], r["station"], r["side"])
        a, k = act.get(key), fnum(r.get("kalshi_value"))
        if a is None or k is None or key in seen:
            continue
        seen.add(key)
        if int(round(k)) == a:
            agree += 1
        else:
            bad.setdefault(r["series"], []).append(f"{r['target_date'][5:]} {int(round(k))} vs {a}")
    if seen:
        n_bad = sum(len(v) for v in bad.values())
        lines.append(f"Kalshi's settled value vs our official number: {agree} match, {n_bad} differ"
                     + (" (" + "; ".join(f"{k}: " + ", ".join(v[:3]) for k, v in sorted(bad.items())) + ")" if bad else "") + ".")
    # Independent, fixed-form probability comparison; does not change bets or grading.
    lines.extend(shadow_report(log, DISPLAY_TZ, MAX_SPREAD))
    lines.extend(new_highs_report(log, DISPLAY_TZ, MAX_SPREAD))
    for l in lines:
        print("[report] finding: " + l)
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("snapshot", "settle", "report", "all"))
    a = ap.parse_args()
    if a.command in ("settle", "all"):
        settle()
    if a.command in ("snapshot", "all"):
        snapshot()
    if a.command in ("report", "all"):
        report()


if __name__ == "__main__":
    main()
