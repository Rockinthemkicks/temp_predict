#!/usr/bin/env python3
"""
notify_picks.py -- tell the owner when a paper-trading run has fresh suggestions.

One message per run, listing the paper bets that run just recorded, best edge
first. Runs with no new paper bet send nothing. Uses Telegram when
TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set, and email (the same Gmail
settings as the daily forecast) when they aren't or when Telegram fails.

Read-only: it never changes the log, the odds or the betting rules, and it
places no orders.   python3 notify_picks.py [--dry-run]
"""
import argparse
import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import paper_trade as pt
import temp_forecast as tf
from handbook import kit

DASHBOARD = "https://rockinthemkicks.github.io/temp_predict/"
# Only the run that just finished counts, so an old snapshot is never announced again.
JUST_NOW = timedelta(minutes=30)
CITY = {c["station"]: c["name"] for c in tf.DEFAULT_CITIES}


def fresh_picks(log, now):
    """Paper bets from the newest snapshot that are still before their local cutoff."""
    stamps = [r["snap_utc"] for r in log if r["snap_utc"]]
    if not stamps:
        return []
    latest = max(stamps, key=datetime.fromisoformat)
    if not timedelta(0) <= now - datetime.fromisoformat(latest) <= JUST_NOW:
        return []
    picks = [r for r in log if r["snap_utc"] == latest and r["bet"] and not r["result"] and before_cutoff(r, now)]
    return sorted(picks, key=lambda r: -float(r["edge"]))


def before_cutoff(r, now):
    local = now.astimezone(ZoneInfo(pt.DISPLAY_TZ.get(r["station"], "America/New_York")))
    day = local.date().isoformat()
    return day < r["target_date"] or (day == r["target_date"] and local.hour < pt.TRADE_BEFORE_LOCAL_HOUR[r["side"]])


def bracket(r):
    if r["lo"] == "":
        return f"{r['hi']}F or below"
    if r["hi"] == "":
        return f"{r['lo']}F or above"
    return f"{r['lo']}F" if r["lo"] == r["hi"] else f"{r['lo']}-{r['hi']}F"


def line(r):
    p = float(r["our_p"])
    ours = p if r["bet"] == "YES" else 1 - p
    return (f"{CITY.get(r['station'], r['station'])} {r['side']} {r['target_date'][5:]}: {r['bet']} {bracket(r)} at "
            f"{float(r['entry']) * 100:.0f}c (our odds {ours:.0%}, edge {float(r['edge']) * 100:.0f}c)")


def message(picks):
    n = len(picks)
    subject = f"{n} fresh paper suggestion{'' if n == 1 else 's'}"
    body = "\n".join(["Paper trading only, no real orders. Through Dec 24 the market's prices were more accurate than our odds,",
                      "so a very large edge often means our forecast is off. Prices are from the snapshot, not live.",
                      DASHBOARD, ""] + [line(r) for r in picks])
    return subject, body


def send(subject, body):
    if kit.telegram(f"{subject}\n{body}"):
        return "Telegram"
    tf.send_email(subject, body, os.environ.get("TEMP_FORECAST_EMAIL_TO") or tf.DEFAULT_EMAIL_TO)
    return "email"


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description="Send the newest paper suggestions to the owner.")
    ap.add_argument("--dry-run", action="store_true", help="print the message instead of sending it")
    a = ap.parse_args(argv)
    picks = fresh_picks(pt.read_log(), now or datetime.now(timezone.utc))
    if not picks:
        print("No fresh suggestions; nothing sent.")
        return
    subject, body = message(picks)
    if a.dry_run:
        print(f"{subject}\n{body}")
        return
    print(f"Sent {len(picks)} suggestions by {send(subject, body)}.")


if __name__ == "__main__":
    main()
