"""CH19 데모 검산 (D-01~D-11, E-01~E-05, F-02~F-06) — 강의 공개 예제만.

사용: python3 src/check_demos.py [--numpy-only]
--numpy-only: NumPy 검산만(TODO 완성 전에도 PASS가 정상).
기본: rules.py 대조 항목 추가(TODO-1~4 완성 후 PASS).
변환 표기 규약(D-1): T_AB: B->A, p_A = T_AB * p_B,
합성 T_AC = T_AB * T_BC (오른쪽부터 적용).
"""
import sys

import numpy as np

TOL = 1e-9
results = []


def report(ok, item_id, label, expected="", actual=""):
    results.append(bool(ok))
    if ok:
        print(f"PASS {item_id} {label}")
    else:
        print(f"FAIL {item_id} {label} expected={expected} actual={actual}")


def close(a, b, tol=TOL):
    return np.allclose(np.array(a, dtype=float),
                       np.array(b, dtype=float), atol=tol)


def make_T(R, t):
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


def elim2(eps, dtype, pivot):
    """eps*x+y=1, x+y=2를 지정 정밀도 직접 소거로 푼다(§4.1 절차)."""
    A = np.array([[eps, 1.0], [1.0, 1.0]], dtype=dtype)
    b = np.array([1.0, 2.0], dtype=dtype)
    if pivot and abs(A[1, 0]) > abs(A[0, 0]):
        A[[0, 1]] = A[[1, 0]]
        b[[0, 1]] = b[[1, 0]]
    f = A[1, 0] / A[0, 0]
    A[1] = A[1] - f * A[0]
    b[1] = b[1] - f * b[0]
    y = b[1] / A[1, 1]
    x = (b[0] - A[0, 1] * y) / A[0, 0]
    return np.array([x, y], dtype=np.float64)


def main():
    numpy_only = "--numpy-only" in sys.argv
    Rz90 = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
    Rx90 = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
    T_AB = make_T(Rz90, [1, 0, 0])          # T_AB: B->A
    T_BC = make_T(Rx90, [0, 0, 2])          # T_BC: C->B

    # D-01 동차좌표 점/방향 + 전단 법선
    pt = T_AB @ [1, 0, 0, 1]
    dr = T_AB @ [1, 0, 0, 0]
    A_sh = np.array([[1., 1], [0, 1]])
    naive = A_sh @ [0, 1]
    inv_t = np.linalg.inv(A_sh).T @ [0, 1]
    report(close(pt, [1, 1, 0, 1]) and close(dr, [0, 1, 0, 0])
           and abs(naive @ [1, 0] - 1) < TOL
           and abs(inv_t @ [1, 0]) < TOL,
           "D-01", "점 (1,1,0,1) 방향 (0,1,0,0), 전단 법선 내적 1 대 0")
    # D-02 SE(3) 블록
    report(close(Rz90 @ [1, 0, 0] + [1, 0, 0], [1, 1, 0])
           and abs(np.linalg.det(T_AB) - 1) < TOL
           and close(T_AB[3], [0, 0, 0, 1]),
           "D-02", "블록 p_A=(1,1,0), det T=1, 마지막 행 보존")
    # D-03 합성 체인 고정 수치
    T_AC = T_AB @ T_BC
    report(close(T_AC[:3, :3], [[0, 0, 1], [1, 0, 0], [0, 1, 0]])
           and close(T_AC[:3, 3], [1, 0, 2])
           and close(T_BC @ [1, 0, 0, 1], [1, 0, 2, 1])
           and close(T_AC @ [1, 0, 0, 1], [1, 1, 2, 1]),
           "D-03", "T_AC t=(1,0,2), p_C(1,0,0)->p_B(1,0,2)->p_A(1,1,2)")
    # D-04 역변환 공식
    T_BA = make_T(Rz90.T, -Rz90.T @ [1, 0, 0])
    report(close(-Rz90.T @ [1, 0, 0], [0, 1, 0])
           and close(T_BA, [[0, 1, 0, 0], [-1, 0, 0, 1],
                            [0, 0, 1, 0], [0, 0, 0, 1]])
           and close(T_BA @ T_AB, np.eye(4))
           and close(T_BA, np.linalg.inv(T_AB)),
           "D-04", "-R^T t=(0,1,0), T_BA*T_AB=I, inv와 일치")
    # D-05 해의 세 경우
    def ranks(A, b):
        A = np.array(A, dtype=float)
        return (np.linalg.matrix_rank(A),
                np.linalg.matrix_rank(np.column_stack([A, b])))
    report(close(np.linalg.solve([[2., 1], [1, 3]], [5, 10]), [1, 3])
           and ranks([[2, 1], [1, 3]], [5, 10]) == (2, 2)
           and ranks([[1, 1], [2, 2]], [3, 7]) == (1, 2)
           and ranks([[1, 1], [2, 2]], [3, 6]) == (1, 1),
           "D-05", "유일해 (1,3) rank2=2, 없음 1<2, 무수히 많음 1=1<2")
    # D-06 가우스 소거 (실습 6~7)
    A6 = np.array([[2., 8, 2], [1, 6, 4], [2, 2, 3]])
    b6 = np.array([14., 15, 10])
    report(close(np.linalg.solve(A6, b6), [1, 1, 2])
           and np.linalg.matrix_rank(A6) == 3
           and abs(np.linalg.det(A6) - 40) < 1e-9,
           "D-06", "해 (1,1,2), rank 3, det 40")
    # D-07 피벗팅 재설계 (§4.1 자릿수 임계값)
    eps = 1e-8
    exact = np.array([1 / (1 - eps), (1 - 2 * eps) / (1 - eps)])
    err_no = np.max(np.abs(elim2(eps, np.float32, False) - exact))
    err_pv = np.max(np.abs(elim2(eps, np.float32, True) - exact))
    cond = np.linalg.cond(np.array([[eps, 1.], [1, 1]]))
    report(err_no > 0.5 and err_pv < 1e-6 and err_no / err_pv > 1e5
           and abs(cond - 2.618) < 0.01,
           "D-07", f"float32 무피벗 오차 {err_no:.3g} 대 피벗팅 "
                   f"{err_pv:.3g}, cond {cond:.3f} 악조건 아님")
    # D-08 가역 동치·2x2 역행렬
    A8 = np.array([[3., 1], [2, 2]])
    report(abs(np.linalg.det(A8) - 4) < TOL
           and close(np.linalg.inv(A8), [[0.5, -0.25], [-0.5, 0.75]])
           and close(A8 @ np.linalg.inv(A8), np.eye(2)),
           "D-08", "det 4, A^-1=[[0.5,-0.25],[-0.5,0.75]]")
    # D-09 Cramer·solve 대 inv
    det_x = np.linalg.det([[5., 1], [6, 2]])
    det_y = np.linalg.det([[3., 5], [2, 6]])
    x_solve = np.linalg.solve(A6, b6)
    x_inv = np.linalg.inv(A6) @ b6
    report(abs(det_x - 4) < TOL and abs(det_y - 8) < TOL
           and close([det_x / 4, det_y / 4], [1, 2])
           and close(x_solve, [1, 1, 2]) and close(x_inv, [1, 1, 2]),
           "D-09", "Cramer det_x=4 det_y=8 해 (1,2), solve·inv 모두 (1,1,2)")
    # D-10 최소자승
    xs = np.array([0., 1, 2, 3, 4])
    ys = np.array([1.2, 2.1, 4.4, 4.1, 6.6])
    A10 = np.column_stack([np.ones(5), xs])
    sol, *_ = np.linalg.lstsq(A10, ys, rcond=None)
    resid = ys - A10 @ sol
    pf = np.polyfit(xs, ys, 1)
    A_rd = np.array([[1., 2], [2, 4], [3, 6]])
    sol_rd, *_ = np.linalg.lstsq(A_rd, [1, 2, 3], rcond=None)
    report(close(sol, [1.12, 1.28])
           and close(resid, [0.08, -0.30, 0.72, -0.86, 0.36])
           and abs(resid @ resid - 1.484) < TOL
           and np.max(np.abs(A10.T @ resid)) < TOL
           and close(pf, [1.28, 1.12])
           and close(sol_rd, [0.2, 0.4])
           and np.linalg.matrix_rank(A_rd) == 1,
           "D-10", "a=1.12 b=1.28 잔차제곱합 1.484, polyfit (1.28,1.12), "
                   "rank부족 최소노름 (0.2,0.4)")
    # D-11 포즈 표현 3종 자유도
    report(3 - 0 == 9 - 6 == 4 - 1 == 3,
           "D-11", "자유도 오일러 3-0=행렬 9-6=쿼터니언 4-1=3")
    # E-01 합성 순서
    report(close(T_AC @ [1, 0, 0, 1], [1, 1, 2, 1])
           and not close(T_BC @ T_AB, T_AC),
           "E-01", "정순 T_AB*T_BC 일치, 역순과 다름")
    # E-02 역변환 공식 전제 (신축 변형)
    R_bad = np.diag([2., 1, 1]) @ Rz90
    T_bad = make_T(R_bad, [1, 0, 0])
    formula = make_T(R_bad.T, -R_bad.T @ [1, 0, 0])
    dev = np.max(np.abs(formula @ T_bad - np.eye(4)))
    report(abs(dev - 3.0) < TOL
           and close(np.linalg.inv(T_bad) @ T_bad, np.eye(4)),
           "E-02", f"신축 변형 공식 이탈 최대 {dev:.3g}, 일반 inv는 성립")
    # E-03 피벗팅 정밀도 확장 + 악조건 대조군
    exact20 = np.array([1.0, 1.0])
    e_no64 = np.max(np.abs(elim2(1e-20, np.float64, False) - exact20))
    e_pv64 = np.max(np.abs(elim2(1e-20, np.float64, True) - exact20))
    A_ill = np.array([[1., 1], [1, 1 + 1e-8]])
    x1 = np.linalg.solve(A_ill, [2, 2 + 1e-8])
    x2 = np.linalg.solve(A_ill, [2, 2 + 2e-8])
    report(e_no64 > 0.5 and e_pv64 < 1e-6
           and np.linalg.cond(A_ill) > 1e8
           and close(x1, [1, 1], tol=1e-6) and close(x2, [0, 2], tol=1e-6),
           "E-03", "float64 eps=1e-20 붕괴·회복, 악조건 cond>1e8 민감도 유지")
    # E-04 solve 대 inv 잔차 (방향 판정만)
    r_solve = np.linalg.norm(A6 @ x_solve - b6)
    r_inv = np.linalg.norm(A6 @ x_inv - b6)
    report(close(x_solve, x_inv) and r_solve < 1e-9 and r_inv < 1e-9,
           "E-04", f"잔차 solve {r_solve:.3g} inv {r_inv:.3g} 허용 오차 내")
    # E-05 최소자승 방법·rank·과결정 정확해
    normal = np.linalg.solve(A10.T @ A10, A10.T @ ys)
    A_over = np.array([[1., 0], [0, 1], [1, 1]])
    sol_over, *_ = np.linalg.lstsq(A_over, [1, 2, 3], rcond=None)
    report(close(normal, [1.12, 1.28])
           and abs(np.linalg.cond(A10.T @ A10)
                   - np.linalg.cond(A10) ** 2) < 0.1
           and close(sol_over, [1, 2])
           and np.linalg.norm(A_over @ sol_over - [1, 2, 3]) < TOL,
           "E-05", "정규방정식·lstsq 일치, cond 제곱, 과결정 정확해 (1,2) 잔차 0")
    # F-02 w=0 방향에 병진 적용 오류 재현
    wrong = Rz90 @ [1, 0, 0] + [1, 0, 0]
    report(close(dr[:3], [0, 1, 0]) and close(wrong, [1, 1, 0])
           and not close(dr[:3], wrong),
           "F-02", "방향 정답 (0,1,0) 대 병진 오적용 (1,1,0)")
    # F-03 법선 과잉 일반화 재현
    report(abs(naive @ (A_sh @ [1, 0])) > 0.5
           and abs(inv_t @ (A_sh @ [1, 0])) < TOL,
           "F-03", "전단 법선 순진 변환 직교 깨짐, 역전치 회복")
    # F-04 비직교 R 공식 재현
    report(dev > 0.5, "F-04", "비직교 R 공식 곱 I 이탈 재현")
    # F-05 작은 피벗 붕괴 재현
    report(close(elim2(eps, np.float32, False), [0, 1], tol=1e-6),
           "F-05", "무피벗 float32 해 (0,1) 붕괴 재현")
    # F-06 polyfit 순서·정규방정식 조건수
    report(close(pf, [1.28, 1.12]) and not close(pf, [1.12, 1.28])
           and np.linalg.cond(A10.T @ A10) > np.linalg.cond(A10),
           "F-06", "polyfit (기울기,절편) 순서, 정규방정식 조건수 제곱")

    if not numpy_only:
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import rules
        try:
            T = rules.make_T(Rz90.tolist(), [1, 0, 0])
            ok = (close(rules.apply_T_AB(T, [1, 0, 0], 1), [1, 1, 0])
                  and close(rules.apply_T_AB(T, [1, 0, 0], 0), [0, 1, 0])
                  and close(rules.compose_T_AB_T_BC(
                      T, rules.make_T(Rx90.tolist(), [0, 0, 2])), T_AC)
                  and close(rules.inverse_T_AB(T), T_BA)
                  and rules.classify_solution(
                      [[1, 1], [2, 2]], [3, 6])[0] == "infinite"
                  and close(rules.gauss_eliminate(
                      A6.tolist(), b6.tolist()), [1, 1, 2])
                  and close(rules.least_squares_line(
                      xs.tolist(), ys.tolist()), [1.12, 1.28]))
        except NotImplementedError:
            ok = False
        report(ok, "RULES", "rules.py TODO-1~4 대조")

    print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
