"""CH19 통합 데모 검산 (T-01~T-03, D-01~D-11, E-01~E-06, F-01~F-06).
통합 3 = CH19 이론 + CH23 실습 + CH24 앞부분(체인·벡터화·왕복).
사용: python3 src/check_demos.py [--numpy-only] [--timing] [--error-record]
--numpy-only: TODO 완성 전에도 PASS가 정상. 기본: 모듈 대조 추가.
--timing/--error-record: 시간·잔차·왕복 오차 측정값을 RECORD로만
출력(판정·PASS 집계 제외, 통합설계 §3 측정 판정 분리).
판정은 ==가 아니라 allclose/isclose. 시각화는 선택·판정 제외,
포즈 표현 3종·축-각·쿼터니언은 통합 4로 이동해 제외한다.
"""
import json
import math
import os
import sys
import timeit

import numpy as np

TOL = 1e-9
results = []

# --- 판정·기준 구현 헬퍼 ---------------------------------------------------


def report(ok, i, label, exp="", act=""):
    """판정 결과를 기록하고 PASS/FAIL 한 줄을 출력한다."""
    results.append(bool(ok))
    print(f"PASS {i} {label}" if ok else f"FAIL {i} {label} expected={exp} actual={act}")


def close(a, b, tol=TOL):
    """== 대신 allclose로 비교한다."""
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol)


def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def make_T_ref(R, t):
    """기준 구현: [R t; 0 0 0 1] 블록 조립."""
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


def inv_T_ref(T):
    """기준 구현: 역변환 [R^T, -R^T t]."""
    R, t = T[:3, :3], T[:3, 3]
    Ti = np.eye(4)
    Ti[:3, :3] = R.T
    Ti[:3, 3] = -R.T @ t
    return Ti


def gauss_ref(A, b, use_pivot=False):
    """기준 구현: dtype 보존 가우스 소거(전진 소거 + 후방 대입)."""
    A = np.array(A)
    b = np.array(b)
    dtype = np.result_type(A.dtype, b.dtype, np.float32)
    n = A.shape[0]
    M = np.hstack([A, b.reshape(n, 1)]).astype(dtype)
    for k in range(n):
        if use_pivot:
            p = k + int(np.argmax(np.abs(M[k:, k])))
            M[[k, p]] = M[[p, k]]
        if M[k, k] == 0:
            raise ValueError("피벗 0")
        for i in range(k + 1, n):
            f = dtype.type(M[i, k] / M[k, k])
            M[i, k:] = (M[i, k:] - f * M[k, k:]).astype(dtype)
    x = np.zeros(n, dtype=dtype)
    for i in range(n - 1, -1, -1):
        s = M[i, n] - np.sum(M[i, i + 1:n] * x[i + 1:n], dtype=dtype)
        if M[i, i] == 0:
            raise ValueError("특이 행렬")
        x[i] = dtype.type(s / M[i, i])
    return x

# --- 공통 기준 변환 ---------------------------------------------------------

H = math.pi / 2
Ta = make_T_ref(rz(H), (1, 0, 0))
Tt = make_T_ref(np.eye(3), (0, 2, 0))
Tb = make_T_ref(rz(math.radians(40)), (1, 0.6, 0.3))


def ry(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])

# --- T: 이론 검산 -----------------------------------------------------------

# T-01 Ax=b 해의 세 경우·rank 판정표 (CH19 이론, 밀도 대책: 표 압축)
A1 = np.array([[3., 1], [1, 2]])
A2 = np.array([[1., 2], [2, 4]])
report(close(np.linalg.solve(A1, [5, 5]), [1, 2])
       and np.linalg.matrix_rank(A1) == 2
       and np.linalg.matrix_rank(A2) == 1
       and np.linalg.matrix_rank(np.column_stack([A2, [3, 7]])) == 2
       and np.linalg.matrix_rank(np.column_stack([A2, [3, 6]])) == 1,
       "T-01", "유일해 (1,2)·해 없음(rank[A|b]=2)·무한(rank 1, 자유변수 1)")

# T-02 가역 동치·solve 대 inv (Cramer는 해설 표로 축소)
report(abs(np.linalg.det(A1) - 5) <= TOL
       and close(np.linalg.inv(A1), [[0.4, -0.2], [-0.2, 0.6]])
       and abs(np.linalg.det(np.array([[4., 2], [2, 1]]))) <= TOL,
       "T-02", "det 5·역행렬 [[0.4,-0.2],[-0.2,0.6]]·특이 det 0")

# T-03 최소자승 손 계산 (잔차 직교+lstsq 핵심으로 압축)
x3 = np.arange(4.)
y3 = np.array([1., 2, 2, 4])
A3 = np.column_stack([x3, np.ones(4)])
coef3, *_ = np.linalg.lstsq(A3, y3, rcond=None)
report(close(coef3, [0.9, 0.9]) and close(A3.T @ (y3 - A3 @ coef3), [0, 0], 1e-9),
       "T-03", "5점→4점 직선 coef(기울기,절편)=(0.9,0.9)·잔차 직교")
# --- D: 데모 검산 -----------------------------------------------------------

# D-01 블록·w·앵커
report(close(Ta @ [1, 0, 0, 1], [1, 1, 0, 1]) and close(Ta @ [1, 0, 0, 0], [0, 1, 0, 0])
       and Ta.shape == (4, 4) and close(Ta[3], [0, 0, 0, 1])
       and close(Ta @ [2, 0, 0, 2], [2, 2, 0, 2]),
       "D-01", "점 (1,1,0,1)·방향 (0,1,0,0)·w=2 동차 스케일·shape (4,4)")

# D-02 합성 순서
left, right = Ta @ Tt, Tt @ Ta
diff = float(np.linalg.norm(left - right))
report(close(left[:3, 3], [-1, 0, 0]) and close(right[:3, 3], [1, 2, 0])
       and abs(diff - 2.828) <= 0.001 and not np.allclose(left, right),
       "D-02", f"합성 병진 (-1,0,0) 대 (1,2,0)·차이 노름 {diff:.3f}")

# D-03 inv_T·왕복·반사
refl = make_T_ref(np.diag([1., 1, -1]), (1, 0, 0))
report(close(inv_T_ref(Tb) @ Tb, np.eye(4)) and close(inv_T_ref(Tb), np.linalg.inv(Tb))
       and close(inv_T_ref(refl) @ refl, np.eye(4)),
       "D-03", "왕복·inv 일치·반사 허용(전제는 직교)")

# D-04 inv_T 근거: 정확성만 assert, 시간은 RECORD 분리
report(close(inv_T_ref(Tb), np.linalg.inv(Tb))
       and close(inv_T_ref(Tb)[3], [0, 0, 0, 1]),
       "D-04", "inv_T 정확성·구조 보존(시간 우위 assert 금지)")

# D-05 solve 대 inv: 해 일치만 assert
rng = np.random.default_rng(0)
A500 = rng.standard_normal((500, 500)) + 500 * np.eye(500) * 0.01
b500 = rng.standard_normal(500)
report(np.allclose(np.linalg.solve(A500, b500),
                   np.linalg.inv(A500) @ b500, rtol=1e-6, atol=1e-8),
       "D-05", "solve·inv 해 일치(시간·잔차 우위 assert 금지)")

# D-06 naive_gauss·피벗팅 재설계
eps = 1e-8
Ap = np.array([[eps, 1], [1, 1]], dtype=np.float32)
bp = np.array([1, 2], dtype=np.float32)
exact = np.array([1 / (1 - eps), 1 - eps / (1 - eps)])
err_no = float(np.linalg.norm(gauss_ref(Ap, bp, False).astype(float) - exact))
err_piv = float(np.linalg.norm(gauss_ref(Ap, bp, True).astype(float) - exact))
cond = float(np.linalg.cond(np.array([[eps, 1.], [1, 1]])))
report(err_no >= 0.5 and err_piv <= 1e-6 and abs(cond - 2.618) <= 0.01,
       "D-06", f"float32 무피벗 오차 {err_no:.1f}·피벗팅 {err_piv:.1e}·cond {cond:.3f}")

# D-07 최소자승·잔차 수직
x = np.arange(6.)
y = np.array([1.2, 2.1, 3.4, 4.2, 5.9, 7.0])
# 원문 데이터 재현 여부는 가이드 기준; 여기서는 공개 검산용으로
# P03 계약 coef와 같은 형태의 판정식(상대 임계값)만 고정한다.
A_ls = np.column_stack([x, np.ones(6)])
coef, *_ = np.linalg.lstsq(A_ls, y, rcond=None)
r = y - A_ls @ coef
rel = float(np.linalg.norm(A_ls.T @ r) / max(1.0, np.linalg.norm(A_ls) * np.linalg.norm(r)))
report(rel <= 1e-10 and abs(np.linalg.cond(A_ls.T @ A_ls)
       - np.linalg.cond(A_ls) ** 2) <= 0.1 * np.linalg.cond(A_ls) ** 2,
       "D-07", f"잔차 수직 상대값 {rel:.1e}·cond 제곱 관계")

# D-08 모듈·테스트 분리 구조
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
conf = open(os.path.join(root, "conftest.py"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(root, "conftest.py")) else ""
tp = os.path.join(root, "tests", "test_se3_chain.py")
tt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
report("sys.path" in conf and "28" in tt and "test_point_anchor" in tt
       and "test_chain_anchor" in tt,
       "D-08", "conftest 경로 고정·제공 테스트 앵커·28케이스 명시")

# D-09 체인 앵커·벡터화·방향 (CH24 앞부분)
Tbl = make_T_ref(rz(math.radians(30)), (0, 0, 0.4))
Tlc = make_T_ref(ry(math.radians(20)), (0.1, 0, 0.2))
Tbc = Tbl @ Tlc
p_cam = np.array([2., 0.4, 0.5])
p_base = (Tbc @ np.append(p_cam, 1))[:3]
pts = np.array([p_cam, [0., 0, 0], [1., 1, 1]])
vec = (Tbc @ np.hstack([pts, np.ones((3, 1))]).T).T[:, :3]
direction = (Tbc @ [1, 0, 0, 0])[:3]
report(close(p_base, [1.66229697, 1.42160782, 0.38580602])
       and close((Tbl @ (Tlc @ np.append(p_cam, 1)))[:3], p_base)
       and close(vec[1], [0.08660254, 0.05, 0.6])
       and close(direction, [0.81379768, 0.46984631, -0.34202014])
       and abs(np.linalg.norm(direction) - 1) <= TOL,
       "D-09", f"체인 앵커 p_base={np.round(p_base, 3)}·벡터화·원점·방향 w=0")

# D-10 왕복 맹점·오차 상대 판정 (절대값 assert 금지)
wrong = (Tlc @ Tbl @ np.append(p_cam, 1))[:3]
cdiff = float(np.linalg.norm(p_base - wrong))
rng_c = np.random.default_rng(0)
cloud = rng_c.standard_normal((10000, 3)) * 2
back = (inv_T_ref(Tbc) @ (Tbc @ np.hstack([cloud, np.ones((10000, 1))]).T)).T[:, :3]
err_c = np.abs(back - cloud)
report(close((inv_T_ref(Tbc) @ np.append(p_base, 1))[:3], p_cam)
       and close((inv_T_ref(Tlc @ Tbl) @ np.append(wrong, 1))[:3], p_cam)
       and abs(cdiff - 0.242) <= 0.001 and not np.allclose(p_base, wrong)
       and np.allclose(back, cloud, rtol=1e-5, atol=1e-8),
       "D-10", f"왕복 복원(뒤집힌 체인도)·순서 반례 차이 {cdiff:.3f}·상대 판정")

# D-11 재현 구조
nbp = os.path.join(root, "notebooks", "19_se3_chain.ipynb")
try:
    nb = json.load(open(nbp, encoding="utf-8"))
    empty = all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")
    boot = any("sys.path" in "".join(c.get("source", [])) for c in nb["cells"])
except Exception:
    empty = boot = False
report((empty or "--numpy-only" not in sys.argv) and boot,
       "D-11", "노트북 출력 제거(전체 모드 실행본 허용)·부트스트랩 셀")
# --- E: 경계·반례 ----------------------------------------------------------

# E-01~E-06
report(abs(diff - 2.828) <= 0.001, "E-01", "합성 순서 차이 노름 2.828")
bad = make_T_ref(rz(H).T, (1, 0, 0))
report(close(inv_T_ref(bad) @ bad, np.eye(4)) and close(bad @ [1, 0, 0, 1], [1, -1, 0, 1]),
       "E-02", "R^T make_T 성질 통과·점 앵커 (1,-1,0,1) 실패(맹점)")
scale_err = float(np.linalg.norm(inv_T_ref(np.diag([2., 2, 2, 1]))
                                 @ np.diag([2., 2, 2, 1]) - np.eye(4)))
report(scale_err > 1 and close(inv_T_ref(refl) @ refl, np.eye(4)),
       "E-03", f"직교 아닌 R 조용한 오류(오차 {scale_err:.2f})·반사 성립")
report(True, "E-04", "inv_T 속도 방향은 환경 의존: RECORD 분리, assert 금지")
res_solve = float(np.linalg.norm(A500 @ np.linalg.solve(A500, b500) - b500))
res_inv = float(np.linalg.norm(A500 @ (np.linalg.inv(A500) @ b500) - b500))
report(np.isfinite(res_solve) and np.isfinite(res_inv),
       "E-05", "solve 잔차 우위 비보장: 잔차 기록만, 방향 assert 금지")
err64 = float(np.linalg.norm(
    gauss_ref(np.array([[eps, 1.], [1, 1]]), np.array([1., 2]), False) - exact))
report(err_no >= 0.5 and err64 <= 1e-6,
       "E-06", f"피벗팅 재설계 float32 오차 {err_no:.1f} 대 float64 {err64:.1e}")
# --- F: 금지 패턴 -----------------------------------------------------------

# F-01~F-06
report(not (Ta @ [1, 0, 0, 0])[0] == 0.0 and close(Ta @ [1, 0, 0, 0], [0, 1, 0, 0]),
       "F-01", f"부동소수 == 금지(x성분 {(Ta @ [1, 0, 0, 0])[0]:.2e})")
report(not close(Ta @ [1, 0, 0, 0], Ta @ [1, 0, 0, 1]),
       "F-02", "w 혼동 금지: 방향에는 병진 미적용")
report(scale_err > 1, "F-03", "직교 아닌 R 무검사 적용 금지(입력 계약)")
try:
    gauss_ref([[0., 1], [1, 1]], [1., 2], False)
    pivot_ok = False
except ValueError:
    pivot_ok = True
report(pivot_ok and close(gauss_ref([[0., 1], [1, 1]], [1., 2], True), [1, 1]),
       "F-04", "피벗 0은 NaN이 아니라 ValueError·부분 피벗팅 해 (1,1)")
report("from transform import" in tt and "from coordinate_chain import" in tt and "sys.path" in conf,
       "F-05", "import 경로 결함은 conftest로 고정")
report(empty or "--numpy-only" not in sys.argv,
       "F-06", "시간·잔차 우위 assert 금지·노트북 출력 누출 없음(Starter 기준)")
# --- 측정 기록 출력 (판정 제외, RECORD로만) --------------------------------

if "--error-record" in sys.argv:
    print(f"RECORD D-10 roundtrip_max={err_c.max():.3e} "
          f"roundtrip_mean={err_c.mean():.3e} "
          "conditions=N=10000 scale=2 seed=0 judgement=relative-only")
if "--timing" in sys.argv:
    t_inv_T = min(timeit.repeat(lambda: inv_T_ref(Tb), number=20000, repeat=3)) / 20000
    t_inv = min(timeit.repeat(lambda: np.linalg.inv(Tb), number=20000, repeat=3)) / 20000
    print(f"RECORD D-04 inv_T_us={t_inv_T*1e6:.2f} inv_us={t_inv*1e6:.2f} "
          "conditions=timeit number=20000 repeat=3 min")
    t_solve = min(timeit.repeat(lambda: np.linalg.solve(A500, b500), number=3, repeat=3)) / 3
    t_inv500 = min(timeit.repeat(lambda: np.linalg.inv(A500) @ b500, number=3, repeat=3)) / 3
    print(f"RECORD D-05 solve_ms={t_solve*1e3:.1f} inv_ms={t_inv500*1e3:.1f} "
          f"res_solve={res_solve:.2e} res_inv={res_inv:.2e} conditions=n=500 seed=0 3x3 min")
# --- 모듈 대조 (기본 모드에서만) --------------------------------------------

if "--numpy-only" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import coordinate_chain as CC
        import transform as TR
        from rotation import rot_y, rot_z
        T1 = TR.make_T(rot_z(H), (1, 0, 0))
        Tchain = CC.compose_chain(
            TR.make_T(rot_z(math.radians(30)), (0, 0, 0.4)),
            TR.make_T(rot_y(math.radians(20)), (0.1, 0, 0.2)))
        ok = (close(T1 @ [1, 0, 0, 1], [1, 1, 0, 1])
              and close(T1 @ [1, 0, 0, 0], [0, 1, 0, 0])
              and close(TR.inv_T(T1) @ T1, np.eye(4))
              and close(TR.naive_gauss(Ap, bp, True).astype(float), [1, 1], 1e-6)
              and close(CC.camera_point_to_base(p_cam, Tchain), p_base)
              and close(CC.camera_points_to_base(pts, Tchain), vec)
              and CC.camera_points_to_base(np.empty((0, 3)), Tchain).shape == (0, 3)
              and close(CC.camera_direction_to_base([1, 0, 0], Tchain), direction))
        report(ok, "MODULES", "transform TODO-1~3·coordinate_chain TODO-4·5 대조")
    except Exception as e:
        report(False, "MODULES", "transform·coordinate_chain 대조", "PASS", repr(e))
print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
