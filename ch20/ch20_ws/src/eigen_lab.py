"""CH20 통합 고유값 판정 모듈 골격 (Starter).

수치 고유값·SVD 계산 자체는 NumPy eig/eigh/svd가 담당하고,
이 모듈은 잔차·대각화 조건·ODE 안정성·스펙트럼 부호성 판정
틀을 제공한다. 고유값 순서·고유벡터 부호는 임의적이므로
집합 대조와 잔차로 판정한다(순서·부호 단정 금지).
SVD 응용·일반화 고유값은 예고·평가 제외다.
"""
import numpy as np


def _as_float_array(M, name):
    try:
        A = np.array(M, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 배열이어야 한다") from e
    if not np.all(np.isfinite(A)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return A


def _validate_square(A, name="A"):
    A = _as_float_array(A, name)
    if A.ndim != 2 or A.shape[0] != A.shape[1] or A.shape[0] == 0:
        raise ValueError(f"{name} shape는 (n,n)이어야 한다: {A.shape}")
    return A


def _validate_symmetric(A, name="A"):
    A = _validate_square(A, name)
    if not np.allclose(A, A.T, atol=1e-9):
        raise ValueError("대칭행렬이 아니다(eigh·스펙트럼 정리 적용 불가)")
    return A



def eigen_residual(A, lam, v):
    """TODO-4: ||Av-λv||. v=0이면 ValueError(고유벡터 아님)."""
    A = _validate_square(A); v = _as_float_array(v, "v")
    if v.shape != (A.shape[0],):
        raise ValueError(f"v shape는 ({A.shape[0]},)이어야 한다: {v.shape}")
    if float(np.linalg.norm(v)) < 1e-12:
        raise ValueError("영벡터는 고유벡터가 아니다")
    raise NotImplementedError("TODO-4 eigen_residual")


def is_diagonalizable(eigenspace_dims, n):
    """TODO-4: 고유공간 차원 합이 n인지로만 판정한다(중복 여부 아님)."""
    dims = list(eigenspace_dims)
    if any(not isinstance(d, (int, np.integer)) or isinstance(d, bool)
           or d < 0 for d in dims):
        raise ValueError("고유공간 차원은 음이 아닌 정수여야 한다")
    if not isinstance(n, (int, np.integer)) or n <= 0:
        raise ValueError("n은 양의 정수여야 한다")
    raise NotImplementedError("TODO-4 is_diagonalizable")


def ode_stability(eigenvalues):
    """TODO-4: ODE 안정성 3분류(실수부 부호). 경계 0은 marginal."""
    if not list(eigenvalues):
        raise ValueError("고유값 목록이 비어 있다")
    raise NotImplementedError("TODO-4 ode_stability")


def spectral_check(A):
    """TODO-4: 대칭 판정 후 부호성 분류. 비대칭이면 ValueError."""
    _validate_symmetric(A)
    raise NotImplementedError("TODO-4 spectral_check")
