"""단위 테스트: 경계 케이스 + TODO 완성 후 판정 (표준 unittest)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rules  # noqa: E402

RZ90 = [[0., -1, 0], [1, 0, 0], [0, 0, 1]]


class TestBoundary(unittest.TestCase):
    def test_det_nonsquare(self):
        with self.assertRaises(ValueError):
            rules.det([[1, 2], [3, 4], [5, 6]])

    def test_matvec_shape(self):
        with self.assertRaises(ValueError):
            rules.matvec([[1, 2]], [1, 2, 3])

    def test_det_and_rank(self):
        self.assertAlmostEqual(rules.det([[2, 1], [1, 3]]), 5.0)
        self.assertEqual(rules.rank([[1, 1], [2, 2]]), 1)

    def test_is_rotation(self):
        self.assertTrue(rules.is_rotation(RZ90))
        self.assertFalse(rules.is_rotation([[0., 1, 0], [1, 0, 0],
                                            [0, 0, 1]]))  # det=-1 반사


class TestTodo(unittest.TestCase):
    def test_make_apply(self):
        T = rules.make_T(RZ90, [1, 0, 0])  # T_AB: B->A
        self.assertEqual(rules.apply_T_AB(T, [1, 0, 0], 1), [1.0, 1.0, 0.0])
        self.assertEqual(rules.apply_T_AB(T, [1, 0, 0], 0), [0.0, 1.0, 0.0])
        with self.assertRaises(ValueError):
            rules.apply_T_AB(T, [1, 0, 0], 2)  # w 경계

    def test_compose_inverse(self):
        T = rules.make_T(RZ90, [1, 0, 0])
        inv = rules.inverse_T_AB(T)
        prod = rules.compose_T_AB_T_BC(inv, T)
        for i in range(4):
            for j in range(4):
                self.assertAlmostEqual(prod[i][j],
                                       1.0 if i == j else 0.0)
        bad = rules.make_T([[2., 0, 0], [0, 1, 0], [0, 0, 1]], [1, 0, 0])
        with self.assertRaises(ValueError):
            rules.inverse_T_AB(bad)  # 비직교 R

    def test_classify_gauss(self):
        self.assertEqual(rules.classify_solution(
            [[1, 1], [2, 2]], [3, 7])[0], "none")
        self.assertEqual(rules.classify_solution(
            [[1, 1], [2, 2]], [3, 6]), ("infinite", 1))
        x = rules.gauss_eliminate([[0., 1], [1, 0]], [2, 3], pivot=True)
        self.assertEqual(x, [3.0, 2.0])
        with self.assertRaises(ValueError):
            rules.gauss_eliminate([[0., 1], [1, 0]], [2, 3], pivot=False)

    def test_least_squares(self):
        a, b = rules.least_squares_line([0, 1, 2, 3, 4],
                                        [1.2, 2.1, 4.4, 4.1, 6.6])
        self.assertAlmostEqual(a, 1.12)
        self.assertAlmostEqual(b, 1.28)
        with self.assertRaises(ValueError):
            rules.least_squares_line([1, 1, 1], [1, 2, 3])  # rank 부족


if __name__ == "__main__":
    unittest.main()
