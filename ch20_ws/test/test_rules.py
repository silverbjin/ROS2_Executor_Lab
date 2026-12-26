"""단위 테스트: 경계 케이스 + TODO 완성 후 판정 (표준 unittest)."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rules  # noqa: E402

S = math.sqrt(2) / 2
Q_Z90 = [S, 0.0, 0.0, S]        # (w,x,y,z) z축 90도
Q_X90 = [S, S, 0.0, 0.0]        # (w,x,y,z) x축 90도
RZ90 = [[0., -1, 0], [1, 0, 0], [0, 0, 1]]


class TestBoundary(unittest.TestCase):
    def test_det_nonsquare(self):
        with self.assertRaises(ValueError):
            rules.det([[1, 2], [3, 4], [5, 6]])

    def test_matvec_shape(self):
        with self.assertRaises(ValueError):
            rules.matvec([[1, 2]], [1, 2, 3])

    def test_det_and_rank(self):
        self.assertAlmostEqual(rules.det([[4, 1], [2, 3]]), 10.0)
        self.assertEqual(rules.rank([[1, 1], [2, 2]]), 1)

    def test_is_rotation(self):
        self.assertTrue(rules.is_rotation(RZ90))
        self.assertFalse(rules.is_rotation([[0., 1, 0], [1, 0, 0],
                                            [0, 0, 1]]))  # det=-1 반사

    def test_quat_normalize_zero(self):
        with self.assertRaises(ValueError):
            rules.quat_normalize([0, 0, 0, 0])

    def test_symmetric_eigenvalues(self):
        vals = rules.symmetric_eigenvalues([[5, 2], [2, 2]])
        self.assertAlmostEqual(vals[0], 1.0)
        self.assertAlmostEqual(vals[1], 6.0)
        with self.assertRaises(ValueError):
            rules.symmetric_eigenvalues([[4, 1], [2, 3]])  # 비대칭


class TestTodo(unittest.TestCase):
    def test_axis_angle_and_order(self):
        q = rules.quat_from_axis_angle([0, 0, 2], math.pi / 2)
        for got, exp in zip(q, Q_Z90):
            self.assertAlmostEqual(got, exp)
        self.assertEqual(rules.quat_to_ros2_xyzw(Q_Z90), [0.0, 0.0, S, S])
        self.assertEqual(rules.quat_from_ros2_xyzw([0, 0, S, S]), Q_Z90)
        with self.assertRaises(ValueError):
            rules.quat_from_axis_angle([0, 0, 0], 1.0)  # 영벡터 축

    def test_multiply_inverse_rotate(self):
        prod = rules.quat_multiply_wxyz(Q_X90, Q_Z90)
        for got, exp in zip(prod, [0.5, 0.5, -0.5, 0.5]):
            self.assertAlmostEqual(got, exp)
        inv = rules.quat_inverse([2 * v for v in Q_Z90])
        ident = rules.quat_multiply_wxyz([2 * v for v in Q_Z90], inv)
        for got, exp in zip(ident, [1.0, 0.0, 0.0, 0.0]):
            self.assertAlmostEqual(got, exp)
        with self.assertRaises(ValueError):
            rules.quat_inverse([0, 0, 0, 0])
        v = rules.rotate_vector(Q_Z90, [1, 0, 0])
        for got, exp in zip(v, [0.0, 1.0, 0.0]):
            self.assertAlmostEqual(got, exp)

    def test_matrix_roundtrip_boundary(self):
        R = rules.quat_to_matrix(Q_Z90)
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(R[i][j], RZ90[i][j])
        axis, theta = rules.matrix_to_axis_angle(RZ90)
        self.assertAlmostEqual(theta, math.pi / 2)
        self.assertAlmostEqual(axis[2], 1.0)
        axis0, theta0 = rules.matrix_to_axis_angle(
            [[1., 0, 0], [0, 1, 0], [0, 0, 1]])
        self.assertIsNone(axis0)          # θ=0 축 미정의
        self.assertEqual(theta0, 0.0)
        axis180, theta180 = rules.matrix_to_axis_angle(
            [[-1., 0, 0], [0, -1, 0], [0, 0, 1]])
        self.assertAlmostEqual(theta180, math.pi)
        self.assertAlmostEqual(abs(axis180[2]), 1.0)
        with self.assertRaises(ValueError):
            rules.matrix_to_axis_angle([[2., 0, 0], [0, 1, 0],
                                        [0, 0, 1]])  # 회전행렬 아님

    def test_slerp_nlerp(self):
        mid = rules.slerp([1, 0, 0, 0], [-v for v in Q_Z90], 0.5)
        self.assertAlmostEqual(mid[0], math.cos(math.radians(22.5)))
        self.assertAlmostEqual(mid[3], math.sin(math.radians(22.5)))
        same = rules.slerp(Q_Z90, Q_Z90, 0.3)   # 폴백
        for got, exp in zip(same, Q_Z90):
            self.assertAlmostEqual(got, exp)
        with self.assertRaises(ValueError):
            rules.slerp([1, 0, 0, 0], Q_Z90, 1.5)  # t 범위 밖
        n = rules.nlerp([1, 0, 0, 0], Q_Z90, 0.25)
        angle = math.degrees(2 * math.acos(min(1.0, abs(n[0]))))
        self.assertAlmostEqual(angle, 21.60, places=2)

    def test_eigen_judgements(self):
        self.assertAlmostEqual(
            rules.eigen_residual([[4, 1], [2, 3]], 5, [1, 1]), 0.0)
        with self.assertRaises(ValueError):
            rules.eigen_residual([[4, 1], [2, 3]], 5, [0, 0])
        self.assertFalse(rules.is_diagonalizable([1], 2))
        self.assertTrue(rules.is_diagonalizable([2], 2))
        self.assertEqual(rules.ode_stability([-1, -2]),
                         "asymptotically_stable")
        self.assertEqual(rules.ode_stability([1j, -1j]), "marginal")
        self.assertEqual(rules.ode_stability([1, -1]), "unstable")
        self.assertEqual(rules.spectral_check([[5, 2], [2, 2]]),
                         "positive_definite")
        self.assertEqual(rules.spectral_check([[1, 2], [2, 1]]),
                         "indefinite")
        with self.assertRaises(ValueError):
            rules.spectral_check([[4, 1], [2, 3]])  # 비대칭


if __name__ == "__main__":
    unittest.main()
