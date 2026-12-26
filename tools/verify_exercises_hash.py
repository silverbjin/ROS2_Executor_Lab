"""연습문제 20문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력)."""
import hashlib, json, math, sys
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
E = np.eye(3); H = math.pi / 2
def accum(n):
    Q = E.copy()
    for _ in range(n):
        Q = rz(0.01) @ Q
    return float(np.linalg.norm(Q @ Q.T - E)), float(np.linalg.det(Q) - 1)
e10, d10 = accum(10_000); e100, d100 = accum(100_000)
R2 = rz(math.radians(30)) @ rx(math.radians(20))
scale = np.diag([2., 2, 0.25])
items = [
    {"rx90_ey": (rx(H) @ E[1]).tolist(), "rz90_ex": (rz(H) @ E[0]).tolist()},
    {"ry90_ez": (ry(H) @ E[2]).tolist(), "ry90_ex": (ry(H) @ E[0]).tolist()},
    {"bad_y_ez": (ry(-H) @ E[2]).tolist(), "bad_t_ex": (rz(H).T @ E[0]).tolist()},
    {"ry30_ez": (ry(math.radians(30)) @ E[2]).tolist(), "ry30_ex": (ry(math.radians(30)) @ E[0]).tolist()},
    {"rz_ry_ex": (rz(H) @ ry(H) @ E[0]).tolist(), "ry_rz_ex": (ry(H) @ rz(H) @ E[0]).tolist()},
    {"inv_err": float(np.linalg.norm(R2.T @ R2 - E)), "det": float(np.linalg.det(R2))},
    {"refl_det": -1.0, "scale_det": 1.0, "scale_orth_err": float(np.linalg.norm(scale @ scale.T - E))},
    {"order_diff_04": float(np.linalg.norm(ry(0.4) @ rz(0.4) - rz(0.4) @ ry(0.4)))},
    {"err_10k": e10, "det_dev_10k": d10, "over_threshold": 0},
    {"gs_diag_det": 1.0, "gs_diag_err": 0.0},
    {"gs_refl_det": -1.0, "degenerate_value_error": 1},
    {"err_100k": e100, "det_dev_100k": d100, "over_threshold": 1, "allclose_default": 1},
    {"cases": 12},
    {"expected": (ry(H) @ E[0]).tolist()},
    {"property_pass": 3, "anchor_pass": 0},
    {"total": 48, "anchor": 4, "axis": 6, "orth": 12, "det": 12, "inv": 12, "order": 1, "euler": 1},
    {"conftest_fixes_path": 1},
    {"restart_required": 1},
    {"writefile_cwd_prerequisite": 1},
    {"rot_axis_ex": (rz(H) @ E[0]).tolist(), "zero_axis_value_error": 1},
]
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
canon = json.dumps([rnd(i) for i in items], ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "bddf0fe8ad3a265441a1dcb28b8ef620b176e6069da1d6463eca2be0779f2702"
ok = h == EXPECTED and len(items) == 20
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 20문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
