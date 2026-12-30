"""CH20 통합 고유값 판정 모듈 골격 (Starter).

수치 고유값·SVD 계산 자체는 NumPy eig/eigh/svd가 담당하고,
이 모듈은 잔차·대각화 조건·ODE 안정성·스펙트럼 부호성 판정
틀을 제공한다. 고유값 순서·고유벡터 부호는 임의적이므로
집합 대조와 잔차로 판정한다(순서·부호 단정 금지).
SVD 응용·일반화 고유값은 예고·평가 제외다.
"""
import numpy as np


# --- 입력 검증 헬퍼 (완성본 제공, 수정 불필요) ---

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


# --- TODO-4: 잔차·대각화·ODE·스펙트럼 판정 ---

def eigen_residual(A, lam, v):
    """TODO-4: ||Av-λv||. v=0이면 ValueError(고유벡터 아님).

    힌트: Av와 λv의 차이 벡터의 노름을 돌려준다. λ는 복소수일
    수 있으니 실수로 강제 변환하지 않는다.
    관련 슬라이드: S-17~S-19(고유값·검산), N-09(반복 적용), S-35(잔차 판정).
    """
    A = _validate_square(A)
    v = _as_float_array(v, "v")
    if v.shape != (A.shape[0],):
        raise ValueError(f"v shape는 ({A.shape[0]},)이어야 한다: {v.shape}")
    if float(np.linalg.norm(v)) < 1e-12:
        raise ValueError("영벡터는 고유벡터가 아니다")
    raise NotImplementedError("TODO-4 eigen_residual")


def is_diagonalizable(eigenspace_dims, n):
    """TODO-4: 고유공간 차원 합이 n인지로만 판정한다(중복 여부 아님).

    힌트: 검증이 끝난 차원들의 합과 n을 비교한다. 고유값이
    중복돼도 차원 합이 n이면 대각화 가능하다(단위행렬).
    관련 슬라이드: S-23(대각화 조건), S-26(불가 반례), N-12(모드 분리), S-35.
    """
    dims = list(eigenspace_dims)
    if any(not isinstance(d, (int, np.integer)) or isinstance(d, bool)
           or d < 0 for d in dims):
        raise ValueError("고유공간 차원은 음이 아닌 정수여야 한다")
    if not isinstance(n, (int, np.integer)) or n <= 0:
        raise ValueError("n은 양의 정수여야 한다")
    raise NotImplementedError("TODO-4 is_diagonalizable")


def ode_stability(eigenvalues):
    """TODO-4: ODE 안정성 3분류(실수부 부호). 경계 0은 marginal.

    힌트: 실수부가 양수인 고유값이 하나라도 있으면 unstable,
    전부 음수면 asymptotically_stable, 그 외(0 경계 포함)는
    marginal이다. 수치 오차 허용 폭을 두고 부호를 본다.
    관련 슬라이드: S-25(ODE와 안정성), N-12(모드 분리), S-35.
    """
    if not list(eigenvalues):
        raise ValueError("고유값 목록이 비어 있다")
    raise NotImplementedError("TODO-4 ode_stability")


def spectral_check(A):
    """TODO-4: 대칭 판정 후 부호성 분류. 비대칭이면 ValueError.

    힌트: 대칭행렬 전용 고유값 계산(eigvalsh)으로 부호를 모아
    양·음·0의 존재 조합으로 다섯 분류 중 하나를 고른다.
    관련 슬라이드: S-27A/B(스펙트럼·PCA 전제), N-13(스펙트럼·PCA·SVD), S-35~S-36.
    """
    _validate_symmetric(A)
    raise NotImplementedError("TODO-4 spectral_check")
