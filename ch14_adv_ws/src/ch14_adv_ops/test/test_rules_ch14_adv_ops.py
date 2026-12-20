import unittest

from ch14_adv_ops.rules import backoff_delays, chain_ok, health_verdict


class TestOpsRules(unittest.TestCase):
    def test_backoff_schedule(self):
        self.assertEqual(backoff_delays(4), [0.5, 1.0, 2.0])
        self.assertEqual(backoff_delays(8),
                         [0.5, 1.0, 2.0, 4.0, 4.0, 4.0, 4.0])
        self.assertEqual(backoff_delays(1), [])

    def test_health_pass(self):
        ok, reasons = health_verdict(10.0, 0.1, True)
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

    def test_health_rate_failure(self):
        ok, reasons = health_verdict(1.0, 0.1, True)
        self.assertFalse(ok)
        self.assertEqual(reasons, ["rate"])

    def test_health_chain_and_age_failure(self):
        ok, reasons = health_verdict(10.0, 2.0, False)
        self.assertFalse(ok)
        self.assertEqual(sorted(reasons), ["age", "chain"])

    def test_chain_ok(self):
        edges = {("map", "odom"), ("odom", "base_link")}
        self.assertTrue(chain_ok(edges))
        self.assertFalse(chain_ok({("odom", "base_link")}))


if __name__ == "__main__":
    unittest.main()
