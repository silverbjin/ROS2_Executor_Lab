import math
import unittest

from ch14_basic.rules import (apply_transform, compose,
                              expected_obstacle_in_map, within_tolerance)


class TestRules(unittest.TestCase):
    def test_contract_fixed_pose(self):
        # P03 계약 기준 실행: pose (1,2,90도), 전방 2.3m -> (1.00, 4.60)
        x, y = expected_obstacle_in_map(1.0, 2.0, 90.0)
        self.assertAlmostEqual(x, 1.00, places=6)
        self.assertAlmostEqual(y, 4.60, places=6)

    def test_no_rotation(self):
        x, y = expected_obstacle_in_map(1.0, 2.0, 0.0)
        self.assertAlmostEqual(x, 3.60, places=6)
        self.assertAlmostEqual(y, 2.00, places=6)

    def test_rotation_before_translation(self):
        # 회전을 먼저 적용해야 한다. 순서를 바꾸면 (2.3, 1) 같은 오답이 된다.
        x, y = apply_transform((1.0, 0.0, math.pi / 2), (2.3, 0.0))
        self.assertAlmostEqual(x, 1.0, places=6)
        self.assertAlmostEqual(y, 2.3, places=6)

    def test_compose_chain(self):
        chained = compose((1.0, 2.0, math.pi / 2), (0.3, 0.0, 0.0))
        self.assertAlmostEqual(chained[0], 1.0, places=6)
        self.assertAlmostEqual(chained[1], 2.3, places=6)
        self.assertAlmostEqual(chained[2], math.pi / 2, places=6)

    def test_tolerance(self):
        self.assertTrue(within_tolerance((1.01, 4.59), (1.00, 4.60)))
        self.assertFalse(within_tolerance((1.10, 4.60), (1.00, 4.60)))


if __name__ == '__main__':
    unittest.main()
