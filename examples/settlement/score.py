"""Local CSV scoring example for positive settlement prices. Uses only the standard library."""
import argparse
import csv
import json
import math
from collections import defaultdict
from statistics import fmean
from pathlib import Path

KEY = ("task_id", "sample_id", "horizon_td")
PRED = KEY + ("y_pred_cny_t",)
REF = KEY + ("y_true_cny_t", "close_cny_t")


def table(stream, fields):
    reader = csv.reader(stream, strict=True)
    header = next(reader, None)
    if header != list(fields):
        raise ValueError("表头应为 " + ",".join(fields))
    result = {}
    for lineno, row in enumerate(reader, 2):
        if len(row) != len(fields) or any(not x or x.strip() != x for x in row):
            raise ValueError(f"第 {lineno} 行的列数、空值或空格有误")
        task, sample, h = row[:3]
        if not h.isascii() or not h.isdigit() or not 1 <= len(h) <= 5 or h[0] == "0":
            raise ValueError(f"第 {lineno} 行的预测期限应为正整数交易日")
        key = task, sample, int(h)
        if key in result:
            raise ValueError(f"第 {lineno} 行的样本键重复 {key}")
        values = tuple(float(v) for v in row[3:])
        if any(not math.isfinite(v) or v <= 0 for v in values):
            raise ValueError(f"第 {lineno} 行需填写有限正价格")
        result[key] = values
    if not result:
        raise ValueError("没有数据行")
    return result


def score(predictions, reference):
    """Accept two open CSV streams. A reference defines the entire required key set."""
    pred = table(predictions, PRED)
    truth = table(reference, REF)
    if pred.keys() != truth.keys():
        missing = truth.keys() - pred.keys()
        extra = pred.keys() - truth.keys()
        raise ValueError(f"样本键不匹配，缺少 {len(missing)} 条，多出 {len(extra)} 条")
    groups = defaultdict(list)
    for key in sorted(truth):
        task, _, h = key
        y, close = truth[key]
        p, = pred[key]
        groups[task, h].append((abs(p - y), abs(math.log(p) - math.log(y)) * 1e4,
                                abs(close - y) - abs(p - y)))
    out = []
    for (task, h), rows in sorted(groups.items()):
        mae, log_bp, gain = (fmean(column) for column in zip(*rows))
        out.append(dict(task_id=task, horizon_td=h, n=len(rows), mae_cny_t=mae,
                        mae_log_bp=log_bp, gain_vs_close_cny_t=gain))
    return out


def main():
    parser = argparse.ArgumentParser(description="逐任务、逐期限校验预测并与今日收盘参照比较")
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--reference", required=True, type=Path, help="评测方保管的标准表")
    args = parser.parse_args()
    try:
        with args.predictions.open(encoding="utf-8-sig", newline="") as p, \
             args.reference.open(encoding="utf-8-sig", newline="") as r:
            print(json.dumps(score(p, r), ensure_ascii=False, allow_nan=False, indent=2))
    except (csv.Error, OSError, ValueError, OverflowError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
