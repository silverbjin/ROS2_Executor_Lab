import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rules


class TestBoundary(unittest.TestCase):
    def test_matmul_shape(self):
        with self.assertRaises(ValueError):
            rules.matmul([[1, 2, 3], [4, 5, 6]], [[1, 2], [3, 4]])

    def test_add_dim(self):
        with self.assertRaises(ValueError):
            rules.add([1, 2], [1, 2, 3])


class TestRules(unittest.TestCase):
    """TODO-1~4 완성 후 통과해야 한다."""

    def test_dot_cross_norm(self):
        self.assertEqual(rules.dot([1, 2, 2], [2, 0, 1]), 4)
        self.assertEqual(rules.cross([1, 2, 2], [2, 0, 1]), [2, 3, -4])
        self.assertEqual(rules.norm([3, 4]), 5.0)

    def test_cross_2d_rejected(self):
        with self.assertRaises(ValueError):
            rules.cross([1, 0], [0, 1])

    def test_angle_projection(self):
        self.assertAlmostEqual(rules.angle_deg([1, 2, 2], [2, 0, 1]), 53.40, delta=0.01)
        self.assertEqual(rules.projection([1, 2, 2], [2, 0, 1]), [1.6, 0.0, 0.8])
        with self.assertRaises(ValueError):
            rules.angle_deg([0, 0, 0], [1, 0, 0])
        with self.assertRaises(ValueError):
            rules.projection([1, 0, 0], [0, 0, 0])

    def test_skew_decompose(self):
        self.assertEqual(rules.matvec(rules.skew([1, 2, 3]), [2, 0, 1]), [2, 5, -4])
        s, k = rules.decompose([[1, 2, 0], [0, 3, 1], [2, 0, 4]])
        self.assertEqual(s[0], [1.0, 1.0, 1.0])
        self.assertEqual(k[0], [0.0, 1.0, -1.0])

    def test_rank_classify(self):
        self.assertEqual(rules.rank([[1, 0, 1], [0, 1, 1], [1, 1, 2]]), 2)
        self.assertEqual(rules.classify_solution([[1, 1], [1, 1]], [1, 2]), "none")
        self.assertEqual(rules.classify_solution([[1, 1], [1, -1]], [3, 1]), "unique")
        self.assertEqual(rules.classify_solution([[1, 1], [2, 2]], [1, 2]), "infinite")


if __name__ == "__main__":
    unittest.main()
