import unittest

from ch13_watchdog.rules import check_design, deadline_missed, recommend


class WatchdogRulesTest(unittest.TestCase):
    def test_sensor_topics_are_best_effort(self):
        self.assertEqual(recommend('/scan')[:3], ('best_effort', 'volatile', 5))
        self.assertEqual(recommend('/image')[:3], ('best_effort', 'volatile', 5))

    def test_map_is_transient_local(self):
        self.assertEqual(recommend('/map')[:3],
                         ('reliable', 'transient_local', 1))
        self.assertEqual(recommend('/cmd_vel')[0], 'reliable')

    def test_deadline_boundary(self):
        # 정확히 deadline만큼 지난 것은 아직 초과가 아니다.
        self.assertFalse(deadline_missed(10.0, 10.5, deadline_s=0.5))
        self.assertTrue(deadline_missed(10.0, 10.6, deadline_s=0.5))
        self.assertFalse(deadline_missed(10.0, 10.2, deadline_s=0.5))

    def test_check_design(self):
        good = {'/scan': ('best_effort', 'volatile'),
                '/map': ('reliable', 'transient_local')}
        self.assertEqual(check_design(good), [])
        bad = {'/scan': ('reliable', 'volatile'), '/unknown': ('reliable', 'volatile')}
        problems = check_design(bad)
        self.assertEqual(len(problems), 2)
        with self.assertRaises(ValueError):
            recommend('/unknown')
