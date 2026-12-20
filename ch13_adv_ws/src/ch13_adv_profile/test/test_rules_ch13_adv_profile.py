import unittest

from ch13_adv_profile.rules import (check_design, default_table,
                                    designed_table, parse_payload,
                                    recommended_profile, summarize)


class TestProfileRules(unittest.TestCase):
    def test_designed_table_passes(self):
        self.assertEqual(check_design(designed_table()), [])

    def test_default_table_violations(self):
        v = check_design(default_table())
        self.assertGreaterEqual(len(v), 4)
        self.assertIn("RELIABILITY:camera", v)
        self.assertIn("DURABILITY:state", v)
        self.assertIn("DEADLINE:command", v)

    def test_recommended(self):
        self.assertEqual(recommended_profile("camera")["reliability"],
                         "best_effort")
        self.assertEqual(recommended_profile("state")["durability"],
                         "transient_local")
        self.assertGreater(recommended_profile("command")["deadline_ms"], 0)

    def test_parse_and_summarize(self):
        self.assertEqual(parse_payload("seq=7 t=1.5 pad=xx"), (7, 1.5))
        s = summarize([10.0, 600.0, 20.0], 3)
        self.assertEqual(s["stale"], 1)
        self.assertAlmostEqual(s["mean_age_ms"], 210.0)


if __name__ == "__main__":
    unittest.main()
