"""Build a deterministic, date-scoped manifest from information checked by local wall-clock cutoff."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from . import gfs
from .common import atomic, canonical, cutoff, digest, iso, parse, require


def pointer(st, r):
    st.verify_product(r)
    return {
        k: r[k]
        for k in (
            "id",
            "feed",
            "logical_key",
            "event_at",
            "received_at",
            "checked_at",
            "revision",
            "fingerprint",
            "fact_sha",
            "tag",
        )
    }


def plan(st, day, at):
    """Only select already received and validated items. A forecast's target can be in the future."""
    require(at <= cutoff(day), "不能使用当日截止后的记录")
    require(at <= st.clock(), "不能生成未来快照")
    daystr = str(day)
    out = {
        "format": "sf-asof-v1",
        "day": daystr,
        "asof": iso(at),
        "cutoff_bjt": iso(cutoff(day)),
        "rule": "收到且通过校验不晚于截止时刻。无盘中价格，卫星缺测不补零。",
        "inputs": {},
        "core_missing": [],
        "optional_missing": [],
        "market": {},
        "weather": {},
        "satellite": {},
    }
    ptr = out["inputs"]

    def add(role, row, required=False):
        if not row:
            out["core_missing" if required else "optional_missing"].append(role)
            return None
        require(row["received_at"] <= row["checked_at"] <= iso(at), "快照越过截止点")
        ptr[role] = pointer(st, row)
        return st.facts(row)

    quotes = add("daily", st.selected("quotes", daystr, at), True)
    warehouse = add("warehouse", st.selected("warehouse", daystr, at), True)
    if quotes:
        require(quotes["trade_date"] == daystr, "交易日错误")
        out["market"].update(
            counts=quotes["counts"],
            sample_contract=quotes["sample_contract"],
            checked_fields=quotes["compared_fields"],
            format_differences=quotes["diff"],
        )
    if warehouse:
        require(warehouse["trade_date"] == daystr, "仓单日期错误")
        out["market"].update(warehouse_rows={p: v["rows"] for p, v in warehouse["by_product"].items()})
    temp = []
    for init, target, lead, url in gfs.specs(day):
        for code in gfs.FIELDS:
            name = f"gfs_{code}_{lead}"
            row = st.selected("gfs_" + code, gfs.key(init, lead), at)
            facts = add(name, row, code == "T")
            if facts:
                require(
                    facts["valid_bjt"] == iso(target)
                    and facts["init_bjt"] == iso(init)
                    and facts["field"] == code,
                    "预报时次错误",
                )
                if code == "T":
                    temp.append(facts)
    if len(temp) == 2:
        out["weather"] = gfs.pair(temp)
    h9 = [
        r for r in st.versions("h9", at) if r["logical_key"][:10] == daystr and parse(r["event_at"]) <= at
    ]
    if h9:
        last = add("h9_latest", h9[-1])
        # Preserve references to the observation sequence, not just the most recent row.
        slots = {r["logical_key"] for r in h9}
        out["h9_history"] = [pointer(st, r) for r in h9]
        first = datetime.fromisoformat(min(slots))
        fin = datetime.fromisoformat(max(slots))
        seq = [
            (first + timedelta(minutes=10 * i)).isoformat(timespec="minutes")
            for i in range(int((fin - first).total_seconds() / 600) + 1)
        ]
        out["satellite"]["h9"] = {
            "n": len(h9),
            "first_slot": min(slots),
            "last_slot": max(slots),
            "missing_within": [s for s in seq if s not in slots],
            "latest_end": last["end"],
            "latest_received": h9[-1]["received_at"],
        }
    else:
        add("h9_latest", None)
    scenes = [
        r
        for r in st.versions("s2", at)
        if day - timedelta(days=15) <= parse(r["event_at"]).date() <= day and parse(r["event_at"]) <= at
    ]
    good = [r for r in scenes if r["tag"] == "usable"]
    out["satellite"]["s2"] = {
        "scenes": len(scenes),
        "passed": len(good),
        "observed_today": sum(r["event_at"][:10] == daystr for r in scenes),
        "usable_today": sum(r["event_at"][:10] == daystr for r in good),
        "latest_event": scenes[-1]["event_at"] if scenes else None,
        "most_recent_usable": good[-1]["event_at"] if good else None,
    }
    out["s2_history"] = [pointer(st, r) for r in scenes]
    # An older usable scene is distinct from a fresh observation.
    if scenes:
        add("s2_last_observation", scenes[-1])
    if good:
        add("s2_last_usable", good[-1])
    if not any(x["event_at"][:10] == daystr for x in good):
        add("s2_usable_today", None)
    out["core_complete"] = not out["core_missing"]
    return out


def frozen(st, day):
    q = st.one("SELECT * FROM manifests WHERE day=?", (str(day),))
    if q is None:
        return None
    raw = st.read(q["sha"])
    require(raw == (st.root / "frozen" / (str(day) + ".json")).read_bytes(), "冻结清单与备份不符")
    doc = json.loads(raw)
    require(doc["asof"] == q["cutoff"] == iso(cutoff(day)) and doc["day"] == q["day"], "清单日期错误")
    return doc


def freeze(st, day):
    when = cutoff(day)
    require(st.clock() >= when, "北京时间 20:00 尚未到，只能生成预览")
    prior = frozen(st, day)
    if prior is not None:
        return prior
    doc = plan(st, day, when)
    content = canonical(doc) + b"\n"
    sha = st.save(content)
    path = st.root / "frozen" / (str(day) + ".json")
    atomic(path, content, immutable=True)
    with st.db:
        st.db.execute(
            "INSERT INTO manifests(day,cutoff,created_at,sha) VALUES(?,?,?,?)",
            (str(day), iso(when), iso(st.clock()), sha),
        )
    return doc


def selected_records(doc):
    return {
        v["id"]: v
        for v in list(doc["inputs"].values()) + doc.get("s2_history", []) + doc.get("h9_history", [])
    }


def restore(st, doc, *, details=False):
    """Check selected hashes and optionally materialize local inputs for offline use. No future data."""
    day = date.fromisoformat(doc["day"])
    at = parse(doc["asof"])
    require(plan(st, day, at) == doc, "按原时点重建的版本选择不同")
    checked = {}
    for idx, ptr in selected_records(doc).items():
        row = st.one("SELECT * FROM checks WHERE id=?", (idx,))
        require(row and pointer(st, row) == ptr and row["checked_at"] <= doc["asof"], "引用已改变")
        for rid in json.loads(row["request_ids"]):
            ref = st.request(rid)
            require(len(st.read(ref["body_sha"])) == ref["nbytes"], "原始段长度异常")
        checked[idx] = st.facts(row)
    if details:
        return {name: checked[v["id"]] for name, v in doc["inputs"].items()}
    return {
        "day": doc["day"],
        "asof": doc["asof"],
        "products": len(checked),
        "core_complete": doc["core_complete"],
        "omitted": doc["core_missing"] + doc["optional_missing"],
        "reproducible": True,
        "manifest_sha256": digest(canonical(doc) + b"\n"),
    }
