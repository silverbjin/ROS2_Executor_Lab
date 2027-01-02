"""제공 완성 모듈: 회전 행렬 (CH18 통합판 규약 재사용).

규약: 능동 열벡터 R @ p, 오른손 규칙, 합성은 오른쪽 먼저 적용,
오일러 ZYX euler_zyx(yaw,pitch,roll)=Rz @ Ry @ Rx. 각도 라디안.
쿼터니언 성분 순서는 (w,x,y,z)이며 ROS 2·scipy (x,y,z,w)와 다르다.
관련: CH18 회전 행렬, CH20 쿼터니언.
"""

import math
import numpy as np


def _angle(theta, name="theta"):
    if isinstance(theta, bool) or isinstance(theta, (str, bytes, complex)):
        raise TypeError(f"{name}은 스칼라 실수(라디안)여야 한다")
    if isinstance(theta, np.ndarray):
        raise ValueError(f"{name}은 스칼라여야 한다: shape {theta.shape}")
    try:
        t = float(theta)
    except (TypeError, ValueError) as e:
        raise TypeError(f"{name}은 스칼라 실수여야 한다") from e
    if not math.isfinite(t):
        raise ValueError(f"{name}은 유한값이어야 한다")
    return t


def rot_x(theta):
    """x축 능동 회전. 앵커 Rx(90도) e_y=e_z."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def rot_y(theta):
    """y축 능동 회전. 앵커 Ry(90도) e_z=e_x, e_x=-e_z."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def rot_z(theta):
    """z축 능동 회전. 앵커 Rz(90도) e_x=e_y."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def euler_zyx(yaw, pitch, roll):
    """Rz(yaw) @ Ry(pitch) @ Rx(roll), 오른쪽 먼저 적용."""
    return rot_z(yaw) @ rot_y(pitch) @ rot_x(roll)


def is_rotation_matrix(R, atol=1e-9):
    """직교성과 det=+1을 함께 검사한다(CH18)."""
    A = np.asarray(R, dtype=float)
    if A.shape != (3, 3) or not np.all(np.isfinite(A)):
        return False
    return bool(
        np.allclose(A @ A.T, np.eye(3), atol=atol)
        and np.isclose(np.linalg.det(A), 1.0, atol=atol)
    )


def quat_from_axis_angle(axis, theta):
    """축-각을 (w,x,y,z) 단위 쿼터니언으로 변환한다(CH20 반각)."""
    a = np.asarray(axis, dtype=float)
    if a.shape != (3,) or not np.all(np.isfinite(a)):
        raise ValueError("axis shape는 (3,) 유한값이어야 한다")
    n = np.linalg.norm(a)
    if n == 0:
        raise ValueError("axis는 영벡터일 수 없다")
    t = _angle(theta)
    a = a / n
    return np.concatenate([[math.cos(t / 2)], math.sin(t / 2) * a])


def quat_to_matrix(q_wxyz):
    """(w,x,y,z) 단위 쿼터니언을 회전 행렬로 변환한다(CH20)."""
    q = np.asarray(q_wxyz, dtype=float)
    if q.shape != (4,) or not np.all(np.isfinite(q)):
        raise ValueError("q shape는 (4,) 유한값이어야 한다")
    n = np.linalg.norm(q)
    if n == 0:
        raise ValueError("q는 영벡터일 수 없다")
    w, x, y, z = q / n
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )
