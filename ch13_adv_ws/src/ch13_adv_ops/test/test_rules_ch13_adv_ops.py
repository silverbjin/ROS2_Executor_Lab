import unittest

from ch13_adv_ops.rules import EVENT_ACTIONS, fixed_table, review, risky_table


class TestOpsRules(unittest.TestCase):
    def test_risky_table(self):
        v = review(risky_table())
        self.assertGreaterEqual(len(v), 5)
        self.assertIn("RELIABILITY_MISMATCH:/Camera/Image", v)
        self.assertIn("DEADLINE_MISSING:/cmd_vel", v)
        self.assertIn("DURABILITY_MISMATCH:/map", v)

    def test_fixed_table_passes(self):
        self.assertEqual(review(fixed_table()), [])

    def test_event_actions(self):
        for kind in ("incompatible_qos", "deadline_missed",
                     "liveliness_changed", "message_lost"):
            self.assertIn(kind, EVENT_ACTIONS)


if __name__ == "__main__":
    unittest.main()
