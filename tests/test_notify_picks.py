import os
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import notify_picks as n

NOW = datetime(2026, 12, 25, 7, 21, tzinfo=timezone.utc)   # 12:21 AM Denver, 2:21 AM Eastern


def row(**kw):
    return dict({"snap_utc": "2026-12-25T07:20+00:00", "target_date": "2026-12-25", "station": "KDEN", "side": "high",
                 "lo": "50", "hi": "51", "our_p": "0.3000", "bet": "NO", "entry": "0.5", "fee": "0.02",
                 "edge": "0.180", "result": ""}, **kw)


class NotifyTest(unittest.TestCase):
    def test_only_new_bets_from_this_run_best_first(self):
        log = [row(snap_utc="2026-12-24T13:45+00:00", edge="0.9"), row(bet="", edge=""), row(),
               row(edge="0.300", station="KSEA"), row(result="yes")]
        self.assertEqual([r["edge"] for r in n.fresh_picks(log, NOW)], ["0.300", "0.180"])

    def test_past_cutoff_is_dropped(self):
        late = datetime(2026, 12, 25, 8, 1, tzinfo=timezone.utc)   # 3:01 AM Eastern, 1:01 AM Denver
        log = [row(side="low", station="KNYC", snap_utc="2026-12-25T07:59+00:00"),
               row(side="low", snap_utc="2026-12-25T07:59+00:00")]
        self.assertEqual([r["station"] for r in n.fresh_picks(log, late)], ["KDEN"])

    def test_old_snapshot_or_empty_log_sends_nothing(self):
        later = datetime(2026, 12, 25, 9, 0, tzinfo=timezone.utc)
        for log, now in (([], NOW), ([row()], later)):
            with mock.patch.object(n.pt, "read_log", return_value=log), mock.patch.object(n, "send") as send:
                n.main([], now)
                send.assert_not_called()

    def test_message_shows_odds_of_the_chosen_side(self):
        subject, body = n.message([row()])
        self.assertEqual(subject, "1 fresh paper suggestion")
        self.assertIn("Denver, CO high 12-25: NO 50-51F at 50c (our odds 70%, edge 18c)", body)
        self.assertIn("no real orders", body)
        self.assertEqual(n.bracket(row(lo="")), "51F or below")
        self.assertEqual(n.bracket(row(hi="")), "50F or above")

    def test_every_city_fits_in_one_telegram_message(self):
        subject, body = n.message([row(station="KSFO", lo="", target_date="2026-12-25")] * len(n.pt.SERIES))
        self.assertLess(len(subject) + len(body), 4000)

    def test_email_only_when_telegram_did_not_send(self):
        for sent, channel in ((True, "Telegram"), (False, "email")):
            with mock.patch.object(n.kit, "telegram", return_value=sent), mock.patch.object(n.tf, "send_email") as mail:
                self.assertEqual(n.send("s", "b"), channel)
                self.assertEqual(mail.called, not sent)


if __name__ == "__main__":
    unittest.main()
