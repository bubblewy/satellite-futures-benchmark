"""Two 00-UTC forecasts for the same next-calendar-day 14:00 Beijing endpoint."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from .common import LOCAL, iso, require

CENTERS = (
    ("宁夏中卫", 37.5, 105.5),
    ("内蒙古鄂尔多斯西部", 39.5, 107.0),
    ("青海西宁大通", 37.0, 101.5),
    ("甘肃兰州永登", 36.5, 103.5),
    ("陕西榆林府谷", 39.0, 111.0),
)
GRID = [(y + dy, x + dx) for _, y, x in CENTERS for dy in (-0.5, 0.0, 0.5) for dx in (-0.5, 0.0, 0.5)]
FIELDS = {
    "T": ("TMP:2 m above ground", "2t", "K"),
    "U": ("UGRD:10 m above ground", "10u", "m s**-1"),
    "V": ("VGRD:10 m above ground", "10v", "m s**-1"),
    "R": ("APCP:surface", "tp", "kg m**-2"),
    "C": ("TCDC:entire atmosphere", "tcc", "%"),
}


def specs(day):
    target = datetime(day.year, day.month, day.day, 14, tzinfo=LOCAL) + timedelta(days=1)
    for lead in (30, 54):
        init = (target - timedelta(hours=lead)).astimezone(UTC)
        url = f"https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{init:%Y%m%d}/00/atmos/gfs.t00z.pgrb2.0p50.f{lead:03d}"
        yield init, target, lead, url


def key(init, lead):
    return f"{init:%Y%m%d}T00Z/f{lead:03d}"


def find_region(idx, init, lead, code="T"):
    lines = idx.decode("utf8").splitlines()
    period = f"{lead - 6}-{lead} hour acc fcst" if code == "R" else f"{lead} hour fcst"
    token = f":d={init:%Y%m%d%H}:{FIELDS[code][0]}:{period}:"
    ids = [i for i, line in enumerate(lines) if token in line]
    require(len(ids) == 1 and ids[0] + 1 < len(lines), "未找到唯一的 GRIB2 消息 " + code)
    pos = ids[0]
    lo, hi = int(lines[pos].split(":")[1]), int(lines[pos + 1].split(":")[1]) - 1
    require(0 <= lo <= hi and hi - lo < 2000000, "GRIB2 偏移不合理")
    return lo, hi


def decode(msg, init, target, lead, code):
    import eccodes as ec
    import numpy as np

    require(
        msg[:4] == b"GRIB" and msg[-4:] == b"7777" and len(msg) == int.from_bytes(msg[8:16], "big"),
        "GRIB2 长度或封尾错误",
    )
    handle = ec.codes_new_from_message(msg)
    try:
        goal = target.astimezone(UTC)
        expect = {
            "edition": 2,
            "gridType": "regular_ll",
            "Ni": 720,
            "Nj": 361,
            "latitudeOfFirstGridPointInDegrees": 90,
            "longitudeOfFirstGridPointInDegrees": 0,
            "iDirectionIncrementInDegrees": 0.5,
            "jDirectionIncrementInDegrees": 0.5,
            "iScansNegatively": 0,
            "jScansPositively": 0,
            "jPointsAreConsecutive": 0,
            "dataDate": int(init.strftime("%Y%m%d")),
            "dataTime": int(init.strftime("%H%M")),
            "validityDate": int(goal.strftime("%Y%m%d")),
            "validityTime": int(goal.strftime("%H%M")),
            "endStep": lead,
            "startStep": lead - 6 if code == "R" else lead,
            "shortName": FIELDS[code][1],
            "units": FIELDS[code][2],
            "stepUnits": 1,
        }
        for k, v in expect.items():
            require(ec.codes_get(handle, k) == v, "GFS 时效或格点属性不符 " + k)
        full = ec.codes_get_values(handle)
        ids = [int((90 - y) * 2) * 720 + int(x * 2) for y, x in GRID]
        require(len(full) == 720 * 361 and len(set(ids)) == 45, "GFS 场尺寸有误")
        vals = full[ids]
        require(np.isfinite(vals).all() and abs(vals).max() < 5000, "缺少格点或数值异常")
        for j, (_, lat, lon) in enumerate(CENTERS):
            z = ec.codes_grib_find_nearest(handle, lat, lon)[0]
            require(
                abs(z["lat"] - lat) + abs(z["lon"] - lon) < 1.0e-6
                and abs(z["value"] - vals[j * 9 + 4]) < 1.0e-5,
                "格点复核不一致",
            )
        if code == "T":
            require(160 < min(vals) and max(vals) < 360, "温度单位或取值异常")
            vals = vals - 273.15
        if code in ("R", "C"):
            require(min(vals) >= 0, "降水或云量为负")
        if code == "C":
            require(max(vals) < 100.01, "云量上限异常")
        return {
            "field": code,
            "unit": "°C" if code == "T" else FIELDS[code][2],
            "grid_count": len(vals),
            "equal_mean": float(vals.mean()),
            "province_means": {
                name: float(vals[j * 9 : j * 9 + 9].mean()) for j, (name, *_) in enumerate(CENTERS)
            },
            "values": vals.tolist(),
            "start_h": expect["startStep"],
            "end_h": lead,
        }
    finally:
        ec.codes_release(handle)


def gather(store, web, day, *, extra=False, refresh=True):
    out = []
    for init, target, lead, url in specs(day):
        item = key(init, lead)
        codes = ["T", "U", "V", "R", "C"] if extra else ["T"]
        if not refresh:
            codes = [k for k in codes if not store.newest("gfs_" + k, item)]
        if not codes:
            continue
        try:
            index, raw = web.get("gfs_index", item, url + ".idx", cap=250000)
        except Exception as e:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
            out.append(
                {
                    "feed": "gfs_index",
                    "key": item,
                    "ok": False,
                    "reason": store.issue("gfs_index", item, e),
                }
            )
            continue
        etag = ""
        for code in codes:
            feed = "gfs_" + code
            try:
                rg = find_region(raw, init, lead, code)
                part, msg = web.get(feed, item, url, rg, etag=etag)
                require(part["etag"], "缺少对象版本标识")
                etag = part["etag"]
                values = decode(msg, init, target, lead, code)
                facts = dict(
                    init_bjt=iso(init),
                    valid_bjt=iso(target),
                    lead_hours=lead,
                    effective_date=str(day),
                    source="NOAA GFS 0.5 degree",
                    **values,
                )
                row = store.publish(feed, item, init, facts, [index, part])
                out.append(
                    {
                        "feed": feed,
                        "key": item,
                        "ok": True,
                        "received_at": row["received_at"],
                        "revision": row["revision"],
                    }
                )
            except Exception as exc:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
                out.append(
                    {"feed": feed, "key": item, "ok": False, "reason": store.issue(feed, item, exc)}
                )
    return out


def pair(rows):
    require(len(rows) == 2, "GFS 双版本缺少一版")
    a, b = sorted(rows, key=lambda f: f["lead_hours"])
    require(
        a["lead_hours"] == 30
        and b["lead_hours"] == 54
        and a["valid_bjt"] == b["valid_bjt"]
        and a["field"] == b["field"] == "T"
        and a["unit"] == b["unit"] == "°C"
        and a["grid_count"] == b["grid_count"] == 45,
        "两版 GFS 未对齐",
    )
    return {
        "valid_bjt": a["valid_bjt"],
        "current_c": a["equal_mean"],
        "prior_c": b["equal_mean"],
        "revision_c": a["equal_mean"] - b["equal_mean"],
    }
