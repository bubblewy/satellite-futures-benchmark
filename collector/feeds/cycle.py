"""Polling rules for the running foreground program. No system scheduler or auto-start."""

from __future__ import annotations

import json
import shutil
import time
import uuid
from datetime import datetime, timedelta

from . import gfs, himawari, market, sentinel, snapshot
from .common import cutoff, iso, parse, require, write_json
from .transport import Web

SOURCES = ("market", "weather", "h9", "s2")
INTERVAL = 600


def expected_market_day(day):
    # A planning hint only. The date on an authentic exchange file is the final evidence.
    return day.weekday() < 5


def batching(t):
    return t.strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:10]


def needs(st, feed, key, t, *, refresh="", failure_pause=900):
    last = st.newest(feed, key, asof=t)
    if last and (not refresh or last["checked_at"][:16] >= str(t.date()) + "T" + refresh):
        return False
    tried = st.one("SELECT max(received_at) x FROM requests WHERE feed=? AND logical_key=?", (feed, key))[
        "x"
    ]
    return not tried or (t - parse(tried)).total_seconds() >= failure_pause


def due(st, t):
    day = t.date()
    key = str(day)
    hm = t.strftime("%H:%M")
    jobs = []
    if expected_market_day(day) and hm >= "15:25":
        refresh = "19:15" if "19:15" <= hm < "20:00" else ""
        parts = [
            k
            for k in ("quotes", "warehouse")
            if needs(st, k, key, t, refresh=refresh, failure_pause=900 if hm < "20:00" else 3600)
        ]
        if parts:
            jobs.append(("market", {"parts": parts}))
    if hm >= "12:10":
        core = any(not st.newest("gfs_T", gfs.key(init, lead), t) for init, _, lead, _ in gfs.specs(day))
        extra = any(
            not st.newest("gfs_" + code, gfs.key(init, lead), t)
            for init, _, lead, _ in gfs.specs(day)
            for code in "UVRC"
        )
        init, _, lead, _ = next(gfs.specs(day))
        ready = (
            needs(st, "gfs_T", gfs.key(init, lead), t, refresh="19:05")
            if "19:05" <= hm < "20:00"
            else False
        )
        last = st.one("SELECT max(received_at) x FROM requests WHERE feed='gfs_index'")["x"]
        if (core or extra or ready) and (not last or (t - parse(last)).total_seconds() >= 1800):
            jobs.append(("weather", {"refresh": ready, "extra": not ready}))
    prev = st.one("SELECT max(start_at) x FROM requests WHERE feed='h9_catalog'")["x"]
    if (not prev or (t - parse(prev)).total_seconds() >= INTERVAL - 10) and (t.hour or t.minute >= 10):
        jobs.append(("h9", {"limit": 2, "window": 3, "from_first": True}))
    if "09:00" <= hm < "19:40":
        last = st.one(
            "SELECT max(received_at) x FROM requests WHERE feed='s2_catalog' AND logical_key=?", (key,)
        )["x"]
        if (
            not last
            or (t - parse(last)).total_seconds() >= 10800
            or (hm >= "19:10" and last[11:16] < "19:10" and (t - parse(last)).total_seconds() > 900)
        ):
            jobs.append(("s2", {}))
    return jobs


def collect(st, day, jobs, *, announce=print):
    require(day <= st.clock().date(), "不能采集未来日期")
    st.batch = batching(st.clock())
    st.mark("start", str(day) + " " + ",".join(k for k, _ in jobs))
    results = []
    try:
        for key, opt in jobs:
            require(key in SOURCES, "未知数据源")
            try:
                require(shutil.disk_usage(st.root).free >= 1024**3, "可用空间低于 1 GiB，暂缓下载")
                web = Web(st, timeout=140 if key == "s2" else 65)
                fn = {
                    "market": market.gather,
                    "weather": gfs.gather,
                    "h9": himawari.gather,
                    "s2": sentinel.gather,
                }[key]
                rows = fn(st, web, day, **opt)
            except Exception as exc:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
                rows = [{"feed": key, "ok": False, "reason": st.issue(key, str(day), exc)}]
            results.extend(rows)
            for r in rows:
                announce(json.dumps(r, ensure_ascii=False, sort_keys=True))
        st.mark("finish", f"{sum(r['ok'] for r in results)}/{len(results)}")
        return results
    except BaseException:
        st.mark("interrupted", "中断。已确认的版本仍可回放。")
        raise


def freeze_past(st):
    t = st.clock()
    row = st.one("SELECT min(start_at) x FROM requests")
    if not row["x"]:
        return []
    start = parse(row["x"]).date()
    through = t.date() if t >= cutoff(t.date()) else t.date() - timedelta(days=1)
    done = {r["day"] for r in st.rows("SELECT day FROM manifests")}
    new = []
    while start <= through:
        if str(start) not in done:
            doc = snapshot.freeze(st, start)
            new.append(snapshot.restore(st, doc))
        start += timedelta(days=1)
    return new


def watch(st, until=None, *, on_cycle=None):
    """Stay active only while this foreground CLI is open. Reopening reconciles missed cutoffs."""

    def notice(*items):
        print(iso(st.clock())[:19], *items, flush=True)

    def freeze_due():
        for row in freeze_past(st):
            notice("已按截止时点封存并重建", row["day"], row["manifest_sha256"][:16])
            if on_cycle:
                on_cycle(st, datetime.fromisoformat(row["day"]).date())

    with st.writer():
        notice("已启动公开来源采集。按 Ctrl+C 正常停止。不会读取快期账户。")
        try:
            while True:
                start = st.clock()
                freeze_due()
                if until and start >= until:
                    break
                write_json(
                    st.root / "watch.json",
                    {
                        "checked_at": iso(start),
                        "status": "running",
                        "next_check": iso(start + timedelta(seconds=INTERVAL)),
                        "until": iso(until) if until else None,
                    },
                )
                jobs = due(st, start)
                if jobs:
                    notice("本轮", ",".join(k for k, _ in jobs))
                    collect(st, start.date(), jobs, announce=notice)
                freeze_due()
                current = st.clock()
                next_check = max(start + timedelta(seconds=INTERVAL), current + timedelta(seconds=10))
                for edge in (
                    cutoff(current.date()),
                    current.replace(hour=15, minute=25, second=0, microsecond=0),
                ):
                    if current < edge < next_check:
                        next_check = edge
                if until:
                    next_check = min(until, next_check)
                if on_cycle:
                    on_cycle(st, current.date())
                write_json(
                    st.root / "watch.json",
                    {
                        "checked_at": iso(current),
                        "next_check": iso(next_check),
                        "status": "running",
                        "until": iso(until) if until else None,
                    },
                )
                notice("下次检查", iso(next_check)[:19])
                while st.clock() < next_check:
                    time.sleep(max(0.01, min(15, (next_check - st.clock()).total_seconds())))
        finally:
            write_json(st.root / "watch.json", {"checked_at": iso(st.clock()), "status": "stopped"})
            notice("本机采集程序已停止。已有记录保留。")
