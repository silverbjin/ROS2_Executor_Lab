"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch24_ws", "src"))
import numpy as np
import coordinate_chain as C
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
T = np.eye(4)
for name, fn in [
    ("점 shape ValueError", lambda: C.camera_point_to_base([1., 2], T)),
    ("점 NaN ValueError", lambda: C.camera_point_to_base([np.nan, 0, 0], T)),
    ("점군 shape ValueError", lambda: C.camera_points_to_base([1., 2, 3], T)),
    ("점군 inf ValueError", lambda: C.camera_points_to_base([[np.inf, 0, 0]], T)),
    ("T shape ValueError", lambda: C.camera_point_to_base([0., 0, 0], np.eye(3))),
    ("마지막 행 ValueError", lambda: C.compose_chain(np.diag([1., 1, 1, 2]), T)),
    ("스케일 블록 ValueError", lambda: C.compose_chain(np.diag([2., 2, 2, 1]), T)),
    ("반사 회전검증 ValueError", lambda: C.axis_angle_from_rotation(np.diag([1., 1, -1]))),
    ("스케일 회전검증 ValueError", lambda: C.axis_angle_from_rotation(2 * np.eye(3))),
    ("R shape ValueError", lambda: C.axis_angle_from_rotation(np.eye(2, 3))),
    ("축 0 theta!=0 ValueError", lambda: C.quaternion_from_axis_angle([0., 0, 0], 1.0)),
    ("theta inf ValueError", lambda: C.quaternion_from_axis_angle([0., 0, 1], math.inf)),
]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
    except Exception:
        check(name, False)
for name, fn in [
    ("compose_chain", lambda: C.compose_chain(T, T)),
    ("camera_point_to_base", lambda: C.camera_point_to_base([0., 0, 0], T)),
    ("camera_points_to_base", lambda: C.camera_points_to_base([[0., 0, 0]], T)),
    ("camera_direction_to_base", lambda: C.camera_direction_to_base([1., 0, 0], T)),
    ("axis_angle_from_rotation", lambda: C.axis_angle_from_rotation(np.eye(3))),
    ("quaternion_from_axis_angle", lambda: C.quaternion_from_axis_angle([0., 0, 1], 1.0)),
]:
    try:
        fn(); check(f"Starter 스텁 {name}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {name}", True)
    except Exception:
        check(f"Starter 스텁 {name}", False)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
