"""CH17 vectors.py 테스트 — 경계 계약과 TODO-1~5 판정.

Starter에서는 TestBoundary만 PASS하고 TestTodo는 TODO 미완성이라
실패하는 것이 정상이다. TODO를 완성하면 전부 PASS해야 한다.
"""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np

import vectors as V

A = [1, 2, 2]; B = [2, 0, 1]


class TestBoundary(unittest.TestCase):
    """입력 검증 계약: shape·유한값·eps 위반은 ValueError."""

    def test_shape(self):
        with self.assertRaises(ValueError):
            V.unit_vector([1, 2])

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            V.unit_vector([1, float("nan"), 0])

    def test_eps_negative(self):
        with self.assertRaises(ValueError):
            V.unit_vector(A, eps=-1)

    def test_skew_shape(self):
        with self.assertRaises(ValueError):
            V.skew([1, 2])

    def test_plane_shape(self):
        with self.assertRaises(ValueError):
            V.plane_normal([0, 0], [1, 0, 0], [0, 1, 0])

    def test_angle_shape(self):
        with self.assertRaises(ValueError):
            V.angle_deg([1, 2], B)


class TestTodo(unittest.TestCase):
    """TODO-1~5 완성 판정: 기준 벡터 쌍 A·B의 손 계산 값과 대조."""

    def test_unit(self):
        self.assertTrue(np.allclose(V.unit_vector(A), [1 / 3, 2 / 3, 2 / 3]))

    def test_angle(self):
        self.assertAlmostEqual(V.angle_deg(A, B), 53.40, places=2)

    def test_zero_guard(self):
        with self.assertRaises(ValueError):
            V.unit_vector([0, 0, 0])

    def test_project(self):
        self.assertTrue(np.allclose(V.project(A, B), [1.6, 0, 0.8]))

    def test_skew(self):
        self.assertTrue(np.allclose(V.skew(A) @ np.array(B, float), [2, 3, -4]))

    def test_plane(self):
        self.assertTrue(np.allclose(
            np.abs(V.plane_normal([0, 0, 0], [1, 0, 0], [0, 1, 0])), [0, 0, 1]))

    def test_rank(self):
        self.assertEqual(V.rank_report([[1, 0, 1], [0, 1, 1], [1, 1, 2]])["rank"], 2)


if __name__ == "__main__":
    unittest.main()
