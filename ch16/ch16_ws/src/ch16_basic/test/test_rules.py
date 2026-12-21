"""Shared contract cases (P03 section 4). Same table as the gtest suite."""
import math
import unittest

from ch16_basic.rules import (
    compute_stop_distance,
    marker_display_ok,
    marker_display_reasons,
)


class TestStopDistance(unittest.TestCase):
    def test_v2_decel2(self):
        self.assertAlmostEqual(compute_stop_distance(2.0, 2.0), 1.0, places=9)

    def test_v3_decel1p5(self):
        self.assertAlmostEqual(compute_stop_distance(3.0, 1.5), 3.0, places=9)

    def test_zero_speed(self):
        self.assertEqual(compute_stop_distance(0.0, 2.0), 0.0)

    def test_negative_speed_is_error(self):
        with self.assertRaises(ValueError):
            compute_stop_distance(-1.0, 2.0)

    def test_zero_decel_is_error(self):
        with self.assertRaises(ValueError):
            compute_stop_distance(2.0, 0.0)

    def test_negative_decel_is_error(self):
        with self.assertRaises(ValueError):
            compute_stop_distance(2.0, -1.0)

    def test_nan_and_inf_are_errors(self):
        with self.assertRaises(ValueError):
            compute_stop_distance(math.nan, 2.0)
        with self.assertRaises(ValueError):
            compute_stop_distance(2.0, math.inf)

    def test_wrong_formula_caught_at_v2(self):
        # E-05/F-05: v/(2a) agrees at v=1 but must differ at v=2.
        wrong = lambda v, a: v / (2.0 * a)
        self.assertAlmostEqual(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0))
        self.assertNotAlmostEqual(wrong(2.0, 2.0), compute_stop_distance(2.0, 2.0))


class TestMarkerDisplay(unittest.TestCase):
    def test_visible(self):
        self.assertTrue(marker_display_ok(0.5, 1.0, "map"))

    def test_scale_zero(self):
        self.assertEqual(marker_display_reasons(0.0, 1.0, "map"), ["scale_zero"])

    def test_alpha_zero(self):
        self.assertEqual(marker_display_reasons(0.5, 0.0, "map"), ["alpha_zero"])

    def test_frame_mismatch(self):
        self.assertEqual(
            marker_display_reasons(0.5, 1.0, "unknown_frame"), ["frame_mismatch"]
        )


if __name__ == "__main__":
    unittest.main()
