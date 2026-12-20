import math
import unittest

from ch14_adv_calib.rules import (judge_corrected, judge_injected,
                                  nominal_point, point_error_m,
                                  predicted_error_m,
                                  required_correction_rad)


class TestCalibRules(unittest.TestCase):
    def test_predicted_error_contract(self):
        # 0.03 rad x 10 m = 0.300 m (현 길이)
        self.assertAlmostEqual(predicted_error_m(), 0.300, places=3)

    def test_injected_point_matches_prediction(self):
        # yaw 0.03 주입 시 점 (10,0)은 (0.3+10cos.03, 10sin.03)
        measured = (0.3 + 10 * math.cos(0.03), 10 * math.sin(0.03))
        self.assertTrue(judge_injected(measured))
        self.assertAlmostEqual(point_error_m(measured), 0.300, places=3)

    def test_corrected_point_is_nominal(self):
        self.assertTrue(judge_corrected(nominal_point()))
        self.assertFalse(judge_corrected((10.30, 0.30)))

    def test_correction_sign(self):
        # +y로 틀어졌으면 보정은 음의 각도, 크기 약 0.03 rad
        correction = required_correction_rad(10 * math.sin(0.03))
        self.assertAlmostEqual(correction, -0.03, places=3)


if __name__ == "__main__":
    unittest.main()
