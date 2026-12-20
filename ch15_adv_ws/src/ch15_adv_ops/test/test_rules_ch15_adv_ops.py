import unittest
from ch15_adv_ops.rules import (build_metrics, diagnose, perf_verdict,
                                 smoke_verdict)

class TestOpsRules(unittest.TestCase):
    def test_perf_verdict(self):
        self.assertEqual(perf_verdict(2.0, 0.1, 100, 100)[0], "PASS")
        self.assertEqual(perf_verdict(1.0, 1.2, 100, 100)[0], "HOLD")
        self.assertEqual(perf_verdict(2.0, 0.1, 50, 100)[0], "FAIL")
    def test_build_metrics(self):
        m = build_metrics(2.0, 10.0)
        self.assertAlmostEqual(m["speedup"], 5.0)
        self.assertTrue(m["select_faster"])
    def test_diagnose(self):
        self.assertEqual(diagnose("PARAM_SET accepted=false"), "PARAM_REJECTED")
        self.assertEqual(diagnose("TRANSITION_FAILURE rolled_back=sensor"),
                         "TRANSITION_FAILURE")
        self.assertEqual(diagnose("WATCHDOG_ALARM stale"), "PROCESS_EXIT")
        self.assertEqual(diagnose("RESULT ok=true ALL_ACTIVE"), "HEALTHY")
    def test_smoke_verdict(self):
        self.assertEqual(smoke_verdict(["core"], {"core", "x"})[0], "PASS")
        v, missing = smoke_verdict(["core", "planner"], {"core"})
        self.assertEqual((v, missing), ("FAIL", ["planner"]))

if __name__ == "__main__":
    unittest.main()
