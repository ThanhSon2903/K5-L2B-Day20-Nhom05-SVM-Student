import unittest

from svmlab import geometry, hungarian


class TestGeometry(unittest.TestCase):
    def test_box_iou(self):
        self.assertAlmostEqual(geometry.box_iou([(0, 0), (10, 10)], [(5, 0), (15, 10)]), 50 / 150)
        self.assertEqual(geometry.box_iou([(0, 0), (1, 1)], [(2, 2), (3, 3)]), 0.0)

    def test_polygon_iou_matches_box(self):
        sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
        sh = [(5, 0), (15, 0), (15, 10), (5, 10)]
        self.assertAlmostEqual(geometry.polygon_iou(sq, sh), 50 / 150, places=2)

    def test_polyline_deviation_parallel_shift(self):
        a = [(0, 0), (0, 100)]
        b = [(3, 0), (3, 100)]
        self.assertAlmostEqual(geometry.polyline_deviation(a, b), 3.0, places=1)

    def test_hungarian_picks_min_cost(self):
        pairs = sorted(hungarian.solve([[4, 1, 3], [2, 0, 5], [3, 2, 2]]))
        cost = sum([[4, 1, 3], [2, 0, 5], [3, 2, 2]][i][j] for i, j in pairs)
        self.assertEqual(cost, 5)

    def test_hungarian_rectangular(self):
        self.assertEqual(len(hungarian.solve([[1, 2, 3]])), 1)


if __name__ == "__main__":
    unittest.main()
