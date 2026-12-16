"""Bounded, anonymous HTTPS. Never puts login details, cookies or arbitrary headers in the ledger."""

from __future__ import annotations

import re
import subprocess
import tempfile
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

from .common import Invalid, iso, require

HOSTS = frozenset(
    {
        "www.czce.com.cn",
        "noaa-gfs-bdp-pds.s3.amazonaws.com",
        "noaa-himawari9.s3.amazonaws.com",
        "earth-search.aws.element84.com",
        "sentinel-cogs.s3.us-west-2.amazonaws.com",
        "s3.us-west-2.amazonaws.com",
    }
)


def validate(url):
    p = urlsplit(url)
    require(p.scheme == "https" and p.netloc in HOSTS and not p.fragment, "非公开采集地址")
    require(
        not re.search(r"(?i)(?:token|signature|password|key|secret|credential|auth)=", p.query),
        "不可保存含凭据的地址",
    )
    if p.netloc == "s3.us-west-2.amazonaws.com":
        require(p.path.startswith("/sentinel-cogs/"), "只允许目标影像桶")


def reason(status, code, body, region, content_range, expected_etag="", etag=""):
    if code:
        return f"传输中断 curl={code}"
    if status != (206 if region else 200):
        return f"HTTP {status}"
    if not body:
        return "空响应"
    if region:
        if len(body) != region[1] - region[0] + 1:
            return "字节段长度不符"
        m = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", content_range)
        if not m or tuple(map(int, m.groups()[:2])) != region or int(m[3]) <= region[1]:
            return "Content-Range 不符"
    if expected_etag and etag != expected_etag:
        return "对象版本改变"
    return ""


def header_time(s):
    try:
        return iso(parsedate_to_datetime(s))
    except (TypeError, ValueError, OverflowError, Invalid):
        return ""


class Web:
    def __init__(self, store, *, tries=2, timeout=45):
        self.store = store
        self.tries = tries
        self.timeout = timeout

    def get(self, feed, key, url, region=None, *, etag="", cap=3500000):
        validate(url)
        bounds = ""
        if region:
            a, b = region
            require(0 <= a <= b and b - a + 1 <= cap, "超出允许的单段大小")
            bounds = f"{a}-{b}"
            cap = b - a + 1
        for i in range(self.tries):
            with tempfile.TemporaryDirectory(prefix="inflight-", dir=self.store.root) as tmp:
                base = Path(tmp)
                file = base / "data"
                hfile = base / "headers"
                cmd = [
                    "/usr/bin/curl",
                    "-q",
                    "--proto",
                    "=https",
                    "--silent",
                    "--show-error",
                    "--max-filesize",
                    str(cap),
                    "--connect-timeout",
                    "10",
                    "--max-time",
                    str(self.timeout),
                    "--output",
                    str(file),
                    "--dump-header",
                    str(hfile),
                    "--write-out",
                    "%{http_code}",
                ]
                if bounds:
                    cmd += ["--range", bounds]
                if etag:
                    require(re.fullmatch(r'"[a-zA-Z0-9._-]{1,120}"', etag), "无效 ETag")
                    cmd += ["--header", "If-Match: " + etag]
                t0 = self.store.clock()
                p = subprocess.run(cmd + ["--url", url], capture_output=True, check=False)
                t1 = self.store.clock()
                body = file.read_bytes() if file.exists() else b""
                raw = hfile.read_bytes().decode("latin1") if hfile.exists() else ""
                hdr = {
                    z.split(":", 1)[0].strip().lower(): z.split(":", 1)[1].strip()
                    for z in raw.splitlines()
                    if ":" in z
                }
                rt = p.stdout.strip()
                status = int(rt) if rt.isdigit() else 0
                cr = hdr.get("content-range", "")
                actual_etag = hdr.get("etag", "")
                err = reason(status, p.returncode, body, region, cr, etag, actual_etag)
                if not err and len(body) > cap:
                    err = "响应超限"
                if (
                    not err
                    and hdr.get("content-length", "").isdigit()
                    and len(body) != int(hdr["content-length"])
                ):
                    err = "Content-Length 不符"
                ref = self.store.receipt(
                    feed,
                    key,
                    t0,
                    t1,
                    url,
                    bounds,
                    status,
                    p.returncode,
                    cr,
                    header_time(hdr.get("last-modified")),
                    actual_etag,
                    body,
                    err,
                )
            if not err:
                return ref, body
            if 400 <= status < 500 or status in (301, 302, 307, 308) or p.returncode in (60, 63):
                break
            if i + 1 < self.tries:
                time.sleep(min(2**i, 5))
        raise Invalid(err)
