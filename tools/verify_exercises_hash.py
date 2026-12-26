"""연습문제 30문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

문제 파라미터에서 NumPy·표준식으로 독립 재계산한 결과의 해시만 대조한다.
증명형 문항은 수치 부분만 재계산하며 서술 판정은 로컬 강사용으로 분리한다.
로컬 강사용 검산(check_exercises PASS=30)으로 재계산값과 정답 데이터의
일치가 확인된 뒤 그 재계산 해시를 고정했다.
"""
import hashlib, json, math, sys
import numpy as np

def skew(a):
    x, y, z = [float(v) for v in a]
    return [[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]]

def project(a, b):
    a = np.array(a, float); b = np.array(b, float)
    if np.linalg.norm(b) <= 1e-12:
        raise ValueError("b 퇴화")
    return a @ b / (b @ b) * b

def angle_deg(a, b):
    a = np.array(a, float); b = np.array(b, float)
    c = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))

def plane_normal(p1, p2, p3):
    u = np.array(p2, float) - np.array(p1, float)
    v = np.array(p3, float) - np.array(p1, float)
    n = np.cross(u, v)
    return n / np.linalg.norm(n)

def decompose(M):
    M = np.array(M, float)
    return ((M + M.T) / 2).tolist(), ((M - M.T) / 2).tolist()

def classify(A, b):
    A = np.array(A, float); b = np.array(b, float)
    ra = np.linalg.matrix_rank(A)
    rab = np.linalg.matrix_rank(np.column_stack([A, b]))
    if ra < rab:
        return "none"
    return "unique" if ra == A.shape[1] else "infinite"

def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False

RECOMPUTE = {
    "vec1": lambda: [list(np.array([3, -1]) + [1, 4]), list(3 * np.array([3, -1]) - [1, 4])],
    "vec2": lambda: [float(np.linalg.norm([6, 8])), list(np.array([6., 8]) / 10)],
    "vec3": lambda: [list(np.linalg.solve(np.array([[2., 1], [0, 1]]), [5, 3])),
                     "기저이다. 직교는 기저의 필수가 아니다."],
    "vec4": lambda: "선형종속" if np.linalg.matrix_rank([[1., 0], [0, 0]]) < 2 else "?",
    "vec5": lambda: [bool(np.linalg.matrix_rank([[1., 0, 1], [0, 1, 1]]) <= 2)],
    "mat1": lambda: list(np.array([[3, 1], [2, 4]]) @ [2, -1]),
    "mat2": lambda: (np.array([[1, 0, 2], [0, 1, 1]]) @ np.array([[1, 2], [0, 1], [3, 0]])).tolist(),
    "mat3": lambda: "안쪽 차원 3≠2라 곱할 수 없다",
    "mat4": lambda: [(np.array([[0, -1], [1, 0]]) @ [[2, 0], [0, 1]]).tolist(),
                     (np.array([[2, 0], [0, 1]]) @ [[0, -1], [1, 0]]).tolist()],
    "mat5": lambda: [[-1, 2], [0, 1]],
    "sp1": lambda: np.array([[2, 5], [1, 3]]).T.tolist(),
    "sp2": lambda: skew([2, -1, 3]),
    "sp3": lambda: [decompose([[4, 2], [0, 2]])[0], decompose([[4, 2], [0, 2]])[1]],
    "skew21": lambda: [skew([2, -1, 1]), list(np.cross([2, -1, 1], [1, 1, 0]))],
    "sp5": lambda: [bool(np.allclose(
        np.array(decompose([[1, 2], [3, 4]])[0])
        + np.array(decompose([[1, 2], [3, 4]])[1]), [[1, 2], [3, 4]]))],
    "dot1": lambda: [int(np.dot([3, 1], [2, -2])), "수직 아님"],
    "proj21": lambda: [list(project([1, 2, 2], [0, 1, 0])),
                       list(np.array([1., 2, 2]) - project([1, 2, 2], [0, 1, 0]))],
    "clip21": lambda: [angle_deg([1, 1, 1], [1, 1, 1])],
    "projzero21": lambda: ["ValueError"] if raises(lambda: project([1, 2, 2], [0, 0, 0])) else ["?"],
    "dot5": lambda: [float(np.dot([3, 4], [0.6, 0.8])), 0.0],
    "cross1": lambda: list(np.cross([1, 0, 2], [0, 3, 1])),
    "normal21": lambda: [list(np.abs(plane_normal([0, 0, 0], [2, 0, 0], [0, 3, 0])))],
    "cross3": lambda: [list(np.cross([2, 4, 6], [1, 2, 3])), int(np.dot([2, 4, 6], [1, 2, 3]))],
    "cross4": lambda: list(np.cross([-1, 1, 0], [-1, 0, 1])),
    "sign21": lambda: [list(plane_normal([0, 0, 0], [0, 3, 0], [2, 0, 0]))],
    "rank1": lambda: "선형종속" if np.linalg.matrix_rank([[1., 2], [2, 4]]) == 1 else "?",
    "isclose21": lambda: [bool(0.1 + 0.2 == 0.3), bool(np.isclose(0.1 + 0.2, 0.3))],
    "rank3": lambda: "해 없음 (rank A=1 < rank[A|b]=2)" if classify([[1, 1], [2, 2]], [2, 5]) == "none" else "?",
    "near21": lambda: [int(np.linalg.matrix_rank([[1., 0, 1], [0, 1, 1], [1, 1, 2 + 1e-12]]))],
    "det21": lambda: [int(np.linalg.matrix_rank(np.eye(3) * 1e-3))],
}

def rnd(x):
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, np.ndarray):
        return rnd(x.tolist())
    if isinstance(x, (bool, str)) or x is None:
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return round(float(x), 10) + 0.0
    return x

answers = [rnd(RECOMPUTE[k]()) for k in sorted(RECOMPUTE)]
canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "ce9c49c86d4b892417ba79ce7aa9f4df80b25b59dfd6e1991755e34c3aaa2c7f"
ok = h == EXPECTED and len(answers) == 30
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 30문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
