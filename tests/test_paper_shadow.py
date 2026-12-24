import unittest
from paper_shadow import pairs, scores, shadow_report

TZ = {"KDEN": "America/Denver"}


def row(**kwargs):
    return dict({"snap_utc":"2026-12-24T14:00+00:00","target_date":"2026-12-24",
                 "station":"KDEN","side":"high","ticker":"T","result":"yes",
                 "our_p":".8","yes_bid":".3","yes_ask":".4"}, **kwargs)


class ShadowTest(unittest.TestCase):
    def test_fixed_probability_and_first_quote(self):
        r = [row(snap_utc="2026-12-24T15:30+00:00",our_p=".1",yes_bid=".5",yes_ask=".55"),
             row(yes_bid=".30",yes_ask=".39"),
             row(ticker="AFTER",snap_utc="2026-12-24T16:00+00:00"),
             row(ticker="UNSETTLED",result=""),
             row(ticker="WIDE",yes_ask=".50"),
             row(ticker="CROSSED",yes_bid=".5"),
             row(ticker="MISSING",our_p=""),
             row(ticker="LOW",side="low"),
             row(ticker="UNZONED",snap_utc="2026-12-24T14:00:00")]
        result = scores(pairs(r,TZ))
        self.assertEqual(result["n"],1)
        self.assertAlmostEqual(result["model"],.04)
        self.assertAlmostEqual(result["market"],(1-.345)**2)
        self.assertAlmostEqual(result["blend"],(1-(.8+.345)/2)**2)

    def test_prospective_and_empty(self):
        r=[row(yes_ask=".39"),row(ticker="NEW",snap_utc="2026-12-25T14:00+00:00",
                                  target_date="2026-12-25",result="no",yes_ask=".39")]
        out=shadow_report(r,TZ)
        self.assertIn("Historical",out[0])
        self.assertIn("1 pre-cutoff brackets",out[0])
        self.assertIn("Prospective",out[1])
        self.assertIn("1 pre-cutoff brackets",out[1])
        self.assertTrue(all("no eligible" in x for x in shadow_report([],TZ)))

    def test_cutoff_local_dst(self):
        summer=[row(snap_utc="2026-07-01T15:00+00:00",target_date="2026-07-01"),
                row(ticker="OK",snap_utc="2026-07-01T14:59+00:00",target_date="2026-07-01",yes_ask=".39")]
        self.assertEqual([r[1] for r in pairs(summer,TZ)],[.8])


if __name__ == "__main__":
    unittest.main()
