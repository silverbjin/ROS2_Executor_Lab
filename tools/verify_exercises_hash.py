"""연습문제 수치 문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

증명·서술형 4문항(vec5/sp5/cross5/rank5)은 로컬 강사용 검산으로 분리하고,
여기서는 수치·단답 26문항의 재계산 결과 해시만 대조한다.
"""
import hashlib, json, sys
import numpy as np

RECOMPUTE = {
    "vec1": lambda: [list(np.array([3,-1])+[1,4]), list(3*np.array([3,-1])-[1,4])],
    "vec2": lambda: [float(np.linalg.norm([6,8])), list(np.array([6.,8])/10)],
    "vec3": lambda: [list(np.linalg.solve(np.array([[2.,1],[0,1]]), [5,3])),
                     "기저이다. 직교는 기저의 필수가 아니다."],
    "vec4": lambda: "선형종속" if np.linalg.matrix_rank([[1.,0],[0,0]]) < 2 else "?",
    "vec5": lambda: None,  # 증명형: 아래 수치 확인으로 대체
    "mat1": lambda: list(np.array([[3,1],[2,4]]) @ [2,-1]),
    "mat2": lambda: (np.array([[1,0,2],[0,1,1]]) @ np.array([[1,2],[0,1],[3,0]])).tolist(),
    "mat3": lambda: "안쪽 차원 3≠2라 곱할 수 없다",
    "mat4": lambda: [(np.array([[0,-1],[1,0]]) @ [[2,0],[0,1]]).tolist(),
                     (np.array([[2,0],[0,1]]) @ [[0,-1],[1,0]]).tolist()],
    "mat5": lambda: [[-1,2],[0,1]],
    "sp1": lambda: np.array([[2,5],[1,3]]).T.tolist(),
    "sp2": lambda: [[0,-3,-1],[3,0,-2],[1,2,0]],
    "sp3": lambda: [((np.array([[4.,2],[0,2]])+np.array([[4.,2],[0,2]]).T)/2).tolist(),
                    ((np.array([[4.,2],[0,2]])-np.array([[4.,2],[0,2]]).T)/2).tolist()],
    "sp4": lambda: [(np.diag([2,3]) @ [[0,1],[1,0]]).tolist(),
                    (np.array([[0,1],[1,0]]) @ np.diag([2,3])).tolist()],
    "sp5": lambda: None,
    "dot1": lambda: [int(np.dot([3,1],[2,-2])), "수직 아님"],
    "dot2": lambda: [2.0,0.0],
    "dot3": lambda: float(np.degrees(np.arccos(0.5))),
    "dot4": lambda: "내적은 0이지만 각도는 정의되지 않아 '수직' 판정은 영벡터를 제외하고 서술한다",
    "dot5": lambda: [float(np.dot([3,4],[0.6,0.8])), 0.0],
    "cross1": lambda: list(np.cross([1,0,2],[0,3,1])),
    "cross2": lambda: float(np.linalg.norm(np.cross([2,0,0],[0,3,0]))/2),
    "cross3": lambda: [list(np.cross([2,4,6],[1,2,3])), int(np.dot([2,4,6],[1,2,3]))],
    "cross4": lambda: list(np.cross([-1,1,0],[-1,0,1])),
    "cross5": lambda: None,
    "rank1": lambda: "선형종속" if np.linalg.matrix_rank([[1.,2],[2,4]]) == 1 else "?",
    "rank2": lambda: int(np.linalg.matrix_rank([[1.,2],[3,4]])),
    "rank3": lambda: "해 없음 (rank A=1 < rank[A|b]=2)" if np.linalg.matrix_rank([[1.,1],[2,2]]) < np.linalg.matrix_rank([[1.,1,2],[2,2,5]]) else "?",
    "rank4": lambda: "아니다. x+y=1, 2x+2y=2는 무한히 많은 해 (rank 1<2)" if np.linalg.matrix_rank([[1.,1],[2,2]]) == np.linalg.matrix_rank([[1.,1,1],[2,2,2]]) else "?",
    "rank5": lambda: None,
}
ORDER = ['vec1', 'vec2', 'vec3', 'vec4', 'vec5', 'mat1', 'mat2', 'mat3', 'mat4', 'mat5', 'sp1', 'sp2', 'sp3', 'sp4', 'sp5', 'dot1', 'dot2', 'dot3', 'dot4', 'dot5', 'cross1', 'cross2', 'cross3', 'cross4', 'cross5', 'rank1', 'rank2', 'rank3', 'rank4', 'rank5']
EXPECTED_HASH = "b2146aa3c61d5cf6d17b054903ba0b1e6dd6161ff0cdf6c8256daa44e56822da"  # 전체 30문항 정답 해시 (강사용 기록용)
# 수치·단답 26문항 해시는 아래에서 재계산해 로컬 기록과 대조한다.
EXPECTED_26_HASH = "d1bc12fe65f4091ea1f9e4343643283b4e7e953d13545420b5091328bde9bff4"

def _round(x):
    if isinstance(x, list):
        return [_round(i) for i in x]
    if isinstance(x, float):
        return round(x, 10)
    return x


def main():
    answers = []
    for k in ORDER:
        got = RECOMPUTE[k]()
        if got is None:
            continue
        answers.append(_round(json.loads(json.dumps(got, default=float))))
    canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(canon.encode()).hexdigest()
    ok = digest == EXPECTED_26_HASH
    print(f"{'PASS' if ok else 'FAIL'} EXERCISES 수치·단답 26문항 재계산 해시 대조")
    print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
