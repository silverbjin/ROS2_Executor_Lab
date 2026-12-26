"""CH23 데모 검산 (D-01~D-08·D-11, E-01~E-06, F-01~F-06) — 공개 예제만.
사용: python3 src/check_demos.py [--numpy-only] [--timing]
--numpy-only: TODO 완성 전에도 PASS가 정상. 기본: transform.py 대조 추가.
--timing: 시간·잔차 측정값을 RECORD로만 출력(판정·PASS 집계 제외, P03 §4).
판정은 ==가 아니라 allclose/isclose. D-09 시각화는 선택·판정 제외,
D-10 미래 참조 예고는 해설 한정이라 필수 검산에서 제외한다.
"""
import json, math, os, sys, timeit
import numpy as np
TOL = 1e-9; results = []
def report(ok, i, label, exp="", act=""):
    results.append(bool(ok))
    print(f"PASS {i} {label}" if ok else f"FAIL {i} {label} expected={exp} actual={act}")
def close(a, b, tol=TOL):
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol)
def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def make_T_ref(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T
def inv_T_ref(T):
    R, t = T[:3, :3], T[:3, 3]
    Ti = np.eye(4); Ti[:3, :3] = R.T; Ti[:3, 3] = -R.T @ t; return Ti
def gauss_ref(A, b, use_pivot=False):
    A = np.array(A); b = np.array(b)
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
H = math.pi / 2
Ta = make_T_ref(rz(H), (1, 0, 0)); Tt = make_T_ref(np.eye(3), (0, 2, 0))
Tb = make_T_ref(rz(math.radians(40)), (1, 0.6, 0.3))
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
x = np.arange(6.); y = np.array([1.2, 2.1, 3.4, 4.2, 5.9, 7.0])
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
tp = os.path.join(root, "tests", "test_transform.py")
tt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
report("sys.path" in conf and "19" in tt and "test_point_anchor" in tt
       and "test_composition_order_matters" in tt,
       "D-08", "conftest 경로 고정·제공 테스트 앵커·19케이스 명시")
# D-11 재현 구조
nbp = os.path.join(root, "notebooks", "23_transform.ipynb")
try:
    nb = json.load(open(nbp, encoding="utf-8"))
    empty = all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")
    boot = any("sys.path" in "".join(c.get("source", [])) for c in nb["cells"])
except Exception:
    empty = boot = False
report((empty or "--numpy-only" not in sys.argv) and boot,
       "D-11", "노트북 출력 제거(전체 모드 실행본 허용)·부트스트랩 셀")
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
# F-01~F-06
report(not (Ta @ [1, 0, 0, 0])[0] == 0.0 and close(Ta @ [1, 0, 0, 0], [0, 1, 0, 0]),
       "F-01", f"부동소수 == 금지(x성분 {(Ta @ [1, 0, 0, 0])[0]:.2e})")
report(not close(Ta @ [1, 0, 0, 0], Ta @ [1, 0, 0, 1]),
       "F-02", "w 혼동 금지: 방향에는 병진 미적용")
report(scale_err > 1, "F-03", "직교 아닌 R 무검사 적용 금지(입력 계약)")
try:
    gauss_ref([[0., 1], [1, 1]], [1., 2], False); pivot_ok = False
except ValueError:
    pivot_ok = True
report(pivot_ok and close(gauss_ref([[0., 1], [1, 1]], [1., 2], True), [1, 1]),
       "F-04", "피벗 0은 NaN이 아니라 ValueError·부분 피벗팅 해 (1,1)")
report("from transform import" in tt and "sys.path" in conf,
       "F-05", "import 경로 결함은 conftest로 고정")
report(empty or "--numpy-only" not in sys.argv,
       "F-06", "시간·잔차 우위 assert 금지·노트북 출력 누출 없음(Starter 기준)")
if "--timing" in sys.argv:
    t_inv_T = min(timeit.repeat(lambda: inv_T_ref(Tb), number=20000, repeat=3)) / 20000
    t_inv = min(timeit.repeat(lambda: np.linalg.inv(Tb), number=20000, repeat=3)) / 20000
    print(f"RECORD D-04 inv_T_us={t_inv_T*1e6:.2f} inv_us={t_inv*1e6:.2f} "
          "conditions=timeit number=20000 repeat=3 min")
    t_solve = min(timeit.repeat(lambda: np.linalg.solve(A500, b500), number=3, repeat=3)) / 3
    t_inv500 = min(timeit.repeat(lambda: np.linalg.inv(A500) @ b500, number=3, repeat=3)) / 3
    print(f"RECORD D-05 solve_ms={t_solve*1e3:.1f} inv_ms={t_inv500*1e3:.1f} "
          f"res_solve={res_solve:.2e} res_inv={res_inv:.2e} conditions=n=500 seed=0 3x3 min")
if "--numpy-only" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import transform as TR
        from rotation import rot_z
        T1 = TR.make_T(rot_z(H), (1, 0, 0))
        ok = (close(T1 @ [1, 0, 0, 1], [1, 1, 0, 1])
              and close(T1 @ [1, 0, 0, 0], [0, 1, 0, 0])
              and close(TR.inv_T(T1) @ T1, np.eye(4))
              and close(TR.naive_gauss(Ap, bp, True).astype(float), [1, 1], 1e-6))
        report(ok, "TRANSFORM", "transform.py TODO-1~3 대조")
    except Exception as e:
        report(False, "TRANSFORM", "transform.py TODO-1~3 대조", "PASS", repr(e))
print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
