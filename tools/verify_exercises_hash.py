"""연습문제 30문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

쿼터니언 표기는 (w,x,y,z) 고정, ROS2·scipy 순서는 (x,y,z,w)다.
scipy 결과는 해설 한정이라 재계산·판정에서 제외한다.
로컬 강사용 검산(check_exercises PASS=30)으로 재계산값과 정답
일치를 확인한 뒤 해시를 고정했다.
"""
import hashlib, json, math, sys
import numpy as np

def _n(q):
    q = np.array(q, dtype=float); return q / np.linalg.norm(q)
def quat_from_axis_angle(axis, theta):
    axis = np.array(axis, dtype=float)
    if theta == 0:
        return [1.0, 0.0, 0.0, 0.0]
    a = axis / np.linalg.norm(axis)
    return [math.cos(theta / 2)] + (a * math.sin(theta / 2)).tolist()
def quat_from_ros2_xyzw(q):
    return [float(q[3]), float(q[0]), float(q[1]), float(q[2])]
def quat_multiply_wxyz(p, q):
    pw, px, py, pz = p; qw, qx, qy, qz = q
    return [pw*qw-px*qx-py*qy-pz*qz, pw*qx+px*qw+py*qz-pz*qy,
            pw*qy-px*qz+py*qw+pz*qx, pw*qz+px*qy-py*qx+pz*qw]
def quat_conjugate(q):
    return [float(q[0]), -float(q[1]), -float(q[2]), -float(q[3])]
def quat_norm(q):
    return float(np.linalg.norm(np.array(q, dtype=float)))
def quat_inverse(q):
    n2 = float(np.dot(q, q))
    return [c / n2 for c in quat_conjugate(q)]
def quat_normalize(q):
    return _n(q).tolist()
def quat_to_matrix(q):
    w, x, y, z = _n(q)
    return [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
            [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
            [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
def rotate_vector(q, v):
    return (np.array(quat_to_matrix(q)) @ np.array(v, dtype=float)).tolist()
def _interp_inputs(q0, q1):
    a, b = _n(q0), _n(q1)
    if float(np.dot(a, b)) < 0:
        b = -b
    return a, b
def nlerp(q0, q1, t):
    a, b = _interp_inputs(q0, q1)
    return _n((1 - t) * a + t * b).tolist()
def slerp(q0, q1, t):
    a, b = _interp_inputs(q0, q1)
    dot = max(-1.0, min(1.0, float(np.dot(a, b))))
    omega = math.acos(dot)
    if abs(math.sin(omega)) < 1e-8:
        return nlerp(q0, q1, t)
    return ((math.sin((1 - t) * omega) * a
             + math.sin(t * omega) * b) / math.sin(omega)).tolist()
def is_diagonalizable(dims, n):
    return sum(dims) == n
def ode_stability(eigenvalues):
    reals = [complex(v).real for v in eigenvalues]
    if all(r < 0 for r in reals):
        return "asymptotically_stable"
    if any(r > 0 for r in reals):
        return "unstable"
    return "marginal"
def spectral_check(A):
    A = np.array(A, dtype=float)
    vals = np.linalg.eigvalsh(A)
    if np.all(vals > 1e-9):
        return "positive_definite"
    if np.all(vals >= -1e-9):
        return "positive_semidefinite"
    if np.all(vals < -1e-9):
        return "negative_definite"
    if np.all(vals <= 1e-9):
        return "negative_semidefinite"
    return "indefinite"
def matvec(A, x):
    return (np.array(A, dtype=float) @ np.array(x, dtype=float)).tolist()
def _validate_rotation(R):
    R = np.array(R, dtype=float)
    if R.shape != (3, 3) or np.linalg.norm(R @ R.T - np.eye(3)) > 1e-8 \
            or abs(np.linalg.det(R) - 1) > 1e-8:
        raise ValueError("회전이 아니다")
    return R
def axis_angle_from_rotation(R):
    R = _validate_rotation(R)
    cos_t = max(-1.0, min(1.0, (np.trace(R) - 1) / 2))
    theta = math.acos(cos_t)
    if theta < 1e-8:
        return np.zeros(3), 0.0
    if math.pi - theta < 1e-6:
        vals, vecs = np.linalg.eigh((R + np.eye(3)) / 2)
        axis = vecs[:, int(np.argmax(vals))]
        return axis / np.linalg.norm(axis), theta
    axis = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0],
                     R[1, 0] - R[0, 1]]) / (2 * math.sin(theta))
    return axis, theta
def matrix_to_axis_angle(R):
    axis, theta = axis_angle_from_rotation(R)
    return axis.tolist(), theta
def quaternion_from_axis_angle(axis, theta):
    return quat_from_axis_angle(axis, theta)
def rot_y(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])
def rot_z(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])

class _Rules:
    quat_from_axis_angle = staticmethod(quat_from_axis_angle)
    quat_from_ros2_xyzw = staticmethod(quat_from_ros2_xyzw)
    quat_multiply_wxyz = staticmethod(quat_multiply_wxyz)
    quat_conjugate = staticmethod(quat_conjugate)
    quat_inverse = staticmethod(quat_inverse)
    quat_norm = staticmethod(quat_norm)
    quat_normalize = staticmethod(quat_normalize)
    quat_to_matrix = staticmethod(quat_to_matrix)
    rotate_vector = staticmethod(rotate_vector)
    slerp = staticmethod(slerp)
    nlerp = staticmethod(nlerp)
    is_diagonalizable = staticmethod(is_diagonalizable)
    ode_stability = staticmethod(ode_stability)
    spectral_check = staticmethod(spectral_check)
    matvec = staticmethod(matvec)
    matrix_to_axis_angle = staticmethod(matrix_to_axis_angle)
rules = _Rules()

class _AA:
    axis_angle_from_rotation = staticmethod(axis_angle_from_rotation)
    quaternion_from_axis_angle = staticmethod(quaternion_from_axis_angle)
_aa = _AA()
class _QT:
    quat_to_matrix = staticmethod(quat_to_matrix)
_qt = _QT()

S = math.sqrt(2) / 2
Q0 = [1.0, 0.0, 0.0, 0.0]
Q_Z90 = [S, 0.0, 0.0, S]
Q_X90 = [S, S, 0.0, 0.0]
Q_Y90 = [S, 0.0, S, 0.0]

def eig_pairs(M):
    vals = sorted((complex(v) for v in np.linalg.eigvals(
        np.array(M, dtype=float))),
        key=lambda z: (-round(z.real, 9), -round(z.imag, 9)))
    return [[v.real, v.imag] for v in vals]
def eig_desc(M):
    return sorted((float(v.real) for v in np.linalg.eigvals(
        np.array(M, dtype=float))), reverse=True)
def angle_deg(q):
    return math.degrees(2 * math.acos(min(1.0, abs(q[0])
                                          / rules.quat_norm(q))))

RECOMPUTE = {
    "ch20:EX-1-L1-1": lambda: [rules.quat_from_axis_angle(
        [1, 0, 0], math.pi),
        rules.quat_norm(rules.quat_from_axis_angle([1, 0, 0], math.pi))],
    "ch20:EX-1-L1-2": lambda: [rules.quat_from_ros2_xyzw([0, S, 0, S]),
                          [0.0, 1.0, 0.0],
                          angle_deg(rules.quat_from_ros2_xyzw(
                              [0, S, 0, S]))],
    "ch20:EX-1-L2-1": lambda: [rules.quat_multiply_wxyz(Q_Y90, Q_Z90),
                          rules.quat_multiply_wxyz(Q_Z90, Q_Y90)],
    "ch20:EX-1-L2-2": lambda: [rules.quat_norm([1, 0, 0, 1]),
                          rules.quat_inverse([1, 0, 0, 1]),
                          rules.quat_conjugate([1, 0, 0, 1]),
                          angle_deg(rules.quat_normalize([1, 0, 0, 1]))],
    "ch20:EX-1-L3-1": lambda: [rules.quat_multiply_wxyz(Q_Z90, Q_X90),
                          rules.quat_multiply_wxyz(Q_X90, Q_Z90),
                          rules.rotate_vector(
                              rules.quat_multiply_wxyz(Q_Z90, Q_X90),
                              [0, 0, 1])],
    "ch20:EX-2-L1-1": lambda: [rules.slerp(Q0, [0, 1, 0, 0], 0.5),
                          angle_deg(rules.slerp(Q0, [0, 1, 0, 0], 0.5))],
    "ch20:EX-2-L1-2": lambda: [float(np.dot(Q0, [-S, 0, 0, -S])),
                          [-v for v in [-S, 0.0, 0.0, -S]],
                          "내적 음수: 부호 뒤집어 최단 경로"],
    "ch20:EX-2-L2-1": lambda: [rules.slerp(Q_Z90, Q_Z90, 0.7),
                          math.degrees(math.acos(max(-1.0, min(
                              1.0, float(np.dot(Q_Z90, Q_Z90))))))],
    "ch20:EX-2-L2-2": lambda: [angle_deg(rules.slerp(Q0, Q_X90, 0.25)),
                          angle_deg(rules.nlerp(Q0, Q_X90, 0.25)),
                          angle_deg(rules.slerp(Q0, Q_X90, 0.5)),
                          angle_deg(rules.nlerp(Q0, Q_X90, 0.5))],
    "ch20:EX-2-L3-1": lambda: [rules.quat_to_matrix(Q_Y90),
                          "q->R 공식의 모든 항이 성분의 이차식이라 q와 -q에서 "
                          "동일하다. 이중 피복: 단위 쿼터니언 2개가 회전 "
                          "1개에 대응"],
    "ch20:EX-3-L1-1": lambda: [eig_desc([[3, 1], [0, 2]]),
                          float(np.trace([[3, 1], [0, 2]])),
                          float(np.linalg.det([[3, 1], [0, 2]]))],
    "ch20:EX-3-L1-2": lambda: [eig_desc([[2, 2], [1, 3]]), [1.0, 1.0],
                          [2.0, -1.0]],
    "ch20:EX-3-L2-1": lambda: [eig_desc([[-2, 1], [0, 0]]),
                          rules.matvec([[-2, 1], [0, 0]], [1, 0]),
                          rules.matvec([[-2, 1], [0, 0]], [1, 2])],
    "ch20:EX-3-L2-2": lambda: [eig_pairs([[0, -2], [2, 0]]),
                          float(np.trace([[0, -2], [2, 0]])),
                          float(np.linalg.det([[0, -2], [2, 0]]))],
    "ch20:EX-3-L3-1": lambda: [eig_desc([[1, 4], [2, 3]]),
                          float(np.trace([[1, 4], [2, 3]])),
                          float(np.linalg.det([[1, 4], [2, 3]])),
                          "특성다항식 det(A-λI)=λ²-(tr A)λ+det A="
                          "(λ-λ1)(λ-λ2) 전개와 계수 비교"],
    "ch20:EX-4-L1-1": lambda: [eig_pairs(rules.quat_to_matrix(Q_X90)),
                          [1.0, 0.0, 0.0]],
    "ch20:EX-4-L1-2": lambda: [math.degrees(math.acos((0 - 1) / 2)),
                          (0 - 1) / 2],
    "ch20:EX-4-L2-1": lambda: [eig_pairs(np.diag([-1., 1, -1])),
                          float(np.trace(np.diag([-1., 1, -1]))),
                          [0.0, 1.0, 0.0]],
    "ch20:EX-4-L2-2": lambda: [
        float(np.trace(rules.quat_to_matrix(
            rules.quat_from_axis_angle([0, 0, 1], math.radians(60))))),
        math.degrees(math.acos((2 - 1) / 2)),
        "tr R=1+2cosθ는 각도 크기만 주고 방향 부호는 미결정. "
        "반대칭 부분 R-R^T의 부호로 축 방향을 결정"],
    "ch20:EX-4-L3-1": lambda: [
        math.degrees(rules.matrix_to_axis_angle(
            [[0, 0, 1], [1, 0, 0], [0, 1, 0]])[1]),
        rules.matrix_to_axis_angle([[0, 0, 1], [1, 0, 0], [0, 1, 0]])[0]],
    "ch20:EX-5-L1-1": lambda: [np.linalg.matrix_power(
        np.diag([3., -1]), 3).tolist(),
        rules.ode_stability([3, -1])],
    "ch20:EX-5-L1-2": lambda: [5.0,
                          2 - int(np.linalg.matrix_rank(
                              5 * np.eye(2) - 5 * np.eye(2))),
                          rules.is_diagonalizable([2], 2)],
    "ch20:EX-5-L2-1": lambda: [
        int(np.linalg.matrix_rank(np.array([[3., 1], [0, 3]])
                                  - 3 * np.eye(2))),
        2 - int(np.linalg.matrix_rank(np.array([[3., 1], [0, 3]])
                                      - 3 * np.eye(2))),
        rules.is_diagonalizable([1], 2)],
    "ch20:EX-5-L2-2": lambda: [eig_pairs([[0, 2], [-2, 0]]),
                          rules.ode_stability([2j, -2j]),
                          rules.ode_stability([-0.5, -2])],
    "ch20:EX-5-L3-1": lambda: [
        int(np.linalg.matrix_rank(np.array([[4., 1], [0, 4]])
                                  - 4 * np.eye(2))),
        2 - int(np.linalg.matrix_rank(np.array([[4., 1], [0, 4]])
                                      - 4 * np.eye(2))),
        "고유공간 차원 1<2라 독립 고유벡터가 부족해 대각화 불가. "
        "ODE 해에 t e^{4t} 항이 등장"],
    "ch20:EX-6-L1-1": lambda: [eig_desc(np.diag([4., 1])),
                          rules.spectral_check([[4, 0], [0, 1]]),
                          [1 / math.sqrt(4), 1 / math.sqrt(1)]],
    "ch20:EX-6-L1-2": lambda: [np.linalg.svd(np.diag([3., -2]),
                                         compute_uv=False).tolist(),
                          eig_desc(np.diag([3., -2]))],
    "ch20:EX-6-L2-1": lambda: [np.linalg.eigvalsh(
        np.array([[2., 1], [1, 2]])).tolist(),
        [1.0, -1.0], [1.0, 1.0]],
    "ch20:EX-6-L2-2": lambda: [eig_desc([[0, 1], [1, 0]]),
                          rules.spectral_check([[0, 1], [1, 0]]),
                          np.linalg.svd(np.array([[0., 1], [1, 0]]),
                                        compute_uv=False).tolist()],
    "ch20:EX-6-L3-1": lambda: _pca_case(),
    "ch19:EX-6-L1-2": lambda: [[4, 1, 4 - 1], [9, 6, 9 - 6]],
    "ch19:EX-6-L2-1": lambda: [float(np.linalg.norm([0.5] * 4)),
                                "파라미터 4·제약 1로 간결하고 보간(SLERP)에 유리"],
    "ch24:EX-4-L1-1": lambda: _axis_case(),
    "ch24:EX-4-L2-1": lambda: _fake_case(),
    "ch24:EX-4-L3-1": lambda: _sign_pair_case(),
}


def _pca_case():
    pts = np.array([[8., 5], [2, 5], [5, 6], [5, 4]])
    centered = pts - pts.mean(axis=0)
    cov = centered.T @ centered / len(pts)          # 1/n 규약
    raw = pts.T @ pts / len(pts)
    return [sorted(np.linalg.eigvalsh(cov).tolist(), reverse=True),
            raw.tolist(), [1.0, 0.0]]



def _axis_case():
    axis, theta = _aa.axis_angle_from_rotation(rot_z(math.radians(60)))
    return {"axis": axis.tolist(), "theta_deg": math.degrees(theta)}


def _fake_case():
    refl = np.diag([1., 1, -1])
    rejected = 0
    for R in (refl, 2 * np.eye(3)):
        try:
            _aa.axis_angle_from_rotation(R)
        except ValueError:
            rejected += 1
    return {"fake_theta_deg": math.degrees(math.acos(max(
                -1., min(1., (np.trace(refl) - 1) / 2)))),
            "refl_det": float(np.linalg.det(refl)),
            "scale_orth_err": float(np.linalg.norm(
                (2 * np.eye(3)) @ (2 * np.eye(3)).T - np.eye(3))),
            "both_rejected": 1 if rejected == 2 else 0}


def _sign_pair_case():
    R = rot_z(math.radians(30)) @ rot_y(math.radians(20))
    axis, theta = _aa.axis_angle_from_rotation(R)
    flip = _qt.quat_to_matrix(
        _aa.quaternion_from_axis_angle(-axis, theta))
    pair = _qt.quat_to_matrix(
        _aa.quaternion_from_axis_angle(-axis, -theta))
    return {"flip_err": float(np.linalg.norm(flip - R)),
            "pair_err": float(np.linalg.norm(pair - R)),
            "r_axis_decides_sign": 0}


ORDER = ["ch19:EX-6-L1-2", "ch20:EX-1-L1-1", "ch19:EX-6-L2-1",
         "ch20:EX-1-L2-1", "ch20:EX-1-L3-1", "ch20:EX-2-L1-1",
         "ch20:EX-2-L1-2", "ch20:EX-2-L2-1", "ch20:EX-2-L2-2",
         "ch20:EX-2-L3-1", "ch20:EX-3-L1-1", "ch20:EX-3-L1-2",
         "ch20:EX-3-L2-1", "ch20:EX-3-L2-2", "ch20:EX-3-L3-1",
         "ch20:EX-4-L1-1", "ch24:EX-4-L1-1", "ch20:EX-4-L2-2",
         "ch24:EX-4-L2-1", "ch24:EX-4-L3-1", "ch20:EX-5-L1-1",
         "ch20:EX-5-L1-2", "ch20:EX-5-L2-1", "ch20:EX-5-L2-2",
         "ch20:EX-5-L3-1", "ch20:EX-6-L1-1", "ch20:EX-6-L1-2",
         "ch20:EX-6-L2-1", "ch20:EX-6-L2-2", "ch20:EX-6-L3-1"]
items = [RECOMPUTE[k]() for k in ORDER]
def rnd(x):
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, np.ndarray):
        return rnd(x.tolist())
    if isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return round(float(x), 10) + 0.0
    return x
canon = json.dumps([rnd(i) for i in items], ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "fd812e8548f83ba7373a52b2ccfe5f6e688ab8bb5f71a24e0c61a46c13461586"
ok = h == EXPECTED and len(items) == 30
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 30문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
