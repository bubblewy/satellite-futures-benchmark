"""Synthetic-only checks. Run from this directory with python3 -B test_score.py."""
import io
import math
from pathlib import Path
import subprocess
import sys
import unittest
from score import score


HERE = Path(__file__).resolve().parent


class Handoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = subprocess.check_output(
            [sys.executable, "-B", str(HERE / "baseline.py")], text=True
        ).splitlines()
        cls.ref = (HERE / "reference.csv").read_text(encoding="utf-8")

    def run_score(self, rows):
        return score(io.StringIO("\n".join(rows)), io.StringIO(self.ref))

    def test_baseline(self):
        a, b = self.run_score(self.rows)
        self.assertEqual((a["n"], a["mae_cny_t"], b["n"], b["mae_cny_t"]), (2, 1.5, 2, 6.0))
        self.assertEqual(a["gain_vs_close_cny_t"], 0)
        self.assertAlmostEqual(a["mae_log_bp"], 5000 * (math.log(102/100) + math.log(110/109)))

    def test_gain(self):
        p = self.rows.copy()
        p[1] = "toy-v1,sim01,1,102"
        self.assertEqual(self.run_score(p)[0]["gain_vs_close_cny_t"], 1.0)

    def test_reordering(self):
        self.assertEqual(self.run_score(self.rows), self.run_score(self.rows[:1] + self.rows[:0:-1]))

    def test_rejections(self):
        for name, rows in {
            "missing": self.rows[:-1],
            "duplicate": self.rows + self.rows[1:2],
            "wrong_task": [s.replace("toy-v1", "other") for s in self.rows],
            "unknown_sample": [s.replace("sim01", "sim00") for s in self.rows],
            "wrong_horizon": [s.replace(",5,", ",2,") for s in self.rows],
            "wrong_price_unit": [s.replace("y_pred_cny_t", "log_return") for s in self.rows],
            "label_attached": [s + ",y_true_cny_t" for s in self.rows],
            "empty": self.rows[:1],
            "extra_column": self.rows[:-1] + [self.rows[-1] + ",0"],
            "non_integer_horizon": [s.replace(",5,", ",1.5,") for s in self.rows],
        }.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.run_score(rows)
        for bad in ["nan", "inf", "-inf", "0", "-1", "?", ""]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_score(self.rows[:-1] + ["toy-v1,sim02,5," + bad])


if __name__ == "__main__":
    unittest.main(verbosity=2)
