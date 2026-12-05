import csv
import tempfile
import unittest
from pathlib import Path

from svmlab import gold_compare as gc


class TestDecision(unittest.TestCase):
    def test_lab_examples(self):
        self.assertEqual(gc.decide(62, 0, 4, 0).verdict, "Rework")
        self.assertEqual(gc.decide(60, 0, 2, 1).verdict, "Hold")

    def test_boundaries(self):
        self.assertEqual(gc.decide(60, 0, 3, 0).verdict, "Release")  # đúng 5% không vượt
        self.assertEqual(gc.decide(59, 0, 0, 0).verdict, "Kiểm thêm")
        self.assertEqual(gc.decide(10, 1, 0, 0).verdict, "Rework")

    def test_label_has_word(self):
        self.assertEqual(gc.decide(60, 0, 0, 0).label, "✓ Release")

    def test_f1_points(self):
        self.assertEqual(gc.f1_points(0.4), 0)
        self.assertEqual(gc.f1_points(0.9), 15)
        self.assertIsNone(gc.f1_points(None))


class TestReadQc(unittest.TestCase):
    def write(self, rows):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        p = Path(temp.name) / "qc.csv"
        with open(p, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=gc.QC_COLUMNS)
            w.writeheader()
            for r in rows:
                defaults = {"clip": "clip_01", "frame": "0", "track_id": r["label_id"][1:], "label": "traffic_light"}
                w.writerow({c: r.get(c, defaults.get(c, "")) for c in gc.QC_COLUMNS})
        return str(p)

    def test_worst_severity_per_label(self):
        p = self.write([
            {"label_id": "L1", "qc_code": "QCV-23", "severity": "nhẹ", "rule_id": "R-GEOM-01"},
            {"label_id": "L1", "qc_code": "QCV-22", "severity": "chính", "rule_id": "R-LIGHT-01"},
            {"label_id": "L2"},
            {"label_id": "L3", "ambiguous_pending": "yes"},
        ])
        q = gc.read_qc(p)
        self.assertEqual((q.n_checked, q.severe, q.major, q.minor, q.ambiguous_pending), (3, 0, 1, 0, 1))

    def test_unknown_severity_reported(self):
        q = gc.read_qc(self.write([{"label_id": "L1", "qc_code": "QCV-22", "severity": "to"}]))
        self.assertEqual(len(q.unknown_severity), 1)

    def test_missing_column(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        p = Path(temp.name) / "x.csv"
        p.write_text("a,b\n1,2\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            gc.read_qc(str(p))


if __name__ == "__main__":
    unittest.main()
