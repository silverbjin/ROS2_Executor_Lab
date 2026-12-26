"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch20_ws", "src"))
import rules
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
try:
    rules.quat_normalize([0, 0, 0, 0]); check("영 쿼터니언 정규화 ValueError", False)
except ValueError:
    check("영 쿼터니언 정규화 ValueError", True)
try:
    rules.symmetric_eigenvalues([[1, 2], [0, 1]])
    check("비대칭 symmetric_eigenvalues ValueError", False)
except ValueError:
    check("비대칭 symmetric_eigenvalues ValueError", True)
try:
    rules.matvec([[1, 2]], [1, 2, 3]); check("shape 불일치 ValueError", False)
except ValueError:
    check("shape 불일치 ValueError", True)
S = math.sqrt(2) / 2
check("quat_norm z90=1, normalize [2,0,0,0]=[1,0,0,0]",
      abs(rules.quat_norm([S, 0, 0, S]) - 1) < 1e-9
      and rules.quat_normalize([2, 0, 0, 0]) == [1.0, 0.0, 0.0, 0.0])
check("symmetric_eigenvalues diag(4,1)=[1,4]",
      all(abs(a - b) < 1e-9 for a, b in
          zip(rules.symmetric_eigenvalues([[4, 0], [0, 1]]), [1.0, 4.0])))
check("is_rotation Rz90 True, 반사 det=-1 False",
      rules.is_rotation([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
      and not rules.is_rotation([[0., 1, 0], [1, 0, 0], [0, 0, 1]]))
Q0 = [1., 0, 0, 0]
QZ90 = [S, 0., 0, S]
for fn, args in [(rules.quat_from_axis_angle, ([0, 0, 1], math.pi / 2)),
                 (rules.quat_to_ros2_xyzw, (QZ90,)),
                 (rules.quat_from_ros2_xyzw, ([0., 0, S, S],)),
                 (rules.quat_multiply_wxyz, (QZ90, QZ90)),
                 (rules.quat_conjugate, (QZ90,)),
                 (rules.quat_inverse, (QZ90,)),
                 (rules.rotate_vector, (QZ90, [1, 0, 0])),
                 (rules.quat_to_matrix, (QZ90,)),
                 (rules.matrix_to_axis_angle,
                  ([[0., -1, 0], [1, 0, 0], [0, 0, 1]],)),
                 (rules.slerp, (Q0, QZ90, 0.5)),
                 (rules.nlerp, (Q0, QZ90, 0.5)),
                 (rules.eigen_residual, ([[2., 0], [0, 1]], 2.0, [1, 0])),
                 (rules.is_diagonalizable, ([1, 1], 2)),
                 (rules.ode_stability, ([-1, -2],)),
                 (rules.spectral_check, ([[4., 0], [0, 1]],))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
