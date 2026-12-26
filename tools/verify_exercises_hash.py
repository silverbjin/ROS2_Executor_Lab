"""연습문제 20문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

문제 파라미터에서 NumPy·표준식으로 재계산한 결과의 해시만 대조한다.
서술형 문항은 수치 부분만 재계산하며 서술 판정은 로컬 강사용으로 분리한다.
"""
import hashlib, json, sys
import numpy as np

def rnd(x):
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, np.ndarray):
        return rnd(x.tolist())
    if isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return round(float(x), 10) + 0.0
    return x

u = np.array([2., 1, 2]); v = np.array([1., 2, 0])
a = np.array([1., 2, 2]); b = np.array([2., 0, 1])
V = np.array([[1., 0, 1], [0, 1, 1], [1, 1, 2 + 1e-12]])
items = [
    lambda: [float(u @ v), float(np.linalg.norm(u))],
    lambda: [[0, 3 / 5, 4 / 5]],
    lambda: [0.0],
    lambda: [float(np.zeros(3) @ [1, 2, 3])],
    lambda: [list(np.cross([1, 0, 2], [0, 1, 1]))],
    lambda: [[0, 0, 1]],
    lambda: [[[0., -1, -1], [1, 0, -2], [1, 2, 0]],
             list(np.cross([2, -1, 1], [1, 1, 0]))],
    lambda: [[0, 0, -1]],
    lambda: [[3., 0, 0]],
    lambda: [[0., 2, 0], [1., 0, 2]],
    lambda: ["ValueError"],
    lambda: [list((a @ (2 * b)) / ((2 * b) @ (2 * b)) * (2 * b))],
    lambda: [int(np.linalg.matrix_rank([[1, 2], [2, 4]])),
             float(np.linalg.det([[1, 2], [2, 4]]))],
    lambda: [3, 1.0],
    lambda: [int(np.linalg.matrix_rank(V))],
    lambda: [int(np.linalg.matrix_rank(np.eye(3) * 1e-3))],
    lambda: [bool(0.1 + 0.2 == 0.3), bool(np.isclose(0.1 + 0.2, 0.3))],
    lambda: [bool(np.isclose(1e-9, 0)), bool(np.isclose(1e-7, 0))],
    lambda: [bool(np.isclose(1e9, 1e9 + 100)), 1e9 * 1e-5],
    lambda: [float(np.random.default_rng(0).standard_normal())],
]
answers = [rnd(fn()) for fn in items]
canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "542c82742f0512d74ceaae19c5bc1c870174a700e2ccb05414d697306dfc6c11"
ok = h == EXPECTED and len(answers) == 20
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 20문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
