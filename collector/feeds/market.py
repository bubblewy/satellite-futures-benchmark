"""郑商所盘后文件。日行情按具体月份对齐，价格不通过状态报告输出。"""

from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from zipfile import ZipFile

from .common import LOCAL, Invalid, require

COLUMNS = (
    "prev_settlement",
    "open",
    "high",
    "low",
    "close",
    "settlement",
    "change_close",
    "change_settlement",
    "volume",
    "open_interest",
    "oi_change",
    "turnover_10000",
    "delivery_settlement",
)
SYMBOLS = ("SF", "SM", "ZC")


def lines(blob):
    try:
        text = blob.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = blob.decode("gb18030")
    return [[c.strip().replace(",", "") for c in line.split("|")] for line in text.splitlines()]


def workbook(blob):
    import openpyxl

    with ZipFile(BytesIO(blob)) as f:
        require(sum(x.file_size for x in f.infolist()) < 20000000, "工作簿解压后体积超限")
    w = openpyxl.load_workbook(BytesIO(blob), read_only=True, data_only=True, keep_links=False)
    try:
        require(len(w.worksheets) == 1, "工作表数量改变")
        return [
            ["" if v is None else str(v).strip().replace(",", "") for v in row]
            for row in w.active.iter_rows(max_col=14, values_only=True)
        ]
    finally:
        w.close()


def decimal(v):
    if v in ("", "--", "-"):
        return None
    try:
        n = Decimal(v)
        require(n.is_finite() and abs(n) < 10**20 and n.as_tuple().exponent >= -12, "非有效报价数值")
        return n
    except InvalidOperation:
        raise Invalid("行情中有无法识别的数值") from None


def parse_daily(rows, day):
    require(len(rows) > 3 and str(day) in rows[0][0], "日报日期或格式不匹配")
    require(
        len(rows[1]) >= 14
        and all(
            name in rows[1][i]
            for i, name in enumerate(
                (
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
                )
            )
        ),
        "表头变化",
    )
    values = {}
    for r in rows[2:]:
        if not r:
            continue
        k = r[0]
        if not re.fullmatch(r"(SF|SM|ZC)\d{3,4}", k):
            continue
        require(1 <= int(k[-2:]) <= 12 and k not in values and len(r) == 14, "合约重复或列数错误")
        nums = dict(zip(COLUMNS, (decimal(x) for x in r[1:])))
        for n in ("volume", "open_interest"):
            v = nums[n]
            require(v is not None and v >= 0 and v == v.to_integral(), "量或持仓字段无效")
        if nums["volume"] > 0:
            require(
                all(nums[n] is not None and nums[n] > 0 for n in ("high", "low", "close", "settlement")),
                "有成交合约缺少有效价格",
            )
            require(nums["low"] <= nums["close"] <= nums["high"], "收盘不在区间内")
        values[k] = nums
    require(any(s.startswith("SF") for s in values), "日报没有硅铁合约")
    return values


def parse_warehouse(rows, day):
    require(len(rows) > 3 and str(day) in rows[0][0], "仓单日期或格式不匹配")
    out = {}
    for symbol in SYMBOLS:
        hits = [
            i
            for i, r in enumerate(rows)
            if r and r[0].startswith("品种：") and symbol in r[0] and str(day) in r[0]
        ]
        if not hits and symbol != "SF":
            continue
        require(len(hits) == 1, "找不到唯一仓单分段 " + symbol)
        i = hits[0]
        head = rows[i + 1]
        idx = [head.index(v) for v in ("仓单数量", "当日增减")]
        details = []
        for r in rows[i + 2 :]:
            if not r:
                continue
            if r[0].isdigit():
                details.append([int(r[k]) for k in idx])
            elif r[0] == "总计":
                total = [int(r[k]) for k in idx]
                require(
                    details and all(sum(v[j] for v in details) == total[j] for j in (0, 1)),
                    "仓单总数或增减对不上 " + symbol,
                )
                out[symbol] = {"warehouse_receipts": total[0], "change": total[1], "rows": len(details)}
                break
            elif r[0].startswith("品种："):
                break
        require(symbol in out, "仓单缺总计 " + symbol)
    return out


def verified_quotes(txt, xlsx, day):
    a, b = parse_daily(lines(txt), day), parse_daily(workbook(xlsx), day)
    require(set(a) == set(b), "两种格式的合约列表不一致")
    require(a == b, "TXT 与 XLSX 价格或数量不一致")
    rows = {s: {k: None if v is None else format(v, "f") for k, v in r.items()} for s, r in a.items()}
    counts = {}
    for p in SYMBOLS:
        names = [k for k in a if k.startswith(p)]
        if not names:
            continue
        counts[p] = {"contracts": len(names), "traded": sum(a[k]["volume"] > 0 for k in names)}
    pool = sorted(
        [s for s in a if s.startswith("SF") and a[s]["volume"] > 0],
        key=lambda x: (-a[x]["volume"], -a[x]["open_interest"], x),
    )
    return {
        "trade_date": str(day),
        "rows": rows,
        "counts": counts,
        "compared_fields": len(a) * len(COLUMNS),
        "diff": 0,
        "sample_contract": pool[0] if pool else None,
        "selection": "按本日成交量、持仓量降序，代码升序。仅用于接入核验",
    }


def cross(prior, current):
    old = prior["rows"]
    today = current["rows"]
    both = sorted(set(old) & set(today))
    same = oi = 0
    for k in both:
        x, y = old[k], today[k]
        if x["settlement"] is not None and y["prev_settlement"] is not None:
            same += int(Decimal(x["settlement"]) == Decimal(y["prev_settlement"]))
        if y["oi_change"] is not None:
            oi += int(
                Decimal(y["open_interest"]) - Decimal(x["open_interest"]) == Decimal(y["oi_change"])
            )
    return {
        "prior_date": prior["trade_date"],
        "matched": len(both),
        "prev_settlement_ok": same,
        "open_interest_change_ok": oi,
    }


def address(day, part):
    suffix = {"txt": "Daily.txt", "xlsx": "Daily.xlsx", "warehouse": "Whsheet.txt"}[part]
    return f"https://www.czce.com.cn/cn/DFSStaticFiles/Future/{day:%Y}/{day:%Y%m%d}/FutureData{suffix}"


def gather(store, web, day, parts=("quotes", "warehouse")):
    # 交易日标识用当地零点编码，绝不作为网站发布时间。
    event = datetime(day.year, day.month, day.day, tzinfo=LOCAL)
    key = str(day)
    output = []
    for f in parts:
        try:
            if f == "quotes":
                a, txt = web.get(f, key, address(day, "txt"))
                b, book = web.get(f, key, address(day, "xlsx"))
                facts = verified_quotes(txt, book, day)
                refs = [a, b]
            elif f == "warehouse":
                a, body = web.get(f, key, address(day, "warehouse"))
                facts = {"trade_date": key, "by_product": parse_warehouse(lines(body), day)}
                refs = [a]
            else:
                raise Invalid("未知交易所来源")
            facts["event_kind"] = "交易日期标识，不是发布时间"
            row = store.publish(f, key, event, facts, refs)
            output.append(
                {
                    "feed": f,
                    "day": key,
                    "revision": row["revision"],
                    "received_at": row["received_at"],
                    "ok": True,
                }
            )
        except Exception as exc:  # noqa: BLE001 - Keep other sources running after a failed download or decode.
            output.append({"feed": f, "day": key, "ok": False, "reason": store.issue(f, key, exc)})
    return output
