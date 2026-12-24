import csv
import os
import sys
import tempfile
import unittest
from datetime import date
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paper_trade as pt
import shadow_odds as so
from paper_shadow import new_highs_report, price_moves

TZ = {"KDEN": "America/Denver"}


def row(**k):
    return dict({"snap_utc": "2026-12-24T07:20+00:00", "target_date": "2026-12-24", "station": "KDEN", "side": "high",
                 "ticker": "T", "result": "yes", "our_p": ".8", "shadow_p": ".9", "yes_bid": ".30", "yes_ask": ".34",
                 "bet": ""}, **k)


class ShadowOdds(unittest.TestCase):
    def test_probabilities(self):
        p = so.degree_probs([-1.0, 0.0, 1.0] * 40, 50.4)
        self.assertAlmostEqual(sum(p.values()), 1)
        self.assertGreater(p[51], p[49])   # leans toward the unrounded side

    def test_centre(self):
        self.assertEqual(so.centre({"fc_high": "50", "raw_high": "50.4"}), 50.4)
        self.assertEqual(so.centre({"fc_high": "53", "raw_high": "50.4"}), 53)
        self.assertIsNone(so.centre({"fc_high": "", "raw_high": "50.4"}))

    def test_only_uses_results_known_the_night_before(self):
        mk = lambda d, a: {"target_date": d, "act_high": a, "nbm_high": "50", "mos_gfs_nx_high": "50",
                           "raw_mos_high": "50", "station": "KDEN"}
        rows = [mk("2026-12-22", 51.0)] * 100 + [mk("2026-12-23", 90.0)] * 5
        self.assertEqual(max(so.fit_errors(date(2026, 12, 24), rows)), 1.0)

    def test_failure_never_raises(self):
        with mock.patch.object(so, "fit_errors", side_effect=OSError("x")):
            s = so.ShadowHighs()
        self.assertIsNone(s.prob({"fc_high": "50"}, 50, 51))
        self.assertIn("OSError", s.problem)

    def test_report(self):
        self.assertIn("no settled", new_highs_report([row(shadow_p="")], TZ)[0])
        self.assertIn("1 brackets over 1 days; Brier current 0.0400, new 0.0100", new_highs_report([row()], TZ)[0])

    def test_price_moves_ignore_after_cutoff(self):
        bet = row(bet="NO")
        late = row(snap_utc="2026-12-24T18:00+00:00", yes_bid=".00", yes_ask=".02")
        self.assertEqual(price_moves([bet, late], TZ), [])
        mid = row(snap_utc="2026-12-24T13:45+00:00", yes_bid=".20", yes_ask=".24")
        self.assertAlmostEqual(price_moves([bet, mid, late], TZ)[0], 0.10)

    def test_snapshot_bets_do_not_depend_on_shadow(self):
        """Same bets with the test odds on, off, or absurd; old log rows survive the new column."""
        day = max(f[:-4] for f in os.listdir(os.path.join(pt.ROOT, "forecasts")) if f.endswith(".csv"))
        d = date.fromisoformat(day)
        fc = int(float(pt.forecast_for(d)["KDEN"]["fc_high"]))
        ev = f"KXHIGHDEN-{d:%y%b%d}".upper()
        mk = [dict(ticker=f"{ev}-B{lo}", event_ticker=ev, strike_type="between", floor_strike=lo, cap_strike=lo + 1,
                   yes_bid=10, yes_ask=14, no_bid=86, no_ask=90) for lo in range(fc - 4, fc + 5, 2)]

        out = []
        for sp in (0.5, None, 0.0):
            with tempfile.TemporaryDirectory() as t:
                log = os.path.join(t, "log.csv")
                with open(log, "w") as f:
                    f.write("snap_utc,target_date,series,ticker,bet,result\nold,2026-01-01,S,OLD,,yes\n")
                with mock.patch.object(pt, "LOG", log), mock.patch.object(pt, "markets", lambda s, st=None: mk if s == "KXHIGHDEN" else []), \
                        mock.patch.object(so.ShadowHighs, "prob", lambda *a: sp), mock.patch("builtins.print"):
                    real = pt.datetime
                    pt.datetime = type("C", (real,), {"now": classmethod(lambda c, tz=None: real.fromisoformat(day + "T07:20:00+00:00"))})
                    try:
                        pt.snapshot()
                    finally:
                        pt.datetime = real
                with open(log) as f:
                    rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["ticker"], "OLD")
            out.append([(r["ticker"], r["our_p"], r["bet"], r["entry"], r["edge"]) for r in rows[1:]])
        self.assertEqual(sum(bool(x[2]) for x in out[0]), 1)
        self.assertEqual(out[0], out[1])
        self.assertEqual(out[0], out[2])


if __name__ == "__main__":
    unittest.main()
