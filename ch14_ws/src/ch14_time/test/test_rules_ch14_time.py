import unittest

from ch14_time.rules import expected_diff, judge_diff


class TestRules(unittest.TestCase):
    def test_expected_diff(self):
        self.assertAlmostEqual(expected_diff(), 1.0)

    def test_judge_pass_near_expected(self):
        self.assertTrue(judge_diff(0.95))
        self.assertTrue(judge_diff(1.20))

    def test_judge_fail_when_past_replaced_by_now(self):
        # 과거 시점 조회가 현재값으로 대체되면 차이가 0에 가깝다.
        self.assertFalse(judge_diff(0.0))
        self.assertFalse(judge_diff(0.1))


if __name__ == '__main__':
    unittest.main()
