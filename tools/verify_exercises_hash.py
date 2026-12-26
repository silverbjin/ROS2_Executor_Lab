"""연습문제 20문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

20문항을 NumPy로 독립 재계산해 해시로만 대조한다.
"""
import json, math, os, sys
import numpy as np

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
def inv(T):
    Ti = np.eye(4); Ti[:3, :3] = T[:3, :3].T
    Ti[:3, 3] = -T[:3, :3].T @ T[:3, 3]; return Ti
def pt(T, p):
    return (T @ np.append(np.array(p, float), 1))[:3]
def rodrigues(axis, theta):
    n = np.array(axis, float); n = n / np.linalg.norm(n)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0.]])
    return np.eye(3) + math.sin(theta) * K + (1 - math.cos(theta)) * (K @ K)
def axis_angle(R):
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
T1 = mk(rz(H), (0, 1, 0)); T2 = mk(ry(H), (0, 0, 2))
Tbl = mk(rz(math.radians(30)), (0, 0, 0.4))
Tlc = mk(ry(math.radians(20)), (0.1, 0, 0.2)); Tbc = Tbl @ Tlc
p_x = np.array([2., 0.4, 0.5]); p_opt = np.array([0.4, 0.5, 2.])
pbase = pt(Tbc, p_x); wrong = pt(Tlc @ Tbl, p_x)
rng = np.random.default_rng(0); cloud = rng.standard_normal((10000, 3)) * 2
hom = np.hstack([cloud, np.ones((10000, 1))])
back = (inv(Tbc) @ (Tbc @ hom.T)).T[:, :3]
err = np.abs(back - cloud)
axis, theta = axis_angle(Tbc[:3, :3])
q = np.array([math.cos(theta / 2), *(axis * math.sin(theta / 2))])
q_flip = np.array([q[0], -q[1], -q[2], -q[3]])
ax60, th60 = axis_angle(rz(math.radians(60)))
ax180, th180 = axis_angle(rz(math.pi))
refl = np.diag([1., 1, -1])
EXPECTED = {
    "EX-1-L1-1": {"p_base": pt(T1 @ T2, [1, 0, 0]).tolist(),
                  "reversed": pt(T2 @ T1, [1, 0, 0]).tolist()},
    "EX-1-L1-2": {"inv_t": inv(Tbc)[:3, 3].tolist(),
                  "wrong_order_t": (inv(Tbl) @ inv(Tlc))[:3, 3].tolist(),
                  "diff_norm": float(np.linalg.norm(inv(Tbc) - inv(Tbl) @ inv(Tlc)))},
    "EX-1-L2-1": {"p_x_forward": pt(Tbc, p_x).tolist(),
                  "p_optical_coords": pt(Tbc, p_opt).tolist(),
                  "diff_norm": float(np.linalg.norm(pt(Tbc, p_x) - pt(Tbc, p_opt))),
                  "convention_must_state": 1},
    "EX-1-L3-1": {"p_base": pt(Tbl @ inv(inv(Tlc)), p_x).tolist(),
                  "matches_anchor": 1, "static_premise": 1},
    "EX-2-L1-1": {"p_out": pt(mk(rx(H), (1, 2, 3)), [0, 1, 0]).tolist()},
    "EX-2-L1-2": {"origin": pt(Tbc, [0, 0, 0]).tolist(),
                  "shape_rows": 3, "shape_cols": 3},
    "EX-2-L2-1": {"empty_allowed": 1, "single_point_to_points_rejected": 1,
                  "nan_rejected": 1},
    "EX-2-L3-1": {"direction": (Tbc @ np.array([0., 1, 0, 0]))[:3].tolist(),
                  "norm": 1.0, "normal_inverse_transpose_needed": 1},
    "EX-3-L1-1": {"restored": pt(inv(Tbc), pbase).tolist()},
    "EX-3-L1-2": {"wrong": wrong.tolist(),
                  "diff_norm": float(np.linalg.norm(pbase - wrong))},
    "EX-3-L2-1": {"max_err_scale": float(err.max()),
                  "mean_err_scale": float(err.mean()),
                  "absolute_judged": 0, "relative_judged": 1},
    "EX-3-L3-1": {"wrong_roundtrip_err": float(np.linalg.norm(pt(inv(Tlc @ Tbl), wrong) - p_x)),
                  "anchor_pass": 0, "roundtrip_pass": 1},
    "EX-4-L1-1": {"axis": ax60.tolist(), "theta_deg": math.degrees(th60)},
    "EX-4-L1-2": {"theta0_deg": 0.0, "axis0": [0, 0, 0],
                  "theta180_deg": math.degrees(th180),
                  "abs_axis_z": abs(float(ax180[2]))},
    "EX-4-L2-1": {"fake_theta_deg": math.degrees(math.acos(max(-1., min(1., (np.trace(refl) - 1) / 2)))),
                  "refl_det": -1.0,
                  "scale_orth_err": float(np.linalg.norm(4 * np.eye(3) - np.eye(3))),
                  "both_rejected": 1},
    "EX-4-L3-1": {"flip_err": float(np.linalg.norm(rodrigues(-axis, theta) - Tbc[:3, :3])),
                  "pair_err": float(np.linalg.norm(rodrigues(-axis, -theta) - Tbc[:3, :3])),
                  "r_axis_decides_sign": 0},
    "EX-5-L1-1": {"q": [math.cos(H / 2), 0, 0, math.sin(H / 2)]},
    "EX-5-L1-2": {"q_zero": [1, 0, 0, 0], "q_scipy_order": q[[1, 2, 3, 0]].tolist()},
    "EX-5-L2-1": {"diff_from_neg_q": float(np.linalg.norm(q_flip - (-q))),
                  "unit_norm_sufficient": 0},
    "EX-5-L3-1": {"provided_cases": 24, "error_absolute_judged": 0,
                  "scipy_judged": 0, "hand_eye_source": 1},
}

import hashlib
def rnd(x):
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return round(float(x), 10) + 0.0
    return x
canon = json.dumps([rnd(EXPECTED[k]) for k in sorted(EXPECTED)], ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED_HASH = "aca3e96239400744a4cdfb2083afc4e5c28fe8093770e2f66504d6480da2b1ed"
ok = h == EXPECTED_HASH and len(EXPECTED) == 20
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 20문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
