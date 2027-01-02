"""마일스톤 3 TODO: 물체 자세 추정 (CH27).

관련: CH18 det=1, CH19 포즈 표현, CH20 고유값·SVD·PCA 구분.
점군은 (N,3) 행벡터 배열로 다룬다.
"""

import numpy as np


def _points(P, name):
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or P.shape[1] != 3 or len(P) < 3 or not np.all(np.isfinite(P)):
        raise ValueError(f"{name} shape는 (N,3), N>=3 유한값이어야 한다")
    return P


def pca_axes(points):
    """TODO-1: PCA 주축을 반환하라. (중심 (3,), 축 (3,3) 행=주축, 고유값 (3,) 내림차순)

    힌트: 중심화 후 공분산의 고유분해 또는 SVD 중 하나를 쓰고,
    고유값이 큰 순서로 정렬한다. 축 부호는 임의임을 기록하라.
    관련 슬라이드: CH20 고유값·고유벡터, N-13 스펙트럼·PCA·SVD 구분.
    """
    _points(points, "points")
    raise NotImplementedError("TODO-1 pca_axes")


def kabsch(P, Q):
    """TODO-2: P를 Q에 정합하는 R,t를 반환하라. Q approx P@R.T+t, det(R)=+1.

    힌트: 두 점군을 각각 중심화하고 교차공분산 SVD 뒤 반사
    (det=-1)를 마지막 축 부호로 방지한다. 행벡터 규약을 적어라.
    관련 슬라이드: CH18 det=1, CH20 SVD, CH27 Kabsch 절차.
    """
    _points(P, "P")
    _points(Q, "Q")
    raise NotImplementedError("TODO-2 kabsch")


def rotation_error_deg(R_est, R_true):
    """TODO-3: 두 회전 사이 각도 오차(도)를 반환하라.

    힌트: 상대 회전의 대각합과 회전각 관계(CH18 축-각)를 쓰고
    arccos 입력을 [-1,1]로 자른다.
    관련 슬라이드: CH18 회전각, CH20 축 복원 경계.
    """
    raise NotImplementedError("TODO-3 rotation_error_deg")


def fit_plane_lstsq(points):
    """TODO-4: z=ax+by+c 평면을 최소제곱으로 피팅하라. (a,b,c), 잔차 (N,) 반환.

    힌트: 설계 행렬 [x y 1]과 np.linalg.lstsq를 쓴다. 수직 평면은
    이 형태의 한계임을 기록하라.
    관련 슬라이드: CH17 선형연립방정식, CH27 최소제곱 평면.
    """
    _points(points, "points")
    raise NotImplementedError("TODO-4 fit_plane_lstsq")


def remove_outliers(points, threshold):
    """TODO-5: 평면 잔차 절댓값이 threshold 이하인 점만 남겨라.

    힌트: fit_plane_lstsq 잔차로 마스크를 만든다. 제거 전후 개수를
    노트북에 기록하라.
    관련 슬라이드: CH27 이상치 제거와 한계.
    """
    _points(points, "points")
    raise NotImplementedError("TODO-5 remove_outliers")
