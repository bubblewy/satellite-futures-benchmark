import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

import tq_readonly as tq


class Fake:
    def __init__(self, t, series=()):
        self.q = SimpleNamespace(datetime=t, last_price=1, open_interest=4, volume=2)
        self.series = list(series)

    def query_quotes(self, **kwargs):
        assert kwargs == {
            "ins_class": "FUTURE",
            "exchange_id": "CZCE",
            "product_id": "SF",
            "expired": False,
        }
        return ["CZCE.SF703", "CZCE.SF704", "CZCE.SM703", "KQ.m@CZCE.SF"]

    def get_quote(self, symbol):
        assert symbol == "CZCE.SF703"
        return self.q

    def wait_update(self, deadline):
        if not self.series:
            return False
        self.q.datetime = self.series.pop(0)
        return True

    def is_changing(self, obj, field):
        return field == "datetime"


class TestProbe(unittest.TestCase):
    def setUp(self):
        self.t = datetime(2026, 12, 16, 10, 1, 3, tzinfo=tq.BJT)
        self.clock = lambda: self.t
        self.s = {}

    def report(self, stage, **fields):
        self.s.update(stage=stage, **fields)
        return stage

    def run_probe(self, delta, symbol="CZCE.SF703"):
        series = [(self.t + timedelta(seconds=k)).isoformat() for k in delta]
        return tq.probe(Fake(series[0], series[1:]), symbol, self.report, clock=self.clock)

    def test_stale_snapshot(self):
        self.assertEqual(self.run_probe([-300, -230, -140]), "snapshot")
        self.assertEqual(self.s["fresh_updates"], 0)

    def test_duplicates(self):
        self.assertEqual(self.run_probe([-4, -4, -4, -6, -3]), "snapshot")
        self.assertEqual(self.s["duplicate_time_count"], 2)
        self.assertEqual(self.s["out_of_order"], 1)

    def test_live_multiple_times(self):
        self.assertEqual(self.run_probe([-3, -2, 0]), "updates")
        self.assertEqual(self.s["contracts_found"], 2)
        self.assertNotIn("last_price", self.s)
        self.assertFalse(self.s["raw_quotes_saved"])

    def test_empty(self):
        a = Fake("")
        self.assertEqual(tq.probe(a, "CZCE.SF703", self.report, clock=self.clock), "no_data")

    def test_no_match(self):
        self.assertEqual(self.run_probe([0], "CZCE.SF901"), "no_symbol")

    def test_off_scope(self):
        self.assertFalse(tq.SF.fullmatch("KQ.m@CZCE.SF"))

    def test_only_unambiguous_month_mapping(self):
        pool, chosen = tq.choose(["CZCE.SF2703", "CZCE.SM2703", "KQ.m@CZCE.SF"], "CZCE.SF703")
        self.assertEqual(pool, ["CZCE.SF2703"])
        self.assertEqual(chosen, "CZCE.SF2703")
        self.assertIsNone(tq.choose(["CZCE.SF2703", "CZCE.SF3703"], "CZCE.SF703")[1])
        self.assertEqual(tq.choose(["CZCE.SF703", "CZCE.SF2703"], "CZCE.SF703")[1], "CZCE.SF703")

    def test_recent_market_stamp_after_break_is_not_live(self):
        self.t = self.t.replace(hour=10, minute=15, second=5)
        self.assertEqual(self.run_probe([-10, -9, -8]), "snapshot")
        self.assertEqual(self.s["fresh_updates"], 0)

    def test_error_redaction(self):
        self.assertEqual(tq.safer_reason(ValueError("密码出错 / REDACT_ME")), "auth_error")

    def test_no_order_operations(self):
        from pathlib import Path

        s = (Path(__file__).parent.parent / "tq_readonly.py").read_text()
        for method in ("insert_order(", "cancel_order(", "TqAccount(", "TqKq(", "set_target_volume("):
            self.assertNotIn(method, s)
