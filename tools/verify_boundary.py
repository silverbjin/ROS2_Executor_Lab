"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch19_ws", "src"))
import numpy as np
import coordinate_chain as C
import transform as T
from rotation import rot_z
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
E4 = np.eye(4)
for name, fn in [
    ("스케일 R ValueError", lambda: T.make_T(2 * np.eye(3), (0, 0, 0))),
    ("전단 R ValueError", lambda: T.make_T([[1., .5, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("R shape ValueError", lambda: T.make_T(np.eye(2, 3), (0, 0, 0))),
    ("t shape ValueError", lambda: T.make_T(np.eye(3), (0, 0))),
    ("NaN R ValueError", lambda: T.make_T([[np.nan, 0, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("inf t ValueError", lambda: T.make_T(np.eye(3), (np.inf, 0, 0))),
    ("마지막 행 ValueError", lambda: T.inv_T(np.diag([1., 1, 1, 2]))),
    ("스케일 블록 ValueError", lambda: T.inv_T(np.diag([2., 2, 2, 1]))),
    ("T shape ValueError", lambda: T.inv_T(np.eye(3))),
    ("gauss A shape ValueError", lambda: T.naive_gauss([[1., 2]], [1.])),
    ("gauss b shape ValueError", lambda: T.naive_gauss([[1., 0], [0, 1]], [1.])),
    ("gauss NaN ValueError", lambda: T.naive_gauss([[np.nan, 0], [0, 1]], [1., 1])),
    ("점 shape ValueError", lambda: C.camera_point_to_base([1., 2], E4)),
    ("점 NaN ValueError", lambda: C.camera_point_to_base([np.nan, 0, 0], E4)),
    ("점군 shape ValueError", lambda: C.camera_points_to_base([1., 2, 3], E4)),
    ("점군 inf ValueError", lambda: C.camera_points_to_base([[np.inf, 0, 0]], E4)),
    ("체인 T shape ValueError", lambda: C.camera_point_to_base([0., 0, 0], np.eye(3))),
    ("체인 스케일 블록 ValueError", lambda: C.compose_chain(np.diag([2., 2, 2, 1]), E4)),
]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
    except Exception:
        check(name, False)
for name, fn in [
    ("make_T", lambda: T.make_T(rot_z(math.pi / 2), (1, 0, 0))),
    ("inv_T", lambda: T.inv_T(E4)),
    ("naive_gauss", lambda: T.naive_gauss([[2., 1], [1, 3]], [5., 10])),
    ("compose_chain", lambda: C.compose_chain(E4, E4)),
    ("camera_point_to_base", lambda: C.camera_point_to_base([0., 0, 0], E4)),
    ("camera_points_to_base", lambda: C.camera_points_to_base([[0., 0, 0]], E4)),
    ("camera_direction_to_base", lambda: C.camera_direction_to_base([1., 0, 0], E4)),
]:
    try:
        fn(); check(f"Starter 스텁 {name}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {name}", True)
    except Exception:
        check(f"Starter 스텁 {name}", False)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
