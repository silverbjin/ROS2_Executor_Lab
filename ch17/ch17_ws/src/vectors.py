"""CH17 통합 벡터 연산 모듈 (src/vectors.py, 통합 2 재사용 연계).

경계 계약(M1 데모 계약 §3): 입력 shape (3,)·유한값 검증, 영벡터·퇴화 입력은
NaN이 아니라 ValueError. norm 임계값 기본 eps=1e-12(절대값, 조정 가능).
부동소수 판정은 ==가 아니라 np.isclose/allclose를 쓴다.
"""
import numpy as np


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

def unit_vector(v, eps=1e-12):
    """TODO-1: 단위벡터. norm<=eps이면 ValueError."""
    a = _vec(v); _check_eps(eps)
    raise NotImplementedError("TODO-1 unit_vector")


def angle_deg(a, b, eps=1e-12):
    """TODO-1: 두 벡터 사이 각도(도). arccos 클립 필수, 퇴화 시 ValueError."""
    _vec(a, "a"); _vec(b, "b"); _check_eps(eps)
    raise NotImplementedError("TODO-1 angle_deg")


def project(a, b, eps=1e-12):
    """TODO-2: a를 b에 정사영. b 퇴화 시 ValueError."""
    _vec(a, "a"); _vec(b, "b"); _check_eps(eps)
    raise NotImplementedError("TODO-2 project")


def skew(a):
    """TODO-3: 반대칭 행렬 [a]x. skew(a)@b == a x b (판정은 allclose)."""
    _vec(a, "a")
    raise NotImplementedError("TODO-3 skew")


def plane_normal(p1, p2, p3, eps=1e-12):
    """TODO-4: 오른손 규칙 단위 법선. 일직선·중복 점이면 ValueError.
    판정은 부호 +- 허용 집합 대조."""
    _vec(p1, "p1"); _vec(p2, "p2"); _vec(p3, "p3"); _check_eps(eps)
    raise NotImplementedError("TODO-4 plane_normal")


def rank_report(M):
    """TODO-5: dict(rank, shape, det, min_singular) 반환.
    det는 정방일 때만(아니면 None). det 단독 판정 금지."""
    raise NotImplementedError("TODO-5 rank_report")
