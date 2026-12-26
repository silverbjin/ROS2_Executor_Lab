"""연습문제 20문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력)."""
import hashlib, json, math, sys
import numpy as np

def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rx(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def mk(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T
def inv_ref(T):
    R, t = T[:3, :3], T[:3, 3]; Ti = np.eye(4)
    Ti[:3, :3] = R.T; Ti[:3, 3] = -R.T @ t; return Ti
def gauss(A, b, use_pivot=False):
    A = np.array(A); b = np.array(b)
    dtype = np.result_type(A.dtype, b.dtype, np.float32)
    n = A.shape[0]; M = np.hstack([A, b.reshape(n, 1)]).astype(dtype)
    for k in range(n):
        if use_pivot:
            p = k + int(np.argmax(np.abs(M[k:, k]))); M[[k, p]] = M[[p, k]]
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
Ta = mk(rz(H), [1, 0, 0]); Tt = mk(np.eye(3), [0, 2, 0])
shear = np.array([[1., .5, 0], [0, 1, 0], [0, 0, 1]])
refl = mk(np.diag([1., 1, -1]), [1, 0, 0]); bad = mk(rz(H).T, [1, 0, 0])
TAB = mk(rz(H), [1, 0, 0]); TBC = mk(rx(H), [0, 1, 0])
Tb = mk(rz(math.radians(40)), [1, .6, .3])
Ap32 = np.array([[1e-8, 1], [1, 1]], dtype=np.float32)
bp32 = np.array([1, 2], dtype=np.float32)
exact = np.array([1 / (1 - 1e-8), 1 - 1e-8 / (1 - 1e-8)])
err_no32 = float(np.linalg.norm(gauss(Ap32, bp32, False).astype(float) - exact))
err_piv32 = float(np.linalg.norm(gauss(Ap32, bp32, True).astype(float) - exact))
err_no64 = float(np.linalg.norm(gauss([[1e-8, 1.], [1, 1]], [1., 2], False) - exact))
try:
    gauss([[1., 2], [2, 4]], [3., 6], True); singular = 0
except ValueError:
    singular = 1
try:
    gauss([[0., 1], [1, 1]], [1., 2], False); zero_pivot = 0
except ValueError:
    zero_pivot = 1
A_ls = np.column_stack([np.arange(4.), np.ones(4)]); y = np.array([1., 2, 2, 4])
coef, *_ = np.linalg.lstsq(A_ls, y, rcond=None); r = y - A_ls @ coef
A_rank = np.array([[1., 1], [2, 2], [3, 3]]); y_rank = np.array([1., 2, 3])
coef_rank, res_rank, rank_rank, _ = np.linalg.lstsq(A_rank, y_rank, rcond=None)
try:
    np.linalg.solve(A_rank.T @ A_rank, A_rank.T @ y_rank); normal_fails = 0
except np.linalg.LinAlgError:
    normal_fails = 1

items = [
    {"point": (Ta @ [1, 0, 0, 1]).tolist(),
     "direction": (Ta @ [1, 0, 0, 0]).tolist()},
    {"point30": (mk(rz(math.radians(30)), [2, 0, 0]) @ [1, 0, 0, 1]).tolist(),
     "shape_rows": 4},
    {"scale_orth_err": float(np.linalg.norm(4 * np.eye(3) - np.eye(3))),
     "shear_orth_err": float(np.linalg.norm(shear @ shear.T - np.eye(3))),
     "both_rejected": 1},
    {"refl_det": -1.0,
     "refl_inv_err": float(np.linalg.norm(inv_ref(refl) @ refl - np.eye(4))),
     "float32_rejected_default": 1},
    {"left_t": (Ta @ Tt)[:3, 3].tolist(), "right_t": (Tt @ Ta)[:3, 3].tolist(),
     "diff_norm": float(np.linalg.norm(Ta @ Tt - Tt @ Ta))},
    {"inv_t": inv_ref(Ta)[:3, 3].tolist(),
     "roundtrip_err": float(np.linalg.norm(
         inv_ref(Ta) @ (Ta @ np.array([1., 2, 3, 1])) - [1, 2, 3, 1]))},
    {"bad_point": (bad @ [1, 0, 0, 1]).tolist(),
     "property_pass": 1, "anchor_pass": 0},
    {"chain_origin": ((TAB @ TBC) @ [0, 0, 0, 1]).tolist(),
     "reversed_origin": ((TBC @ TAB) @ [0, 0, 0, 1]).tolist(),
     "diff_norm": float(np.linalg.norm(
         (TAB @ TBC) @ [0, 0, 0, 1] - (TBC @ TAB) @ [0, 0, 0, 1]))},
    {"inv_match_err": float(np.linalg.norm(inv_ref(Tb) - np.linalg.inv(Tb))),
     "last_row_preserved": 1},
    {"x_solve": np.linalg.solve([[2., 1], [1, 3]], [5., 10]).tolist(),
     "x_inv": (np.linalg.inv([[2., 1], [1, 3]]) @ [5., 10]).tolist()},
    {"speed_guaranteed": 0, "record_only": 1, "direction_is_answer": 0},
    {"residual_guaranteed": 0, "multi_rhs_solve_reuse": 1,
     "assert_superiority": 0},
    {"x": gauss([[2., 1], [1, 3]], [5., 10]).tolist()},
    {"pivot_x": gauss([[0., 1], [1, 1]], [1., 2], True).tolist(),
     "no_pivot_value_error": zero_pivot},
    {"err_no_pivot_f32": err_no32, "err_pivot_f32": err_piv32},
    {"cond": float(np.linalg.cond(np.array([[1e-8, 1.], [1, 1]]))),
     "err_no_pivot_f64": err_no64, "singular_value_error": singular},
    {"coef": coef.tolist()},
    {"atr_norm": float(np.linalg.norm(A_ls.T @ r)),
     "rel": float(np.linalg.norm(A_ls.T @ r)
                  / max(1.0, np.linalg.norm(A_ls) * np.linalg.norm(r))),
     "pass_rel_threshold": 1},
    {"coef_min_norm": coef_rank.tolist(), "rank": int(rank_rank),
     "normal_eq_fails": normal_fails,
     "residuals_empty": int(len(res_rank) == 0)},
    {"cond_A": float(np.linalg.cond(A_ls)),
     "cond_AtA": float(np.linalg.cond(A_ls.T @ A_ls)),
     "provided_cases": 19, "timing_direction_judged": 0},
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
EXPECTED = "f0fd491b9c074c5a4ab91b8efa8c9815f6c4c68fe0912035face8e28d0c6f4e7"
ok = h == EXPECTED and len(items) == 20
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 20문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
