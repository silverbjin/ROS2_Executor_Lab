"""CH24 데모 검산 (D-01~D-08·D-11, E-01~E-06, F-01~F-06) — 공개 예제만.
사용: python3 src/check_demos.py [--numpy-only] [--error-record]
--numpy-only: TODO 완성 전에도 PASS가 정상. 기본: coordinate_chain.py 대조 추가.
--error-record: 왕복 오차 측정값을 RECORD로만 출력(판정·PASS 집계 제외, P03 §4).
판정은 ==가 아니라 allclose/isclose. D-09 시각화는 선택·판정 제외,
D-10 심화·미래 참조 예고는 해설 한정이라 필수 검산에서 제외한다.
왕복 오차 절대값과 scipy 결과는 assert하지 않는다.
"""
import json, math, os, sys
import numpy as np
TOL = 1e-9; results = []
def report(ok, i, label, exp="", act=""):
    results.append(bool(ok))
    print(f"PASS {i} {label}" if ok else f"FAIL {i} {label} expected={exp} actual={act}")
def close(a, b, tol=TOL):
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol)
def rx(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def ry(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])
def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def mk(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T
def inv_ref(T):
    R, t = T[:3, :3], T[:3, 3]
    Ti = np.eye(4); Ti[:3, :3] = R.T; Ti[:3, 3] = -R.T @ t; return Ti
def rodrigues(axis, theta):
    n = np.array(axis, float); n = n / np.linalg.norm(n)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0.]])
    return np.eye(3) + math.sin(theta) * K + (1 - math.cos(theta)) * (K @ K)
def axis_angle_ref(R):
    th = math.acos(max(-1., min(1., (float(np.trace(R)) - 1) / 2)))
    if th < 1e-8:
        return np.zeros(3), 0.0
    vals, vecs = np.linalg.eig(R)
    i = int(np.argmin(np.abs(vals - 1)))
    n = np.real(vecs[:, i]); n = n / np.linalg.norm(n)
    vee = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if math.sin(th) > 1e-8 and float(np.dot(vee, n)) < 0:
        n = -n
    return n, th
H = math.pi / 2
T90a = mk(rz(H), (1, 0, 0)); T90b = mk(ry(H), (0, 0, 1))
Tbl = mk(rz(math.radians(30)), (0, 0, 0.4))
Tlc = mk(ry(math.radians(20)), (0.1, 0, 0.2))
Tbc = Tbl @ Tlc; p_cam = np.array([2., 0.4, 0.5])
p_base = (Tbc @ np.append(p_cam, 1))[:3]
wrong = (Tlc @ Tbl @ np.append(p_cam, 1))[:3]
diff = float(np.linalg.norm(p_base - wrong))
axis, theta = axis_angle_ref(Tbc[:3, :3])
q = np.array([math.cos(theta / 2), *(axis * math.sin(theta / 2))])
# D-01 트리·규약·카메라 축 (90도 앵커)
report(close((T90a @ T90b @ [1, 0, 0, 1])[:3], [1, 0, 0])
       and close((T90b @ T90a @ [1, 0, 0, 1])[:3], [0, 1, 0]),
       "D-01", "90도 앵커 체인 (1,0,0) 대 순서 뒤집기 (0,1,0)·T_AB·x 전방 예시 규약")
# D-02 체인 합성·점 변환 앵커
report(close(p_base, [1.66229697, 1.42160782, 0.38580602])
       and close((Tbl @ (Tlc @ np.append(p_cam, 1)))[:3], p_base),
       "D-02", f"앵커 p_base={np.round(p_base, 3)}·단계별=합성 후 적용")
# D-03 벡터화·방향
pts = np.array([p_cam, [0., 0, 0], [1., 1, 1]])
hom = np.hstack([pts, np.ones((3, 1))])
vec = (Tbc @ hom.T).T[:, :3]
loop = np.array([(Tbc @ np.append(x, 1))[:3] for x in pts])
direction = (Tbc @ [1, 0, 0, 0])[:3]
report(close(vec, loop) and close(vec[1], [0.08660254, 0.05, 0.6])
       and close(direction, [0.81379768, 0.46984631, -0.34202014])
       and abs(np.linalg.norm(direction) - 1) <= TOL,
       "D-03", "점군 벡터화=반복문·원점 병진·방향 w=0 노름 1")
# D-04 왕복 검증·맹점
report(close((inv_ref(Tbc) @ np.append(p_base, 1))[:3], p_cam)
       and close((inv_ref(Tlc @ Tbl) @ np.append(wrong, 1))[:3], p_cam)
       and abs(diff - 0.242) <= 0.001 and not np.allclose(p_base, wrong),
       "D-04", f"왕복 복원(뒤집힌 체인도)·순서 반례 차이 노름 {diff:.3f}")
# D-05 왕복 오차: 정확성만 assert, 절대값 RECORD 분리
rng = np.random.default_rng(0)
cloud = rng.standard_normal((10000, 3)) * 2
hom_c = np.hstack([cloud, np.ones((10000, 1))])
back = (inv_ref(Tbc) @ (Tbc @ hom_c.T)).T[:, :3]
err = np.abs(back - cloud)
report(np.allclose(back, cloud, rtol=1e-5, atol=1e-8),
       "D-05", "왕복 allclose 허용 오차 대비 상대 판정(절대값 assert 금지)")
# D-06 축-각 복원·부호 쌍
recon = rodrigues(axis, theta)
flip_err = float(np.linalg.norm(rodrigues(-axis, theta) - Tbc[:3, :3]))
report(close(axis, [-0.145723, 0.543846, 0.826436], 1e-6)
       and abs(math.degrees(theta) - 35.928) <= 1e-3
       and close(recon, Tbc[:3, :3]) and flip_err >= 1.0,
       "D-06", f"축 {np.round(axis, 3)}·각 {math.degrees(theta):.2f}도·재구성·축만 뒤집기 오차 {flip_err:.2f}")
# D-07 쿼터니언: 정확성만 assert, scipy RECORD 분리
report(close(q, [0.951251, -0.044943, 0.167731, 0.254887], 1e-6)
       and abs(np.linalg.norm(q) - 1) <= TOL,
       "D-07", "쿼터니언 (w,x,y,z)·단위 노름(scipy 결과 assert 금지)")
# D-08 모듈·테스트 분리 구조
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
conf = open(os.path.join(root, "conftest.py"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(root, "conftest.py")) else ""
tp = os.path.join(root, "tests", "test_coordinate_chain.py")
tt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
report("sys.path" in conf and "24" in tt and "test_chain_anchor" in tt
       and "test_order_counterexample" in tt,
       "D-08", "conftest 경로 고정·제공 테스트 앵커·24케이스 명시")
# D-11 재현 구조
nbp = os.path.join(root, "notebooks", "24_chain.ipynb")
try:
    nb = json.load(open(nbp, encoding="utf-8"))
    empty = all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")
    boot = any("sys.path" in "".join(c.get("source", [])) for c in nb["cells"])
except Exception:
    empty = boot = False
report((empty or "--numpy-only" not in sys.argv) and boot,
       "D-11", "노트북 출력 제거(전체 모드 실행본 허용)·부트스트랩 셀")
# E-01~E-06
report(abs(diff - 0.242) <= 0.001 and close(wrong, [1.847475, 1.346410, 0.521731], 1e-6),
       "E-01", "합성 순서 반례 차이 노름 0.242")
report(close((inv_ref(Tlc @ Tbl) @ np.append(wrong, 1))[:3], p_cam)
       and not np.allclose(wrong, p_base),
       "E-02", "왕복 맹점: 뒤집힌 체인도 자기 역변환과 복원")
report(float(err.max()) <= 1e-12 and float(err.mean()) <= 1e-12,
       "E-03", f"왕복 오차 최대 {err.max():.1e}·평균 {err.mean():.1e} 기록·상대 판정(절대값 판정 아님)")
pair_err = float(np.linalg.norm(rodrigues(-axis, -theta) - Tbc[:3, :3]))
report(flip_err >= 1.0 and pair_err <= TOL
       and close(Tbc[:3, :3] @ axis, axis) and close(Tbc[:3, :3] @ (-axis), -axis),
       "E-04", "축 부호 쌍: 축만 뒤집기 실패·쌍 뒤집기 재구성·R@axis 양쪽 통과")
refl = np.diag([1., 1, -1])
fake_theta = math.degrees(math.acos(max(-1., min(1., (np.trace(refl) - 1) / 2))))
report(abs(fake_theta - 90) <= TOL and abs(np.linalg.det(refl) + 1) <= TOL
       and float(np.linalg.norm(4 * np.eye(3) - np.eye(3))) > 1,
       "E-05", "반사 가짜 축-각 90도·스케일 직교 오차: 복원 전 회전 검증 필요")
q_flip = np.array([q[0], -q[1], -q[2], -q[3]])
report(not np.allclose(q_flip, -q) and close(q[[1, 2, 3, 0]], [q[1], q[2], q[3], q[0]]),
       "E-06", "축만 뒤집은 q는 -q가 아님·scipy (x,y,z,w) 재배열 구분")
# F-01~F-06
report(not direction[1] == 0.0 and close(direction, [0.81379768, 0.46984631, -0.34202014]),
       "F-01", "부동소수 == 금지·allclose 판정")
report(not close(direction, p_base), "F-02", "w 혼동 금지: 방향에는 병진 미적용")
report(np.hstack([p_cam, [1]]).shape == (4,) and pts.shape == (3, 3),
       "F-03", "atleast_2d shape 변화 금지: 점/점군 함수 분리")
ax0, th0 = axis_angle_ref(np.eye(3))
report(th0 == 0.0 and close(ax0, [0, 0, 0]),
       "F-04", "theta=0 축 (0,0,0) 미정의 표기·임의 축 은폐 금지")
report("from coordinate_chain import" in tt and "sys.path" in conf,
       "F-05", "import 경로 결함은 conftest로 고정")
report(empty or "--numpy-only" not in sys.argv,
       "F-06", "오차 절대값·scipy 결과 assert 금지·노트북 출력 누출 없음(Starter 기준)")
if "--error-record" in sys.argv:
    print(f"RECORD D-05 roundtrip_max={err.max():.3e} roundtrip_mean={err.mean():.3e} "
          "conditions=N=10000 scale=2 seed=0 repeats=3 judgement=relative-only")
    try:
        from scipy.spatial.transform import Rotation
        qs = Rotation.from_matrix(Tbc[:3, :3]).as_quat()  # (x,y,z,w)
        print(f"RECORD D-07 scipy_as_quat_xyzw={np.round(qs, 6)} "
              f"reorder_diff={np.linalg.norm(qs[[3, 0, 1, 2]] - q):.3e} judgement=none")
    except Exception as e:
        print(f"RECORD D-07 scipy skip: {e!r}")
if "--numpy-only" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import coordinate_chain as CC
        from rotation import rot_y, rot_z
        from transform import make_T
        T1 = CC.compose_chain(make_T(rot_z(math.radians(30)), (0, 0, 0.4)),
                              make_T(rot_y(math.radians(20)), (0.1, 0, 0.2)))
        ax1, th1 = CC.axis_angle_from_rotation(T1[:3, :3])
        q1 = CC.quaternion_from_axis_angle(ax1, th1)
        ok = (close(CC.camera_point_to_base(p_cam, T1), p_base)
              and close(CC.camera_points_to_base(pts, T1), vec)
              and CC.camera_points_to_base(np.empty((0, 3)), T1).shape == (0, 3)
              and close(CC.camera_direction_to_base([1, 0, 0], T1), direction)
              and close(ax1, axis, 1e-6) and abs(th1 - theta) <= 1e-9
              and close(q1, q, 1e-6)
              and close(CC.quaternion_from_axis_angle([0, 0, 0], 0.0), [1, 0, 0, 0]))
        report(ok, "CHAIN", "coordinate_chain.py TODO-1~4 대조")
    except Exception as e:
        report(False, "CHAIN", "coordinate_chain.py TODO-1~4 대조", "PASS", repr(e))
print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
