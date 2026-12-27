"""CH20 통합 데모 검산 (T-01, D-01~D-13, E-01~E-05, F-01~F-06) — 강의 공개 예제만.

통합 4 = CH20 이론 + CH24 뒷부분(축 복원·쿼터니언 생성).
T-01 포즈 표현 3종은 CH19에서 이동, D-13 축 복원은 CH24
뒷부분 병합, SLERP·고유값 실습(D-04~D-12)은 전용 실습이
없던 CH20 데모를 모듈·테스트 형태로 전환한 신규 보강이다.

사용: python3 src/check_demos.py [--numpy-only]
--numpy-only: NumPy 검산만(TODO 완성 전에도 PASS가 정상).
기본: 모듈 대조 항목 추가(TODO-1~5 완성 후 PASS).
성분 순서 규약(D-1): 쿼터니언은 q=(w,x,y,z) 고정.
ROS2·scipy 순서는 (x,y,z,w)이며 변환 지점마다 명시한다.
합성 순서: q2⊗q1이 R2R1에 대응한다(오른쪽부터 적용).
scipy는 필수 검산 경로에서 제외한다(학생 환경 NOT_RUN).
"""
import math
import sys

import numpy as np

TOL = 1e-9
results = []


# --- 판정 출력·근사 비교 ---


def report(ok, item_id, label, expected="", actual=""):
    results.append(bool(ok))
    if ok:
        print(f"PASS {item_id} {label}")
    else:
        print(f"FAIL {item_id} {label} expected={expected} actual={actual}")


def close(a, b, tol=TOL):
    return np.allclose(np.array(a, dtype=float),
                       np.array(b, dtype=float), atol=tol)


# --- 쿼터니언 기준 구현 (공개 예제 검산용, (w,x,y,z)) ---

def qmul(p, q):
    """(w,x,y,z) 쿼터니언 곱 p⊗q (q를 먼저 적용)."""
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return np.array([pw * qw - px * qx - py * qy - pz * qz,
                     pw * qx + px * qw + py * qz - pz * qy,
                     pw * qy - px * qz + py * qw + pz * qx,
                     pw * qz + px * qy - py * qx + pz * qw])


def qconj(q):
    return np.array([q[0], -q[1], -q[2], -q[3]], dtype=float)


def q2R_raw(q):
    """정규화 없는 q->R 공식 (단위 전제 위반 재현용)."""
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w),
                      2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
                      2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w),
                      1 - 2 * (x * x + y * y)]])


def q2R(q):
    return q2R_raw(np.array(q, dtype=float) / np.linalg.norm(q))


def axis_angle(axis, deg):
    axis = np.array(axis, dtype=float)
    axis = axis / np.linalg.norm(axis)
    half = math.radians(deg) / 2
    return np.concatenate([[math.cos(half)], axis * math.sin(half)])


# --- 보간 기준 구현 (SLERP·NLERP) ---

def slerp(a, b, t, flip=True):
    a = np.array(a, dtype=float) / np.linalg.norm(a)
    b = np.array(b, dtype=float) / np.linalg.norm(b)
    dot = float(a @ b)
    if flip and dot < 0:
        b, dot = -b, -dot
    omega = math.acos(max(-1.0, min(1.0, dot)))
    if math.sin(omega) < 1e-8:      # 동일 자세 폴백
        r = (1 - t) * a + t * b
        return r / np.linalg.norm(r)
    return (math.sin((1 - t) * omega) * a
            + math.sin(t * omega) * b) / math.sin(omega)


def nlerp(a, b, t):
    a = np.array(a, dtype=float) / np.linalg.norm(a)
    b = np.array(b, dtype=float) / np.linalg.norm(b)
    if a @ b < 0:
        b = -b
    r = (1 - t) * a + t * b
    return r / np.linalg.norm(r)


# --- 각도·고유값 집합 판정 헬퍼 ---

def rot_angle_deg(q):
    """단위 쿼터니언 (w,x,y,z)의 회전각(도, 0~180)."""
    w = abs(q[0]) / np.linalg.norm(q)
    return math.degrees(2 * math.acos(min(1.0, w)))


def eig_set_close(vals, expected, tol=1e-9):
    """고유값 집합 대조(순서 임의성 허용)."""
    got = sorted((complex(v) for v in vals),
                 key=lambda z: (round(z.real, 9), round(z.imag, 9)))
    exp = sorted((complex(v) for v in expected),
                 key=lambda z: (round(z.real, 9), round(z.imag, 9)))
    return len(got) == len(exp) and all(
        abs(g - e) < tol for g, e in zip(got, exp))


# --- 데모 검산 본체: T·D(공개 예제) -> E(대조) -> F(오판 재현) -> MODULES ---

def main():
    numpy_only = "--numpy-only" in sys.argv
    s = math.sqrt(2) / 2
    q0 = np.array([1., 0, 0, 0])                    # (w,x,y,z) 항등
    q_z90 = np.array([s, 0, 0, s])                  # z축 90도
    q_x90 = np.array([s, s, 0, 0])                  # x축 90도
    Rz90 = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
    A = np.array([[4., 1], [2, 3]])
    S = np.array([[5., 2], [2, 2]])
    B = np.array([[2., 1], [0, 2]])

    # ===== T·D: 강의 공개 예제 검산 =====

    # T-01 포즈 표현 3종 (CH19 이동): 파라미터·제약·자유도
    q_pose = np.array([0.5, 0.5, 0.5, 0.5])          # (w,x,y,z)
    report(abs(np.linalg.norm(q_pose) - 1) < TOL
           and close(q2R(q_pose), [[0., 0, 1], [1, 0, 0], [0, 1, 0]])
           and close(q2R(-q_pose), q2R(q_pose)),
           "T-01", "오일러 3-0=3, 쿼터니언 4-1=3, 회전행렬 9-6=3, "
                   "q=(.5,.5,.5,.5) 순환 회전, -q 같은 R")

    # D-01 축-각 인코딩·성분 순서 변환
    ros2 = np.array([q_z90[1], q_z90[2], q_z90[3], q_z90[0]])  # (x,y,z,w)
    back = np.array([ros2[3], ros2[0], ros2[1], ros2[2]])       # (w,x,y,z)
    report(close(axis_angle([0, 0, 1], 90), q_z90)
           and abs(np.linalg.norm(q_z90) - 1) < TOL
           and close(ros2, [0, 0, s, s]) and close(back, q_z90)
           and not close(q2R(ros2), Rz90),
           "D-01", "q_z90=(√2/2,0,0,√2/2) 크기 1, ROS2 (0,0,√2/2,√2/2), "
                   "왕복 일치, 순서 오독은 다른 회전")

    # D-02 곱·합성·켤레·벡터 회전
    rot = qmul(qmul(q_z90, [0, 1, 0, 0]), qconj(q_z90))[1:]
    report(close(qmul(q_z90, q_z90), [0, 0, 0, 1])
           and close(qmul(q_x90, q_z90), [0.5, 0.5, -0.5, 0.5])
           and close(qmul(q_z90, q_x90), [0.5, 0.5, 0.5, 0.5])
           and close(q2R(qmul(q_x90, q_z90)), q2R(q_x90) @ q2R(q_z90))
           and close(rot, [0, 1, 0])
           and close(qmul(q_z90, qconj(q_z90)), q0),
           "D-02", "q_z90⊗q_z90=(0,0,0,1), 합성 순서 대조, "
                   "(1,0,0)->(0,1,0), 켤레=역원(단위)")

    # D-03 q->R·R->축/각 경계
    Rz180 = np.diag([-1., -1, 1])
    report(close(q2R(q_z90), Rz90) and close(q2R(-q_z90), Rz90)
           and abs(np.linalg.norm(2 * q_z90) - 2) < TOL
           and close(q2R(2 * q_z90), Rz90)
           and close(np.eye(3) - np.eye(3).T, np.zeros((3, 3)))
           and close(Rz180 - Rz180.T, np.zeros((3, 3))),
           "D-03", "R(q_z90)=Rz(90), -q도 같은 R, 2q 정규화 후 같은 R, "
                   "θ=0·180 반대칭 부분 소멸")

    # D-04 SLERP 일정 각속도
    angles = [rot_angle_deg(slerp(q0, q_z90, t))
              for t in (0, 0.25, 0.5, 0.75, 1)]
    report(close(angles, [0, 22.5, 45, 67.5, 90], tol=1e-7)
           and close(slerp(q0, q_z90, 0.5),
                     [math.cos(math.radians(22.5)), 0, 0,
                      math.sin(math.radians(22.5))])
           and abs(rot_angle_deg(nlerp(q0, q_z90, 0.25)) - 21.60) < 0.01
           and abs(rot_angle_deg(nlerp(q0, q_z90, 0.5)) - 45) < 1e-7
           and abs(rot_angle_deg(nlerp(q0, q_z90, 0.75)) - 68.40) < 0.01,
           "D-04", "Ω=45도, SLERP 각도 비례, NLERP t=0.25 약 21.60도"
                   "(t=0.5 대칭점 구분 불가)")

    # D-05 이중 피복·부호 뒤집기·폴백
    mid_flip = slerp(q0, -q_z90, 0.5, flip=True)
    mid_raw = slerp(q0, -q_z90, 0.5, flip=False)
    report(abs(q0 @ (-q_z90) + s) < TOL
           and close(mid_flip, slerp(q0, q_z90, 0.5))
           and abs(math.degrees(2 * math.acos(
               max(-1.0, min(1.0, mid_raw[0])))) - 135) < 1e-7
           and close(axis_angle([0, 0, -1], -90), q_z90)
           and close(axis_angle([0, 0, -1], 270), -q_z90)
           and close(axis_angle([0, 0, 1], 450), -q_z90)
           and close(slerp(q_z90, q_z90, 0.3), q_z90),
           "D-05", "내적 음수 뒤집으면 중간 45도, 없으면 긴 경로 135도, "
                   "-n축 -90도는 q 자체(교정), 동일 자세 폴백")

    # D-06 고유값·특성방정식·tr/det
    vals_A = np.linalg.eigvals(A)
    report(eig_set_close(vals_A, [5, 2])
           and np.linalg.norm(A @ [1, 1] - 5 * np.array([1., 1])) < TOL
           and np.linalg.norm(A @ [1, -2] - 2 * np.array([1., -2])) < TOL
           and abs(np.trace(A) - 7) < TOL
           and abs(np.linalg.det(A) - 10) < TOL
           and abs(sum(vals_A) - np.trace(A)) < 1e-9
           and abs(np.prod(vals_A) - np.linalg.det(A)) < 1e-9,
           "D-06", "λ=5(1,1)·λ=2(1,-2), tr 7=5+2, det 10=5·2, eig 집합 대조")

    # D-07 회전 고유값·축·각 복원
    theta_tr2 = math.degrees(math.acos(max(-1.0, min(1.0, (2 - 1) / 2))))
    report(eig_set_close(np.linalg.eigvals(Rz90), [1, 1j, -1j])
           and np.linalg.norm(Rz90 @ [0, 0, 1] - [0, 0, 1]) < TOL
           and abs(np.trace(Rz90) - 1) < 1e-9
           and abs(theta_tr2 - 60) < 1e-7
           and eig_set_close(np.linalg.eigvals(np.eye(3)), [1, 1, 1])
           and eig_set_close(np.linalg.eigvals(Rz180), [1, -1, -1])
           and abs(np.trace(Rz180) + 1) < TOL,
           "D-07", "Rz(90) 고유값 1·±i 축 z, tr=1->90도, tr=2->60도, "
                   "θ=0·180 퇴화 고유값")

    # D-08 대각화·거듭제곱
    P = np.array([[1., 1], [1, -2]])
    report(close(np.linalg.inv(P) @ A @ P, np.diag([5., 2]))
           and close(np.linalg.matrix_power(A, 5),
                     [[2094, 1031], [2062, 1063]])
           and close(P @ np.diag([5. ** 5, 2. ** 5]) @ np.linalg.inv(P),
                     np.linalg.matrix_power(A, 5)),
           "D-08", "P^-1AP=diag(5,2), A^5=[[2094,1031],[2062,1063]] 직접 대조")

    # D-09 ODE 안정성·대각화 불가 반례
    def max_real(M):
        return max(v.real for v in np.linalg.eigvals(M))
    report(np.linalg.matrix_rank(B - 2 * np.eye(2)) == 1
           and eig_set_close(np.linalg.eigvals(B), [2, 2])
           and np.linalg.matrix_rank(np.eye(2) - np.eye(2)) == 0
           and max_real(np.diag([-1., -2])) < 0
           and abs(max_real(np.array([[0., -1], [1, 0]]))) < 1e-9
           and max_real(np.diag([1., -1])) > 0,
           "D-09", "B 고유공간 차원 1<2 불가, I는 가능, ODE 실수부 "
                   "음수/0 경계/양수 3분류")

    # D-10 스펙트럼 정리·이차형식·부호성
    w_S, Q_S = np.linalg.eigh(S)          # 오름차순 [1,6]
    report(eig_set_close(w_S, [6, 1])
           and abs(np.array([2., 1]) @ [1, -2]) < TOL
           and np.linalg.norm(S @ [2, 1] - 6 * np.array([2., 1])) < TOL
           and np.linalg.norm(S @ [1, -2] - np.array([1., -2])) < TOL
           and close(Q_S @ np.diag(w_S) @ Q_S.T, S)
           and abs(1 / math.sqrt(6) - 0.408) < 0.001
           and abs(np.trace(S) - 7) < TOL
           and abs(np.linalg.det(S) - 6) < TOL,
           "D-10", "S λ=6(2,1)·λ=1(1,-2) 직교, QΛQ^T 복원, "
                   "타원 반축 1/√6·1, tr 7·det 6")

    # D-11 PCA·eigh 전제
    pts = np.array([[12., 10], [10, 11], [8, 10], [10, 9]])
    centered = pts - pts.mean(axis=0)
    cov = centered.T @ centered / len(pts)          # 1/n 규약
    raw = pts.T @ pts / len(pts)                    # 중심화 없는 2차 모멘트
    cov_ddof1 = np.cov(pts.T)                       # 기본 ddof=1: 스케일 다름
    report(close(cov, np.diag([2., 0.5]))
           and eig_set_close(np.linalg.eigvalsh(cov), [2, 0.5])
           and close(raw, [[102, 100], [100, 100.5]])
           and close(cov_ddof1, np.diag([8 / 3, 2 / 3]))
           and close(w_S, [1, 6]),
           "D-11", "중심화 공분산(1/n) diag(2,0.5) 주축 x, 중심화 없으면 "
                   "[[102,100],[100,100.5]], eigh(S) 오름차순 [1,6]")

    # D-12 SVD 정의·스펙트럼 정리와 구분
    U, sv, Vt = np.linalg.svd(A)
    report(close(sv, [5.116673, 1.954395], tol=1e-6)
           and close(sv ** 2, sorted(np.linalg.eigvalsh(A.T @ A),
                                      reverse=True))
           and np.max(np.abs(U @ np.diag(sv) @ Vt - A)) < TOL
           and abs(np.linalg.det(U) + 1) < TOL
           and abs(np.linalg.det(Vt.T) + 1) < TOL,
           "D-12", "σ≈(5.117,1.954)=√(A^T A 고유값), 재구성 오차 이내, "
                   "det U=det V=-1(반사 포함)")

    # D-13 축-각 복원·부호 쌍·쿼터니언 생성 (CH24 뒷부분)
    def rot(axis, deg):
        return q2R(axis_angle(axis, deg))
    R_chain = rot([0, 0, 1], 30) @ rot([0, 1, 0], 20)
    vals, vecs = np.linalg.eig(R_chain)
    i1 = int(np.argmin(np.abs(vals - 1)))
    ax = np.real(vecs[:, i1])
    ax = ax / np.linalg.norm(ax)
    vee = np.array([R_chain[2, 1] - R_chain[1, 2],
                    R_chain[0, 2] - R_chain[2, 0],
                    R_chain[1, 0] - R_chain[0, 1]])
    if vee @ ax < 0:
        ax = -ax
    th = math.acos(max(-1., min(1., (np.trace(R_chain) - 1) / 2)))
    q_rec = axis_angle(ax, math.degrees(th))
    report(close(ax, [-0.146, 0.544, 0.826], tol=1e-3)
           and abs(math.degrees(th) - 35.93) < 0.01
           and close(q2R(q_rec), R_chain)
           and close(q_rec, [0.951, -0.045, 0.168, 0.255], tol=1e-3)
           and np.linalg.norm(q2R(axis_angle(-ax, math.degrees(th)))
                              - R_chain) > 1.0
           and close(q2R(axis_angle(-ax, -math.degrees(th))), R_chain),
           "D-13", "체인 축 (-.146,.544,.826)·35.93도, q=(.951,-.045,"
                   ".168,.255) (w,x,y,z) 재구성, 축만 뒤집으면 역회전, "
                   "쌍 뒤집기는 같은 R")

    # ===== E: 개념 대조 =====

    # E-01 성분 순서·합성 순서
    report(close(q2R(q_z90), Rz90) and not close(q2R(ros2), Rz90)
           and close(qmul(q_x90, q_z90), [0.5, 0.5, -0.5, 0.5])
           and not close(qmul(q_x90, q_z90), qmul(q_z90, q_x90)),
           "E-01", "정순 (w,x,y,z) 일치, (x,y,z,w) 오독·역순 합성과 다름")

    # E-02 SLERP 대 NLERP·부호 뒤집기
    report(abs(rot_angle_deg(slerp(q0, q_z90, 0.25)) - 22.5) < 1e-7
           and abs(rot_angle_deg(nlerp(q0, q_z90, 0.25)) - 22.5) > 0.5
           and abs(rot_angle_deg(slerp(q0, q_z90, 0.75)) - 67.5) < 1e-7
           and abs(rot_angle_deg(nlerp(q0, q_z90, 0.75)) - 67.5) > 0.5
           and close(slerp(q0, -q_z90, 0.5), slerp(q0, q_z90, 0.5)),
           "E-02", "SLERP 비례 대 NLERP 어긋남, 부호 뒤집기 최단 경로")

    # E-03 eig 대 eigh·집합 대조
    vals_eig_S, vecs_eig_S = np.linalg.eig(S)
    # 고유벡터는 부호·스케일 정규화 후 잔차로 판정
    resid = max(np.linalg.norm(
        S @ (vecs_eig_S[:, i] / np.linalg.norm(vecs_eig_S[:, i]))
        - vals_eig_S[i] * (vecs_eig_S[:, i]
                           / np.linalg.norm(vecs_eig_S[:, i])))
        for i in range(2))
    report(eig_set_close(vals_eig_S, w_S) and resid < 1e-9
           and close(w_S, [1, 6]) and w_S[0] < w_S[1]
           and eig_set_close(np.linalg.eigvals(Rz90), [1, 1j, -1j]),
           "E-03", "eig·eigh 고유값 집합 일치, 벡터 잔차 판정, "
                   "eigh 오름차순 [1,6] 관찰")

    # E-04 중복 고유값 대각화 가능/불가
    report(2 - np.linalg.matrix_rank(B - 2 * np.eye(2)) == 1
           and 2 - np.linalg.matrix_rank(np.eye(2) - np.eye(2)) == 2
           and max_real(np.diag([-1., -2])) < 0
           and abs(max_real(np.array([[0., -1], [1, 0]]))) < 1e-9
           and max_real(np.diag([1., -1])) > 0,
           "E-04", "중복 고유값 B 차원 1 불가 대 I 차원 2 가능, "
                   "실수부 3경우 구분")

    # E-05 SVD 대 스펙트럼 정리
    _, sv_S, _ = np.linalg.svd(S)
    U_r, sv_r, Vt_r = np.linalg.svd(np.diag([1., -1]))
    report(not close(sorted(sv), [2, 5], tol=0.01)
           and abs(np.linalg.det(U) + 1) < TOL
           and close(sorted(sv_S), [1, 6])
           and close(sv_r, [1, 1])
           and abs(np.linalg.det(Vt_r.T) + 1) < TOL,
           "E-05", "A 특이값≠고유값·det=-1, S 특이값=|고유값|, "
                   "diag(1,-1) σ=(1,1) 반사 포함")
    # ===== F: 흔한 오판 재현 =====

    # F-01 성분 순서 혼동·합성 순서 뒤집기 재현
    report(not close(q2R(ros2), Rz90)
           and close(qmul(q_z90, q_x90), [0.5, 0.5, 0.5, 0.5])
           and not close(qmul(q_z90, q_x90), qmul(q_x90, q_z90)),
           "F-01", "순서 오독 다른 회전, 역순 합성 (1/2,1/2,1/2,1/2) 재현")

    # F-02 비단위 쿼터니언 켤레=역원·공식 오적용 재현
    q2 = 2 * q_z90
    inv_q2 = qconj(q2) / (q2 @ q2)
    report(not close(qconj(q2), inv_q2)
           and close(qmul(q2, inv_q2), q0)
           and not close(q2R_raw(q2), Rz90)
           and close(q2R(q2), Rz90),
           "F-02", "2q 켤레≠역원, 정규화 없는 공식 오류, 정규화 후 회복")

    # F-03 부호 뒤집기·폴백 누락 재현
    omega_same = math.acos(max(-1.0, min(1.0, float(q_z90 @ q_z90))))
    report(abs(math.degrees(2 * math.acos(
               max(-1.0, min(1.0, mid_raw[0])))) - 135) < 1e-7
           and math.sin(omega_same) < 1e-8
           and close(slerp(q_z90, q_z90, 0.5), q_z90),
           "F-03", "뒤집기 없으면 긴 경로 135도, 동일 자세 sinΩ=0 폴백 필요")

    # F-04 방향 유지 오판·tr 각도 부호 과신 재현
    M_flip = np.diag([-1., 0])
    Rz_m90 = q2R(axis_angle([0, 0, 1], -90))
    report(close(M_flip @ [1, 0], [-1, 0])
           and close(M_flip @ [0, 1], [0, 0])
           and abs(np.trace(Rz_m90) - np.trace(Rz90)) < TOL
           and not close(Rz_m90, Rz90),
           "F-04", "λ=-1 반전·λ=0 붕괴(방향 유지 아님), tr 복원은 "
                   "각도 크기만·부호 미결정")

    # F-05 중복=불가 오판·ODE 경계 오판 재현
    report(2 - np.linalg.matrix_rank(np.eye(2) - np.eye(2)) == 2
           and eig_set_close(np.linalg.eigvals(
               np.array([[0., -1], [1, 0]])), [1j, -1j]),
           "F-05", "단위행렬 중복 고유값이나 대각화 가능, 실수부 0은 "
                   "점근 안정 아님")

    # F-06 eigh 순서·PCA 중심화·SVD 반사 오판 재현
    w_raw, Q_raw = np.linalg.eigh(raw)
    principal_raw = Q_raw[:, -1] / np.linalg.norm(Q_raw[:, -1])
    report(close(w_S, [1, 6]) and w_S[0] != 6
           and abs(abs(principal_raw @ [1, 0]) - 1) > 0.1
           and abs(np.linalg.det(U) + 1) < TOL,
           "F-06", "eigh 첫 값은 최소 고유값, 중심화 없는 주축은 x축 아님, "
                   "U 반사 det=-1")

    # ===== MODULES: 학생 모듈(TODO-1~5) 대조 =====
    if not numpy_only:
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import axis_angle as aa
        import eigen_lab as el
        import quaternion as qt
        try:
            q = qt.quat_from_axis_angle([0, 0, 2], math.pi / 2)
            axis, theta = aa.axis_angle_from_rotation(Rz90)
            axis0, theta0 = aa.axis_angle_from_rotation(np.eye(3))
            ok = (close(q, q_z90)
                  and close(qt.quat_to_ros2_xyzw(q), [0, 0, s, s])
                  and close(qt.quat_from_ros2_xyzw([0, 0, s, s]), q_z90)
                  and close(qt.quat_multiply_wxyz(q_x90, q_z90),
                            [0.5, 0.5, -0.5, 0.5])
                  and close(qt.rotate_vector(q, [1, 0, 0]), [0, 1, 0])
                  and close(qt.quat_to_matrix(q), Rz90)
                  and close(qt.quat_to_matrix(-q), Rz90)
                  and close(qt.slerp(q0, -q_z90, 0.5), slerp(q0, q_z90, 0.5))
                  and abs(rot_angle_deg(qt.nlerp(q0, q_z90, 0.25))
                          - 21.60) < 0.01
                  and el.eigen_residual(A, 5, [1, 1]) < TOL
                  and not el.is_diagonalizable([1], 2)
                  and el.is_diagonalizable([2], 2)
                  and el.ode_stability([-1, -2]) == "asymptotically_stable"
                  and el.ode_stability([1j, -1j]) == "marginal"
                  and el.ode_stability([1, -1]) == "unstable"
                  and el.spectral_check(S) == "positive_definite"
                  and close(axis, [0, 0, 1])
                  and abs(theta - math.pi / 2) < TOL
                  and close(axis0, [0, 0, 0]) and theta0 == 0.0
                  and close(aa.quaternion_from_axis_angle([0, 0, 1],
                                                          math.pi / 2),
                            q_z90))
        except NotImplementedError:
            ok = False
        report(ok, "MODULES", "quaternion·eigen_lab·axis_angle TODO-1~5 대조")

    print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
