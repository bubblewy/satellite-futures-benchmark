"""All fixtures are synthetic; never modify the user's archive or use a network."""

import json
import sqlite3
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import capture
from feeds import (
    audit,
    cycle,
    gfs,
    himawari,
    market,
    report,
    sentinel,
    snapshot,
    transport,
)
from feeds.common import LOCAL, Invalid, cutoff, iso, parse
from feeds.store import Store

D = date(2030, 1, 2)


def t(h=19, m=30, s=0):
    return datetime(D.year, D.month, D.day, h, m, s, tzinfo=LOCAL)


class TestArchive(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.clock = t()
        self.st = Store(self.root, clock=lambda: self.clock)
        self.addCleanup(self.st.db.close)
        self.st.batch = "synthetic-offline"

    def receipt(self, body=b"first", *, day=D, feed="warehouse", bad="", key=None):
        return self.st.receipt(
            feed,
            key or str(day),
            self.clock - timedelta(milliseconds=20),
            self.clock,
            market.address(day, "warehouse"),
            "",
            200,
            0,
            "",
            "",
            "",
            body,
            bad,
        )

    def entry(self, body=b"first", day=D, rows=2):
        r = self.receipt(body, day=day)
        return self.st.publish(
            "warehouse",
            str(day),
            datetime.combine(day, t().timetz()).replace(hour=0, minute=0),
            {"trade_date": str(day), "by_product": {"SF": {"rows": rows}}},
            [r],
        )

    def test_version_first_seen_and_reversion(self):
        first = self.entry()
        self.clock += timedelta(seconds=30)
        again = self.entry()
        asof = self.clock
        self.clock += timedelta(seconds=30)
        changed = self.entry(b"new", rows=3)
        self.clock += timedelta(seconds=30)
        reverted = self.entry()
        self.assertEqual([v["revision"] for v in (first, again, changed, reverted)], [1, 1, 2, 3])
        self.assertEqual(self.st.selected("warehouse", str(D), asof)["id"], first["id"])
        self.assertEqual(self.st.versions("warehouse", self.clock)[0]["id"], reverted["id"])
        self.assertEqual(self.st.verify()["revisions"], 2)

    def test_content_diff_requires_version_even_if_facts_same(self):
        self.entry()
        self.assertEqual(self.entry(b"same meaning")["revision"], 2)

    def test_append_only(self):
        self.entry()
        for sql in ("DELETE FROM checks", "UPDATE requests SET ok=0"):
            with self.assertRaises(sqlite3.IntegrityError):
                self.st.db.execute(sql)
            self.st.db.rollback()

    def test_lock(self):
        with self.st.writer():
            with self.assertRaises(Invalid), self.st.writer():
                pass
            self.assertIn("正在", capture.live_status(self.root))
        self.assertIn("未运行", capture.live_status(self.root))

    def test_read_only(self):
        self.entry()
        with Store(self.root, read_only=True) as st:
            with self.assertRaises(Invalid), st.writer():
                pass
            self.assertEqual(st.verify()["valid_checks"], 1)

    def test_bad_request_is_not_an_input(self):
        r = self.receipt(body=b"short", bad="Content-Range 不符")
        self.assertFalse(self.st.blob_path(r["body_sha"]).exists())
        with self.assertRaises(Invalid):
            self.st.publish("warehouse", str(D), t(), {}, [r])

    def test_first_day_and_late_revision(self):
        self.clock = t(19, 59, 59)
        old = self.entry()
        with self.assertRaises(Invalid):
            snapshot.freeze(self.st, D)
        self.clock = t(20, 0, 1)
        new = self.entry(b"new", rows=3)
        frozen = snapshot.freeze(self.st, D)
        self.assertEqual(frozen["inputs"]["warehouse"]["id"], old["id"])
        self.assertEqual(self.st.newest("warehouse", str(D))["id"], new["id"])
        self.clock += timedelta(minutes=1)
        self.entry(b"later", rows=4)
        self.assertEqual(snapshot.freeze(self.st, D), frozen)
        self.assertTrue(snapshot.restore(self.st, frozen)["reproducible"])
        self.assertEqual(
            snapshot.restore(self.st, frozen, details=True)["warehouse"]["by_product"]["SF"]["rows"], 2
        )
        self.assertEqual(self.st.verify()["frozen_days"], 1)
        self.assertEqual(audit.check(self.st)["replayed"][0]["products"], 1)
        self.assertTrue(report.status(self.st, D)["fixed"])
        self.assertIn("20:00 已封存", report.describe(report.status(self.st, D)))

    def test_received_on_time_checked_late(self):
        self.clock = t(19, 59, 59)
        r = self.receipt()
        self.clock = t(20, 0, 1)
        self.st.publish("warehouse", str(D), t(), {"trade_date": str(D), "by_product": {}}, [r])
        self.assertIn("warehouse", snapshot.freeze(self.st, D)["core_missing"])

    def test_history_excludes_preview_and_retains_unobserved_day(self):
        self.entry()
        folder = self.root / "reports"
        report.save_report(self.st, D, folder)
        self.assertFalse((folder / "近期封存记录.md").exists())
        self.clock = t(21) + timedelta(days=1)
        self.assertEqual(len(cycle.freeze_past(self.st)), 2)
        report.save_report(self.st, D, folder)
        md = (folder / "近期封存记录.md").read_text()
        self.assertIn("2 个已封存自然日", md)
        self.assertIn("0 日四项核心输入齐全", md)
        self.assertIn(str(D + timedelta(days=1)), md)
        self.assertIn("未收日报", md)

    def test_short_trial_fixed_asof_replay_and_no_future(self):
        folder = self.root / "short-trial"
        self.clock = t(16, 29)
        original = self.entry()
        with self.assertRaises(Invalid):
            report.save_report(self.st, D, folder, as_of=t(16, 30))
        self.clock = t(16, 30, 1)
        self.entry(b"new", rows=3)
        report_row = report.save_report(self.st, D, folder, as_of=t(16, 30))
        self.assertFalse(report_row["fixed"])
        self.assertTrue(report_row["specified_asof"])
        self.assertIsNone(snapshot.frozen(self.st, D))
        path = folder / report_row["saved_manifest"]
        self.assertEqual(path.name, str(D) + "_163000清单.json")
        doc = json.loads(path.read_text())
        self.assertEqual(doc["inputs"]["warehouse"]["id"], original["id"])
        self.assertEqual(doc["asof"], iso(t(16, 30)))
        self.assertEqual(doc["cutoff_bjt"], iso(cutoff(D)))
        self.clock = t(20, 1)
        self.assertNotEqual(snapshot.freeze(self.st, D), doc)
        self.assertEqual(snapshot.restore(self.st, doc), report_row["replay"])
        self.assertEqual(report.save_report(self.st, D, folder, as_of=t(16, 30)), report_row)

    def test_at_exact_limit(self):
        self.clock = cutoff(D)
        self.entry()
        self.assertNotIn("warehouse", snapshot.freeze(self.st, D)["core_missing"])

    def test_historical_download_cannot_rewrite_past(self):
        y = D - timedelta(days=1)
        self.entry(day=y)
        self.assertIn("warehouse", snapshot.plan(self.st, y, cutoff(y))["core_missing"])
        self.clock = t(20, 1)
        self.assertEqual([r["day"] for r in cycle.freeze_past(self.st)], [str(D)])
        self.assertEqual(cycle.freeze_past(self.st), [])

    def test_cannot_use_future_or_clock_rollback(self):
        with self.assertRaises(Invalid):
            snapshot.plan(self.st, D, t(19, 31))
        self.entry()
        self.clock = t(19, 29)
        with self.assertRaises(Invalid):
            self.entry()
        self.clock = t(20, 3)
        with self.assertRaises(Invalid):
            snapshot.plan(self.st, D, t(20, 1))
        snapshot.freeze(self.st, D)
        self.clock = t(19, 59)
        with self.assertRaises(Invalid):
            self.entry()

    def test_detects_blob_change(self):
        self.entry()
        self.st.blob_path(self.st.request(1)["body_sha"]).write_bytes(b"other")
        with self.assertRaises(Invalid):
            self.st.verify()
        with self.assertRaises(Invalid):
            snapshot.restore(self.st, snapshot.plan(self.st, D, self.clock))

    def test_detects_manifest_change(self):
        self.entry()
        self.clock = t(20, 1)
        doc = snapshot.freeze(self.st, D)
        doc["inputs"] = {}
        with self.assertRaises(Invalid):
            snapshot.restore(self.st, doc)
        (self.root / "frozen" / (str(D) + ".json")).write_text("{}")
        with self.assertRaises(Invalid):
            self.st.verify()

    def test_rejected_input_does_not_poison_other_sources(self):
        def fail(*_):
            raise ValueError("not for public logs")

        with (
            patch.object(market, "gather", side_effect=fail),
            patch.object(gfs, "gather", return_value=[{"ok": True}]),
        ):
            out = cycle.collect(self.st, D, [("market", {}), ("weather", {})], announce=lambda *_: None)
        self.assertEqual([x["ok"] for x in out], [False, True])
        self.assertEqual(out[0]["reason"], "ValueError")

    def test_foreground_watch_time_limit_and_lock_release(self):
        self.entry()
        self.clock = t(19, 59, 50)

        def advance(seconds):
            self.clock += timedelta(seconds=seconds)

        with (
            patch.object(cycle, "due", return_value=[]),
            patch.object(cycle.time, "sleep", side_effect=advance),
            patch("builtins.print"),
        ):
            cycle.watch(self.st, t(20, 0, 0))
        self.assertEqual(json.loads((self.root / "watch.json").read_text())["status"], "stopped")
        self.assertIsNotNone(snapshot.frozen(self.st, D))
        with self.st.writer():
            pass

    def test_weekend_and_market_refresh(self):
        self.assertNotIn("market", dict(cycle.due(self.st, t(15, 24))))
        self.assertIn("market", dict(cycle.due(self.st, t(15, 25))))
        self.assertNotIn("market", dict(cycle.due(self.st, t(18, 0) + timedelta(days=3))))
        self.clock = t(16, 0)
        self.entry()
        self.assertEqual(dict(cycle.due(self.st, t(16, 1)))["market"]["parts"], ["quotes"])
        self.assertIn("warehouse", dict(cycle.due(self.st, t(19, 16)))["market"]["parts"])

    def test_gap_and_qc_history(self):
        for minute in (0, 20):
            slot = t(15, minute).strftime("%Y-%m-%dT%H:%M")
            end = t(15, minute + 9)
            self.st.publish("h9", slot, end, {"end": iso(end)}, [self.receipt(feed="h9", key=slot)])
        for key, tag, obs in [
            ("past", "usable", t() - timedelta(days=1)),
            ("today", "scl_missing", t(12)),
        ]:
            self.st.publish("s2", key, obs, {}, [self.receipt(feed="s2", key=key)], tag)
        doc = snapshot.plan(self.st, D, self.clock)
        self.assertEqual(doc["satellite"]["h9"]["missing_within"], [str(D) + "T15:10"])
        self.assertEqual(doc["inputs"]["s2_last_usable"]["logical_key"], "past")
        self.assertIn("s2_usable_today", doc["optional_missing"])
        self.assertEqual(snapshot.restore(self.st, doc)["products"], 4)


class TestFormats(unittest.TestCase):
    def test_no_credentials_or_unknown_host(self):
        for u in (
            "http://www.czce.com.cn/",
            "https://a@www.czce.com.cn/",
            "https://www.czce.com.cn/?token=mock",
            "https://www.czce.com.cn.fake/",
            "https://s3.us-west-2.amazonaws.com/other/",
            "file:///tmp/test",
        ):
            with self.assertRaises(Invalid):
                transport.validate(u)

    def test_http_range_rules(self):
        args = [206, 0, b"abc", (4, 6), "bytes 4-6/10", '"a"', '"a"']
        self.assertFalse(transport.reason(*args))
        for index, value in [
            (0, 200),
            (1, 28),
            (2, b"ab"),
            (4, "bytes 4-6/6"),
            (4, "bytes 3-5/10"),
            (6, '"b"'),
        ]:
            copy = args.copy()
            copy[index] = value
            self.assertTrue(transport.reason(*copy))

    def test_timezone(self):
        self.assertEqual(parse("2030-01-02T12:00:00Z"), cutoff(D))
        self.assertEqual(capture.bjt("2030-01-02T20:00:00"), cutoff(D))
        with self.assertRaises(Invalid):
            parse("2030-01-02T12:00:00")

    def test_gfs_two_cycles_one_target_year_boundary(self):
        a, b = gfs.specs(date(2026, 12, 31))
        self.assertEqual(a[1], b[1])
        self.assertEqual(a[1].date(), date(2027, 1, 1))
        self.assertEqual(a[1].hour, 14)
        for init, target, h, _ in (a, b):
            self.assertEqual(init + timedelta(hours=h), target)
        self.assertEqual(len(set(gfs.GRID)), 45)

    def test_reject_inconsistent_gfs(self):
        a, _b = gfs.specs(D)
        with self.assertRaises(Invalid):
            gfs.find_region(b"missing", a[0], a[2])
        with self.assertRaises(Invalid):
            gfs.decode(b"short", *a[:3], "T")
        with self.assertRaises(Invalid):
            gfs.pair(
                [
                    {},
                ]
            )

    def test_warehouse_detail(self):
        lines = [
            ["日报 " + str(D)],
            ["品种：硅铁 SF " + str(D)],
            ["编号", "仓单数量", "当日增减"],
            ["1", "15", "-2"],
            ["2", "7", "3"],
            ["总计", "22", "1"],
        ]
        self.assertEqual(market.parse_warehouse(lines, D)["SF"]["rows"], 2)
        lines[-1][-1] = "3"
        with self.assertRaises(Invalid):
            market.parse_warehouse(lines, D)

    def test_daily_scope_and_status(self):
        header = [
            "合约",
            "昨结算",
            "今开盘",
            "最高价",
            "最低价",
            "今收盘",
            "今结算",
            "涨跌1",
            "涨跌2",
            "成交量",
            "持仓量",
            "增减量",
            "成交额",
            "交割结算价",
        ]
        values = ["SF001", "1", "2", "3", "1", "2", "2", "1", "1", "2", "1", "1", "1", ""]
        rows = [[str(D)], header, values, ["小计"]]
        self.assertIsNone(market.parse_daily(rows, D)["SF001"]["delivery_settlement"])
        with self.assertRaises(Invalid):
            market.parse_daily(rows, D + timedelta(days=1))
        with self.assertRaises(Invalid):
            market.parse_daily(rows + [values], D)
        values[5] = "4"
        with self.assertRaises(Invalid):
            market.parse_daily(rows, D)

    def test_s2_mask(self):
        masks = sentinel.geometry()
        self.assertEqual(masks["core"].sum(), 302)
        self.assertEqual(masks["ring"].sum(), 4404)
        self.assertFalse((masks["core"] & masks["ring"]).any())

    def test_h9_time_and_listing(self):
        self.assertEqual(himawari.stamp("202612162350000").strftime("%m%d%H%M"), "12170750")
        with self.assertRaises(Invalid):
            himawari.parse_catalog(b"<List><IsTruncated>true</IsTruncated></List>")
