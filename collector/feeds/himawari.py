"""Himawari-9 AHI cloud mask. Decode a bounded set of HDF5 ranges, not a full disk."""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta

from .common import LOCAL, iso, parse, require

BUCKET = "https://noaa-himawari9.s3.amazonaws.com/"
TARGET = (37.5, 105.5)
PATTERN = re.compile(
    r"AHI-L2-FLDK-Clouds/\d{4}/\d\d/\d\d/\d{4}/AHI-CMSK_[\w.-]+_h09_s(\d{15})_e(\d{15})_c(\d{15})\.nc"
)


def stamp(s):
    return datetime.strptime(s, "%Y%m%d%H%M%S%f").replace(tzinfo=UTC).astimezone(LOCAL)


def parse_catalog(data):
    t = ET.fromstring(data)
    require(t.findtext("{*}IsTruncated") == "false", "葵花目录被截断")
    rows = []
    for c in t.findall("{*}Contents"):
        k = c.findtext("{*}Key")
        if "AHI-CMSK_" not in k:
            continue
        match = PATTERN.fullmatch(k)
        require(match, "葵花对象名变化")
        start, end, created = map(stamp, match.groups())
        modified = parse(c.findtext("{*}LastModified"))
        require(start < end <= created <= modified + timedelta(seconds=1), "云产品时间异常")
        n = int(c.findtext("{*}Size"))
        require(1000000 < n < 2000000000, "云产品大小异常")
        rows.append(
            {
                "obj": k,
                "start": iso(start),
                "end": iso(end),
                "created": iso(created),
                "modified": iso(modified),
                "size": n,
                "etag": c.findtext("{*}ETag"),
                "slot": start.strftime("%Y-%m-%dT%H:%M"),
            }
        )
    require(len(rows) == len({q["obj"] for q in rows}), "葵花目录重复")
    return sorted(rows, key=lambda r: (r["slot"], r["modified"]))


class WindowFile(io.RawIOBase):
    def __init__(self, web, row):
        self.i = 0
        self.row = row
        self.size = row["size"]
        self.chunks = []
        self.refs = []
        self.web = web

    def tell(self):
        return self.i

    def readable(self):
        return True

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.i = offset + (0, self.i, self.size)[whence]
        return self.i

    def readinto(self, buf):
        if not buf or self.i == self.size:
            return 0
        pos = self.i
        end = min(self.size, pos + len(buf))
        require(0 <= pos < end <= self.size, "HDF5 读取范围错误")
        for a, b, chunk in self.chunks:
            if a <= pos and end <= b:
                break
        else:
            a = (pos // 16384) * 16384
            b = min(self.size, a + max(65536 if not a else 16384, ((end - a + 16383) // 16384) * 16384))
            require(
                len(self.chunks) < 30 and sum(len(x[2]) for x in self.chunks) + b - a <= 2800000,
                "超过单景读取限额",
            )
            req, chunk = self.web.get(
                "h9", self.row["slot"], BUCKET + self.row["obj"], (a, b - 1), etag=self.row["etag"]
            )
            require(req["content_range"] == f"bytes {a}-{b - 1}/{self.size}", "云产品长度不匹配")
            self.refs.append(req)
            self.chunks.append((a, b, chunk))
        buf[: end - pos] = chunk[pos - a : end - a]
        self.i = end
        return end - pos


def center(lat, lon):
    import numpy as np

    # Approximate geostationary projection. Actual file geolocation must agree below.
    u = np.deg2rad(lat)
    v = np.deg2rad(lon - 140.7)
    ell = 6356.7523 / 6378.137
    phi = np.arctan(ell**2 * np.tan(u))
    rad = 6356.7523 / np.sqrt(1 - (1 - ell**2) * np.cos(phi) ** 2)
    a = 42164 - rad * np.cos(phi) * np.cos(v)
    b = rad * np.cos(phi) * np.sin(v)
    c = rad * np.sin(phi)
    return round(2749.5 - np.arcsin(c / np.sqrt(a * a + b * b + c * c)) / (2 / 35785.86)), round(
        2749.5 + np.arctan2(b, a) / (2 / 35785.86)
    )


def read_scene(web, row):
    import h5py
    import numpy as np

    doc = WindowFile(web, row)
    r, c = center(*TARGET)
    with h5py.File(doc, "r") as f:
        names = ("Latitude", "Longitude", "CloudMask", "CloudMaskQualFlag")
        a = {}
        for name in names:
            var = f[name]
            require(var.shape == (5500, 5500), "葵花投影尺寸变化")
            crop = var[r - 5 : r + 6, c - 5 : c + 6]
            if name in names[:2]:
                crop = crop * var.attrs.get("scale_factor", 1.0) + var.attrs.get("add_offset", 0.0)
            else:
                lo, hi = var.attrs["valid_range"]
                require(np.all((crop >= lo) & (crop <= hi)), "葵花分类或质量码含无效值")
            require(crop.shape == (11, 11), "窗口尺寸变化")
            a[name] = crop
    delta = np.hypot(a["Latitude"] - TARGET[0], a["Longitude"] - TARGET[1])
    i, j = np.unravel_index(np.argmin(delta), delta.shape)
    require(delta[i, j] < 0.05, "葵花格点偏离目标")

    def bins(xs):
        return {str(k): int((xs == k).sum()) for k in np.unique(xs)}

    facts = dict(
        **row,
        source="JMA Himawari-9 AHI-CMSK via NOAA",
        shape=[11, 11],
        target=list(TARGET),
        nearest=[float(a["Latitude"][i, j]), float(a["Longitude"][i, j])],
        class_counts=bins(a["CloudMask"]),
        quality_counts=bins(a["CloudMaskQualFlag"]),
        arrays={k: x.tolist() for k, x in a.items()},
        bytes_read=sum(x["nbytes"] for x in doc.refs),
    )
    return facts, doc.refs


def gather(store, web, day, *, limit=2, window=4, from_first=False):
    end = min(store.clock(), datetime(day.year, day.month, day.day, tzinfo=LOCAL) + timedelta(days=1))
    start = max(end - timedelta(hours=window), datetime(day.year, day.month, day.day, tzinfo=LOCAL))
    if from_first:
        # Keep filling gaps from our actual first slot. Do not count an earlier partial day as monitored.
        first = store.one(
            "SELECT min(logical_key) k FROM checks WHERE feed='h9' AND logical_key LIKE ?",
            (str(day) + "T%",),
        )["k"]
        if first:
            start = max(start, datetime.fromisoformat(first).replace(tzinfo=LOCAL))
    require(start < end, "目标日还未开始")
    dates = {d.astimezone(UTC).date() for d in (start, end - timedelta(microseconds=1))}
    out = []
    pool = {}
    for d in sorted(dates):
        try:
            prefix = f"AHI-L2-FLDK-Clouds/{d:%Y/%m/%d}/"
            u = BUCKET + "?list-type=2&prefix=" + prefix + "&max-keys=600"
            _ref, data = web.get("h9_catalog", str(d), u, cap=1000000)
            rows = parse_catalog(data)
            require(all(r["obj"].startswith(prefix) for r in rows), "目录与请求日期不符")
            # A time slot can have multiple processing revisions. Keep the newest currently visible version.
            for row in rows:
                if start <= parse(row["start"]) and parse(row["end"]) < end:
                    pool[row["slot"]] = row
        except Exception as e:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
            out.append(
                {"feed": "h9_catalog", "ok": False, "reason": store.issue("h9_catalog", str(d), e)}
            )
    todo = []
    for slot, row in sorted(pool.items(), reverse=True):
        current = store.newest("h9", slot)
        if current and store.facts(current)["etag"] == row["etag"]:
            continue
        todo.append(row)
        if len(todo) >= limit:
            break
    for row in todo:
        slot = row["slot"]
        try:
            facts, refs = read_scene(web, row)
            s = store.publish("h9", slot, parse(row["end"]), facts, refs)
            out.append(
                {
                    "feed": "h9",
                    "slot": slot,
                    "ok": True,
                    "revision": s["revision"],
                    "bytes": facts["bytes_read"],
                    "received_at": s["received_at"],
                }
            )
        except Exception as exc:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
            out.append({"feed": "h9", "slot": slot, "ok": False, "reason": store.issue("h9", slot, exc)})
    if not todo and not out:
        out.append({"feed": "h9_catalog", "ok": True, "available": len(pool), "no_change": True})
    return out
