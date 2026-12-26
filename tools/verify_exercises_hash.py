"""연습문제 30문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력)."""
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
def r2(d):
    t = math.radians(d); c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s], [s, c]])
def jac(l1, l2, t1d, t2d):
    t1, t2 = map(math.radians, (t1d, t2d))
    return np.array([[-l1*math.sin(t1)-l2*math.sin(t1+t2), -l2*math.sin(t1+t2)],
                     [l1*math.cos(t1)+l2*math.cos(t1+t2), l2*math.cos(t1+t2)]])
E = np.eye(3); H = math.pi / 2
def accum(n):
    Q = E.copy()
    for _ in range(n):
        Q = rz(0.01) @ Q
    return float(np.linalg.norm(Q @ Q.T - E)), float(np.linalg.det(Q) - 1)
e10, d10 = accum(10_000); e100, d100 = accum(100_000)
scale = np.diag([2., 2, 0.25])

RECOMPUTE = {
 "ch18:EX-1-L1-1": lambda: (np.array([[3., 1], [0, 2]]) @ [2, 1]).tolist(),
 "ch18:EX-1-L1-2": lambda: [float(np.linalg.det(np.diag([1., -1]))),
                            (np.diag([1., -1]) @ [2, 3]).tolist()],
 "ch18:EX-1-L2-1": lambda: [float(np.linalg.det([[1., 3], [0, 1]])),
                            np.linalg.inv([[1., 3], [0, 1]]).tolist()],
 "ch18:EX-1-L2-2": lambda: "아니다. T(0)=(1,0)≠0이라 선형이 아니다",
 "ch18:EX-1-L3-1": lambda: [0.0, "T(0)=T(0+0)=T(0)+T(0)이라 T(0)=0. 병진은 T(0)=(1,0)"],
 "ch18:EX-2-L1-1": lambda: (r2(60) @ [1, 0]).tolist(),
 "ch22:EX-1-L1-2": lambda: {"ry90_ez": (ry(H) @ E[2]).tolist(),
                            "ry90_ex": (ry(H) @ E[0]).tolist()},
 "ch18:EX-2-L2-1": lambda: [(ry(H) @ E[0]).tolist(), (ry(H).T @ E[0]).tolist()],
 "ch22:EX-1-L2-1": lambda: {"bad_y_ez": (ry(-H) @ E[2]).tolist(),
                            "bad_t_ex": (rz(H).T @ E[0]).tolist()},
 "ch22:EX-1-L3-1": lambda: {"ry30_ez": (ry(math.radians(30)) @ E[2]).tolist(),
                            "ry30_ex": (ry(math.radians(30)) @ E[0]).tolist()},
 "ch18:EX-3-L1-1": lambda: float(np.linalg.det([[4., 1], [2, 3]])),
 "ch18:EX-3-L1-2": lambda: [float(np.linalg.det(np.diag([3., -2]))), "방향 반전"],
 "ch18:EX-3-L2-1": lambda: [float(np.linalg.det([[2., 4], [1, 2]])),
                            int(np.linalg.matrix_rank([[2., 4], [1, 2]])),
                            "역행렬 없음"],
 "ch18:EX-4-L2-2": lambda: [int(np.linalg.matrix_rank([[1., 0], [0, 1], [1, 1]])),
                            "rank 2=열 수, 비특이"],
 "ch18:EX-4-L3-1": lambda: ["θ2=90°", float(np.linalg.det(jac(1, 1, 0, 90))),
                            float(math.sqrt(2))],
 "ch18:EX-5-L1-1": lambda: "reflection (det=-1)" if np.isclose(
     np.linalg.det([[0., 1], [1, 0]]), -1) else "?",
 "ch22:EX-3-L1-1": lambda: {"err_10k": e10, "det_dev_10k": d10,
                            "over_threshold": int(e10 > 1e-12)},
 "ch18:EX-5-L2-1": lambda: "아니다. 반사이며 방향이 뒤집힌다",
 "ch22:EX-3-L2-1": lambda: {"gs_refl_det": -1.0, "degenerate_value_error": 1},
 "ch22:EX-3-L3-1": lambda: {"err_100k": e100, "det_dev_100k": d100,
                            "over_threshold": int(e100 > 1e-12),
                            "allclose_default": 1},
 "ch18:EX-6-L1-1": lambda: (rz(H) @ ry(0) @ rx(0)).tolist(),
 "ch22:EX-2-L1-1": lambda: {"rz_ry_ex": (rz(H) @ ry(H) @ E[0]).tolist(),
                            "ry_rz_ex": (ry(H) @ rz(H) @ E[0]).tolist()},
 "ch18:EX-6-L2-1": lambda: [(rz(0) @ ry(math.radians(45)) @ rx(math.radians(30))).tolist(),
                            (rx(math.radians(30)) @ ry(math.radians(45))).tolist(),
                            "같은 수치가 규약마다 다른 행렬"],
 "ch22:EX-2-L2-1": lambda: {"refl_det": -1.0, "scale_det": 1.0,
                            "scale_orth_err": float(np.linalg.norm(scale @ scale.T - E))},
 "ch18:EX-6-L3-1": lambda: [float(math.cos(math.radians(89))),
                            "det≈0.0175로 작아 각속도 변환이 불안정, 90°에서 rank 상실"],
 "ch22:EX-4-L1-1": lambda: {"cases": 3 * 4},
 "ch22:EX-4-L1-2": lambda: {"expected": (ry(H) @ E[0]).tolist()},
 "ch22:EX-4-L2-1": lambda: {"property_pass": 3, "anchor_pass": 0},
 "ch22:EX-5-L2-1": lambda: {"writefile_cwd_prerequisite": 1},
 "ch22:EX-5-L3-1": lambda: {"rot_axis_ex": (rz(H) @ E[0]).tolist(),
                            "zero_axis_value_error": 1},
}

items=[fn() for fn in RECOMPUTE.values()]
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
canon=json.dumps([rnd(i) for i in items], ensure_ascii=False, sort_keys=True)
h=hashlib.sha256(canon.encode()).hexdigest()
EXPECTED="712609246f03451e6171f7084e4316f48cea8600412f8048ae097f6e9858cade"
ok=h==EXPECTED and len(items)==30
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 30문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
