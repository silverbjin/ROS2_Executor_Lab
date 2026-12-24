"""CH18 데모 검산 (D-01~D-10, E-03~E-05, F-02~F-06) — 강의 공개 예제만.

사용: python3 src/check_demos.py [--numpy-only]
--numpy-only: NumPy 검산만(TODO 완성 전에도 PASS가 정상).
기본: rules.py 대조 항목 추가(TODO-1~4 완성 후 PASS).
오일러 각은 ZYX 규약 R=Rz(yaw)·Ry(pitch)·Rx(roll), 단위 도(°).
"""
import math
import sys

import numpy as np

TOL = 1e-9
results = []


def report(ok, item_id, label, expected="", actual=""):
    results.append(ok)
    if ok:
        print(f"PASS {item_id} {label}")
    else:
        print(f"FAIL {item_id} {label} expected={expected} actual={actual}")


def close(a, b, tol=TOL):
    return np.allclose(np.array(a, dtype=float), np.array(b, dtype=float), atol=tol)


def Rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=float)


def Ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=float)


def Rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)


def R2(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s], [s, c]])


def euler_zyx(roll, pitch, yaw):
    return Rz(yaw) @ Ry(pitch) @ Rx(roll)


def main():
    numpy_only = "--numpy-only" in sys.argv

    # D-01 선형변환·열=기저 상
    A = np.array([[2., 1], [0, 3]])
    report(close(A @ [1, 0], [2, 0]) and close(A @ [0, 1], [1, 3])
           and close(A @ [1, 2], [4, 6]), "D-01", "열=기저 상 A(1,2)=(4,6)")
    # D-02 대표 변환·반사
    refl = np.array([[0., 1], [1, 0]])
    report(abs(np.linalg.det(refl) + 1) < TOL
           and abs(np.linalg.det(np.diag([2., 3])) - 6) < TOL
           and abs(np.linalg.det([[1., 2], [0, 1]]) - 1) < TOL,
           "D-02", "반사 det=-1, 신축 det=6, 전단 det=1")
    # D-03 2D 회전·합성=각 덧셈
    report(close(R2(90) @ [1, 0], [0, 1]) and close(R2(30) @ R2(30), R2(60)),
           "D-03", "R(90)(1,0)=(0,1), R(30)^2=R(60)")
    # D-04 3D 축별 회전·능동/수동
    report(close(Rx(90) @ [0, 1, 0], [0, 0, 1])
           and close(Rx(90).T @ [0, 1, 0], [0, 0, -1])
           and close(Rz(30).T @ Rz(30), np.eye(3))
           and abs(np.linalg.det(Rz(30)) - 1) < TOL,
           "D-04", "능동 (0,0,1) 대 수동 (0,0,-1), Rz(30) 직교·det=1")
    # D-05 행렬식 기하 의미
    B = np.array([[2., 1], [1, 3]])
    C = np.array([[1., 2], [0, 1]])
    report(abs(np.linalg.det(B) - 5) < TOL
           and abs(np.linalg.det([[2., 1], [1, 0.5]])) < TOL
           and abs(np.linalg.det(B @ C) - np.linalg.det(B) * np.linalg.det(C)) < TOL,
           "D-05", "det=5 넓이 5배, det=0 변형, det(AB)=detA detB")
    # D-06 2링크 특이점
    def jac(l1, l2, t1, t2):
        a, b = math.radians(t1), math.radians(t1 + t2)
        return np.array([[-l1 * math.sin(a) - l2 * math.sin(b), -l2 * math.sin(b)],
                         [l1 * math.cos(a) + l2 * math.cos(b), l2 * math.cos(b)]])
    report(abs(np.linalg.det(jac(2, 1, 30, 90)) - 2) < TOL
           and abs(np.linalg.det(jac(2, 1, 30, 0))) < TOL
           and np.linalg.matrix_rank(jac(2, 1, 30, 0)) == 1,
           "D-06", "detJ=2 (θ2=90°), detJ=0·rank1 (θ2=0°)")
    # D-07 직교 두 조건·det=-1 반사
    report(close(refl.T @ refl, np.eye(2)) and np.linalg.det(refl) < 0
           and close(R2(30).T @ R2(30), np.eye(2)) and np.linalg.det(R2(30)) > 0
           and close(R2(30) @ R2(45), R2(45) @ R2(30)),
           "D-07", "반사 det=-1 회전 아님, R(30) det=+1, 2D 교환 성립")
    # D-08 Gram-Schmidt
    v1, v2 = np.array([3., 1]), np.array([1., 2])
    u1 = v1 / np.linalg.norm(v1)
    w2 = v2 - (v2 @ u1) * u1
    u2 = w2 / np.linalg.norm(w2)
    report(close(u1, np.array([3, 1]) / math.sqrt(10))
           and close(w2, [-0.5, 1.5]) and abs(u1 @ u2) < TOL
           and abs(np.linalg.det(np.column_stack([u1, u2])) - 1) < TOL,
           "D-08", "u1=(3,1)/√10, w2=(-1/2,3/2), 내적 0, det=+1")
    # D-09 합성 순서 의존성
    report(close(Ry(90) @ Rz(90), [[0, 0, 1], [1, 0, 0], [0, 1, 0]])
           and close(Rz(90) @ Ry(90), [[0, -1, 0], [0, 0, 1], [-1, 0, 0]]),
           "D-09", "RyRz≠RzRy (E-01)")
    # D-10 오일러 ZYX·짐벌락
    s3 = math.sqrt(3) / 2
    expected = [[0, 0.5, s3], [0, s3, -0.5], [-1, 0, 0]]
    report(close(euler_zyx(30, 90, 0), expected)
           and close(euler_zyx(0, 90, -30), expected)
           and close(euler_zyx(30, -90, 0), euler_zyx(0, -90, 30)),
           "D-10", "pitch=90° roll−yaw, pitch=−90° roll+yaw만으로 결정")
    # E-03 비정방 자코비안 rank 판정
    report(np.linalg.matrix_rank([[1., 2], [2, 4], [3, 6]]) == 1,
           "E-03", "3×2 열 평행 rank 1 (det 정의 불가)")
    # E-04 직교성 상실 오차 누적·재직교화
    dR = Rz(0.1) @ Ry(0.07) @ Rx(0.05)
    errs = {}
    last32 = None
    for dt in (np.float64, np.float32):
        R = np.eye(3, dtype=dt)
        D = dR.astype(dt)
        for _ in range(100000):
            R = D @ R
        Rf = R.astype(np.float64)
        errs[dt] = np.linalg.norm(Rf.T @ Rf - np.eye(3))
        if dt is np.float32:
            last32 = Rf
    c1 = last32[:, 0] / np.linalg.norm(last32[:, 0])
    w = last32[:, 1] - (last32[:, 1] @ c1) * c1
    c2 = w / np.linalg.norm(w)
    Q = np.column_stack([c1, c2, np.cross(c1, c2)])
    report(errs[np.float64] < 1e-9 and errs[np.float32] > 1e-4
           and errs[np.float32] / max(errs[np.float64], 1e-300) > 100
           and np.linalg.norm(Q.T @ Q - np.eye(3)) < 1e-12
           and abs(np.linalg.det(Q) - 1) < TOL,
           "E-04", f"오차 누적 f64={errs[np.float64]:.2e} f32={errs[np.float32]:.2e}, 재직교화 회복")
    # E-05 짐벌락 경계: 오일러 각속도 자코비안 det=cos(pitch)
    def euler_rate_det(pitch_deg):
        p, r = math.radians(pitch_deg), math.radians(30)
        # ZYX 각속도 자코비안 (roll,pitch,yaw) -> 몸체 각속도
        E = np.array([[1, 0, -math.sin(p)],
                      [0, math.cos(r), math.cos(p) * math.sin(r)],
                      [0, -math.sin(r), math.cos(p) * math.cos(r)]])
        return np.linalg.det(E), np.linalg.matrix_rank(E, tol=1e-9)
    d0, r0 = euler_rate_det(0)
    d89, r89 = euler_rate_det(89)
    d90, r90 = euler_rate_det(90)
    report(r0 == 3 and r89 == 3 and abs(d89 - math.cos(math.radians(89))) < 1e-9
           and r90 == 2 and abs(d90) < TOL,
           "E-05", f"rank 3/3/2, det89={d89:.4f}")
    # F-02 능동/수동 혼동 재현
    report(not close(Rx(90) @ [0, 1, 0], Rx(90).T @ [0, 1, 0]),
           "F-02", "R과 Rᵀ 결과 다름 (혼동 시 방향 반대)")
    # F-03 det=-1 회전 오판 재현
    report(close(refl.T @ refl, np.eye(2)) and abs(np.linalg.det(refl) + 1) < TOL,
           "F-03", "RᵀR=I만으로는 부족, det=-1 반사")
    # F-04 셋째 열 정규화만으로 det 부호 보장 불가 재현
    bad = np.column_stack([c1, c2, -np.cross(c1, c2)])
    report(abs(np.linalg.det(bad) + 1) < TOL and abs(np.linalg.det(Q) - 1) < TOL,
           "F-04", "셋째 열 외적 고정 시에만 det=+1 보장")
    # F-05 비정방 det 시도 오류 재현
    try:
        np.linalg.det(np.ones((3, 2)))
        f05 = False
    except np.linalg.LinAlgError:
        f05 = True
    report(f05, "F-05", "비정방 det는 LinAlgError, rank로 판정")
    # F-06 단위·부동소수 오판 재현
    report(not close(R2(30), np.array([[math.cos(30), -math.sin(30)],
                                       [math.sin(30), math.cos(30)]]))
           and abs(np.linalg.det(jac(2, 1, 30, 0))) < TOL,
           "F-06", "도/라디안 혼동 결과 다름, detJ≈0은 허용 오차 판정")

    if not numpy_only:
        try:
            import os
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import rules
            ok = (close(rules.rot2d(90), R2(90))
                  and close(rules.euler_zyx_deg(30, 90, 0), expected)
                  and rules.is_rotation([[0., 1], [1, 0]]) == "reflection"
                  and rules.is_rotation(rules.rot_z(30)) == "rotation")
            u1r, u2r = rules.gram_schmidt_2d([3., 1], [1., 2])
            ok = ok and abs(sum(a * b for a, b in zip(u1r, u2r))) < TOL
            report(ok, "RULES", "rules.py 대조 (TODO-1~4)")
        except NotImplementedError:
            report(False, "RULES", "rules.py 대조 (TODO-1~4 미완성)")

    passed = sum(results)
    print(f"RESULT PASS={passed} FAIL={len(results) - passed}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
