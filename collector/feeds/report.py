"""Reader-facing aggregate status. Never includes login, raw quote or warehouse values."""

from __future__ import annotations

import json
from datetime import date, datetime

from . import market, snapshot
from .common import (
    BASE,
    DEFAULT_ROOT,
    LOCAL,
    atomic,
    canonical,
    cutoff,
    iso,
    parse,
    require,
    write_json,
)


def short(s):
    return s[5:10] + " " + s[11:19] if s else "—"


def tq_summary(day, at):
    folder = BASE / ".private" / "tq" / "verified"
    found = []
    for f in sorted(folder.glob(day.strftime("%Y%m%d") + "T*.json")):
        try:
            a = json.loads(f.read_text())
            if a.get("stage") in ("snapshot", "updates") and parse(a["checked_bjt"]) <= at:
                found.append(
                    {
                        k: a[k]
                        for k in (
                            "symbol",
                            "checked_bjt",
                            "stage",
                            "last_source_time",
                            "contracts_found",
                            "first_received_bjt",
                            "fresh_updates",
                            "raw_quotes_saved",
                        )
                    }
                )
        except (ValueError, KeyError, OSError):
            continue
    return found[-1] if found else None


def status(st, day, *, as_of=None):
    at = as_of or min(cutoff(day), st.clock())
    require(at.date() == day and at <= st.clock() and at <= cutoff(day), "报告日期、时区或截止时刻有误")
    fixed = snapshot.frozen(st, day) if at == cutoff(day) else None
    doc = fixed or snapshot.plan(st, day, at)
    ref = snapshot.restore(st, doc)
    b0 = iso(datetime(day.year, day.month, day.day, tzinfo=LOCAL))
    stats = st.one(
        """SELECT count(*) AS n, COALESCE(sum(ok),0) AS ok, COALESCE(sum(nbytes),0) AS nbytes
        FROM requests WHERE received_at>=? AND received_at<=?""",
        (b0, iso(at)),
    )
    revisions = st.rows(
        """SELECT feed,logical_key,max(revision) AS n FROM checks
        WHERE checked_at<=? AND checked_at>=? GROUP BY feed,logical_key HAVING max(revision)>1""",
        (iso(at), b0),
    )
    cross = None
    if "daily" in doc["inputs"]:
        prev = st.one(
            """SELECT * FROM checks WHERE feed='quotes' AND logical_key<? AND checked_at<=?
         ORDER BY logical_key DESC,checked_at DESC,id DESC LIMIT 1""",
            (str(day), iso(at)),
        )
        if prev:
            cross = market.cross(st.facts(prev), st.facts(doc["inputs"]["daily"]))
    observed = {}
    for role in ("daily", "warehouse", "gfs_T_30", "gfs_T_54"):
        p = doc["inputs"].get(role)
        if p:
            observed[role] = st.one(
                """SELECT min(received_at) AS first_seen, max(received_at) AS last_seen,
                  count(*) AS checks_count, max(revision) AS version FROM checks WHERE feed=? AND logical_key=? AND checked_at<=?""",
                (p["feed"], p["logical_key"], iso(at)),
            )
    h9_lags = sorted(
        (parse(r["received_at"]) - parse(r["event_at"])).total_seconds() / 60
        for r in doc.get("h9_history", [])
    )
    issues = st.rows(
        """SELECT feed,logical_key,reason,checked_at FROM problems WHERE checked_at>=? AND checked_at<=?
        ORDER BY id DESC LIMIT 12""",
        (b0, iso(at)),
    )
    return {
        "day": str(day),
        "time": iso(at),
        "fixed": bool(fixed),
        "specified_asof": as_of is not None,
        "replay": ref,
        "transport": stats,
        "versions_changed": revisions,
        "data": doc,
        "comparisons": cross,
        "observed": observed,
        "h9_lag_min_max_minutes": [min(h9_lags), max(h9_lags)] if h9_lags else [],
        "market_login": tq_summary(day, at) if st.root == DEFAULT_ROOT else None,
        "issues": issues,
    }


def describe(a):
    doc = a["data"]
    m = doc["market"]
    wx = doc["weather"]
    sat = doc["satellite"]
    tq = a["market_login"]
    ref = a["replay"]
    status_name = "已封存" if a["fixed"] else "截止时点预览，未封存"
    if parse(a["time"]) < parse(doc["cutoff_bjt"]):
        status_name = "20:00 前预览，未封存"
    if a.get("specified_asof") and not a["fixed"]:
        status_name = "已按指定时点留存，独立于日终封存"
    if a["fixed"]:
        status_name = "20:00 已封存"
    s = [
        f"# {a['day']}｜硅铁数据接收记录",
        f"**{status_name}**　统计至北京时间 {a['time'][11:19]}。本机已按该时点重建 {ref['products']} 份来源记录。",
        "## 核心输入",
        f"**{4 - len(doc['core_missing'])}/4 份通过。** 核心范围包括日报、仓单与对次日 14:00 气温的两版预报。盘中行情、其他气象变量和卫星单列。",
    ]
    labels = {
        "daily": "郑商所日报",
        "warehouse": "郑商所仓单",
        "gfs_T_30": "GFS 当天起报 +30 小时",
        "gfs_T_54": "GFS 前日起报 +54 小时",
        "h9_latest": "葵花 9 号最新窗口",
        "s2_last_observation": "Sentinel-2 最近观测",
        "s2_last_usable": "Sentinel-2 最近合格影像",
    }
    table = ["| 来源 | 本机收齐时间 | 校验完成 | 版本 |", "|---|---|---|---:|"]
    for k, name in labels.items():
        x = doc["inputs"].get(k)
        if x:
            table.append(
                f"| {name} | {short(x['received_at'])} | {short(x['checked_at'])} | {x['revision']} |"
            )
        else:
            table.append(f"| {name} | 未取得 | — | — |")
    s.append("\n".join(table))
    if a["observed"]:
        fmt = ["| 核心来源 | 本归档首次收齐 | 最近一次收齐 | 成功校验次数 |", "|---|---|---|---:|"]
        for k, v in a["observed"].items():
            fmt.append(
                f"| {labels[k]} | {short(v['first_seen'])} | {short(v['last_seen'])} | {v['checks_count']} |"
            )
        s.append("上表列出入选版本首次收齐的时间。下表包含同一内容的重复核查，时间只代表本机采集记录。")
        s.append("\n".join(fmt))
    if m.get("counts"):
        counts = "、".join(f"{p} {v['traded']}/{v['contracts']}" for p, v in sorted(m["counts"].items()))
        s.append(
            f"有成交合约数 / 当日合约数为 {counts}。TXT 和 XLSX 同日比对 {m['checked_fields']} 个字段，差异 {m['format_differences']} 项。"
        )
    if m.get("warehouse_rows"):
        s.append("仓单各品种明细的数量和当日增减均与总计相符。")
    if a["comparisons"]:
        c = a["comparisons"]
        s.append(
            f"与入库的 {c['prior_date']} 日报匹配 {c['matched']} 个同代码合约，昨结算相符 {c['prev_settlement_ok']} 个，持仓增减相符 {c['open_interest_change_ok']} 个。该核对只用截止前已收到的文件。"
        )
    s.append("## 天勤只读验证")
    if tq:
        s.append(
            f"发现 {tq['contracts_found']} 个未到期硅铁合约。验证 {tq['symbol']}，首条于 {short(tq['first_received_bjt'])} 读取，行情时间为 {short(tq['last_source_time'])}。"
            + (
                f"已观察到 {tq['fresh_updates']} 次新的近实时行情时间戳。"
                if tq["stage"] == "updates"
                else "已验证快照，仍缺盘中连续更新的证据。"
            )
            + "程序不保留账户密码和盘中价格，不连接交易账户。"
        )
    else:
        s.append("本日截止前无成功的天勤只读验证。没有把盘后日报当作实时行情。")
    s.append("## 预报与卫星")
    if wx:
        s.append(
            f"同一有效时刻 {short(wx['valid_bjt'])}，五区平均预报气温从 {wx['prior_c']:.2f} °C 调整至 {wx['current_c']:.2f} °C，差值 {wx['revision_c']:+.2f} °C。该差值仅描述预报修订。"
        )
    if "h9" in sat:
        v = sat["h9"]
        s.append(
            f"葵花 9 号共 {v['n']} 个窗口。观测起点从 {v['first_slot'][11:]} 至 {v['last_slot'][11:]}，按 10 分钟间隔统计，首末之间缺 {len(v['missing_within'])} 档。不推算首条之前和末条之后的到达情况。"
        )
    if a["h9_lag_min_max_minutes"]:
        lo, hi = a["h9_lag_min_max_minutes"]
        s.append(
            f"葵花从观测结束到本机收齐用时 {lo:.1f} 至 {hi:.1f} 分钟，含产品生成、轮询、补收和传输等待。"
        )
    q = sat["s2"]
    s.append(
        f"Sentinel-2 近 16 日范围内已核 {q['scenes']} 景，合格 {q['passed']} 景。当天有 {q['usable_today']} 景合格。最近合格观测为 {short(q['most_recent_usable'])}。当天缺测时不将旧影像当作当天观测。"
    )
    n = a["transport"]
    s += [
        "## 接收与复核",
        f"本地接收 {n['n']} 次 HTTP 响应或失败记录，传输通过 {n['ok']} 次，失败 {n['n'] - n['ok']} 次。切片、索引和重试均按请求计数。内容发生修订的产品键数为 {len(a['versions_changed'])}。",
    ]
    if a["issues"]:
        s.append(
            "最近未完成的请求或解析记录保留在下方，后续重试成功不删除失败证据。\n\n"
            + "\n".join(f"- {short(r['checked_at'])}　{r['feed']}　{r['reason']}" for r in a["issues"])
        )
    if doc["optional_missing"]:
        names = {"s2_usable_today": "当天合格的 Sentinel-2 观测", "h9_latest": "葵花云掩膜"}
        s.append(
            "未进入本次输入的补充项为 "
            + "、".join(names.get(key, key) for key in doc["optional_missing"])
            + "。"
        )
    if a.get("saved_manifest"):
        s.append(
            f"[本次留存清单](./{a['saved_manifest']})中的 asof 是本次指定的回放时间，cutoff_bjt 是原项目的日终参考时刻。"
        )
    s.append("清单 SHA-256 为 " + chr(96) + ref["manifest_sha256"] + chr(96) + "。")
    s.append(
        "数据来自郑商所、NOAA GFS、JMA Himawari-9 经 NOAA 分发、Copernicus Sentinel-2。Contains modified Copernicus Sentinel data ["
        + a["day"][:4]
        + "]."
    )
    return "\n\n".join(s) + "\n"


def recent_frozen(st, limit=30):
    """Summarize only genuinely sealed days. An absent daily file cannot identify a holiday."""
    rows = []
    for item in st.rows("SELECT day FROM manifests ORDER BY day DESC LIMIT ?", (limit,)):
        d = date.fromisoformat(item["day"])
        doc = snapshot.frozen(st, d)
        sf = doc["market"].get("counts", {}).get("SF")
        h = doc["satellite"].get("h9", {})
        tq = tq_summary(d, cutoff(d)) if st.root == DEFAULT_ROOT else None
        label = {"snapshot": "快照", "updates": "观察到更新"}.get(tq["stage"] if tq else "", "未验证")
        flag = "未收日报" if not sf else f"{sf['traded']}/{sf['contracts']}"
        rows.append((d, flag, doc, label, h))
    n = sum(1 for _, _, doc, _, _ in rows if doc["core_complete"])
    q = sum(1 for _, _, doc, _, _ in rows if "daily" in doc["inputs"])
    lines = [
        "# 按日核查｜20:00 已封存记录",
        "",
        f"最近 {len(rows)} 个已封存自然日中，有 {q} 日收齐了当日交易所日报，{n} 日四项核心输入齐全。未收日报的日期须另查休市安排和采集日志。",
        "",
        "| 日期 | SF 有成交 / 总数 | 核心项 | 天勤只读 | 葵花档数 | 葵花首末间缺口 | 当天合格 Sentinel-2 |",
        "|---|---:|---:|---|---:|---:|---:|",
    ]
    for d, flag, doc, label, h in rows:
        missing = len(h["missing_within"]) if h else "—"
        lines.append(
            f"| {d} | {flag} | {4 - len(doc['core_missing'])}/4 | {label} | {h.get('n', 0)} | {missing} | {doc['satellite']['s2']['usable_today']} |"
        )
    lines += [
        "",
        "表中只统计封存时已收到且已校验的内容。盘中更新只按验证摘要标记，不计入四项核心来源。",
        "",
    ]
    return "\n".join(lines)


def save_report(st, day, dest, *, as_of=None):
    a = status(st, day, as_of=as_of)
    dest.mkdir(parents=True, exist_ok=True)
    if as_of is not None:
        stamp = as_of.strftime("%H%M%S") + (as_of.strftime("_%f") if as_of.microsecond else "")
        name = str(day) + "_" + stamp + "清单.json"
        atomic(dest / name, canonical(a["data"]) + b"\n", immutable=True)
        a["saved_manifest"] = name
    write_json(dest / (str(day) + "_状态.json"), a)
    atomic(dest / (str(day) + "_接收记录.md"), describe(a).encode())
    if a["fixed"]:
        atomic(dest / "近期封存记录.md", recent_frozen(st).encode())
    return a
