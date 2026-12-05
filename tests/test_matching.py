import unittest

from svmlab.cvat_video import Shape, Track
from svmlab.matching import Match, flicker_count, id_switches, track_flicker


def m(frame, a, b):
    s = Shape("rectangle", [(0, 0), (1, 1)])
    return Match(frame, "traffic_sign", a, b, s, s, 1.0)


class TestMatching(unittest.TestCase):
    def test_flicker_lab_example(self):
        self.assertEqual(flicker_count(list("RRRGRGGG"), real_change_indices=[3]), 2)

    def test_flicker_estimated_without_real_changes(self):
        self.assertEqual(flicker_count(list("RRRRRGGGGG")), 0)
        self.assertEqual(flicker_count(list("RRRRGRRRRR")), 2)

    def test_id_switch_split_track_counts_once(self):
        self.assertEqual(id_switches([m(0, 1, 1), m(1, 1, 1), m(2, 1, 7), m(3, 1, 7)]), 1)

    def test_id_switch_swap_counts_two(self):
        ms = [m(0, 1, 1), m(0, 2, 2), m(1, 1, 2), m(1, 2, 1)]
        self.assertEqual(id_switches(ms), 2)

    def test_track_flicker(self):
        colors = "RRRRRGRRRR"
        t = Track(3, "traffic_light", {f: Shape("rectangle", [(0, 0), (1, 1)], {"color": c}) for f, c in enumerate(colors)})
        self.assertEqual(track_flicker(t, "color", 3), 2)


if __name__ == "__main__":
    unittest.main()
