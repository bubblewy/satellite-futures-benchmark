"""Offline handoff test. Run from any directory with Python 3.9 or newer."""

import csv
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "settlement"


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(script, *args, cwd):
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(DEMO / script), *map(str, args)],
        capture_output=True,
        cwd=cwd,
        check=False,
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode("utf8", errors="replace"))
    return proc.stdout.decode("utf8").replace("\r\n", "\n")


def handoff():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "predictions.csv"
        text = run("baseline.py", cwd=d)
        ensure(
            text == (DEMO / "example_predictions.csv").read_text(encoding="utf8"),
            "模拟预测表与登记样例不符",
        )
        p.write_text(text, encoding="utf8")
        result = json.loads(run("score.py", p, "--reference", DEMO / "reference.csv", cwd=d))
    expected = [("toy-v1", 1, 2, 1.5, 0), ("toy-v1", 5, 2, 6.0, 0)]
    ensure(
        [
            (x["task_id"], x["horizon_td"], x["n"], x["mae_cny_t"], x["gain_vs_close_cny_t"])
            for x in result
        ]
        == expected,
        "模拟评分不一致",
    )
    print("模拟提交 / toy-v1")
    for row in result:
        print(f"  {row['horizon_td']} 个交易日 · {row['n']} 个样本 · MAE {row['mae_cny_t']:.2f} 元/吨")
    subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(DEMO / "test_score.py")], cwd=DEMO, check=True
    )


def registered_summary():
    with (ROOT / "experiments/summary.csv").open(encoding="utf-8-sig", newline="") as file:
        records = list(csv.DictReader(file))
    uniq = set()
    for r in records:
        k = (r["task_id"], r["method_id"], int(r["horizon_td"]))
        ensure(k not in uniq, "历史摘要有重复条目")
        uniq.add(k)
        ensure(math.isfinite(float(r["mae_cny_t"])) and float(r["mae_cny_t"]) >= 0, "历史误差无效")
        ensure(0 <= float(r["recheck_abs_diff"]) < 1e-9, "既有复核误差超限")
        if k[0] == "zc26.1-dev":
            ensure(int(r["n"]) == 470 and k[2] == 1, "动力煤样本数或预测期改变")
        else:
            ensure(
                k[0] == "sf06-K-common-v1" and k[2] in (1, 3, 5, 10) and int(r["n"]) == 405,
                "硅铁口径改变",
            )
    zc = "A B C C_T D16 H_L H_LD H_LDR H_LR M T_L T_LD T_LDR T_LR T_OD T_ODR".split()
    sf = "A B BG C D E F I L N P Q QR QW QWR R W WR".split()
    expected = {("zc26.1-dev", m, 1) for m in zc}
    expected.update(("sf06-K-common-v1", m, h) for m in sf for h in (1, 3, 5, 10))
    ensure(expected == uniq, "历史摘要所含方法或期限已改变")
    print("已检查 88 项历史汇总的格式和数量。没有加载历史标签或重新训练。")


def paper_index():
    papers = ROOT / "papers"
    with (papers / "index.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    hashes = set()
    names = set()
    pdfs = set()
    topics = {"01-timeseries", "02-futures", "03-remote-sensing", "04-multimodal", "05-evaluation"}
    titles = set()
    urls = set()
    seen_topics = set()
    for row in rows:
        path = Path(row["relative_path"])
        ensure(len(path.parts) == 2 and not path.is_absolute() and ".." not in path.parts, "论文目录无效")
        ensure(path.parts[0] in topics and not (papers / path.parent).is_symlink(), "方向目录不在清单中")
        seen_topics.add(path.parts[0])
        ensure(re.fullmatch("[0-9a-f]{64}", row["source_sha256"]), "原文 SHA-256 格式错误")
        title = "".join(x for x in row["title"].casefold() if x.isalnum())
        ensure(
            title and title not in titles and row["paper_url"].lower() not in urls, "题目或出版入口重复"
        )
        titles.add(title)
        urls.add(row["paper_url"].lower())
        expect = f"{row['short_name']} -{row['venue']}{row['year']}.pdf"
        ensure(path.name == expect and expect.casefold() not in names, "论文命名错误或重复")
        names.add(expect.casefold())
        ensure(row["source_sha256"] not in hashes, "同一论文文件重复登记")
        hashes.add(row["source_sha256"])
        ensure(row["paper_url"].startswith("https://"), "缺少 HTTPS 文献入口")
        ensure((papers / path.parent / "README.md").is_file(), "缺少方向索引")
        if row["distribution"] == "pdf":
            pdf = papers / path
            ensure(not pdf.is_symlink() and pdf.is_file(), "索引中的论文未收录")
            ensure(row["license_url"].startswith("https://creativecommons.org/licenses/"), "缺少许可依据")
            ensure(hashlib.sha256(pdf.read_bytes()).hexdigest() == row["source_sha256"], "论文指纹错误")
            pdfs.add(pdf)
        else:
            ensure(
                row["distribution"] == "link" and not (papers / path).exists(), "链接条目含有未登记的原文"
            )
    ensure(seen_topics == topics, "缺少论文方向")
    ensure(
        rows and pdfs == {f for f in papers.rglob("*") if f.suffix.lower() == ".pdf"},
        "有 PDF 未登记或索引为空",
    )
    print(f"文献 {len(rows)} 篇 · 附原文 {len(pdfs)} 篇 · 其余提供出处与阅读线索。")


if __name__ == "__main__":
    handoff()
    registered_summary()
    paper_index()
    print("通过。全程离线，仅演示提交、评分和资料核对。")
