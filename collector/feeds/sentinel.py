"""Project SF-06, one fixed Ningxia study window. Contains modified Copernicus Sentinel data."""

from __future__ import annotations

import io
import json
import re
import zlib
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from .common import LOCAL, Invalid, iso, parse, require

CENTER = (105 + 22 / 60 + 27 / 3600, 37 + 33 / 60 + 36 / 3600)
BASE = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
ALT = "https://s3.us-west-2.amazonaws.com/sentinel-cogs/"
# Fixed mapping used by the user's SF-06/regions.py. This is a study mask, not a cadastral boundary.
POINTS = [
    [492, 208, 130, 133],
    [580, 190, 148, 129.5],
    [699, 261, 169, 143.5],
    [693, 437, 169, 177.5],
    [375, 640, 108.5, 217],
    [484, 640, 129, 217],
    [951, 522, 220, 195.5],
    [735, 689, 176.5, 219.5],
    [749, 225, 178, 137.5],
]
POLY = [[466, 153], [750, 229], [735, 410], [542, 360], [531, 531], [425, 450]]


def geometry():
    import numpy as np

    p = np.asarray(POINTS, dtype="float64")
    z = np.linalg.lstsq(np.c_[p[:, :2], np.ones(len(p))], p[:, 2:], rcond=None)[0]
    polygon = np.c_[POLY, np.ones(len(POLY))] @ z
    r, c = np.indices((105, 105))
    x = (c + 1601 + 0.5) * 2 - 3157
    y = (r + 2094 + 0.5) * 2 - 4144
    inside = np.zeros_like(x, dtype=bool)
    dist = np.full(x.shape, np.inf)
    for (a, b), (u, v) in zip(polygon, np.roll(polygon, -1, axis=0)):
        dx, dy = u - a, v - b
        if abs(dy) > 1e-9:
            inside ^= ((b > y) != (v > y)) & (x < a + (y - b) * dx / dy)
        t = np.clip(((x - a) * dx + (y - b) * dy) / (dx * dx + dy * dy), 0, 1)
        dist = np.minimum(dist, np.hypot(x - a - t * dx, y - b - t * dy))
    radius = np.hypot(x - 149.6199079787593, y - 149.628840929223) * 10
    areas = {
        "core": inside & (dist * 10 >= 60),
        "ring": (radius >= 500) & (radius < 900),
        "circle": radius <= 250,
    }
    require(areas["core"].sum() == 302 and areas["ring"].sum() == 4404, "区域像元数量不一致")
    return areas


def header(data, asset):
    import pyproj
    import tifffile

    with tifffile.TiffFile(io.BytesIO(data)) as tif:
        m = tif.pages[0]
        require(
            m.compression == 8 and m.predictor in (1, 2) and m.tilewidth == m.tilelength,
            "未支持的 TIFF 编码",
        )
        require(
            tuple(asset["proj:shape"]) == m.shape[:2] == (5490, 5490) and data[:2] == b"II",
            "TIFF 尺寸变化",
        )
        tr = asset["proj:transform"]
        require(
            tr == [20, 0, 499980, 0, -20, 4200000]
            and tuple(m.tags[33550].value[:2]) == (20, 20)
            and tuple(m.tags[33922].value[3:5]) == (tr[2], tr[5]),
            "影像位置或分辨率变化",
        )
        require(tif.geotiff_metadata["ProjectedCSTypeGeoKey"] == 32648, "影像投影变化")
        x, y = pyproj.Transformer.from_crs(4326, 32648, always_xy=True).transform(*CENTER)
        r, c = int((tr[5] - y) / 20), int((x - tr[2]) / 20)
        require((r - 52, c - 52) == (2094, 1601), "切片与固定研究区未对齐")
        side = m.tilewidth
        require(
            128 <= side <= 2048 and 52 <= r % side < side - 52 and 52 <= c % side < side - 52,
            "研究区跨图块或图块异常",
        )
        slot = (r // side) * ((m.shape[1] + side - 1) // side) + (c // side)
        a, n = m.dataoffsets[slot], m.databytecounts[slot]
        require(0 < n <= 3200000 and m.bitspersample in (8, 16), "波段数据类型或范围异常")
        return (a, a + n - 1), side, m.bitspersample, int(m.predictor), r % side, c % side


def decode(data, meta):
    import numpy as np

    _, side, bits, predict, i, j = meta
    limit = side * side * (bits // 8)
    decoder = zlib.decompressobj()
    raw = decoder.decompress(data, limit + 1)
    require(len(raw) == limit and decoder.eof and not decoder.unused_data, "TIFF 图块不完整")
    arr = np.frombuffer(raw, dtype="<u2" if bits == 16 else "uint8").reshape(side, side)
    if predict == 2:
        arr = arr.cumsum(axis=1, dtype=arr.dtype)
    return arr[i - 52 : i + 53, j - 52 : j + 53].copy()


def band(web, feature, name, key):
    asset = feature["assets"][name]
    u = asset["href"]
    require(u.startswith(BASE + "sentinel-s2-l2a-cogs/48/S/WG/") and ".." not in u, "目标影像路径异常")
    for endpoint in (u, u.replace(BASE, ALT, 1)):
        try:
            a, h = web.get("s2_" + name, key, endpoint, (0, 16383))
            meta = header(h, asset)
            require(bool(a["etag"]), "原始图块缺少 ETag")
            refs = [a]
            parts = []
            # One missed transfer should only require repeating a bounded piece.
            lo, hi = meta[0]
            spans = (
                web.regions("s2_" + name, key, meta[0])
                if hasattr(web, "regions")
                else ((i, min(i + 524287, hi)) for i in range(lo, hi + 1, 524288))
            )
            for span in spans:
                b, d = web.get("s2_" + name, key, endpoint, span, etag=a["etag"])
                require(
                    a["content_range"].split("/")[-1] == b["content_range"].split("/")[-1],
                    "同一文件总长不一致",
                )
                parts.append(d)
                refs.append(b)
            return decode(b"".join(parts), meta), refs
        except Invalid as e:
            if endpoint != u or not str(e).startswith("传输中断"):
                raise
    raise Invalid("影像传输失败")


def metadata(feature):
    p = feature["properties"]
    uri = p["s2:product_uri"].removesuffix(".SAFE")
    require(re.fullmatch(r"S2[A-Z]_MSIL2A_\d{8}T\d{6}_N\d+_R\d+_T48SWG_\d{8}T\d{6}", uri), "产品标识异常")
    name = uri.split("_")
    key = "_".join(name[k] for k in (0, 2, 4, 5))
    d = {
        "product": uri,
        "observed": iso(parse(p["datetime"])),
        "created": iso(parse(p["created"])),
        "generated": iso(parse(p["s2:generation_time"])),
        "updated": iso(parse(p["updated"])),
        "coverage_cloud": float(p["eo:cloud_cover"]),
        "tile": "48SWG",
        "processing": p["s2:processing_baseline"],
    }
    require(0 <= d["coverage_cloud"] <= 100, "云量超界")
    return key, d


def scene(web, feature, key, summary):
    import numpy as np

    masks = geometry()
    facts = summary.copy()
    scl, refs = band(web, feature, "scl", key)
    require(scl.max() <= 11 and scl.dtype == np.uint8, "SCL 超界")
    good = np.isin(scl, [4, 5])
    facts.update(
        n_core=302,
        n_ring=4404,
        study="SF06 中卫固定区",
        threshold=0.60,
        scl_fraction={k: float(good[v].mean()) for k, v in masks.items()},
    )
    if min(facts["scl_fraction"][k] for k in ("circle", "ring")) < 0.6:
        return facts, refs, "scl_missing"
    a, b = [feature["assets"][x]["raster:bands"][0] for x in ("swir16", "swir22")]
    require(
        a["scale"] == b["scale"] == 0.0001
        and a["offset"] == b["offset"]
        and a["nodata"] == b["nodata"] == 0,
        "SWIR 标度或偏移不同",
    )
    v11, ra = band(web, feature, "swir16", key)
    v12, rb = band(web, feature, "swir22", key)
    require(v11.dtype == v12.dtype == np.uint16, "短波红外像元类型错误")
    refs += ra + rb
    valid = good & (v11 > 0) & (v12 > 0)
    fractions = {k: float(valid[masks[k]].mean()) for k in ("core", "ring")}
    facts.update(coverage=fractions, scale=a["scale"], offset=a["offset"])
    if min(fractions.values()) < 0.60:
        return facts, refs, "band_missing"
    delta = (v12.astype("float64") - v11.astype("float64")) * a["scale"]
    facts["band_difference_means"] = {k: float(delta[valid & masks[k]].mean()) for k in fractions}
    return facts, refs, "usable"


def gather(store, web, day, *, limit=5, lookback=16):
    today = store.clock().astimezone(UTC)
    end = min(
        today, datetime(day.year, day.month, day.day, tzinfo=LOCAL).astimezone(UTC) + timedelta(days=1)
    )
    start = day - timedelta(days=lookback - 1)
    x, y = CENTER
    bbox = ",".join(f"{q:.7f}" for q in (x - 0.0025, y - 0.0025, x + 0.0025, y + 0.0025))
    opts = {
        "collections": "sentinel-2-l2a",
        "bbox": bbox,
        "datetime": f"{start}T00:00:00Z/{end:%Y-%m-%dT%H:%M:%SZ}",
        "limit": 50,
    }
    url = "https://earth-search.aws.element84.com/v1/search?" + urlencode(opts, safe=":,-/")
    _ref, body = web.get("s2_catalog", str(day), url, cap=2000000)
    cat = json.loads(body)
    require(cat["numberMatched"] == len(cat["features"]) == cat["numberReturned"], "STAC 页未收全")
    pool = {}
    for item in cat["features"]:
        if "_48SWG_" not in item["id"]:
            continue
        key, data = metadata(item)
        require(parse(data["observed"]) <= end, "出现未来影像")
        if key not in pool or data["generated"] > pool[key][1]["generated"]:
            pool[key] = (item, data)
    out = []
    for k, (item, info) in sorted(pool.items(), key=lambda pair: pair[1][1]["observed"], reverse=True):
        if len(out) >= limit:
            break
        current = store.newest("s2", k)
        if current:
            prev = store.facts(current)
            if all(info[x] == prev.get(x) for x in info):
                continue
            if info["generated"] < prev["generated"]:
                continue
        try:
            facts, refs, tag = scene(web, item, k, info)
            row = store.publish("s2", k, parse(info["observed"]), facts, refs, tag=tag)
            out.append(
                {
                    "feed": "s2",
                    "date": info["observed"][:10],
                    "tag": tag,
                    "revision": row["revision"],
                    "ok": True,
                    "received_at": row["received_at"],
                }
            )
        except Exception as exc:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
            out.append({"feed": "s2", "item": k, "ok": False, "reason": store.issue("s2", k, exc)})
    if not out:
        out.append({"feed": "s2_catalog", "available": len(pool), "no_change": True, "ok": True})
    return out
