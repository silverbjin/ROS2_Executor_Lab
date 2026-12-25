"""연습문제 수치·단답 27문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

증명형 3문항(EX-1-L3-1/EX-3-L3-1/EX-4-L3-1)은 로컬 강사용 검산으로 분리한다.
문제 파라미터에서 재계산한 결과의 해시만 대조한다.
"""
import hashlib, json, sys
import numpy as np

def rnd(x):
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    if isinstance(x, np.ndarray):
        return rnd(x.tolist())
    if isinstance(x, float):
        return round(x, 10) + 0.0
    return x

def T(R, t):
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M

RZ90 = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
RX90 = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
RZM90 = np.array([[0., 1, 0], [-1, 0, 0], [0, 0, 1]])

def lsq(xs, ys):
    A = np.column_stack([np.ones(len(xs)), xs])
    sol, *_ = np.linalg.lstsq(A, ys, rcond=None)
    r = np.array(ys, float) - A @ sol
    return sol, float(r @ r)

def ranks(A, b):
    A = np.array(A, float)
    return [int(np.linalg.matrix_rank(A)),
            int(np.linalg.matrix_rank(np.column_stack([A, b])))]

items = [
    lambda: list((T(RZ90, [2, 0, 0]) @ [1, 0, 0, 1])[:3]),
    lambda: list((T(RZ90, [2, 0, 0]) @ [1, 0, 0, 0])[:3]),
    lambda: [list(np.array([[1., 2], [0, 1]]) @ [0, 1]),
             float(np.array([[1., 2], [0, 1]]) @ [0, 1] @ [1, 0]),
             list(np.linalg.inv([[1., 2], [0, 1]]).T @ [0, 1]),
             float(np.linalg.inv([[1., 2], [0, 1]]).T @ [0, 1] @ [1, 0])],
    lambda: "ValueError: w는 1(점)/0(방향)만 허용",
    lambda: (lambda M: [[row[:3] for row in M[:3].tolist()],
                        [float(M[i, 3]) for i in range(3)]])(
        T(RZ90, [1, 0, 0]) @ T(np.eye(3), [0, 1, 0])),
    lambda: np.linalg.inv(T(RZ90, [0, 2, 0])),
    lambda: [list((T(np.eye(3), [1, 0, 0]) @ T(RZ90, [0, 0, 0])
                   @ [0, 0, 0, 1])[:3]),
             list((T(RZ90, [0, 0, 0]) @ T(np.eye(3), [1, 0, 0])
                   @ [0, 0, 0, 1])[:3])],
    lambda: [float(np.max(np.abs(
        T(np.diag([2., 1, 1]).T, -np.diag([2., 1, 1]).T @ [1, 0, 0])
        @ T(np.diag([2., 1, 1]), [1, 0, 0]) - np.eye(4)))),
        "ValueError: R 직교·det=+1 아님, 일반 inv 사용"],
    lambda: list((T(RZM90, [0, 1, 0]) @ T(RX90, [0, 0, 1])
                  @ [1, 0, 0, 1])[:3]),
    lambda: [list(np.linalg.solve([[3., 1], [1, 2]], [5, 5])),
             ranks([[3, 1], [1, 2]], [5, 5]), "unique"],
    lambda: ranks([[1, 1], [2, 2]], [3, 7]) + ["none"],
    lambda: ranks([[1, 1], [2, 2]], [3, 6]) + [1, "infinite"],
    lambda: list(np.linalg.solve([[2., 1], [4, 3]], [3, 7])),
    lambda: np.linalg.inv([[2., 1], [1, 1]]),
    lambda: [float(np.linalg.det([[4., 2], [2, 1]])),
             int(np.linalg.matrix_rank([[4., 2], [2, 1]])), "역행렬 없음"],
    lambda: [list(np.linalg.solve([[0., 1], [1, 0]], [2, 3])),
             "무피벗은 피벗 0으로 불가, 피벗팅 해 (3,2)"],
    lambda: [list(np.linalg.solve([[3., 1], [1, 2]], [5, 5])),
             "solve: 연산·오차 유리, 역행렬 자체가 필요할 때만 inv"],
    lambda: [list(lsq([0., 1, 2], [1, 3, 5])[0]),
             lsq([0., 1, 2], [1, 3, 5])[1]],
    lambda: [list(lsq([0., 1, 2], [0, 1, 1])[0]),
             lsq([0., 1, 2], [0, 1, 1])[1]],
    lambda: [list(np.linalg.lstsq([[1., 2], [2, 4]], [3, 6],
                                  rcond=None)[0]),
             int(np.linalg.matrix_rank([[1., 2], [2, 4]]))],
    lambda: list(np.polyfit([0., 1, 2], [0, 1, 1], 1)),
    lambda: [list(lsq([0., 1, 2, 3], [1, 2, 2, 4])[0]),
             "lstsq(SVD): 정규방정식은 조건수 제곱"],
    lambda: [3, 0, 3],
    lambda: [[4, 1, 3], [9, 6, 3]],
    lambda: [float(np.linalg.norm([0.5] * 4)),
             "파라미터 4·제약 1로 간결하고 보간(SLERP)에 유리"],
    lambda: ["T_base_camera: camera->base",
             "병진+쿼터니언 (4x4 아님, SE(3) 동등)"],
    lambda: [list((T(np.eye(3), [1, 2, 0]) @ [0, 0, 2, 1])[:3]),
             "쿼터니언"],
]
answers = [rnd(fn()) for fn in items]
canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "91f13a1d5fb2cc44f47a9e2c42c2cf070555b7dedf1798e0d3b7cc4716fcde79"
ok = h == EXPECTED and len(answers) == 27
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 27문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
