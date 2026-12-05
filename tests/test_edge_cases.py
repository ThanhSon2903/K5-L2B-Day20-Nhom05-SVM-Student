"""Các ca biên: dữ liệu xấu, ngưỡng ghép, hệ số không xác định, ghi/đọc track có chỗ vắng."""
import csv
import tempfile
import unittest
from pathlib import Path

from svmlab import agreement, geometry, gold_compare, iaa_video, make_clips, prelabel_acceptance
from svmlab.cvat_video import CvatFormatError, Shape, Track, Video, parse_bytes, to_xml
from svmlab.matching import Match, flicker_count, match_shapes


def box(x, y=0.0, w=10.0, h=10.0):
    return Shape("rectangle", [(x, y), (x + w, y + h)])


class TestMatchingThreshold(unittest.TestCase):
    def test_assignment_maximises_valid_matches(self):
        # A0=B0 trùng hẳn; A0–B1 và A1–B0 lệch 3 px (IoU 0,54); A1–B1 lệch 6 px (IoU 0,25).
        # Ghép theo tổng chi phí rồi mới lọc ngưỡng sẽ chọn A0–B0 + A1–B1 và chỉ còn 1 cặp hợp lệ.
        a, b = [box(0), box(-3)], [box(0), box(3)]
        self.assertGreater(geometry.box_iou(a[0].points, b[1].points), 0.5)
        self.assertLess(geometry.box_iou(a[1].points, b[1].points), 0.5)
        self.assertEqual(len(match_shapes("rectangle", a, b)), 2)


class TestGeometryEdges(unittest.TestCase):
    def test_polygon_iou_is_exact_near_threshold(self):
        sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
        moved = [(x + 3.4, y) for x, y in sq]
        self.assertAlmostEqual(geometry.polygon_iou(sq, moved), 6.6 / 13.4, places=6)
        self.assertLess(geometry.polygon_iou(sq, moved), 0.5)

    def test_u_shaped_line_is_not_a_perfect_match_for_its_centre(self):
        u = [(-10.0, 0.0), (-10.0, 100.0), (10.0, 100.0), (10.0, 0.0)]
        centre = [(0.0, 0.0), (0.0, 100.0)]
        self.assertGreater(geometry.polyline_deviation(u, centre), 5.0)


class TestUndefinedAgreement(unittest.TestCase):
    def test_single_category_kappa_is_undefined(self):
        self.assertIsNone(agreement.cohen_kappa(["red"] * 4, ["red"] * 4))
        self.assertIn("không xác định", agreement.kappa_reading(None))

    def test_single_category_alpha_is_undefined(self):
        self.assertIsNone(agreement.krippendorff_alpha_nominal([["red", "red"], ["red", "red", None]]))


class TestFlicker(unittest.TestCase):
    def test_duplicate_real_change_index_counts_once(self):
        seq = list("RRRGRGGG")
        self.assertEqual(flicker_count(seq, [3, 3]), 2)


class TestAlphaUnits(unittest.TestCase):
    def test_cluster_with_two_tracks_of_one_annotator_is_skipped(self):
        def v(name, ids):
            return Video(name, 100, 100, 1, [Track(i, "traffic_light", {0: Shape("rectangle", [(0, 0), (5, 5)],
                                                                                {"color": c})}) for i, c in ids])
        videos = [v("a", [(1, "red"), (2, "green")]), v("b", [(5, "red")]), v("c", [(7, "red")])]
        s = box(0)
        pm = {(0, 1): [Match(0, "traffic_light", 1, 5, s, s, 1.0)],
              (1, 2): [Match(0, "traffic_light", 5, 7, s, s, 1.0)],
              (0, 2): [Match(0, "traffic_light", 2, 7, s, s, 1.0)]}
        skipped: list = []
        units = iaa_video.alpha_units(videos, pm, "traffic_light", "color", None, skipped)
        self.assertEqual(units, [])
        self.assertEqual(len(skipped), 1)


class TestCvatEdges(unittest.TestCase):
    def test_write_closes_every_visible_segment(self):
        shapes = {f: box(f) for f in list(range(0, 5)) + list(range(10, 15))}
        video = Video("gap", 100, 100, 20, [Track(1, "traffic_sign", shapes)])
        xml = to_xml(video)
        self.assertIn('frame="5" outside="1"', xml)
        self.assertIn('frame="15" outside="1"', xml)
        self.assertEqual(parse_bytes(xml.encode(), "gap.xml").tracks[0].frames, sorted(shapes))

    def test_bad_number_raises_format_error(self):
        xml = (b'<annotations><version>1.1</version><track id="0" label="traffic_sign">'
               b'<box frame="0" outside="0" xtl="abc" ytl="0" xbr="5" ybr="5"/></track></annotations>')
        with self.assertRaises(CvatFormatError):
            parse_bytes(xml, "bad.xml")


class TestPrelabelOcclusion(unittest.TestCase):
    def test_occlusion_change_is_an_edit(self):
        pre = Track(1, "traffic_sign", {f: box(0) for f in range(3)})
        cor = pre.copy()
        cor.shapes[1].occluded = True
        status, reasons = prelabel_acceptance.classify(pre, cor)
        self.assertEqual(status, "edit")
        self.assertIn("occluded", reasons)


class TestQcSheet(unittest.TestCase):
    def _write(self, rows):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "qc.csv"
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=gold_compare.QC_COLUMNS)
            w.writeheader()
            w.writerows(rows)
        return str(path)

    @staticmethod
    def _row(i, **kw):
        row = {c: "" for c in gold_compare.QC_COLUMNS}
        row.update(label_id=f"L{i:03d}", clip="clip_02", frame="0", track_id=str(i), label="lane")
        row.update(kw)
        return row

    def test_error_without_severity_blocks_release(self):
        rows = [self._row(i) for i in range(1, 61)] + [self._row(61, qc_code="QCV-22", severity="")]
        qc = gold_compare.read_qc(self._write(rows))
        dec = gold_compare.decide(qc.n_checked, qc.severe, qc.major, qc.ambiguous_pending, len(qc.unknown_severity))
        self.assertNotEqual(dec.verdict, "Release")
        self.assertEqual(dec.verdict, "Kiểm thêm")

    def test_blank_rows_do_not_count_as_labels(self):
        blank = {c: "" for c in gold_compare.QC_COLUMNS}
        rows = [self._row(i) for i in range(1, 60)] + [blank] * 5
        qc = gold_compare.read_qc(self._write(rows))
        self.assertEqual(qc.n_checked, 59)
        self.assertEqual(qc.unknown_severity, [])


class TestCliArguments(unittest.TestCase):
    def test_gold_and_annotator_files_must_come_together(self):
        with self.assertRaises(SystemExit):
            gold_compare.main(["--gold", "gold.xml"])
        with self.assertRaises(SystemExit):
            gold_compare.main(["a.xml", "--qc", "qc.csv"])

    def test_sample_must_be_positive(self):
        for n in ("0", "-3"):
            with self.assertRaises(SystemExit):
                iaa_video.main(["a.xml", "b.xml", "--sample", n])

    def test_nan_time_rejected(self):
        with self.assertRaises(ValueError):
            make_clips.parse_time("nan")

    def test_empty_starts_is_an_error(self):
        self.assertEqual(make_clips.main(["cut", "src.mp4", "--starts", ",", "--dry-run"]), 2)


if __name__ == "__main__":
    unittest.main()
