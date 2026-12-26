"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch17_ws", "src"))
import vectors as V
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
A = [1, 2, 2]; B = [2, 0, 1]
for name, fn in [
    ("shape (3,) 위반 ValueError", lambda: V.unit_vector([1, 2])),
    ("비유한값 ValueError", lambda: V.unit_vector([1, float("nan"), 0])),
    ("eps 음수 ValueError", lambda: V.unit_vector(A, eps=-1)),
    ("angle shape ValueError", lambda: V.angle_deg([1, 2], B)),
    ("project shape ValueError", lambda: V.project(A, [1, 2])),
    ("skew shape ValueError", lambda: V.skew([1, 2])),
    ("plane_normal shape ValueError",
     lambda: V.plane_normal([0, 0], [1, 0, 0], [0, 1, 0])),
]:
    try:
        fn(); check(name, False)
    except ValueError:
        check(name, True)
    except Exception:
        check(name, False)
for fn, args in [(V.unit_vector, (A,)), (V.angle_deg, (A, B)),
                 (V.project, (A, B)), (V.skew, (A,)),
                 (V.plane_normal, ([0, 0, 0], [1, 0, 0], [0, 1, 0])),
                 (V.rank_report, ([[1, 0], [0, 1]],))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
    except Exception:
        check(f"Starter 스텁 {fn.__name__}", False)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
