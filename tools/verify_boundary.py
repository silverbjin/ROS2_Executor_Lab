"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch20_ws", "src"))
import numpy as np
import axis_angle as AA
import eigen_lab as EL
import quaternion as Q
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
S = math.sqrt(2) / 2
Q0 = [1., 0, 0, 0]; QZ = [S, 0, 0, S]
for name, fn in [
    ("영축 인코딩 ValueError", lambda: Q.quat_from_axis_angle([0, 0, 0], 1.0)),
    ("축 shape ValueError", lambda: Q.quat_from_axis_angle([0, 0], 1.0)),
    ("각 NaN ValueError", lambda: Q.quat_from_axis_angle([0, 0, 1], float("nan"))),
    ("쿼터니언 shape ValueError", lambda: Q.quat_multiply_wxyz([1, 0, 0], Q0)),
    ("쿼터니언 NaN ValueError", lambda: Q.quat_conjugate([np.nan, 0, 0, 0])),
    ("영 쿼터니언 역원 ValueError", lambda: Q.quat_inverse([0., 0, 0, 0])),
    ("영 쿼터니언 정규화 ValueError", lambda: Q.quat_normalize([0., 0, 0, 0])),
    ("ROS2 shape ValueError", lambda: Q.quat_from_ros2_xyzw([0, 0, 1])),
    ("벡터 shape ValueError", lambda: Q.rotate_vector(Q0, [1., 0])),
    ("slerp t 범위 ValueError", lambda: Q.slerp(Q0, QZ, 1.5)),
    ("nlerp t 범위 ValueError", lambda: Q.nlerp(Q0, QZ, -0.1)),
    ("영 고유벡터 ValueError", lambda: EL.eigen_residual([[4., 1], [2, 3]], 5, [0, 0])),
    ("잔차 v shape ValueError", lambda: EL.eigen_residual(np.eye(2), 1, [1, 0, 0])),
    ("비대칭 스펙트럼 ValueError", lambda: EL.spectral_check([[4., 1], [2, 3]])),
    ("고유값 빈 목록 ValueError", lambda: EL.ode_stability([])),
    ("차원 음수 ValueError", lambda: EL.is_diagonalizable([-1], 2)),
    ("반사 축 복원 ValueError", lambda: AA.axis_angle_from_rotation(np.diag([1., 1, -1]))),
    ("스케일 축 복원 ValueError", lambda: AA.axis_angle_from_rotation(2 * np.eye(3))),
    ("R shape ValueError", lambda: AA.axis_angle_from_rotation(np.eye(2))),
    ("영축 쿼터니언 생성 ValueError", lambda: AA.quaternion_from_axis_angle([0, 0, 0], 1.0)),
]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
    except Exception:
        check(name, False)
for name, fn in [
    ("quat_from_axis_angle", lambda: Q.quat_from_axis_angle([0, 0, 1], math.pi / 2)),
    ("quat_to_ros2_xyzw", lambda: Q.quat_to_ros2_xyzw(QZ)),
    ("quat_from_ros2_xyzw", lambda: Q.quat_from_ros2_xyzw([0, 0, S, S])),
    ("quat_multiply_wxyz", lambda: Q.quat_multiply_wxyz(QZ, Q0)),
    ("quat_conjugate", lambda: Q.quat_conjugate(QZ)),
    ("quat_inverse", lambda: Q.quat_inverse(QZ)),
    ("rotate_vector", lambda: Q.rotate_vector(QZ, [1., 0, 0])),
    ("quat_to_matrix", lambda: Q.quat_to_matrix(QZ)),
    ("nlerp", lambda: Q.nlerp(Q0, QZ, 0.5)),
    ("slerp", lambda: Q.slerp(Q0, QZ, 0.5)),
    ("eigen_residual", lambda: EL.eigen_residual([[4., 1], [2, 3]], 5, [1, 1])),
    ("is_diagonalizable", lambda: EL.is_diagonalizable([1, 1], 2)),
    ("ode_stability", lambda: EL.ode_stability([-1, -2])),
    ("spectral_check", lambda: EL.spectral_check([[2., 1], [1, 2]])),
    ("axis_angle_from_rotation", lambda: AA.axis_angle_from_rotation(np.eye(3))),
    ("quaternion_from_axis_angle", lambda: AA.quaternion_from_axis_angle([0, 0, 1], 1.0)),
]:
    try:
        fn(); check(f"Starter 스텁 {name}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {name}", True)
    except Exception:
        check(f"Starter 스텁 {name}", False)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
