"""제공 완성 모듈: 동차 변환 (CH19 통합판 규약 재사용).

규약: T_AB는 "B의 점을 A로", p_A=T_AB @ p_B, 합성 T_AC=T_AB @ T_BC
(오른쪽 먼저 적용). 점은 병진 적용, 방향은 병진 미적용.
관련: CH19 동차 변환·합성·역변환.
"""

import numpy as np


def _arr(M, name):
    try:
        A = np.array(M, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 배열이어야 한다") from e
    if not np.all(np.isfinite(A)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return A


def _check_T(T, name="T"):
    T = _arr(T, name)
    if T.shape != (4, 4):
        raise ValueError(f"{name} shape는 (4,4)이어야 한다: {T.shape}")
    if not np.allclose(T[3], [0, 0, 0, 1], atol=1e-9):
        raise ValueError(f"{name} 마지막 행은 [0 0 0 1]이어야 한다")
    R = T[:3, :3]
    if not np.allclose(R @ R.T, np.eye(3), atol=1e-8):
        raise ValueError(f"{name}의 R 블록이 직교가 아니다")
    return T


def make_T(R, t):
    """회전 R(3,3)과 병진 t(3,)로 동차 변환을 만든다."""
    R = _arr(R, "R")
    t = _arr(t, "t")
    if R.shape != (3, 3):
        raise ValueError("R shape는 (3,3)이어야 한다")
    if t.shape != (3,):
        raise ValueError("t shape는 (3,)이어야 한다")
    if not np.allclose(R @ R.T, np.eye(3), atol=1e-8):
        raise ValueError("R이 직교가 아니다")
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


def inv_T(T):
    """강체 변환 역변환 [R^T, -R^T t] (CH19)."""
    T = _check_T(T)
    R, t = T[:3, :3], T[:3, 3]
    return make_T(R.T, -R.T @ t)


def apply_T(T, points):
    """점 (3,) 또는 (N,3)에 동차 변환을 적용한다."""
    T = _check_T(T)
    P = _arr(points, "points")
    single = P.shape == (3,)
    if single:
        P = P[None, :]
    if P.ndim != 2 or P.shape[1] != 3:
        raise ValueError("points shape는 (3,) 또는 (N,3)이어야 한다")
    out = P @ T[:3, :3].T + T[:3, 3]
    return out[0] if single else out


def apply_direction(T, directions):
    """방향 (3,) 또는 (N,3): 회전만 적용하고 병진은 적용하지 않는다."""
    T = _check_T(T)
    D = _arr(directions, "directions")
    single = D.shape == (3,)
    if single:
        D = D[None, :]
    if D.ndim != 2 or D.shape[1] != 3:
        raise ValueError("directions shape는 (3,) 또는 (N,3)이어야 한다")
    out = D @ T[:3, :3].T
    return out[0] if single else out
