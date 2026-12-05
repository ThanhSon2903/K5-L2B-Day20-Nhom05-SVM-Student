import json
import unittest
from pathlib import Path

from svmlab import make_clips, taxonomy

ROOT = Path(__file__).resolve().parent.parent


class TestTaxonomy(unittest.TestCase):
    def test_labels_json_in_sync(self):
        on_disk = json.loads((ROOT / "cvat" / "labels.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk, json.loads(taxonomy.to_json()), "chạy lại: make labels")

    def test_no_vehicles_or_people(self):
        self.assertFalse(set(taxonomy.LABELS) & taxonomy.FORBIDDEN_LABELS)

    def test_light_color_is_mutable(self):
        self.assertIn("color", taxonomy.mutable_attributes("traffic_light"))

    def test_kappa_attributes_exist(self):
        for label, attr in taxonomy.KAPPA_ATTRIBUTES:
            self.assertIn(label, taxonomy.LABELS)


class TestMakeClips(unittest.TestCase):
    def test_parse_time(self):
        self.assertEqual(make_clips.parse_time("80"), 80)
        self.assertEqual(make_clips.parse_time("01:20"), 80)
        self.assertEqual(make_clips.parse_time("00:01:20.5"), 80.5)
        with self.assertRaises(ValueError):
            make_clips.parse_time("1:2:3:4")

    def test_cut_cmd_matches_lab(self):
        cmd = make_clips.cut_cmd("blurred.mp4", 80, "clip_01.mp4")
        self.assertEqual(cmd[cmd.index("-ss") + 1], "00:01:20.000")
        self.assertIn("fps=5,scale=1280:-2", cmd)
        self.assertIn("-an", cmd)

    def test_summarise_probe(self):
        info = {"format": {"duration": "12.5"},
                "streams": [{"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "30000/1001",
                             "codec_name": "h264"}, {"codec_type": "audio"}]}
        s = make_clips.summarise_probe(info)
        self.assertEqual((s["width"], s["has_audio"]), (1920, True))
        self.assertAlmostEqual(s["fps"], 29.97, places=2)


if __name__ == "__main__":
    unittest.main()
