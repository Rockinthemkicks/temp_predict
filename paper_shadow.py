"""Fixed, read-only market/model blend for prospective paper calibration.

Never influences paper_trade.snapshot(), the existing forecaster, or orders.
The comparison uses the first *eligible* settled quote for each ticker.
The rule was specified on Dec 24, 2026; observations from Dec 25 UTC on are
a separately reported prospective sample, not a retuned historical fit.
"""
from datetime import date, datetime, timezone
from statistics import mean
from zoneinfo import ZoneInfo

PROSPECTIVE_START = datetime(2026, 12, 25, tzinfo=timezone.utc)
CUTOFF = {"low": 3, "high": 9}


def number(value):
    try:
        if value is None or value == "":
            return None
        v = float(value)
        return v if 0 <= v <= 1 else None
    except (ValueError, TypeError):
        return None


def eligible(row, station_zones, max_spread=0.10):
    """Return (snapshot UTC, p_model_yes, p_market_yes) or None."""
    try:
        stamp = datetime.fromisoformat(row["snap_utc"])
        if stamp.tzinfo is None:
            return None
        local = stamp.astimezone(ZoneInfo(station_zones[row["station"]]))
        target = date.fromisoformat(row["target_date"])
        cutoff = CUTOFF[row["side"]]
        if not (local.date() < target or
                (local.date() == target and local.hour < cutoff)):
            return None
        p, bid, ask = (number(row.get(k)) for k in ("our_p", "yes_bid", "yes_ask"))
        if None in (p, bid, ask) or ask < bid or ask - bid > max_spread:
            return None
        return stamp.astimezone(timezone.utc), p, (bid + ask) / 2
    except (KeyError, ValueError, TypeError):
        return None


def pairs(rows, station_zones, max_spread=0.10):
    """Deduplicate each settled ticker to its first eligible captured quote."""
    first = {}
    for row in rows:
        if row.get("result") not in ("yes", "no") or not row.get("ticker"):
            continue
        e = eligible(row, station_zones, max_spread)
        if e is None:
            continue
        stamp, p, market = e
        ticker = row["ticker"]
        if ticker not in first or stamp < first[ticker][0]:
            first[ticker] = (stamp, p, market, int(row["result"] == "yes"), row["side"])
    return list(first.values())


def scores(items):
    if not items:
        return {"n": 0, "model": None, "market": None, "blend": None}
    return {
        "n": len(items),
        "model": mean((p - o) ** 2 for _, p, _, o, _ in items),
        "market": mean((m - o) ** 2 for _, _, m, o, _ in items),
        "blend": mean(((p + m) / 2 - o) ** 2 for _, p, m, o, _ in items),
    }


def first_rows(rows, station_zones, max_spread=0.10):
    """First eligible settled row per ticker: [(stamp, p_model, p_market, outcome, row)]."""
    first = {}
    for row in rows:
        if row.get("result") not in ("yes", "no") or not row.get("ticker"):
            continue
        e = eligible(row, station_zones, max_spread)
        if e and (row["ticker"] not in first or e[0] < first[row["ticker"]][0]):
            first[row["ticker"]] = (*e, int(row["result"] == "yes"), row)
    return list(first.values())


def new_highs_report(rows, station_zones, max_spread=0.10):
    """Current vs new highs odds vs market, on the same first eligible quotes. Test only."""
    s = [(p, number(r.get("shadow_p")), m, o, r) for _, p, m, o, r in first_rows(rows, station_zones, max_spread)
         if r["side"] == "high" and number(r.get("shadow_p")) is not None]
    if not s:
        return ["New highs odds (test only): no settled brackets yet."]
    cur, new, mkt = (mean((x[i] - x[3]) ** 2 for x in s) for i in range(3))
    days = len({x[4]["target_date"] for x in s})
    return [f"New highs odds (test only): {len(s)} brackets over {days} days; Brier current {cur:.4f}, "
            f"new {new:.4f}, market {mkt:.4f} (lower is better). Not used for bets."]


def price_moves(rows, station_zones, max_spread=0.10):
    """For each paper bet, how far the market's mid price moved toward our side by the last snapshot
    that was still before the trading cutoff. Prices after the cutoff are left out: by then the
    market can see the day's temperatures, so they only repeat who won."""
    later = {}
    for row in rows:
        e = eligible(row, station_zones, max_spread)
        if e and (row["ticker"] not in later or e[0] > later[row["ticker"]][0]):
            later[row["ticker"]] = (e[0], e[2])
    out = []
    for row in rows:
        if row.get("bet") not in ("YES", "NO"):
            continue
        e = eligible(row, station_zones, max_spread)
        if e and later[row["ticker"]][0] > e[0]:
            move = later[row["ticker"]][1] - e[2]
            out.append(move if row["bet"] == "YES" else -move)
    return out


def shadow_report(rows, station_zones, max_spread=0.10):
    eligible_pairs = pairs(rows, station_zones, max_spread)
    lines = []
    for label, sample in (
        ("Historical (before Dec 25 UTC)", [x for x in eligible_pairs if x[0] < PROSPECTIVE_START]),
        ("Prospective (Dec 25 UTC onward)", [x for x in eligible_pairs if x[0] >= PROSPECTIVE_START]),
    ):
        s = scores(sample)
        if not s["n"]:
            lines.append(f"50/50 shadow model {label}: no eligible settled brackets yet.")
        else:
            nh = sum(x[4] == "high" for x in sample)
            lines.append(
                f"50/50 shadow model {label}: {s['n']} pre-cutoff brackets "
                f"({nh} high, {s['n'] - nh} low); Brier raw {s['model']:.4f}, "
                f"market {s['market']:.4f}, blend {s['blend']:.4f} (lower is better). "
                "For evaluation only; not the paper execution model."
            )
    return lines
