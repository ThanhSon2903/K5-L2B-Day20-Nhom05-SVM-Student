import tempfile
import unittest
from pathlib import Path

from svmlab import check_tracks, prelabel_acceptance, synthetic
from svmlab.cvat_video import CvatFormatError, load, parse_bytes, to_xml


class TestCvatRoundTrip(unittest.TestCase):
    def test_round_trip_keeps_tracks_and_attributes(self):
        v = synthetic.annotator_binh()
        back = parse_bytes(to_xml(v).encode("utf-8") if isinstance(to_xml(v), str) else to_xml(v))
        self.assertEqual(len(back.tracks), len(v.tracks))
        self.assertEqual(back.track(3).shapes[12].attributes["color"], "green")
        self.assertEqual(back.track_frames(), v.track_frames())

    def test_bad_xml_raises(self):
        with self.assertRaises(CvatFormatError):
            parse_bytes(b"<annotations><meta>")


class TestChecks(unittest.TestCase):
    def test_binh_has_id_and_flicker_candidates(self):
        codes = sorted(f.code for f in check_tracks.run_checks(synthetic.annotator_binh()))
        self.assertEqual(codes, ["QCV-21", "QCV-22"])

    def test_gap_without_occluded_is_flagged(self):
        v = synthetic.gold()
        t = v.track(6)
        for f in range(20, 25):
            del t.shapes[f]
        codes = [f.code for f in check_tracks.run_checks(v)]
        self.assertIn("QCV-24", codes)

    def test_gap_with_occluded_is_ok(self):
        v = synthetic.gold()
        t = v.track(6)
        for f in range(20, 25):
            del t.shapes[f]
        t.shapes[19].occluded = True
        self.assertNotIn("QCV-24", [f.code for f in check_tracks.run_checks(v)])

    def test_prelabel_counts(self):
        r = prelabel_acceptance.analyse(synthetic.model_prelabel(), synthetic.gold())
        self.assertEqual(r["counts"], {"accept": 3, "edit": 1, "delete": 1, "missed": 2})

    def test_write_and_load_zip_free_xml(self):
        with tempfile.TemporaryDirectory() as d:
            paths = synthetic.write_all(d)
            self.assertEqual(load(paths["gold"]).n_frames, 50)
            self.assertTrue(Path(paths["qc"]).read_text(encoding="utf-8").startswith("label_id"))


if __name__ == "__main__":
    unittest.main()
