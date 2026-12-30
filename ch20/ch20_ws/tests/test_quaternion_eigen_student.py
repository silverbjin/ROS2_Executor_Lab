"""학생 작성 테스트 TODO 틀 (TODO-6).

TODO-6: parametrize 테스트와 경계 테스트를 작성하라.
축-각 3종 이상에 인코딩→q->R→축 복원 왕복 또는 SLERP
각도 비례를 학생이 직접 parametrize로 작성하고 케이스 수를
파일 머리말에 명시하라. 경계는 영벡터 축, t 범위 밖,
반사·스케일 축 복원 거부, 비대칭 spectral 거부 중 2건 이상.
placeholder skip을 실제 테스트로 교체한다. skip은 PASS가 아니다.
힌트: 제공 테스트(tests/test_quaternion_eigen.py)의 parametrize
형식을 본떠 케이스 표만 바꿔 작성하면 된다. 왕복은 인코딩 ->
q->R -> 축 복원 후 원래 R과 allclose로 대조한다.
관련 슬라이드: S-30(합성 판정), N-04(프레임 체인),
S-33~S-34(SLERP 판정·경계), N-06~N-08(SLERP 개념 다리),
N-11(복원 경계), S-37A/B(축-각 복원), S-39(독립 설명).
"""
import pytest


def test_todo6_parametrize_roundtrip():
    pytest.skip("TODO-6 parametrize 인코딩·복원 왕복 테스트 작성")


def test_todo6_boundary():
    pytest.skip("TODO-6 경계 테스트 작성")
