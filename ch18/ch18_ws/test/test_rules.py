"""CH18 단위 테스트 골격 — 경계 케이스 중심 (F-03·F-06 재현 포함).

예상값을 먼저 기록한 뒤 실행해 대조한다.
실행: python3 -m unittest discover -s test -v
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rules  # noqa: E402


class TestBoundary(unittest.TestCase):
    def test_det_nonsquare_raises(self):
        with self.assertRaises(ValueError):
            rules.det([[1, 2], [3, 4], [5, 6]])

    def test_matvec_shape_raises(self):
        with self.assertRaises(ValueError):
            rules.matvec([[1, 2]], [1, 2, 3])

    def test_det_values(self):
        self.assertAlmostEqual(rules.det([[2, 1], [1, 3]]), 5)
        self.assertAlmostEqual(rules.det([[0, 1], [1, 0]]), -1)

    def test_jacobian_det_formula(self):
        j = rules.jacobian_2link(2, 1, 30, 90)
        self.assertAlmostEqual(rules.det(j), 2, places=9)
        j0 = rules.jacobian_2link(2, 1, 30, 0)
        self.assertAlmostEqual(rules.det(j0), 0, places=9)  # 허용 오차 판정(F-06)


class TestTodo(unittest.TestCase):
    """TODO-1~4 완성 후 PASS에 도달한다."""

    def test_rot2d_90(self):
        r = rules.rot2d(90)
        self.assertAlmostEqual(r[0][0], 0, places=9)
        self.assertAlmostEqual(r[1][0], 1, places=9)

    def test_is_rotation_reflection(self):
        self.assertEqual(rules.is_rotation([[0., 1], [1, 0]]), "reflection")
        self.assertEqual(rules.is_rotation(rules.rot_z(30)), "rotation")

    def test_gram_schmidt_dependent_raises(self):
        with self.assertRaises(ValueError):
            rules.gram_schmidt_2d([1., 1], [2., 2])

    def test_euler_zyx_gimbal(self):
        a = rules.euler_zyx_deg(30, 90, 0)
        b = rules.euler_zyx_deg(0, 90, -30)
        for ra, rb in zip(a, b):
            for x, y in zip(ra, rb):
                self.assertAlmostEqual(x, y, places=9)


if __name__ == "__main__":
    unittest.main()
