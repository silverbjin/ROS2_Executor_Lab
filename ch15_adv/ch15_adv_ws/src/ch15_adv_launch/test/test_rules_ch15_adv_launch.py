import unittest
from ch15_adv_launch.rules import (check_node_set, recovery_policy,
                                   resolve_param, validate_gain)

class TestLaunchRules(unittest.TestCase):
    def test_node_sets(self):
        self.assertTrue(check_node_set("minimal", {"/core"})["ok"])
        r = check_node_set("full", {"/core", "/planner"})
        self.assertEqual(r["missing"], ["/sensors/sensor"])
    def test_param_precedence(self):
        v = {"default": 1.0, "yaml_wildcard": 1.5, "yaml_node": 2.0,
             "launch": 2.5, "cli": 4.0}
        self.assertEqual(resolve_param(v), ("cli", 4.0))
        del v["cli"]; del v["launch"]
        self.assertEqual(resolve_param(v), ("yaml_node", 2.0))
    def test_validate_gain(self):
        self.assertTrue(validate_gain(3.5)[0])
        self.assertFalse(validate_gain(99.0)[0])
        self.assertFalse(validate_gain(-1.0)[0])
    def test_recovery_policy(self):
        self.assertEqual(recovery_policy(1, 10), "RESPAWN")
        self.assertEqual(recovery_policy(3, 10), "STOP_AND_ALARM")
        self.assertEqual(recovery_policy(3, 300), "RESPAWN")

if __name__ == "__main__":
    unittest.main()
