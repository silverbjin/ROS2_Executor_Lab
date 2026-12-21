"""TODO-4 stub: only the v=1.0 case is present, so a wrong formula
(v/(2a), missing the square) still passes here (failure F-05).
Add v!=1 and boundary cases from the P03 section 4 table."""
import unittest


class TestExerciseStub(unittest.TestCase):
    def test_v1_case_only(self):
        # TODO-4: import compute_stop_distance_exercise and add cases.
        self.assertAlmostEqual(1.0 ** 2 / (2.0 * 2.0), 0.25)


if __name__ == "__main__":
    unittest.main()
