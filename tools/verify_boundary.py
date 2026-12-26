"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch22_ws", "src"))
import numpy as np
import rotation as R
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
for name, fn, exc in [
    ("배열 각도 ValueError", lambda: R.rot_x(np.array([0.1, 0.2])), ValueError),
    ("NaN 각도 ValueError", lambda: R.rot_y(float("nan")), ValueError),
    ("inf 각도 ValueError", lambda: R.rot_z(float("inf")), ValueError),
    ("문자열 각도 TypeError", lambda: R.rot_x("0.3"), TypeError),
    ("euler NaN ValueError", lambda: R.euler_zyx(0, float("nan"), 0), ValueError),
    ("is_rotation shape ValueError", lambda: R.is_rotation_matrix(np.eye(2)), ValueError),
    ("gram_schmidt shape ValueError", lambda: R.gram_schmidt(np.eye(2)), ValueError),
    ("gram_schmidt eps 음수 ValueError", lambda: R.gram_schmidt(np.eye(3), eps=-1), ValueError),
    ("rot_axis shape ValueError", lambda: R.rot_axis([0, 0], 0.3), ValueError),
    ("rot_axis NaN 각도 ValueError", lambda: R.rot_axis([0, 0, 1], float("nan")), ValueError),
]:
    try:
        fn(); check(name, False)
    except exc:
        check(name, True)
    except Exception:
        check(name, False)
for fn, args in [(R.rot_x, (0.3,)), (R.rot_y, (0.3,)), (R.rot_z, (0.3,)),
                 (R.euler_zyx, (0.1, 0.2, 0.3)),
                 (R.is_rotation_matrix, (np.eye(3),)),
                 (R.gram_schmidt, (np.eye(3),)),
                 (R.rot_axis, ([0, 0, 1], 0.3))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
