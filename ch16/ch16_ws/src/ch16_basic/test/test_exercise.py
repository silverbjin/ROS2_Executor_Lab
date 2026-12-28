"""TODO-4 stub: only the v=1.0 case is present, so a wrong formula
(v/(2a), missing the square) still passes here (failure F-05).
Add v!=1 and boundary cases from the P03 section 4 table."""
# 힌트(TODO-4): 지금 케이스가 왜 약한지부터 설명해 보라. 변수 하나만 바꿔 틀린 구현과 올바른 구현의 결과가 갈라지는 케이스와, 경계 입력을 다루는 케이스를 나눠 설계하라.
# 관련 슬라이드: 본편 S-10 「테스트 피라미드 — 생기기 전에 잡는 쪽으로」, S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」
import unittest


class TestExerciseStub(unittest.TestCase):
    def test_v1_case_only(self):
        # TODO-4: import compute_stop_distance_exercise and add cases.
        self.assertAlmostEqual(1.0 ** 2 / (2.0 * 2.0), 0.25)


if __name__ == "__main__":
    unittest.main()
