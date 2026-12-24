"""CH17 벡터·행렬 판정 로직 (순수 파이썬, NumPy 비의존).

경계 계약(P03 데모 설계 §4):
- 차원/shape 불일치는 ValueError. 잘라내거나 채우지 않는다.
- 외적은 3차원 입력만 받는다.
- 영벡터와의 각도·영벡터 방향 정사영은 ValueError.
- arccos 입력은 [-1, 1]로 clip한다.
"""
import math
from fractions import Fraction


def _check_same_dim(a, b):
    if len(a) != len(b):
        raise ValueError(f"차원 불일치: {len(a)} vs {len(b)}")


def add(a, b):
    _check_same_dim(a, b)
    return [x + y for x, y in zip(a, b)]


def scale(c, a):
    return [c * x for x in a]


def transpose(m):
    return [list(row) for row in zip(*m)]


def matvec(m, x):
    if any(len(row) != len(x) for row in m):
        raise ValueError("shape 불일치: 행렬 열 수와 벡터 차원이 다르다")
    return [sum(r * v for r, v in zip(row, x)) for row in m]


def matmul(a_mat, b_mat):
    if len(a_mat[0]) != len(b_mat):
        raise ValueError("shape 불일치: 안쪽 차원이 다르다")
    bt = transpose(b_mat)
    return [[sum(r * v for r, v in zip(row, col)) for col in bt] for row in a_mat]

# TODO-1: dot, cross, norm 구현 (차원 불일치·3차원 아닌 외적은 ValueError)
def dot(a, b):
    raise NotImplementedError("TODO-1")


def cross(a, b):
    raise NotImplementedError("TODO-1")


def norm(a):
    raise NotImplementedError("TODO-1")


def unit(a):
    raise NotImplementedError("TODO-1")


# TODO-2: angle_deg, projection 구현 (영벡터 ValueError, arccos clip)
def angle_deg(a, b):
    raise NotImplementedError("TODO-2")


def projection(a, b):
    """a를 b 방향으로 정사영한 벡터를 반환한다."""
    raise NotImplementedError("TODO-2")


# TODO-3: skew([a]x 반대칭행렬), decompose(대칭+반대칭 분해) 구현
def skew(a):
    raise NotImplementedError("TODO-3")


def decompose(m):
    """(S, K) 반환: S=1/2(M+M^T), K=1/2(M-M^T)."""
    raise NotImplementedError("TODO-3")


# TODO-4: rank 판정과 classify_solution(A, b) 구현 (P03 §4 판정표)
def rank(m):
    raise NotImplementedError("TODO-4")


def classify_solution(a_mat, b):
    """'none' | 'unique' | 'infinite' 중 하나를 반환한다."""
    raise NotImplementedError("TODO-4")
