"""학생 작성 테스트 TODO 틀 (TODO-4·TODO-5).

TODO-4: parametrize 성질 테스트를 직접 작성하라. 3축 x 각도 4개
조합 중 직교·det 중 1종 이상을 parametrize로 작성하고 케이스 수를
파일 머리말 또는 주석에 명시하라. 앵커 없는 성질 테스트만으로
규약 정확성을 주장할 수 없음을 기록에 남겨라.
TODO-5: 재직교화 테스트를 작성하라. 누적 후 gram_schmidt 복구
오차 노름·det 재확인 1건, 퇴화 입력 ValueError 1건.
아래 placeholder skip 2개를 실제 테스트로 교체하라. skip은 PASS가
아니다.

힌트: TODO-4는 제공 테스트(test_rotation.py)의 parametrize
꼴을 참고하되 판정식은 직접 쓴다. TODO-5는 작은 각도 회전을
여러 번 누적해 직교성 오차를 만든 뒤 복구 전후를 비교한다.
관련 슬라이드: S-34(누적 오차 정량화), S-35(Gram-Schmidt와
SVD 구분), S-36(pytest 성질 테스트의 맹점), S-37(pytest 실행).
"""
import pytest


# TODO-4: parametrize 성질 테스트 (직교·det 중 1종 이상, 케이스 수 명시)
def test_todo4_student_property():
    pytest.skip("TODO-4 parametrize 성질 테스트 작성")


# TODO-5: 재직교화 테스트 (복구 오차·det 재확인 1건, 퇴화 ValueError 1건)
def test_todo5_student_reorthogonalize():
    pytest.skip("TODO-5 재직교화 테스트 작성")
