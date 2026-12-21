import math
import unittest

from ch16_adv_observe.rules import (compute_stop_distance, jitter_stats,
                                    log_policy_ok, regression_verdict,
                                    timing_anomaly, validate_repro_spec)


class TestReproSpec(unittest.TestCase):
    def test_complete_spec(self):
        spec = {"symptom": "간헐 정지", "condition": "주행 중", "input": "signal",
                "expected": "계속 주행", "actual": "정지", "removed_variables": ["조명"]}
        self.assertEqual(validate_repro_spec(spec), [])

    def test_missing_fields_detected(self):
        self.assertEqual(validate_repro_spec({"symptom": "멈춤"}),
                         ["condition", "input", "expected", "actual", "removed_variables"])


class TestVerdicts(unittest.TestCase):
    def test_regression(self):
        self.assertTrue(regression_verdict(24, 10))
        self.assertFalse(regression_verdict(0, 10))

    def test_log_policy(self):
        self.assertTrue(log_policy_ok(12, 4.0, 5.0, True))
        self.assertFalse(log_policy_ok(80, 4.0, 5.0, True))
        self.assertFalse(log_policy_ok(12, 4.0, 5.0, False))


class TestTiming(unittest.TestCase):
    def test_jitter_stats(self):
        s = jitter_stats([0.1, 0.1, 0.6])
        self.assertEqual(s["count"], 3)
        self.assertAlmostEqual(s["max"], 0.6)

    def test_timing_anomaly(self):
        self.assertFalse(timing_anomaly([0.1] * 10, 0.1))
        self.assertTrue(timing_anomaly([0.1] * 9 + [0.6], 0.1))


class TestStopDistance(unittest.TestCase):
    def test_values(self):
        self.assertEqual(compute_stop_distance(0.0, 2.0), 0.0)
        self.assertEqual(compute_stop_distance(2.0, 2.0), 1.0)
        self.assertEqual(compute_stop_distance(3.0, 1.5), 3.0)

    def test_wrong_formula_caught(self):
        wrong = lambda v, a: v / (2.0 * a)
        self.assertAlmostEqual(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0))
        self.assertNotAlmostEqual(wrong(2.0, 2.0), compute_stop_distance(2.0, 2.0))

    def test_monotonic_property(self):
        values = [compute_stop_distance(v, 2.0) for v in (0.5, 1.0, 1.5, 2.0)]
        self.assertEqual(values, sorted(values))

    def test_boundary_errors(self):
        for v, a in [(-1.0, 2.0), (1.0, 0.0), (1.0, -1.0),
                     (math.nan, 2.0), (1.0, math.inf)]:
            with self.assertRaises(ValueError):
                compute_stop_distance(v, a)


if __name__ == "__main__":
    unittest.main()
