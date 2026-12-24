"""D-01~D-09 NumPy 검산·판정 출력 (강의 공개 예제 수치만).

사용법: python3 src/check_demos.py [--numpy-only]
TODO 완성 전에는 rules 대조 항목이 FAIL로 출력되는 것이 정상이다.
"""
import sys
import numpy as np

results = []


def check(cid, name, ok, expected="", actual=""):
    results.append(ok)
    if ok:
        print(f"PASS {cid} {name}")
    else:
        print(f"FAIL {cid} {name} expected={expected} actual={actual}")


def close(a, b, tol=1e-9):
    return bool(np.allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float), atol=tol))


def main():
    u, v = np.array([2., 1.]), np.array([-1., 3.])
    check("D-01", "벡터 연산·크기", close(u+v, [1, 4]) and close(2*u+v, [3, 5])
          and abs(np.linalg.norm(2*u+v) - np.sqrt(34)) < 1e-9
          and close(np.array([3., 4.]) / 5, [0.6, 0.8]))
    b1, b2, p = np.array([1., 0.]), np.array([1., 1.]), np.array([3., 2.])
    coord = np.linalg.solve(np.column_stack([b1, b2]), p)
    check("D-02", "비직교 기저 좌표", close(coord, [1, 2]) and float(b1 @ b2) == 1.0)
    A = np.array([[2., 1.], [0., 3.]]); x = np.array([1., 2.])
    try:
        np.zeros((2, 3)) @ np.zeros((2, 2)); shape_err = False
    except ValueError:
        shape_err = True
    check("D-03", "행렬 곱=열 선형결합·shape", close(A @ x, [4, 6]) and shape_err)
    A4 = np.array([[1., 2.], [0., 1.]]); B4 = np.array([[0., 1.], [1., 0.]])
    check("D-04", "AB!=BA", close(A4 @ B4, [[2, 1], [1, 0]]) and close(B4 @ A4, [[0, 1], [1, 2]]))
    M = np.array([[1., 2., 0.], [0., 3., 1.], [2., 0., 4.]])
    S, K = (M + M.T) / 2, (M - M.T) / 2
    check("D-05", "대칭+반대칭 분해", close(S, [[1,1,1],[1,3,.5],[1,.5,4]])
          and close(K, [[0,1,-1],[-1,0,.5],[1,-.5,0]]) and close(S + K, M)
          and close((A4 @ B4).T, B4.T @ A4.T))
    a = np.array([1., 2., 3.]); b = np.array([2., 0., 1.])
    skew = np.array([[0.,-3,2],[3,0,-1],[-2,1,0]])
    check("D-06", "[a]x b = a x b", close(skew @ b, [2, 5, -4]) and close(skew @ b, np.cross(a, b)))
    a7 = np.array([1., 2., 2.]); b7 = np.array([2., 0., 1.])
    proj = (a7 @ b7) / (b7 @ b7) * b7
    ang = np.degrees(np.arccos(np.clip(a7 @ b7 / (np.linalg.norm(a7)*np.linalg.norm(b7)), -1, 1)))
    check("D-07", "내적·각도·정사영", float(a7 @ b7) == 4.0 and abs(ang - 53.40) < 0.01
          and close(proj, [1.6, 0, 0.8]) and abs(float((a7 - proj) @ b7)) < 1e-9,
          "53.40", f"{ang:.2f}")
    check("D-08", "외적·법선·넓이", close(np.cross(a7, b7), [2, 3, -4])
          and close(np.cross([1,0,0],[0,1,0]), [0,0,1])
          and close(np.cross([1,0,0],[0,1,1]), [0,-1,1]))
    V = np.array([[1.,0,1],[0,1,1],[1,1,2]])
    check("D-09", "종속·rank 2", np.linalg.matrix_rank(V) == 2
          and close(V[0] + V[1], V[2]))
    # 경계·실험 판정
    check("E-02", "내적·외적 0 조건 경계",
          float(a7 @ np.array([2.,-1,0])) == 0.0
          and close(np.cross(a7, 2*a7), [0,0,0]) and float(a7 @ (2*a7)) == 18.0
          and float(a7 @ np.zeros(3)) == 0.0 and close(np.cross(a7, np.zeros(3)), [0,0,0]))
    cases = [([[1,1],[1,1]],[1,2],1,2), ([[1,1],[1,-1]],[3,1],2,2), ([[1,1],[2,2]],[1,2],1,1)]
    ok = all(np.linalg.matrix_rank(np.array(A_,float)) == ra and
             np.linalg.matrix_rank(np.column_stack([A_,b_]).astype(float)) == rab
             for A_, b_, ra, rab in cases)
    check("E-04", "rank 해 판정 3경우", ok)
    if "--numpy-only" not in sys.argv:
        import rules
        try:
            ok = (rules.dot([1,2,2],[2,0,1]) == 4
                  and rules.cross([1,2,2],[2,0,1]) == [2,3,-4]
                  and abs(rules.angle_deg([1,2,2],[2,0,1]) - 53.40) < 0.01
                  and rules.classify_solution([[1,1],[1,-1]],[3,1]) == "unique")
            check("RULES", "rules.py 대조 (TODO 완성 후 PASS)", ok)
        except NotImplementedError as e:
            check("RULES", "rules.py 대조 (TODO 완성 전 FAIL 정상)", False, "완성", str(e))
    n_pass = sum(results); n_fail = len(results) - n_pass
    print(f"RESULT PASS={n_pass} FAIL={n_fail}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
