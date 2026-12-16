"""Fake terminal and SDK only. Exercise the one-click path without contacting any account."""

import contextlib
import io
import json
import os
import sys
import warnings
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import tq_readonly as tq


class Screen(io.StringIO):
    def isatty(self):
        return True


class FakeSdk:
    def __init__(self, *, auth, web_gui, debug):
        assert not web_gui and not debug
        self.sample = SimpleNamespace(
            datetime="2026-12-16 09:15:00", volume=4567, last_price=98765, open_interest=56789
        )
        self.ticks = iter(["09:15:01", "09:15:02"])
        (Path.home() / "temporary-sdk-file").write_text("fake cache")

    def query_quotes(self, **kw):
        return ["CZCE.SF703"]

    def get_quote(self, symbol):
        return self.sample

    def wait_update(self, *, deadline):
        tick = next(self.ticks, None)
        if not tick:
            return False
        self.sample.datetime = "2026-12-16 " + tick
        return True

    def is_changing(self, q, field):
        return True

    def close(self):
        pass


class TestEntry(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.out = Screen()
        self.user = "local-user-fixture"
        self.secret = "local-secret-fixture"
        self.at = datetime(2026, 12, 16, 9, 15, 2, tzinfo=tq.BJT)

    def run_local(self, auth, interactive=True):
        old = os.umask(0o077)
        self.addCleanup(os.umask, old)
        original = tq.probe

        def probe(*a, **kw):
            return original(*a, **kw, clock=lambda: self.at)

        module = SimpleNamespace(TqApi=FakeSdk, TqAuth=auth)
        with (
            patch.object(tq, "ROOT", self.root),
            patch.object(tq, "BASE", Path.cwd()),
            patch.dict(os.environ),
            patch.object(tq.logging, "disable"),
            patch.object(tq, "probe", side_effect=probe),
            patch.dict(sys.modules, {"tqsdk": module}),
            patch.object(tq.getpass, "getpass", side_effect=[self.user, self.secret]) as ask,
            patch.object(sys, "stdin", Screen() if interactive else io.StringIO()),
            contextlib.redirect_stdout(self.out),
            warnings.catch_warnings(),
        ):
            code = tq.local_login("CZCE.SF703", seconds=60)
        if not interactive:
            ask.assert_not_called()
        text = self.out.getvalue() + "".join(p.read_text() for p in self.root.rglob("*") if p.is_file())
        for restricted in (self.user, self.secret, "98765.0", "4567.0", "56789.0", "fake cache"):
            self.assertNotIn(restricted, text)
        self.assertFalse(list(self.root.glob("sdk-*")))
        return code, json.loads((self.root / "check.json").read_text())

    def test_logged_in_live_summary_only(self):
        code, state = self.run_local(lambda *args: object())
        self.assertEqual(code, 0)
        self.assertEqual(state["stage"], "updates")
        self.assertFalse(state["raw_quotes_saved"])
        self.assertFalse(state["order_entry"])
        self.assertEqual(len(list((self.root / "verified").glob("*.json"))), 1)
        self.assertEqual(state["approx_lag_seconds"], [1, 0])
        for key in ("password", "account", "auth", "last_price", "volume", "open_interest"):
            self.assertNotIn(key, state)

    def test_auth_failure_no_leak(self):
        def fail(*args):
            raise ValueError("密码错误 " + " ".join(args))

        code, state = self.run_local(fail)
        self.assertEqual(code, 1)
        self.assertEqual(state["stage"], "auth_error")
        self.assertFalse((self.root / "verified").exists())

    def test_pipe_refused(self):
        code, state = self.run_local(lambda *args: object(), interactive=False)
        self.assertEqual(code, 1)
        self.assertEqual(state["stage"], "local_terminal")

    def test_bad_identity_nonnumeric_or_future(self):
        for changes in (
            {"volume": -1},
            {"volume": 0.5},
            {"open_interest": float("nan")},
            {"exchange_id": "OTHER"},
            {"instrument_id": "SF704"},
            {"last_price": 0},
            {"datetime": (self.at + timedelta(seconds=6)).isoformat()},
        ):
            data = {"datetime": self.at.isoformat(), "last_price": 1, "volume": 0, "open_interest": 0}
            data.update(changes)
            self.assertIsNone(tq.fields_of(SimpleNamespace(**data), "CZCE.SF703", self.at))

    def test_break_weekend(self):
        for hour, minute in ((8, 59), (10, 15), (11, 30), (13, 29), (15, 0), (21, 1)):
            self.assertFalse(tq.session_time(self.at.replace(hour=hour, minute=minute)))
        self.assertFalse(tq.session_time(self.at + timedelta(days=3)))
        for hour, minute in ((9, 0), (10, 30), (13, 30), (14, 59)):
            self.assertTrue(tq.session_time(self.at.replace(hour=hour, minute=minute)))
