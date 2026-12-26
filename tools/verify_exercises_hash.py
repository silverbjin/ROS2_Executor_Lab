"""연습문제 30문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

시간·잔차·왕복 오차 방향·절대값은 판정에서 제외한다.
"""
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
def mk(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T
def inv_ref(T):
    R, t = T[:3, :3], T[:3, 3]
    Ti = np.eye(4); Ti[:3, :3] = R.T; Ti[:3, 3] = -R.T @ t; return Ti
def gauss(A, b, use_pivot=False):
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
Ta = mk(rz(H), (1, 0, 0))
Tbl = mk(rz(math.radians(30)), (0, 0, 0.4))
Tlc = mk(ry(math.radians(20)), (0.1, 0, 0.2))
Tbc = Tbl @ Tlc
eps = 1e-8
Ap = np.array([[eps, 1], [1, 1]], dtype=np.float32)
bp = np.array([1, 2], dtype=np.float32)
exact = np.array([1 / (1 - eps), 1 - eps / (1 - eps)])
err_no32 = float(np.linalg.norm(gauss(Ap, bp, False).astype(float) - exact))
err_piv32 = float(np.linalg.norm(gauss(Ap, bp, True).astype(float) - exact))
err_no64 = float(np.linalg.norm(
    gauss(np.array([[eps, 1.], [1, 1]]), np.array([1., 2]), False) - exact))
x_ls = np.arange(4.); y_ls = np.array([1., 2, 2, 4])
A_ls = np.column_stack([x_ls, np.ones(4)])
coef_ls, *_ = np.linalg.lstsq(A_ls, y_ls, rcond=None)
A_rd = np.array([[1., 1], [2, 2], [3, 3]]); y_rd = np.array([1., 2, 3])
coef_rd, res_rd, rank_rd, _ = np.linalg.lstsq(A_rd, y_rd, rcond=None)
try:
    np.linalg.solve(A_rd.T @ A_rd, A_rd.T @ y_rd); normal_fails = 0
except np.linalg.LinAlgError:
    normal_fails = 1
Tb = mk(rz(math.radians(40)), (1, 0.6, 0.3))
refl = mk(np.diag([1., 1, -1]), (1, 0, 0))
bad = mk(rz(H).T, (1, 0, 0))
wrong_chain = (Tlc @ Tbl @ np.append([2., 0.4, 0.5], 1))[:3]
p_base = (Tbc @ np.append([2., 0.4, 0.5], 1))[:3]

RECOMPUTE = {
 "ch19:EX-1-L1-1": lambda: (mk(rz(H), (2, 0, 0)) @ [1, 0, 0, 1])[:3].tolist(),
 "ch23:EX-1-L1-2": lambda: {"point30": (mk(rz(math.radians(30)), (2, 0, 0))
     @ [1, 0, 0, 1]).tolist(), "shape_rows": 4},
 "ch19:EX-1-L2-1": lambda: [(np.array([[1., 2], [0, 1]]) @ [0, 1]).tolist(),
     float(np.array([1., 0]) @ (np.array([[1., 2], [0, 1]]) @ [0, 1])),
     (np.linalg.inv(np.array([[1., 2], [0, 1]])).T @ [0, 1]).tolist(),
     float(np.array([1., 0]) @ (np.linalg.inv(
         np.array([[1., 2], [0, 1]])).T @ [0, 1]))],
 "ch23:EX-1-L2-1": lambda: {
     "scale_orth_err": float(np.linalg.norm(4 * np.eye(3) - np.eye(3))),
     "shear_orth_err": float(np.linalg.norm(
         np.array([[1., 0.5, 0], [0, 1, 0], [0, 0, 1]])
         @ np.array([[1., 0.5, 0], [0, 1, 0], [0, 0, 1]]).T - np.eye(3))),
     "both_rejected": 1},
 "ch23:EX-1-L3-1": lambda: {"refl_det": float(np.linalg.det(np.diag([1., 1, -1]))),
     "refl_inv_err": float(np.linalg.norm(inv_ref(refl) @ refl - np.eye(4))),
     "float32_rejected_default": int(float(np.linalg.norm(
         rz(math.radians(40)).astype(np.float32).astype(float)
         @ rz(math.radians(40)).astype(np.float32).astype(float).T
         - np.eye(3))) > 1e-8)},
 "ch19:EX-2-L1-1": lambda: [(Ta @ mk(np.eye(3), (0, 1, 0)))[:3, :3].tolist(),
     (Ta @ mk(np.eye(3), (0, 1, 0)))[:3, 3].tolist()],
 "ch23:EX-2-L1-2": lambda: {"inv_t": inv_ref(Ta)[:3, 3].tolist(),
     "roundtrip_err": float(np.linalg.norm(
         inv_ref(Ta) @ (Ta @ [1., 2, 3, 1]) - [1., 2, 3, 1]))},
 "ch23:EX-2-L2-1": lambda: {"bad_point": (bad @ [1, 0, 0, 1]).tolist(),
     "property_pass": int(np.allclose(inv_ref(bad) @ bad, np.eye(4))),
     "anchor_pass": int(np.allclose(bad @ [1, 0, 0, 1], [1, 1, 0, 1]))},
 "ch19:EX-2-L2-2": lambda: [float(np.max(np.abs(
     mk(np.diag([2., 1, 1]), (1, 0, 0))
     @ mk(np.diag([2., 1, 1]), (-2, 0, 0)) - np.eye(4)))),
     "ValueError: R 직교·det=+1 아님, 일반 inv 사용"],
 "ch19:EX-2-L3-1": lambda: (mk(rz(-H), (0, 1, 0)) @ mk(rx(H), (0, 0, 1))
     @ [1, 0, 0, 1])[:3].tolist(),
 "ch24:EX-1-L1-1": lambda: {
     "p_base": (mk(rz(H), (0, 1, 0)) @ mk(ry(H), (0, 0, 2)) @ [1, 0, 0, 1])[:3].tolist(),
     "reversed": (mk(ry(H), (0, 0, 2)) @ mk(rz(H), (0, 1, 0)) @ [1, 0, 0, 1])[:3].tolist()},
 "ch24:EX-2-L1-2": lambda: {"origin": (Tbc @ [0, 0, 0, 1])[:3].tolist(),
     "shape_rows": 3, "shape_cols": 3},
 "ch24:EX-1-L2-1": lambda: {
     "p_x_forward": p_base.tolist(),
     "p_optical_coords": (Tbc @ np.append([0.4, 0.5, 2.], 1))[:3].tolist(),
     "diff_norm": float(np.linalg.norm(
         p_base - (Tbc @ np.append([0.4, 0.5, 2.], 1))[:3])),
     "convention_must_state": 1},
 "ch24:EX-2-L2-1": lambda: {"empty_allowed": 1,
     "single_point_to_points_rejected": 1, "nan_rejected": 1},
 "ch24:EX-3-L3-1": lambda: {
     "wrong_roundtrip_err": float(np.linalg.norm(
         (inv_ref(Tlc @ Tbl) @ np.append(wrong_chain, 1))[:3] - [2., 0.4, 0.5])),
     "anchor_pass": int(np.allclose(wrong_chain, p_base)),
     "roundtrip_pass": int(np.allclose(
         (inv_ref(Tlc @ Tbl) @ np.append(wrong_chain, 1))[:3], [2., 0.4, 0.5]))},
 "ch19:EX-3-L1-1": lambda: [np.linalg.solve(
     np.array([[3., 1], [1, 2]]), [5, 5]).tolist(),
     [int(np.linalg.matrix_rank(np.array([[3., 1], [1, 2]]))),
      int(np.linalg.matrix_rank(np.column_stack(
          [np.array([[3., 1], [1, 2]]), [5, 5]])))], "unique"],
 "ch23:EX-4-L1-2": lambda: {"pivot_x": gauss(
     [[0., 1], [1, 1]], [1., 2], True).tolist(), "no_pivot_value_error": 1},
 "ch19:EX-3-L2-1": lambda: [int(np.linalg.matrix_rank(
     np.array([[1., 2], [2, 4]]))),
     int(np.linalg.matrix_rank(np.column_stack(
         [np.array([[1., 2], [2, 4]]), [3, 6]]))), 1, "infinite"],
 "ch23:EX-4-L2-1": lambda: {"err_no_pivot_f32": err_no32,
     "err_pivot_f32": err_piv32},
 "ch23:EX-4-L3-1": lambda: {"cond": float(np.linalg.cond(
     np.array([[eps, 1.], [1, 1]]))), "err_no_pivot_f64": err_no64,
     "singular_value_error": 1},
 "ch23:EX-3-L1-1": lambda: {"inv_match_err": float(np.linalg.norm(
     inv_ref(Tb) - np.linalg.inv(Tb))), "last_row_preserved": int(
     np.allclose(inv_ref(Tb)[3], [0, 0, 0, 1]))},
 "ch23:EX-3-L1-2": lambda: {
     "x_solve": np.linalg.solve(np.array([[2., 1], [1, 3]]), [5, 10]).tolist(),
     "x_inv": (np.linalg.inv(np.array([[2., 1], [1, 3]])) @ [5, 10]).tolist()},
 "ch19:EX-4-L2-2": lambda: [np.linalg.solve(
     np.array([[3., 1], [1, 2]]), [5, 5]).tolist(),
     "solve: 연산·오차 유리, 역행렬 자체가 필요할 때만 inv"],
 "ch23:EX-3-L2-1": lambda: {"speed_guaranteed": 0, "record_only": 1,
     "direction_is_answer": 0},
 "ch23:EX-3-L3-1": lambda: {"residual_guaranteed": 0,
     "multi_rhs_solve_reuse": 1, "assert_superiority": 0},
 "ch19:EX-5-L1-2": lambda: [[float(np.linalg.lstsq(
     np.column_stack([np.arange(3.), np.ones(3)]), [0., 1, 1],
     rcond=None)[0][1]), float(np.linalg.lstsq(
     np.column_stack([np.arange(3.), np.ones(3)]), [0., 1, 1],
     rcond=None)[0][0])],
     float(np.sum(([0., 1, 1] - np.column_stack(
         [np.arange(3.), np.ones(3)]) @ np.linalg.lstsq(
         np.column_stack([np.arange(3.), np.ones(3)]), [0., 1, 1],
         rcond=None)[0]) ** 2))],
 "ch23:EX-5-L1-1": lambda: {"coef": coef_ls.tolist()},
 "ch23:EX-5-L2-1": lambda: {"coef_min_norm": coef_rd.tolist(),
     "rank": int(rank_rd), "normal_eq_fails": normal_fails,
     "residuals_empty": int(len(res_rd) == 0)},
 "ch19:EX-5-L2-2": lambda: np.polyfit([0., 1, 2], [0., 1, 1], 1).tolist(),
 "ch23:EX-5-L3-1": lambda: {"cond_A": float(np.linalg.cond(A_ls)),
     "cond_AtA": float(np.linalg.cond(A_ls.T @ A_ls)),
     "provided_cases": 28, "timing_direction_judged": 0},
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
EXPECTED="b90b21f13624c0ab8a028f4bb9ae3b39902f0f8cfc975aa2fdb4581715bda354"
ok=h==EXPECTED and len(items)==30
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 30문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
