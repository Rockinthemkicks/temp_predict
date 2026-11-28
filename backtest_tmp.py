"""One-off backtest (temporary): what NBM and GFS MOS forecast for each day
Nov 2-27 2026, using the 00Z run of the target day -- the run a midnight
forecast uses -- graded later against the official climate report."""
import csv, json, sys, time
from datetime import date, datetime, timedelta
import temp_forecast as tf

tf._IEM_MIN_INTERVAL_S = 1.0
tf.RETRY_BUDGET_S = 900
START, END = date(2026, 11, 2), date(2026, 11, 27)

def try_formats():
    for fmt in ("%Y-%m-%dT%H:%MZ", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%SZ", "%Y%m%d%H%M"):
        rt = datetime(2026, 11, 10, 0, 0).strftime(fmt)
        try:
            d = tf.fetch_mos("KDEN", "NBS", runtime=rt)
        except Exception as e:
            print("format", fmt, "->", e); continue
        rows = d.get("data", [])
        got = {r.get("runtime") for r in rows}
        print("format", fmt, "-> rows", len(rows), "runtimes", list(got)[:3], flush=True)
        if rows and any(str(g).startswith("2026-11-10 00:00") or str(g).startswith("2026-11-10T00:00") for g in got):
            return fmt
    sys.exit("no runtime format returned the requested run")

def maxmin(rows, target):
    hi = lo = None
    for r in rows:
        ft = str(r.get("ftime", "")).replace("T", " ")[:16]
        if ft == f"{target + timedelta(days=1)} 00:00":
            hi = tf._pick(r, "n_x", "txn")
        elif ft == f"{target} 12:00":
            lo = tf._pick(r, "n_x", "txn")
    return hi, lo

fmt = try_formats()
out = []
for c in tf.DEFAULT_CITIES:
    st, lon = c["station"], c["lon"]
    off = tf.std_offset_hours(st, lon)
    d = START
    while d <= END:
        row = {"target_date": d.isoformat(), "city": c["name"], "station": st}
        rt = datetime(d.year, d.month, d.day, 0, 0).strftime(fmt)
        for model, tag in (("NBS", "nbm"), ("GFS", "gfs")):
            try:
                rows = tf.fetch_mos(st, model, runtime=rt).get("data", [])
                row[f"{tag}_runtime"] = rows[0].get("runtime") if rows else ""
                hi, lo = maxmin(rows, d)
                row[f"{tag}_high"], row[f"{tag}_low"] = hi, lo
                if model == "NBS":
                    amt = lambda r: None if tf._pick(r, "q06") is None else tf._pick(r, "q06") / 100.0
                else:
                    row["raw_mos_high"], row["raw_mos_low"] = tf.mos_tmax_tmin_for_date({"data": rows}, d.isoformat())
                    amt = lambda r: None if tf._pick(r, "q06") is None else tf.GFS_QPF_CATEGORY_INCHES.get(int(tf._pick(r, "q06")), 0.0)
                a, p = tf._mos_precip_for_day(rows, d, off, amt)
                row[f"{tag}_precip"], row[f"{tag}_pop"] = a, p
            except Exception as e:
                row[f"{tag}_error"] = str(e)[:120]
        out.append(row)
        d += timedelta(days=1)
    print("done", c["name"], flush=True)

actual = {}
for c in tf.DEFAULT_CITIES:
    try:
        res = tf.http_get("https://mesonet.agron.iastate.edu/json/cli.py", {"station": c["station"], "year": 2026}).json().get("results", [])
        for r in res:
            actual[(c["station"], r.get("valid"))] = (r.get("high"), r.get("low"), r.get("precip"), r.get("snow"))
    except Exception as e:
        print("cli error", c["station"], e)
for row in out:
    a = actual.get((row["station"], row["target_date"]), (None,) * 4)
    row["act_high"], row["act_low"], row["act_precip"], row["act_snow"] = a

fields = sorted({k for r in out for k in r}, key=lambda k: (k not in ("target_date", "city", "station"), k))
with open("backtest_results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out)
print("rows", len(out), "errors", sum(1 for r in out if r.get("nbm_error") or r.get("gfs_error")))
