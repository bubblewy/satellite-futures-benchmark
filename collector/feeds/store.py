"""Append-only local receipt ledger, content-addressed blobs and cutoff manifests."""

from __future__ import annotations

import contextlib
import fcntl
import json
import re
import sqlite3
from pathlib import Path

from .common import Invalid, atomic, canonical, digest, iso, now, require

DDL = """
CREATE TABLE IF NOT EXISTS requests(
 id INTEGER PRIMARY KEY, batch TEXT NOT NULL, feed TEXT NOT NULL, logical_key TEXT NOT NULL,
 start_at TEXT NOT NULL, received_at TEXT NOT NULL, url TEXT NOT NULL, requested_range TEXT,
 status INTEGER NOT NULL, transport INTEGER NOT NULL, content_range TEXT, modified TEXT, etag TEXT,
 nbytes INTEGER NOT NULL, body_sha TEXT NOT NULL, ok INTEGER NOT NULL, reason TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS req_src ON requests(feed,logical_key,received_at);
CREATE TABLE IF NOT EXISTS checks(
 id INTEGER PRIMARY KEY, batch TEXT NOT NULL, feed TEXT NOT NULL, logical_key TEXT NOT NULL,
 event_at TEXT NOT NULL, received_at TEXT NOT NULL, checked_at TEXT NOT NULL, revision INTEGER NOT NULL,
 fingerprint TEXT NOT NULL, fact_sha TEXT NOT NULL, request_ids TEXT NOT NULL, tag TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS asof_idx ON checks(feed,logical_key,checked_at);
CREATE TABLE IF NOT EXISTS problems(
 id INTEGER PRIMARY KEY, batch TEXT NOT NULL, feed TEXT NOT NULL, logical_key TEXT NOT NULL,
 checked_at TEXT NOT NULL, reason TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS manifests(
 day TEXT PRIMARY KEY, cutoff TEXT NOT NULL, created_at TEXT NOT NULL, sha TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS batches(
 id INTEGER PRIMARY KEY, batch TEXT NOT NULL, stage TEXT NOT NULL, at TEXT NOT NULL, note TEXT NOT NULL);
"""


class Store:
    def __init__(self, root, *, clock=now, read_only=False):
        self.root = Path(root).resolve()
        self.clock = clock
        self.read_only = read_only
        path = self.root / "receipts.sqlite3"
        if read_only:
            self.db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=20)
        else:
            self.root.mkdir(parents=True, mode=0o700, exist_ok=True)
            self.db = sqlite3.connect(path, timeout=20)
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.executescript(DDL)
            for name in ("requests", "checks", "problems", "manifests", "batches"):
                for stmt in ("UPDATE", "DELETE"):
                    self.db.execute(f"""CREATE TRIGGER IF NOT EXISTS seal_{name}_{stmt} BEFORE {stmt} ON {name}
                                       BEGIN SELECT RAISE(ABORT,'append only'); END""")
            self.db.commit()
        self.db.row_factory = sqlite3.Row
        self.batch = "manual"

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def rows(self, sql, args=()):
        return [dict(x) for x in self.db.execute(sql, args)]

    def one(self, sql, args=()):
        row = self.db.execute(sql, args).fetchone()
        return dict(row) if row else None

    @contextlib.contextmanager
    def writer(self, scope="collector"):
        require(not self.read_only, "只读账本")
        with (self.root / (scope + ".lock")).open("a") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Invalid("另一采集进程已持有锁，拒绝重复启动") from None
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    def mark(self, stage, note):
        with self.db:
            self.db.execute(
                "INSERT INTO batches(batch,stage,at,note) VALUES(?,?,?,?)",
                (self.batch, stage, iso(self.clock()), note),
            )

    def blob_path(self, sha):
        require(re.fullmatch("[a-f0-9]{64}", sha), "指纹格式错误")
        return self.root / "objects" / sha[:2] / sha[2:]

    def save(self, data):
        sha = digest(data)
        atomic(self.blob_path(sha), data, immutable=True)
        return sha

    def read(self, sha):
        try:
            data = self.blob_path(sha).read_bytes()
        except FileNotFoundError:
            raise Invalid("缺少归档对象 " + sha) from None
        require(digest(data) == sha, "指纹核对失败 " + sha)
        return data

    def receipt(
        self,
        feed,
        key,
        start,
        end,
        url,
        requested_range,
        status,
        transport,
        received_range,
        modified,
        etag,
        body,
        reason,
    ):
        sha = self.save(body) if not reason else digest(body)
        attrs = (
            self.batch,
            feed,
            key,
            iso(start),
            iso(end),
            url,
            requested_range,
            status,
            transport,
            received_range,
            modified,
            etag,
            len(body),
            sha,
            int(not reason),
            reason,
        )
        with self.db:
            c = self.db.execute(
                "INSERT INTO requests(batch,feed,logical_key,start_at,received_at,url,requested_range,status,transport,content_range,modified,etag,nbytes,body_sha,ok,reason) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                attrs,
            )
        return self.request(c.lastrowid)

    def request(self, idx):
        r = self.one("SELECT * FROM requests WHERE id=?", (idx,))
        require(r is not None, "找不到请求")
        return r

    def issue(self, feed, key, exc):
        reason = str(exc) if isinstance(exc, Invalid) else type(exc).__name__
        with self.db:
            self.db.execute(
                "INSERT INTO problems(batch,feed,logical_key,checked_at,reason) VALUES(?,?,?,?,?)",
                (self.batch, feed, key, iso(self.clock()), reason[:200]),
            )
        return reason[:200]

    def facts(self, row):
        return json.loads(self.read(row["fact_sha"]))

    def newest(self, feed, key, asof=None):
        return self.one(
            """SELECT * FROM checks WHERE feed=? AND logical_key=? AND checked_at<=?
            ORDER BY checked_at DESC,id DESC LIMIT 1""",
            (feed, key, iso(asof or self.clock())),
        )

    def selected(self, feed, key, asof):
        # Return the first actual receipt for the revision visible at the requested instant.
        current = self.newest(feed, key, asof)
        if not current:
            return None
        return self.one(
            """SELECT * FROM checks WHERE feed=? AND logical_key=? AND revision=? AND checked_at<=?
            ORDER BY checked_at,id LIMIT 1""",
            (feed, key, current["revision"], iso(asof)),
        )

    def versions(self, feed, asof):
        return self.rows(
            """WITH ranked AS (SELECT *, ROW_NUMBER() OVER(
        PARTITION BY logical_key ORDER BY revision DESC,checked_at ASC,id ASC) AS rank_order
        FROM checks WHERE feed=? AND checked_at<=?) SELECT * FROM ranked WHERE rank_order=1
        ORDER BY event_at,logical_key""",
            (feed, iso(asof)),
        )

    def publish(self, feed, key, event, facts, refs, tag="usable"):
        require(refs and all(r["ok"] for r in refs), "缺少完整请求")
        require(all(self.request(r["id"]) == r for r in refs), "请求引用不一致")
        # Fingerprints do not include request time, retries, etc. A-B-A still creates v3.
        fact_sha = self.save(canonical(facts))
        fingerprint = digest(canonical([fact_sha, [r["body_sha"] for r in refs], iso(event), tag]))
        latest = self.one(
            "SELECT * FROM checks WHERE feed=? AND logical_key=? ORDER BY id DESC LIMIT 1", (feed, key)
        )
        rev = 1 if not latest else latest["revision"] + int(latest["fingerprint"] != fingerprint)
        receipt = max(r["received_at"] for r in refs)
        checked = iso(self.clock())
        require(
            checked >= receipt and all(r["received_at"] >= r["start_at"] for r in refs),
            "本机时间异常，请先校时",
        )
        require(not latest or latest["checked_at"] <= checked, "本机时间回退，不写版本")
        require(
            not self.one("SELECT day FROM manifests WHERE cutoff>=? LIMIT 1", (checked,)),
            "不能向已封存时间回写",
        )
        attrs = (
            self.batch,
            feed,
            key,
            iso(event),
            receipt,
            checked,
            rev,
            fingerprint,
            fact_sha,
            json.dumps([r["id"] for r in refs]),
            tag,
        )
        with self.db:
            c = self.db.execute(
                """INSERT INTO checks(batch,feed,logical_key,event_at,received_at,checked_at,
            revision,fingerprint,fact_sha,request_ids,tag) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                attrs,
            )
        return self.one("SELECT * FROM checks WHERE id=?", (c.lastrowid,))

    def verify_product(self, row):
        facts = self.facts(row)
        refs = [self.request(k) for k in json.loads(row["request_ids"])]
        require(
            refs and all(v["ok"] and v["start_at"] <= v["received_at"] for v in refs), "请求状态不完整"
        )
        require(
            max(x["received_at"] for x in refs) == row["received_at"] <= row["checked_at"],
            "可用时点不一致",
        )
        require(
            row["fingerprint"]
            == digest(
                canonical([row["fact_sha"], [r["body_sha"] for r in refs], row["event_at"], row["tag"]])
            ),
            "版本指纹不一致",
        )
        return facts

    def verify(self):
        require(self.db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "SQLite 结构错误")
        uniq = {}
        versions = {}
        n = 0
        for r in self.rows("SELECT * FROM requests WHERE ok=1"):
            k = r["body_sha"]
            if k not in uniq:
                uniq[k] = len(self.read(k))
            require(uniq[k] == r["nbytes"], "响应长度不匹配")
            require(r["start_at"] <= r["received_at"], "收到早于发起请求")
            require(
                r["transport"] == 0 and r["status"] == (206 if r["requested_range"] else 200), "请求异常"
            )
            if r["requested_range"]:
                a, b = map(int, r["requested_range"].split("-"))
                require(
                    r["nbytes"] == b - a + 1
                    and r["content_range"].startswith("bytes " + r["requested_range"] + "/"),
                    "字节段不完整",
                )
        for row in self.rows("SELECT * FROM checks ORDER BY id"):
            self.verify_product(row)
            k = (row["feed"], row["logical_key"])
            fp, last = versions.get(k, (None, 0))
            require(row["revision"] == last + int(fp != row["fingerprint"]), "版本号不连续")
            versions[k] = (row["fingerprint"], row["revision"])
            n += 1
        for r in self.rows("SELECT * FROM manifests"):
            raw = self.read(r["sha"])
            require(
                raw == (self.root / "frozen" / (r["day"] + ".json")).read_bytes(), "冻结快照与账本不符"
            )
            snap = json.loads(raw)
            require(
                snap["day"] == r["day"]
                and snap["asof"] == r["cutoff"]
                and r["cutoff"] <= r["created_at"],
                "冻结时间不符",
            )
        return {
            "unique_response_bodies": len(uniq),
            "valid_checks": n,
            "logical_products": len(versions),
            "revisions": sum(rev - 1 for _, rev in versions.values()),
            "frozen_days": self.one("SELECT COUNT(*) n FROM manifests")["n"],
        }
