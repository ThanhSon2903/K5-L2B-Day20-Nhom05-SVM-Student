import unittest

from svmlab import agreement


class TestAgreement(unittest.TestCase):
    def test_f1_lab_example(self):
        self.assertAlmostEqual(agreement.f1_from_totals(20, 16, 12), 2 / 3, places=6)

    def test_f1_empty_both_sides(self):
        self.assertEqual(agreement.f1_from_counts(0, 0, 0), (1.0, 1.0, 1.0))

    def test_kappa_perfect_and_chance(self):
        self.assertEqual(agreement.cohen_kappa(list("RRGG"), list("RRGG")), 1.0)
        self.assertAlmostEqual(agreement.cohen_kappa(list("RRGG"), list("RGRG")), 0.0)
        self.assertIsNone(agreement.cohen_kappa([], []))

    def test_alpha_perfect_and_reading(self):
        units = [["R", "R", "R"], ["G", "G", "G"], ["R", "R", None]]
        self.assertAlmostEqual(agreement.krippendorff_alpha_nominal(units), 1.0)
        self.assertIn("tin dùng", agreement.alpha_reading(0.81))
        self.assertIn("không dùng", agreement.alpha_reading(0.5))

    def test_alpha_known_value(self):
        # Hai người, 4 đơn vị, bất đồng 1 đơn vị: tính tay D_o = 2/8, D_e = 2*4*4/(8*7) → α = 1 − 0,25/0,5714
        units = [["a", "a"], ["a", "b"], ["b", "b"], ["b", "b"]]
        n_a, n_b = 3, 5
        d_e = 2 * n_a * n_b / (8 * 7)
        self.assertAlmostEqual(agreement.krippendorff_alpha_nominal(units), 1 - (2 / 8) / d_e, places=6)

    def test_bootstrap_ci_is_deterministic(self):
        units = [["R", "R"], ["R", "G"], ["G", "G"], ["R", "R"], ["G", "G"], ["G", "R"]]
        self.assertEqual(agreement.bootstrap_alpha_ci(units, seed=20), agreement.bootstrap_alpha_ci(units, seed=20))


if __name__ == "__main__":
    unittest.main()
