"""快期账户的本地只读 SF 验证。只记录连接状态、时点及是否收到有效字段。"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import getpass
import hashlib
import inspect
import json
import logging
import math
import os
import re
import signal
import sqlite3
import sys
import tempfile
import time
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE / ".private" / "tq"
BJT = timezone(timedelta(hours=8))
DEFAULT = "CZCE.SF703"  # 2026-12-16 郑商所该日 SF 成交量最大合约。实收时重新核对合约身份。
SF = re.compile(r"CZCE\.SF[0-9]{3,4}\Z")
LABELS = {
    "waiting": "等待本人在此终端输入快期账户。输入时屏幕不显示字符，输入完按回车。",
    "login": "正在通过官方 TqSdk 登录。只请求行情。",
    "contracts": "已建立连接，正在查询郑商所未到期硅铁合约。",
    "subscribing": "已核对合约，正在订阅只读行情。",
    "waiting_snapshot": "等待有时间、价格、成交量和持仓量的有效快照。",
    "snapshot": "已读到有效快照。尚未证明能连续收到盘中更新。",
    "updates": "已收到多次新的近实时行情时间戳。",
    "no_symbol": "合约表中没有请求的合约。请核对当前月份合约或更换代码。",
    "no_contracts": "未查到未到期的郑商所 SF 合约，需检查数据权限。",
    "no_data": "未读到完整快照。休市、网络或账户行情权限均可能影响结果。",
    "auth_error": "账户认证失败，请本人检查快期账户和登录方式，不要提供密码给他人。",
    "access_error": "服务提示权限不足。请在快期账户中心核对期货行情权限。",
    "network_error": "连接超时或网络中断。请检查网络后重试。",
    "sdk_error": "官方 SDK 初始化或数据请求未完成。请按本机显示的失败阶段排查。",
    "cancelled": "已取消。本次未保存账户密码。",
    "sdk_missing": "天勤独立环境不完整，请检查 requirements-tq.txt。",
    "login_timeout": "登录或查询等待超时，请本人重新启动验证。",
    "local_terminal": "请在本机终端直接打开，禁止把账户密码写在命令行或通过管道输入。",
}


def now():
    return datetime.now(BJT)


def timestamp():
    return now().isoformat(timespec="milliseconds")


def write_json(file: Path, value):
    with tempfile.NamedTemporaryFile(dir=file.parent, mode="w", encoding="utf-8", delete=False) as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, file)


def safe_float(obj, name):
    try:
        v = float(getattr(obj, name))
        return v if math.isfinite(v) else None
    except (ValueError, TypeError, AttributeError, OverflowError):
        return None


def parse_stamp(val):
    if not isinstance(val, str) or not val.strip():
        return None
    try:
        dt = datetime.fromisoformat(val.strip())
    except ValueError:
        return None
    return dt.replace(tzinfo=BJT) if dt.tzinfo is None else dt.astimezone(BJT)


def fields_of(q, symbol, at):
    t = parse_stamp(getattr(q, "datetime", ""))
    if t is None or t > at + timedelta(seconds=5) or t.year < 2000:
        return None
    if getattr(q, "instrument_id", symbol) not in (symbol, symbol.split(".", 1)[1]):
        return None
    if getattr(q, "exchange_id", "CZCE") != "CZCE":
        return None
    data = {k: safe_float(q, k) for k in ("last_price", "volume", "open_interest")}
    if any(data[k] is None or data[k] < 0 for k in ("last_price", "volume", "open_interest")):
        return None
    if (
        data["last_price"] <= 0
        or not data["volume"].is_integer()
        or not data["open_interest"].is_integer()
    ):
        return None
    return {
        "source_time": t.isoformat(timespec="microseconds"),
        "received_bjt": at.isoformat(timespec="milliseconds"),
        "symbol": symbol,
    }


def safer_reason(exc):
    # Never expose SDK exception text, request bodies, URLs or credentials.
    s = (type(exc).__name__ + " " + str(exc)).lower()
    if any(
        k in s
        for k in [
            "timeout",
            "timed out",
            "network",
            "websocket",
            "socket",
            "resolve",
            "连接失败",
            "超时",
            "断开",
            "connection",
            "sslerror",
            "代理",
            "certificate",
        ]
    ):
        return "network_error"
    if any(
        k in s
        for k in [
            "您的账户不支持查看",
            "无权限",
            "没有权限",
            "行情权限",
            "无权",
            "没有订阅",
            "not permitted",
            "permission",
            "forbidden",
            "403",
        ]
    ):
        return "access_error"
    if any(
        k in s
        for k in [
            "密码",
            "账户",
            "账号",
            "登录",
            "认证",
            "autherror",
            "authentication",
            "unauthorized",
            "invalid_grant",
            "401",
        ]
    ):
        return "auth_error"
    return "sdk_error"


class StageTimeout(BaseException):
    pass


def timeout_fail(*_):
    raise StageTimeout()


def latest_month():
    # Observed source files only. No data is sent to the terminal apart from the contract code.
    root = BASE / ".private" / "archive"
    path = root / "receipts.sqlite3"
    if path.exists():
        try:
            with contextlib.closing(
                sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=3)
            ) as db:
                el = db.execute(
                    "SELECT fact_sha FROM checks WHERE feed='quotes' AND checked_at<=? ORDER BY logical_key DESC,id DESC LIMIT 1",
                    (now().isoformat(timespec="microseconds"),),
                ).fetchone()
            if el and re.fullmatch("[0-9a-f]{64}", el[0]):
                raw = (root / "objects" / el[0][:2] / el[0][2:]).read_bytes()
                if hashlib.sha256(raw).hexdigest() == el[0]:
                    candidate = "CZCE." + str(json.loads(raw).get("sample_contract"))
                    if SF.fullmatch(candidate):
                        return candidate
        except (ValueError, OSError, sqlite3.Error):
            pass
    return DEFAULT


def session_time(t):
    v = t.strftime("%H:%M:%S")
    return t.weekday() < 5 and (
        "09:00:00" <= v < "10:15:00" or "10:30:00" <= v < "11:30:00" or "13:30:00" <= v < "15:00:00"
    )


def choose(available, requested):
    pool = sorted(s for s in set(available) if isinstance(s, str) and SF.fullmatch(s))
    if requested in pool:
        return pool, requested
    # Only accept an unambiguous 3- vs 4-digit exchange month abbreviation.
    other = [x for x in pool if x[-3:] == requested[-3:] and abs(len(x) - len(requested)) == 1]
    return pool, other[0] if len(other) == 1 else None


def probe(api, requested, emit, seconds=12, clock=now):
    emit("contracts", connected=True)
    names = api.query_quotes(ins_class="FUTURE", exchange_id="CZCE", product_id="SF", expired=False)
    pool, symbol = choose(names, requested)
    if not symbol:
        return emit("no_symbol" if pool else "no_contracts", contracts_found=len(pool))
    emit("subscribing", symbol=symbol, contracts_found=len(pool))
    q = api.get_quote(symbol)
    emit("waiting_snapshot")
    deadline = time.time() + seconds
    valid = updates = duplicates = out_of_order = 0
    last = None
    first_local = last_local = first_remote = None
    observed_lags = []
    while True:
        at = clock()
        point = fields_of(q, symbol, at)
        if point is not None:
            t = parse_stamp(point["source_time"])
            if last is None or t > last:
                if (
                    last is not None
                    and session_time(t)
                    and session_time(at)
                    and t.date() == at.date()
                    and -5 <= (at - t).total_seconds() <= 120
                ):
                    observed_lags.append(round((at - t).total_seconds(), 3))
                    updates += 1
                last = t
                valid += 1
                last_local = point["received_bjt"]
                first_local = first_local or last_local
                first_remote = first_remote or point["source_time"]
            elif t == last:
                duplicates += 1
            else:
                out_of_order += 1
        if (updates >= 2) or time.time() >= deadline:
            break
        while time.time() < deadline:
            if not api.wait_update(deadline=deadline):
                deadline = 0
                break
            if api.is_changing(q, "datetime"):
                break
        if deadline == 0:
            break
    if not valid:
        return emit("no_data")
    return emit(
        "updates" if updates >= 2 else "snapshot",
        distinct_timestamps=valid,
        fresh_updates=updates,
        first_source_time=first_remote,
        last_source_time=last.isoformat(),
        first_received_bjt=first_local,
        last_received_bjt=last_local,
        duplicate_time_count=duplicates,
        out_of_order=out_of_order,
        approx_lag_seconds=observed_lags,
        session_date=last.date().isoformat(),
        validated_fields=["datetime", "last_price", "volume", "open_interest"],
        raw_quotes_saved=False,
    )


def local_login(symbol, seconds=12, status_file=None):
    """Only the person sitting at this Mac ever types the credentials."""
    os.umask(0o077)
    ROOT.mkdir(parents=True, exist_ok=True, mode=0o700)
    dest = status_file or ROOT / "check.json"
    state = {
        "started_bjt": timestamp(),
        "requested_symbol": symbol,
        "raw_quotes_saved": False,
        "order_entry": False,
    }
    terminal = sys.stdout

    def emit(stage, **info):
        if stage.endswith(("_error", "_timeout")):
            state["failed_at"] = state.get("stage")
        state.update(stage=stage, checked_bjt=timestamp(), **info)
        write_json(dest, state)
        if stage in ("snapshot", "updates"):
            history = ROOT / "verified"
            history.mkdir(exist_ok=True, mode=0o700)
            write_json(history / (now().strftime("%Y%m%dT%H%M%S_%f") + ".json"), state)
        print(LABELS[stage], file=terminal, flush=True)
        return stage

    lock = (ROOT / "login.lock").open("a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("本机已有一个天勤窗口正在运行，请使用已有窗口。")
        return 1
    try:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            emit("local_terminal")
            return 1
        print("\n郑商所硅铁 SF  |  官方天勤 SDK  |  只读验证")
        print("本次检查", symbol, "，订阅后最多等待", seconds, "秒的新行情。")
        if not session_time(now()):
            print("当前不在常规日盘时段，可能只收到上一条快照。")
        print("只输入快期账户。不要使用期货资金账号、交易密码或短信验证码。")
        print("不会发出委托、绑定实盘账户或购买服务。验证不保存行情数值。")
        print("本地状态文件仅含步骤、合约、时间和校验结果。可按 Ctrl+C 退出。\n")
        emit("waiting")
        with tempfile.TemporaryDirectory(prefix="sdk-", dir=ROOT) as private:
            os.environ["HOME"] = private
            os.environ["XDG_CACHE_HOME"] = private
            for var in [k for k in os.environ if k.startswith(("TQ_", "TQSDK_"))]:
                os.environ.pop(var, None)
            os.chdir(private)
            logging.disable(logging.CRITICAL)
            old = signal.signal(signal.SIGALRM, timeout_fail)
            try:
                print("请先阅读天勤官方免责条款 https://www.shinnytech.com/blog/disclaimer/")
                print("如不同意，请按 Ctrl+C 停止。只有本人决定继续时才输入账户。", flush=True)
                warnings.simplefilter("error", getpass.GetPassWarning)
                user = getpass.getpass("快期账户（输入隐藏，输完按回车）> ").strip()
                if not user:
                    raise EOFError()
                secret = getpass.getpass("快期密码（同样隐藏，输完按回车）> ")
                if not secret:
                    raise EOFError()
                emit("login")
                signal.alarm(120 + int(seconds))
                try:
                    with (
                        open(os.devnull, "w") as sink,
                        contextlib.redirect_stderr(sink),
                        contextlib.redirect_stdout(sink),
                    ):
                        from tqsdk import TqApi, TqAuth

                        options = {"auth": TqAuth(user, secret), "web_gui": False, "debug": False}
                        if "disable_print" in inspect.signature(TqApi).parameters:
                            options["disable_print"] = True
                        del secret, user
                        api = TqApi(**options)
                        try:
                            result = probe(api, symbol, emit, seconds)
                        finally:
                            with contextlib.suppress(Exception):
                                api.close()
                    if result in ("updates", "snapshot"):
                        print("合约", state["symbol"], "有效快照时间", state["last_source_time"])
                        print(
                            "有效时间戳",
                            state["distinct_timestamps"],
                            "个，新鲜更新",
                            state["fresh_updates"],
                            "次。",
                        )
                        if result == "updates":
                            print("✓ 盘中只读验证通过。初始快照后，至少两次行情时间向前更新。")
                        else:
                            print("仅确认快照。请在正常日盘有交易时重试，建议 09:05 至 10:10。")
                        print("本机首条接收时间", state["first_received_bjt"])
                        print("已检查最新价、成交量和持仓量。只保留验证摘要，未保存这些行情数值。")
                        print("摘要文件", dest, flush=True)
                        return 0
                    return 1
                finally:
                    signal.alarm(0)
            except ImportError:
                emit("sdk_missing")
                return 1
            except StageTimeout:
                emit("login_timeout")
                return 1
            except (KeyboardInterrupt, EOFError, getpass.GetPassWarning):
                emit("cancelled")
                return 1
            except Exception as e:  # noqa: BLE001 - Do not leak SDK exception strings.
                emit(safer_reason(e))
                return 1
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old)
                os.chdir(BASE)
    finally:
        lock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symbol", default=latest_month())
    a = parser.parse_args()
    if not SF.fullmatch(a.symbol):
        print("仅支持 CZCE.SF 加三位或四位月份代码。")
        sys.exit(2)
    sys.exit(local_login(a.symbol, seconds=60 if session_time(now()) else 12))
