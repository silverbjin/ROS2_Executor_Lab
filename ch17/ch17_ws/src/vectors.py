"""CH17 통합 벡터 연산 모듈 (src/vectors.py, 통합 2 재사용 연계).

경계 계약(M1 데모 계약 §3): 입력 shape (3,)·유한값 검증, 영벡터·퇴화 입력은
NaN이 아니라 ValueError. norm 임계값 기본 eps=1e-12(절대값, 조정 가능).
부동소수 판정은 ==가 아니라 np.isclose/allclose를 쓴다.

각 TODO docstring에 기본 힌트와 관련 슬라이드(S-xx) 위치를 적어 두었다.
힌트는 출발점일 뿐이니, 세부 공식과 경계 조건은 슬라이드에서 확인할 것.
"""
import numpy as np


# ── 입력 검증 헬퍼 (제공 코드 — 수정하지 않는다) ──────────────────────

def _vec(v, name="v"):
    a = np.array(v, dtype=float)
    if a.shape != (3,):
        raise ValueError(f"{name} shape는 (3,)이어야 한다: {a.shape}")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return a


def _check_eps(eps):
    if eps < 0:
        raise ValueError("eps는 0 이상이어야 한다")


# ── TODO-1~5: 아래 함수를 완성하라 ─────────────────────────────────────

def unit_vector(v, eps=1e-12):
    """TODO-1: 단위벡터. norm <= eps이면 ValueError.

    힌트: 방향은 그대로 두고 크기만 1로 만든다. norm으로 나누기 전에
    영벡터 가드(norm <= eps)부터 확인할 것.
    관련 슬라이드: S-05(크기·단위벡터), S-33(영벡터 경계 가드).
    """
    a = _vec(v); _check_eps(eps)
    raise NotImplementedError("TODO-1 unit_vector")


def angle_deg(a, b, eps=1e-12):
    """TODO-1: 두 벡터 사이 각도(도). arccos 클립 필수, 퇴화 시 ValueError.

    힌트: 내적을 두 norm의 곱으로 나눈 값이 cos이다. arccos에 넣기 전에
    [-1, 1]로 클립하고, 결과는 도로 변환할 것. 두 벡터 모두 가드 대상이다.
    관련 슬라이드: S-16(내적 손 계산), S-18(각도·수직 판정), S-32(코드 판정).
    """
    _vec(a, "a"); _vec(b, "b"); _check_eps(eps)
    raise NotImplementedError("TODO-1 angle_deg")


def project(a, b, eps=1e-12):
    """TODO-2: a를 b에 정사영. b 퇴화 시 ValueError.

    힌트: b 방향 성분의 계수(내적 비율)를 구해 b에 곱한다.
    검산: 잔차 a - p가 b와 직교하는지 내적으로 확인할 것.
    관련 슬라이드: S-19(정사영 예측), S-20(정사영·잔차), S-35(코드 판정).
    """
    _vec(a, "a"); _vec(b, "b"); _check_eps(eps)
    raise NotImplementedError("TODO-2 project")


def skew(a):
    """TODO-3: 반대칭 행렬 [a]x. skew(a) @ b == a x b (판정은 allclose).

    힌트: 반대칭 행렬은 전치하면 부호가 반대가 된다. 성분 배치는
    슬라이드 표와 대조하고, skew(a) @ b와 외적을 allclose로 검산할 것.
    관련 슬라이드: S-15(대칭+반대칭 분해와 [a]×), S-34(외적·skew·법선).
    """
    _vec(a, "a")
    raise NotImplementedError("TODO-3 skew")


def plane_normal(p1, p2, p3, eps=1e-12):
    """TODO-4: 오른손 규칙 단위 법선. 일직선·중복 점이면 ValueError.
    판정은 부호 +- 허용 집합 대조.

    힌트: 두 변 벡터의 외적을 단위벡터로 만든다. 점 순서를 바꾸면
    부호가 반전되고, 일직선·중복이면 외적 norm 가드에서 걸린다.
    관련 슬라이드: S-21(외적 법선·넓이), S-34(외적·skew·법선 부호).
    """
    _vec(p1, "p1"); _vec(p2, "p2"); _vec(p3, "p3"); _check_eps(eps)
    raise NotImplementedError("TODO-4 plane_normal")


def rank_report(M):
    """TODO-5: dict(rank, shape, det, min_singular) 반환.
    det는 정방일 때만(아니면 None). det 단독 판정 금지.

    힌트: rank·특잇값·det를 한 dict로 묶어 반환한다. 입력이 유한한
    2차원 행렬인지 먼저 검증하고, det는 정방 행렬일 때만 계산할 것.
    관련 슬라이드: S-25(rank), S-26(Ax=b 해 판정), S-36(rank·det 전제).
    """
    raise NotImplementedError("TODO-5 rank_report")
