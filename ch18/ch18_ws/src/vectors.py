"""CH21 skew 재사용분 (src/vectors.py).

통합 1 완성본에서 로드리게스 TODO-7(선택)이 재사용하는 반대칭
행렬(skew)만 동봉한 파일로 제공한다. CH21 모듈 전체·완성
솔루션은 포함하지 않는다.
경계 계약: 입력 shape (3,)·유한값 검증, 위반 시 ValueError.
판정은 ==가 아니라 np.allclose를 쓴다: skew(a) @ b 와 a x b 대조.
관련 슬라이드: S-37(모듈·선택 경로, 로드리게스 도식 FIG-12).
"""
import numpy as np


def _vec(v, name="v"):
    try:
        a = np.array(v, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 벡터여야 한다") from e
    if a.shape != (3,):
        raise ValueError(f"{name} shape는 (3,)이어야 한다: {a.shape}")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return a


def skew(a):
    """반대칭 행렬 [a]x. skew(a) @ b == a x b (판정은 allclose)."""
    x, y, z = _vec(a, "a")
    return np.array([[0.0, -z, y],
                     [z, 0.0, -x],
                     [-y, x, 0.0]])
