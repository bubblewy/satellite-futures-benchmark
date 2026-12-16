from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOCAL = timezone(timedelta(hours=8))
BASE = Path(__file__).resolve().parent.parent
DEFAULT_ROOT = BASE / ".private" / "archive"


class Invalid(ValueError):
    """Reject the entire product, retaining the transport evidence."""


def require(ok, msg):
    if not ok:
        raise Invalid(msg)


def now():
    return datetime.now(LOCAL)


def iso(dt):
    require(dt.tzinfo is not None, "必须显式指定时区")
    return dt.astimezone(LOCAL).isoformat(timespec="microseconds")


def parse(s):
    dt = datetime.fromisoformat(s)
    require(dt.tzinfo is not None, "缺少时区")
    return dt.astimezone(LOCAL)


def cutoff(day):
    return datetime(day.year, day.month, day.day, 20, tzinfo=LOCAL)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def atomic(path: Path, data: bytes, *, immutable=False):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if immutable and path.exists():
        require(path.read_bytes() == data, "同名内容冲突，拒绝覆盖")
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        if immutable:
            try:
                os.link(tmp, path)
            except FileExistsError:
                require(path.read_bytes() == data, "文件写入冲突")
        else:
            os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def write_json(path, value, *, immutable=False):
    atomic(
        path,
        (
            json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"
        ).encode(),
        immutable=immutable,
    )
