import unittest

from ch14_adv_fleet.rules import (frame_name, judge_yaw_diff,
                                  stamp_yaw_error_rad)


class TestFleetRules(unittest.TestCase):
    def test_frame_name_prefix(self):
        self.assertEqual(frame_name("robot1", "base_link"), "robot1/base_link")
        self.assertEqual(frame_name("/robot2/", "lidar_link"),
                         "robot2/lidar_link")
        self.assertEqual(frame_name("", "base_link"), "base_link")

    def test_stamp_yaw_error_contract(self):
        # 0.5 rad/s x 0.4 s = 0.20 rad
        self.assertAlmostEqual(stamp_yaw_error_rad(), 0.20, places=6)

    def test_judge_yaw_diff(self):
        self.assertTrue(judge_yaw_diff(0.20))
        self.assertTrue(judge_yaw_diff(0.15))
        self.assertFalse(judge_yaw_diff(0.0))


if __name__ == "__main__":
    unittest.main()
