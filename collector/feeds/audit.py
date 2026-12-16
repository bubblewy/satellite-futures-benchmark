"""Offline verification. Re-decode every archived product with networking disabled by construction."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from datetime import date, datetime

from . import gfs, himawari, market, sentinel, snapshot, transport
from .common import (
    LOCAL,
    Invalid,
    atomic,
    canonical,
    digest,
    iso,
    parse,
    require,
    write_json,
)


class CachedWeb:
    """Serve only the exact successful ranges cited by a single validated product."""

    def __init__(self, st, refs):
        self.st = st
        self.pending = list(refs)

    def get(self, feed, key, url, region=None, *, etag="", cap=3500000):
        require(self.pending, "本机复核缺少来源切片")
        ref = self.pending[0]
        if ref["url"] == url.replace(sentinel.BASE, sentinel.ALT, 1) and url.startswith(sentinel.BASE):
            # A fallback endpoint was used in the original capture.
            raise Invalid("传输中断，改查原接收记录中的备用域名")
        require((ref["feed"], ref["logical_key"], ref["url"]) == (feed, key, url), "复核来源与记录不符")
        require(
            ref["requested_range"] == ("-".join(map(str, region)) if region else ""), "复核切片范围不一致"
        )
        require(not etag or ref["etag"] == etag, "复核对象版本不一致")
        self.pending.pop(0)
        return ref, self.st.read(ref["body_sha"])

    def regions(self, feed, key, rg):
        # Allow both old single-range TIFF tiles and new chunked transfers.
        pos, last = rg
        for ref in self.pending.copy():
            if ref["feed"] != feed or ref["logical_key"] != key:
                break
            a, b = map(int, ref["requested_range"].split("-"))
            require(a == pos and b <= last, "复核图块分段不连续")
            yield a, b
            pos = b + 1
            if pos > last:
                break
        require(pos == last + 1, "复核图块分段未完整覆盖")


def catalog_bodies(st, row, name):
    rows = st.rows(
        "SELECT * FROM requests WHERE feed=? AND batch=? AND ok=1 AND received_at<=? ORDER BY id",
        (name, row["batch"], row["received_at"]),
    )
    for r in rows:
        yield st.read(r["body_sha"])


def recompute(st, row):
    refs = [st.request(k) for k in json.loads(row["request_ids"])]
    require(
        all(r["batch"] == row["batch"] and r["logical_key"] == row["logical_key"] for r in refs),
        "产品和传输批次不符",
    )
    feed = row["feed"]
    key = row["logical_key"]
    tag = "usable"
    original = st.verify_product(row)

    def body(i):
        return st.read(refs[i]["body_sha"])

    if feed in ("quotes", "warehouse"):
        d = date.fromisoformat(key)
        event = datetime(d.year, d.month, d.day, tzinfo=LOCAL)
        if feed == "quotes":
            require(
                [r["url"] for r in refs] == [market.address(d, k) for k in ("txt", "xlsx")],
                "交易所日报文件路径不符",
            )
            facts = market.verified_quotes(body(0), body(1), d)
        else:
            require(
                len(refs) == 1 and refs[0]["url"] == market.address(d, "warehouse"), "仓单文件路径不符"
            )
            facts = {"trade_date": key, "by_product": market.parse_warehouse(market.lines(body(0)), d)}
        facts["event_kind"] = "交易日期标识，不是发布时间"
    elif feed.startswith("gfs_"):
        code = feed.removeprefix("gfs_")
        d = date.fromisoformat(original["effective_date"])
        group = [v for v in gfs.specs(d) if gfs.key(v[0], v[2]) == key]
        require(len(group) == 1 and len(refs) == 2 and code in gfs.FIELDS, "GFS 时效标识有误")
        init, target, lead, url = group[0]
        require([x["url"] for x in refs] == [url + ".idx", url], "GFS 索引与原报路径不符")
        require(
            refs[1]["requested_range"] == "-".join(map(str, gfs.find_region(body(0), init, lead, code))),
            "GFS 索引指向的字节范围不符",
        )
        values = gfs.decode(body(1), init, target, lead, code)
        facts = dict(
            init_bjt=iso(init),
            valid_bjt=iso(target),
            lead_hours=lead,
            effective_date=str(d),
            source="NOAA GFS 0.5 degree",
            **values,
        )
        event = init
    elif feed in ("h9", "s2"):
        cache = CachedWeb(st, refs)
        if feed == "h9":
            pool = [
                entry
                for blob in catalog_bodies(st, row, "h9_catalog")
                for entry in himawari.parse_catalog(blob)
                if entry["slot"] == key and entry["etag"] == refs[0]["etag"]
            ]
            require(len(pool) == 1, "复核未找到唯一葵花目录记录")
            facts, _ = himawari.read_scene(cache, pool[0])
            event = parse(pool[0]["end"])
        else:
            pool = []
            for blob in catalog_bodies(st, row, "s2_catalog"):
                catalog = json.loads(blob)
                require(
                    catalog["numberMatched"] == len(catalog["features"]) == catalog["numberReturned"],
                    "STAC 目录不完整",
                )
                for feature in catalog["features"]:
                    if "_48SWG_" not in feature["id"]:
                        continue
                    ident, info = sentinel.metadata(feature)
                    if ident == key and info["product"] == original["product"]:
                        pool.append((feature, info))
            require(len(pool) == 1, "复核未找到唯一 Sentinel-2 目录记录")
            feature, info = pool[0]
            facts, _, tag = sentinel.scene(cache, feature, key, info)
            event = parse(info["observed"])
        require(not cache.pending, "存在多余切片")
    else:
        raise Invalid("无法复核的产品类型")
    require(
        canonical(facts) == canonical(original) and digest(canonical(facts)) == row["fact_sha"],
        "从原始内容重算不一致 " + feed,
    )
    require(
        row["tag"] == tag and iso(event) == row["event_at"], "从原始内容还原的事件时间或质量标记不一致"
    )
    return facts


def summarize_attempts(rows):
    failed = Counter()
    later_ok = {}
    same = mirrored = 0
    normalized = {}
    recovered = []
    for r in reversed(rows):
        k = (r["url"], r["requested_range"])
        mirrored_key = (r["url"].replace(sentinel.ALT, sentinel.BASE, 1), r["requested_range"])
        if r["ok"]:
            later_ok[k] = r
            normalized[mirrored_key] = r
        else:
            failed[r["reason"]] += 1
            match = later_ok.get(k) or normalized.get(mirrored_key)
            if match:
                primary = match["url"] == r["url"]
                same += int(primary)
                mirrored += int(not primary)
                recovered.append(
                    {
                        "failed_id": r["id"],
                        "feed": r["feed"],
                        "status": r["status"],
                        "received_bytes_before_failure": r["nbytes"],
                        "completed_id": match["id"],
                        "complete_bytes": match["nbytes"],
                        "same_endpoint": primary,
                        "same_etag": match["etag"] == r["etag"] if r["etag"] else None,
                        "completed_at": match["received_at"],
                    }
                )
    return {
        "attempts": len(rows),
        "successful": sum(int(x["ok"]) for x in rows),
        "failed": sum(failed.values()),
        "failed_then_received_same_url_range": same,
        "failed_then_received_equivalent_s3_path": mirrored,
        "failure_kinds": dict(failed),
        "failed_attempts_with_later_success": list(reversed(recovered)),
        "distinct_recoveries": len({x["completed_id"] for x in recovered}),
        "successful_bytes": sum(r["nbytes"] for r in rows if r["ok"]),
    }


def check(st, *, deep=False):
    verification = st.verify()
    requests = st.rows("SELECT * FROM requests ORDER BY id")
    for r in requests:
        transport.validate(r["url"])
        if not r["ok"]:
            continue
        bounds = tuple(map(int, r["requested_range"].split("-"))) if r["requested_range"] else None
        require(
            not transport.reason(
                r["status"], r["transport"], st.read(r["body_sha"]), bounds, r["content_range"]
            ),
            "归档响应长度或范围有误",
        )
    products = st.rows("SELECT * FROM checks ORDER BY id")
    by_source = Counter()
    if deep:
        for row in products:
            recompute(st, row)
            by_source[row["feed"]] += 1
    rec = []
    for f in st.rows("SELECT * FROM manifests ORDER BY day"):
        doc = snapshot.frozen(st, date.fromisoformat(f["day"]))
        v = snapshot.restore(st, doc)
        require(f["sha"] == v["manifest_sha256"], "复算的冻结摘要不一致")
        rec.append(dict(created_bjt=f["created_at"], **v))
    return {
        "verification_completed_bjt": iso(st.clock()),
        "offline": True,
        "full_decode": bool(deep),
        "ledger": verification,
        "transport": summarize_attempts(requests),
        "redecoded": dict(by_source),
        "redecoded_count": sum(by_source.values()),
        "replayed": rec,
        "rejected_products": st.one("SELECT count(*) n FROM problems")["n"],
    }


def csv_bytes(rows, columns):
    data = io.StringIO(newline="")
    writer = csv.DictWriter(data, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return data.getvalue().encode("utf-8-sig")


def export(st, result, dest):
    dest.mkdir(mode=0o700, exist_ok=True, parents=True)
    write_json(dest / "归档核验.json", result)
    requests = st.rows("SELECT * FROM requests ORDER BY id")
    require(len(requests) == result["transport"]["attempts"], "导出时归档状态有变化，需重新核对")
    for r in requests:
        transport.validate(r["url"])
    atomic(
        dest / "公开请求.csv",
        csv_bytes(
            requests,
            [
                "id",
                "batch",
                "feed",
                "logical_key",
                "start_at",
                "received_at",
                "url",
                "requested_range",
                "status",
                "transport",
                "content_range",
                "modified",
                "nbytes",
                "body_sha",
                "ok",
                "reason",
            ],
        ),
    )
    atomic(
        dest / "版本与时点.csv",
        csv_bytes(
            st.rows("SELECT * FROM checks ORDER BY id"),
            [
                "id",
                "batch",
                "feed",
                "logical_key",
                "event_at",
                "received_at",
                "checked_at",
                "revision",
                "fingerprint",
                "fact_sha",
                "request_ids",
                "tag",
            ],
        ),
    )
    atomic(
        dest / "未完成记录.csv",
        csv_bytes(
            st.rows("SELECT * FROM problems ORDER BY id"),
            ["id", "batch", "feed", "logical_key", "checked_at", "reason"],
        ),
    )
    for row in st.rows("SELECT * FROM manifests ORDER BY day"):
        atomic(dest / (row["day"] + "_2000清单.json"), st.read(row["sha"]), immutable=True)
