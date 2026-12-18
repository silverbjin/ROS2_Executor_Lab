import unittest
from ch15_basic.rules import absolute_topic, publish_allowed, valid_transition

class TestRules(unittest.TestCase):
    def test_absolute_topic_no_namespace(self):
        self.assertEqual(absolute_topic("", "chatter"), "/chatter")
    def test_absolute_topic_namespace(self):
        self.assertEqual(absolute_topic("robot1", "chatter"), "/robot1/chatter")
    def test_absolute_topic_strips_slashes(self):
        self.assertEqual(absolute_topic("/robot2/", "/chatter"), "/robot2/chatter")
    def test_publish_only_active(self):
        self.assertTrue(publish_allowed("active"))
        self.assertFalse(publish_allowed("inactive"))
        self.assertFalse(publish_allowed("unconfigured"))
    def test_valid_transitions(self):
        self.assertEqual(valid_transition("unconfigured", "configure"), "inactive")
        self.assertEqual(valid_transition("inactive", "activate"), "active")
        self.assertEqual(valid_transition("active", "deactivate"), "inactive")
        self.assertEqual(valid_transition("inactive", "cleanup"), "unconfigured")
    def test_invalid_transition(self):
        self.assertIsNone(valid_transition("unconfigured", "activate"))

if __name__ == "__main__":
    unittest.main()
