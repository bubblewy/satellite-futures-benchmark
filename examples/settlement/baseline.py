"""Read only features. Emit a single prediction CSV to standard output."""
import csv
from pathlib import Path
import sys


def predict(row):
    return float(row["close_cny_t"])


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["task_id", "sample_id", "horizon_td", "y_pred_cny_t"])
    with Path(__file__).with_name("features.csv").open(encoding="utf-8-sig", newline="") as f:
        for example in csv.DictReader(f):
            writer.writerow([example["task_id"], example["sample_id"], example["horizon_td"], predict(example)])
