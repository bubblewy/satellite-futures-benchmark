"""采集、核对和按北京时间回放本机公开数据。天勤登录使用独立入口。"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from feeds import cycle, report, snapshot
from feeds.common import DEFAULT_ROOT, LOCAL, Invalid, cutoff, require
from feeds.store import Store


def bjt(v):
    try:
        parsed = datetime.fromisoformat(v)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=LOCAL)
        return parsed.astimezone(LOCAL)
    except ValueError:
        raise argparse.ArgumentTypeError("请输入 YYYY-MM-DDTHH:MM:SS，默认北京时间") from None


def parser():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="本机归档目录")
    cmds = arg.add_subparsers(dest="command", title="命令")
    for key, help_text in (
        ("status", "查看状态与摘要"),
        ("report", "写入接收记录"),
        ("replay", "离线按时点重建"),
        ("freeze", "按当日 20:00 截止封存"),
        ("once", "手动采集一次，允许补采历史日期"),
    ):
        sub = cmds.add_parser(key, help=help_text)
        sub.add_argument("day", metavar="YYYY-MM-DD", type=date.fromisoformat, nargs="?")
        if key in ("replay", "report"):
            sub.add_argument("--as-of", type=bjt, help="回放到该时刻，默认不晚于 20:00")
        if key == "report":
            sub.add_argument("--dest", type=Path, help="输出目录，默认在本机归档 reports")
        elif key == "once":
            sub.add_argument(
                "--sources",
                choices=cycle.SOURCES,
                nargs="+",
                default=cycle.SOURCES,
                help="market 日报仓单，weather 两版预报，h9 葵花，s2 哨兵",
            )
            sub.add_argument("--extra", action="store_true", help="同时采集两版风、降水和云量")
    sub = cmds.add_parser("watch", help="在此窗口持续轮询公开来源")
    sub.add_argument("--until", type=bjt, help="到此时完成当前轮次后退出，默认持续到手动停止")
    sub = cmds.add_parser("verify", help="检查归档完整性、封存清单与回放")
    sub.add_argument("--deep", action="store_true", help="从已收文件和切片离线重新解析每个产品")
    sub.add_argument("--export", type=Path, help="导出不含原始行情数值的复核摘要与请求索引")
    return arg


def display(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False))


def live_status(root):
    try:
        with (root / "collector.lock").open("rb") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                try:
                    info = json.loads((root / "watch.json").read_text())
                except (OSError, ValueError):
                    info = {}
                if info.get("status") == "running" and info.get("next_check"):
                    if info.get("until") == info["next_check"]:
                        stop = info["until"][:19].replace("T", " ")
                        return f"公开采集正在运行。本轮计划于北京时间 {stop} 结束。"
                    return (
                        "公开数据采集窗口正在运行。下次计划检查 "
                        + info["next_check"][:19].replace("T", " ")
                        + "，下载耗时可能顺延。"
                    )
                return "本机采集程序正在写入或检查数据。"
    except FileNotFoundError:
        pass
    return "当前未运行持续采集。双击本目录的「开始公开采集.command」可启动。"


def write_daily(st, day):
    report.save_report(st, day, st.root / "reports")


def main(argv=None):
    os.umask(0o077)
    args = parser().parse_args(argv)
    cmd = args.command or "status"
    read = cmd in ("verify", "replay", "status", "report")
    if read and not (args.root / "receipts.sqlite3").is_file():
        raise Invalid("还没有接收记录。请先运行一次公开采集。")
    with Store(args.root, read_only=read) as st:
        if read:
            st.db.execute("BEGIN")
        day = getattr(args, "day", None) or st.clock().date()
        require(day <= st.clock().date(), "不可指定未来日期")
        if cmd == "status":
            print(live_status(st.root))
            print(report.describe(report.status(st, day)))
        elif cmd == "report":
            dest = args.dest or st.root / "reports"
            a = report.save_report(st, day, dest, as_of=args.as_of)
            print(dest / (str(day) + "_接收记录.md"))
            display(a["replay"])
        elif cmd == "replay":
            at = args.as_of or min(cutoff(day), st.clock())
            require(at.date() == day, "回放日期与时点不符")
            doc = snapshot.frozen(st, day) if at == cutoff(day) else None
            display(dict(frozen=bool(doc), **snapshot.restore(st, doc or snapshot.plan(st, day, at))))
        elif cmd == "watch":
            require(not args.until or args.until > st.clock(), "结束时间必须晚于当前时间")
            cycle.watch(st, args.until, on_cycle=write_daily)
        elif cmd == "once":
            jobs = [
                (key, {"extra": args.extra} if key == "weather" else {})
                for key in dict.fromkeys(args.sources)
            ]
            with st.writer():
                rows = cycle.collect(st, day, jobs)
                for r in cycle.freeze_past(st):
                    write_daily(st, date.fromisoformat(r["day"]))
                write_daily(st, day)
            if not all(row["ok"] for row in rows):
                return 1
        elif cmd == "freeze":
            with st.writer():
                doc = snapshot.freeze(st, day)
                display(snapshot.restore(st, doc))
                write_daily(st, day)
        elif cmd == "verify":
            from feeds import audit

            summary = audit.check(st, deep=args.deep)
            if args.export:
                audit.export(st, summary, args.export)
            display(summary)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("已停止。已校验的记录均保留。")
        sys.exit(130)
    except (Invalid, sqlite3.Error, OSError) as e:
        print(f"未完成。{e}", file=sys.stderr)
        sys.exit(2)
