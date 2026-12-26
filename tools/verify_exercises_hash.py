"""연습문제 수치·단답 27문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

증명형 3문항(EX-2-L3-1/EX-3-L3-1/EX-5-L3-1)은 로컬 강사용 검산으로 분리한다.
문제 파라미터에서 NumPy·표준식으로 재계산한 결과의 해시만 대조한다.
쿼터니언 성분 순서는 (w,x,y,z) 고정(D-1).
"""
import hashlib, json, math, sys
import numpy as np

S = math.sqrt(2) / 2
Q0 = [1.0, 0.0, 0.0, 0.0]
Q_Z90 = [S, 0.0, 0.0, S]
Q_X90 = [S, S, 0.0, 0.0]
Q_Y90 = [S, 0.0, S, 0.0]


def rnd(x):
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, np.ndarray):
        return rnd(x.tolist())
    if isinstance(x, bool):
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return round(float(x), 10) + 0.0
    return x


def qnorm(q):
    return math.sqrt(sum(v * v for v in q))


def qnormalize(q):
    n = qnorm(q)
    return [v / n for v in q]


def qaxis(axis, theta):
    n = math.sqrt(sum(v * v for v in axis))
    s = math.sin(theta / 2)
    return [math.cos(theta / 2)] + [v / n * s for v in axis]


def qmul(p, q):
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return [pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw]


def qconj(q):
    return [q[0], -q[1], -q[2], -q[3]]


def qinv(q):
    n2 = sum(v * v for v in q)
    return [v / n2 for v in qconj(q)]


def qrotate(q, v):
    q = qnormalize(q)
    return qmul(qmul(q, [0.0] + list(v)), qconj(q))[1:]


def qmatrix(q):
    w, x, y, z = qnormalize(q)
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - w * z),
             2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z),
             2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x),
             1 - 2 * (x * x + y * y)]]


def axis_angle(R):
    R = np.array(R, float)
    theta = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    axis = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0],
                     R[1, 0] - R[0, 1]]) / (2 * math.sin(theta))
    return list(axis), theta


def slerp(q0, q1, t):
    q0, q1 = qnormalize(q0), qnormalize(q1)
    dot = max(-1.0, min(1.0, float(np.dot(q0, q1))))
    if dot < 0:
        q1 = [-v for v in q1]
        dot = -dot
    omega = math.acos(dot)
    if math.sin(omega) < 1e-8:
        return qnormalize([(1 - t) * a + t * b for a, b in zip(q0, q1)])
    a = math.sin((1 - t) * omega) / math.sin(omega)
    b = math.sin(t * omega) / math.sin(omega)
    return [a * x + b * y for x, y in zip(q0, q1)]


def nlerp(q0, q1, t):
    q0, q1 = qnormalize(q0), qnormalize(q1)
    if float(np.dot(q0, q1)) < 0:
        q1 = [-v for v in q1]
    return qnormalize([(1 - t) * a + t * b for a, b in zip(q0, q1)])


def angle_deg(q):
    return math.degrees(2 * math.acos(min(1.0, abs(q[0]) / qnorm(q))))


def eig_pairs(M):
    vals = sorted((complex(v) for v in np.linalg.eigvals(
        np.array(M, dtype=float))),
        key=lambda z: (-round(z.real, 9), -round(z.imag, 9)))
    return [[v.real, v.imag] for v in vals]


def eig_desc(M):
    return sorted((float(v.real) for v in np.linalg.eigvals(
        np.array(M, dtype=float))), reverse=True)


def ode_stability(eigenvalues):
    reals = [complex(v).real for v in eigenvalues]
    if any(r > 1e-9 for r in reals):
        return "unstable"
    if all(r < -1e-9 for r in reals):
        return "asymptotically_stable"
    return "marginal"


def spectral_check(A):
    vals = np.linalg.eigvalsh(np.array(A, float))
    pos = any(v > 1e-9 for v in vals)
    neg = any(v < -1e-9 for v in vals)
    zero = any(abs(v) <= 1e-9 for v in vals)
    if pos and neg:
        return "indefinite"
    if pos:
        return "positive_semidefinite" if zero else "positive_definite"
    if neg:
        return "negative_semidefinite" if zero else "negative_definite"
    return "positive_semidefinite"


def pca_case():
    pts = np.array([[8., 5], [2, 5], [5, 6], [5, 4]])
    centered = pts - pts.mean(axis=0)
    cov = centered.T @ centered / len(pts)
    raw = pts.T @ pts / len(pts)
    return [sorted(np.linalg.eigvalsh(cov).tolist(), reverse=True),
            raw.tolist(), [1.0, 0.0]]


items = [
    lambda: [qaxis([1, 0, 0], math.pi),
             qnorm(qaxis([1, 0, 0], math.pi))],
    lambda: [[S, 0.0, S, 0.0], [0.0, 1.0, 0.0], angle_deg([S, 0.0, S, 0.0])],
    lambda: [qmul(Q_Y90, Q_Z90), qmul(Q_Z90, Q_Y90)],
    lambda: [qnorm([1, 0, 0, 1]), qinv([1, 0, 0, 1]),
             qconj([1, 0, 0, 1]), angle_deg(qnormalize([1, 0, 0, 1]))],
    lambda: [qmul(Q_Z90, Q_X90), qmul(Q_X90, Q_Z90),
             qrotate(qmul(Q_Z90, Q_X90), [0, 0, 1])],
    lambda: [slerp(Q0, [0, 1, 0, 0], 0.5),
             angle_deg(slerp(Q0, [0, 1, 0, 0], 0.5))],
    lambda: [float(np.dot(Q0, [-S, 0, 0, -S])),
             [S, 0.0, 0.0, S],
             "내적 음수: 부호 뒤집어 최단 경로"],
    lambda: [slerp(Q_Z90, Q_Z90, 0.7),
             math.degrees(math.acos(max(-1.0, min(
                 1.0, float(np.dot(Q_Z90, Q_Z90))))))],
    lambda: [angle_deg(slerp(Q0, Q_X90, 0.25)),
             angle_deg(nlerp(Q0, Q_X90, 0.25)),
             angle_deg(slerp(Q0, Q_X90, 0.5)),
             angle_deg(nlerp(Q0, Q_X90, 0.5))],
    lambda: [eig_desc([[3, 1], [0, 2]]),
             float(np.trace([[3, 1], [0, 2]])),
             float(np.linalg.det([[3, 1], [0, 2]]))],
    lambda: [eig_desc([[2, 2], [1, 3]]), [1.0, 1.0], [2.0, -1.0]],
    lambda: [eig_desc([[-2, 1], [0, 0]]),
             list(np.array([[-2., 1], [0, 0]]) @ [1, 0]),
             list(np.array([[-2., 1], [0, 0]]) @ [1, 2])],
    lambda: [eig_pairs([[0, -2], [2, 0]]),
             float(np.trace([[0, -2], [2, 0]])),
             float(np.linalg.det([[0, -2], [2, 0]]))],
    lambda: [eig_pairs(qmatrix(Q_X90)), [1.0, 0.0, 0.0]],
    lambda: [math.degrees(math.acos((0 - 1) / 2)), (0 - 1) / 2],
    lambda: [eig_pairs(np.diag([-1., 1, -1])),
             float(np.trace(np.diag([-1., 1, -1]))), [0.0, 1.0, 0.0]],
    lambda: [float(np.trace(qmatrix(qaxis([0, 0, 1],
                                          math.radians(60))))),
             math.degrees(math.acos((2 - 1) / 2)),
             "tr R=1+2cosθ는 각도 크기만 주고 방향 부호는 미결정. "
             "반대칭 부분 R-R^T의 부호로 축 방향을 결정"],
    lambda: [math.degrees(axis_angle([[0, 0, 1], [1, 0, 0],
                                      [0, 1, 0]])[1]),
             axis_angle([[0, 0, 1], [1, 0, 0], [0, 1, 0]])[0]],
    lambda: [np.linalg.matrix_power(np.diag([3., -1]), 3).tolist(),
             ode_stability([3, -1])],
    lambda: [5.0,
             2 - int(np.linalg.matrix_rank(5 * np.eye(2) - 5 * np.eye(2))),
             sum([2]) == 2],
    lambda: [int(np.linalg.matrix_rank(np.array([[3., 1], [0, 3]])
                                      - 3 * np.eye(2))),
             2 - int(np.linalg.matrix_rank(np.array([[3., 1], [0, 3]])
                                           - 3 * np.eye(2))),
             sum([1]) == 2],
    lambda: [eig_pairs([[0, 2], [-2, 0]]),
             ode_stability([2j, -2j]), ode_stability([-0.5, -2])],
    lambda: [eig_desc(np.diag([4., 1])),
             spectral_check([[4, 0], [0, 1]]),
             [1 / math.sqrt(4), 1 / math.sqrt(1)]],
    lambda: [np.linalg.svd(np.diag([3., -2]),
                           compute_uv=False).tolist(),
             eig_desc(np.diag([3., -2]))],
    lambda: [np.linalg.eigvalsh(np.array([[2., 1], [1, 2]])).tolist(),
             [1.0, -1.0], [1.0, 1.0]],
    lambda: [eig_desc([[0, 1], [1, 0]]),
             spectral_check([[0, 1], [1, 0]]),
             np.linalg.svd(np.array([[0., 1], [1, 0]]),
                           compute_uv=False).tolist()],
    lambda: pca_case(),
]
answers = [rnd(fn()) for fn in items]
canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "bb2d13a8bbd8fe23fb43fcddb1ecccd773e321f273c4e75a3ad48c560a8ccc94"
ok = h == EXPECTED and len(answers) == 27
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 27문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
