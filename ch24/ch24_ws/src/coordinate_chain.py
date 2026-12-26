"""CH24 좌표 변환 체인 모듈 골격 (Starter).

규약(P03 §4): T_AB = "B의 점을 A로", p_base = T_base_link @
T_link_cam @ p_cam (오른쪽 먼저 적용). 예시 p_cam은 x 전방·z 상방
예시 규약이며 ROS 카메라 광학 프레임(z 전방·x 우측·y 하방)과
다르다. 미리 합성은 정적 전제이며 관절 이동 시 갱신·시간 동기화가
필요하다. 점 w=1, 방향 w=0(병진 미적용). 법선은 공변 벡터라
강체 변환에선 w=0 방향과 같지만 일반 아핀에선 역전치가 필요하다.
입력 계약 위반은 NaN 반환이 아니라 ValueError다.
"""
import math

import numpy as np


def _as_float_array(M, name):
    try:
        A = np.array(M, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 배열이어야 한다") from e
    if not np.all(np.isfinite(A)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return A


def _check_orth(R, orth_atol, name="R"):
    err = float(np.linalg.norm(R @ R.T - np.eye(3)))
    if err > orth_atol:
        raise ValueError(
            f"{name}이 직교 행렬이 아니다: ||RR^T-I||={err:.3e} > orth_atol={orth_atol:.1e} "
            "(float64 계약: float32로 만든 회전은 orth_atol을 키워야 한다)")


def _validate_transform(T, name="T", orth_atol=1e-8):
    T = _as_float_array(T, name)
    if T.shape != (4, 4):
        raise ValueError(f"{name} shape는 (4,4)이어야 한다: {T.shape}")
    if not np.allclose(T[3], [0, 0, 0, 1], atol=1e-9):
        raise ValueError(f"{name} 마지막 행은 [0 0 0 1]이어야 한다: {T[3]}")
    _check_orth(T[:3, :3], orth_atol, f"{name}의 R 블록")
    return T


def _validate_point(p, name="p"):
    p = _as_float_array(p, name)
    if p.shape != (3,):
        raise ValueError(f"{name} shape는 (3,)이어야 한다: {p.shape}")
    return p


def _validate_points(pts, name="pts"):
    pts = _as_float_array(pts, name)
    if pts.ndim != 2 or pts.shape[1] != 3:
        raise ValueError(f"{name} shape는 (N,3)이어야 한다: {pts.shape} "
                         "(단일 점 (3,)은 camera_point_to_base를 쓴다)")
    return pts


def _validate_rotation(R, orth_atol=1e-8):
    R = _as_float_array(R, "R")
    if R.shape != (3, 3):
        raise ValueError(f"R shape는 (3,3)이어야 한다: {R.shape}")
    _check_orth(R, orth_atol)
    det = float(np.linalg.det(R))
    if abs(det - 1.0) > 1e-8:
        raise ValueError(f"R은 회전이 아니다: det={det:.6f} (반사·스케일 거부)")
    return R


def compose_chain(T_base_link, T_link_cam):
    """TODO-1: T_base_cam = T_base_link @ T_link_cam을 반환한다.

    두 변환의 shape·유한성·마지막 행·R 블록 직교성 검증은 헬퍼가
    수행한다. 트리 경로에서 방향이 반대인 구간은 inv_T를 넣고,
    역방향 합성은 순서가 뒤집힌다(inv(T1@T2)=inv(T2)@inv(T1)).
    """
    T_base_link = _validate_transform(T_base_link, "T_base_link")
    T_link_cam = _validate_transform(T_link_cam, "T_link_cam")
    raise NotImplementedError("TODO-1 compose_chain")


def camera_point_to_base(p_cam, T_base_cam):
    """TODO-1: 점 p_cam (3,)을 base 좌표로 변환한다 (w=1).

    변환을 인자로 받아 전역 상태·정의 순서에 의존하지 않는다.
    """
    p_cam = _validate_point(p_cam, "p_cam")
    T_base_cam = _validate_transform(T_base_cam, "T_base_cam")
    raise NotImplementedError("TODO-1 camera_point_to_base")


def camera_points_to_base(pts_cam, T_base_cam):
    """TODO-2: 점군 (N,3)을 벡터화 변환한다. 빈 점군 (0,3) 허용."""
    pts_cam = _validate_points(pts_cam, "pts_cam")
    T_base_cam = _validate_transform(T_base_cam, "T_base_cam")
    raise NotImplementedError("TODO-2 camera_points_to_base")


def camera_direction_to_base(d_cam, T_base_cam):
    """TODO-2: 방향 d_cam (3,)을 w=0으로 변환한다 (병진 미적용)."""
    d_cam = _validate_point(d_cam, "d_cam")
    T_base_cam = _validate_transform(T_base_cam, "T_base_cam")
    raise NotImplementedError("TODO-2 camera_direction_to_base")


def axis_angle_from_rotation(R, orth_atol=1e-8):
    """TODO-3: 회전 R에서 (axis, theta)를 복원한다.

    복원 전 회전 검증(직교성+det=+1)은 헬퍼가 수행한다.
    theta=arccos(clip((trace-1)/2,-1,1)) 라디안 [0,pi], 축은
    고유값 1의 고유벡터로 구하고 sin(theta)>1e-8이면 반대칭 부분
    vee(R-R^T)=2sin(theta)n과의 내적 부호로 축 부호를 확정한다.
    theta<1e-8이면 축 미정의로 (0,0,0)을 반환하고, theta=180도
    근처에서는 축 부호 임의 허용으로 재구성으로만 판정한다.
    R@axis 검증은 양쪽 부호 모두 통과해 부호 확정 근거가 아니다.
    """
    R = _validate_rotation(R, orth_atol)
    raise NotImplementedError("TODO-3 axis_angle_from_rotation")


def quaternion_from_axis_angle(axis, theta):
    """TODO-4: 축-각에서 쿼터니언 (w,x,y,z)를 만든다.

    theta=0이면 axis가 (0,0,0)이어도 (1,0,0,0)을 반환한다.
    theta!=0이면 axis 노름>0을 요구하고 정규화한다. 표기는
    (w,x,y,z) 의무이며 scipy·ROS2 (x,y,z,w) 대응은 변환 지점마다
    명시한다. 부호 반대(q와 -q)는 이중 피복이며 축만 뒤집기와
    다르다.
    """
    axis = _validate_point(axis, "axis")
    if isinstance(theta, bool) or isinstance(theta, (str, bytes, complex)):
        raise TypeError("theta는 스칼라 실수(라디안)여야 한다")
    if isinstance(theta, np.ndarray):
        raise ValueError(f"theta는 스칼라여야 한다: shape {theta.shape}")
    try:
        theta = float(theta)
    except (TypeError, ValueError) as e:
        raise TypeError("theta는 스칼라 실수(라디안)여야 한다") from e
    if not math.isfinite(theta):
        raise ValueError(f"theta는 유한값이어야 한다: {theta}")
    if theta != 0.0 and float(np.linalg.norm(axis)) == 0.0:
        raise ValueError("theta!=0이면 axis 노름이 0보다 커야 한다")
    raise NotImplementedError("TODO-4 quaternion_from_axis_angle")
