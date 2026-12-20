import unittest
from ch15_adv_lifecycle.rules import (STACK, check_order, classify_states,
                                     rollback_plan, shutdown_plan)

class TestLifecycleRules(unittest.TestCase):
    def test_stack_order_ok(self):
        self.assertEqual(check_order(STACK), [])
    def test_reversed_order_violations(self):
        v = check_order(list(reversed(STACK)))
        self.assertGreaterEqual(len(v), 3)
    def test_missing_node(self):
        self.assertIn("MISSING:controller", check_order(STACK[:3]))
    def test_rollback_reverse(self):
        plan = rollback_plan(["sensor", "perception"], ["sensor"])
        self.assertEqual(plan[0], ("deactivate", "sensor"))
        self.assertIn(("cleanup", "perception"), plan)
    def test_shutdown_reverse_and_classify(self):
        self.assertEqual(shutdown_plan(STACK)[0], ("deactivate", "controller"))
        self.assertEqual(classify_states({"a": "active"}), "ALL_ACTIVE")
        self.assertEqual(classify_states({"a": "active", "b": "inactive"}),
                         "PARTIAL")

if __name__ == "__main__":
    unittest.main()
