"""CH17 통합 데모 검산 (D-01~D-10, E-01~E-05, F-01~F-06) — 공개 예제만.

사용: python3 src/check_demos.py [--numpy-only]
--numpy-only: TODO 완성 전에도 PASS가 정상. 기본: vectors.py 대조 추가.
판정은 ==가 아니라 allclose/isclose. 시각화는 선택·판정 제외.

구성: D 본편 데모 → E 경계·반례 → F 실패 재현 → VECTORS(TODO 대조).
각 검사의 주석 ID는 출력 ID와 같게 맞췄다(D-04·D-06은 각 2건).
"""
import json, math, os, sys

import numpy as np

TOL = 1e-9
results = []


def report(ok, i, label, exp="", act=""):
    results.append(bool(ok))
    print(f"PASS {i} {label}" if ok else f"FAIL {i} {label} expected={exp} actual={act}")


def close(a, b, tol=TOL):
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol)


# 공통 입력: 강의·실습 전반에서 쓰는 기준 벡터 쌍
a = np.array([1., 2, 2]); b = np.array([2., 0, 1])

# ── D: 본편 데모 검산 ──────────────────────────────────────────────────

# D-01 벡터 연산·비직교 기저 좌표 (CH17 D-01·D-02)
u = np.array([2., 1.]); v = np.array([-1., 3.])
coord = np.linalg.solve(np.column_stack([[1., 0.], [1., 1.]]), [3., 2.])
report(close(u + v, [1, 4]) and close(2 * u + v, [3, 5]) and close(coord, [1, 2]),
       "D-01", "벡터 연산·비직교 기저 좌표")

# D-02 행렬 곱·shape·합성 순서 (CH17 D-03·D-04)
A = np.array([[2., 1.], [0., 3.]])
A4 = np.array([[1., 2.], [0., 1.]]); B4 = np.array([[0., 1.], [1., 0.]])
try:
    np.zeros((2, 3)) @ np.zeros((2, 2)); shape_err = False
except ValueError:
    shape_err = True
report(close(A @ [1., 2.], [4, 6]) and shape_err
       and close(A4 @ B4, [[2, 1], [1, 0]]) and close(B4 @ A4, [[0, 1], [1, 2]]),
       "D-02", "행렬 곱=열 선형결합·shape·AB!=BA")

# D-03 대칭+반대칭 분해 (CH17 D-05)
M = np.array([[1., 2., 0.], [0., 3., 1.], [2., 0., 4.]])
S = (M + M.T) / 2; K = (M - M.T) / 2
report(close(S, [[1, 1, 1], [1, 3, .5], [1, .5, 4]])
       and close(K, [[0, 1, -1], [-1, 0, .5], [1, -.5, 0]]) and close(S + K, M),
       "D-03", "대칭+반대칭 분해")

# D-04 (1/2) array/shape/dot-@ 동치 (구 CH21 D-01·D-02)
Rz = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
report(close(a @ b, 4.0) and np.isscalar(a @ b) and Rz.shape == (3, 3)
       and close(np.dot(a, b), a @ b),
       "D-04", "array/shape/dot-@ 동치(1·2차원)")

# D-04 (2/2) 각도·단위벡터
ang = math.degrees(math.acos(np.clip(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)), -1, 1)))
report(abs(ang - 53.40) <= 0.01 and close(a / np.linalg.norm(a), [1 / 3, 2 / 3, 2 / 3]),
       "D-04", f"각도 {ang:.2f}도·단위벡터")

# D-06 (1/2) 외적·skew allclose
sk = np.array([[0., -2, 2], [2, 0, -1], [-2, 1, 0]])
report(close(np.cross(a, b), [2, 3, -4]) and close(sk @ b, np.cross(a, b))
       and close(sk, -sk.T),
       "D-06", "외적·skew allclose")

# D-06 (2/2) 평면 법선 부호 집합 대조
n = np.cross([1., 0, 0], [0, 1, 0]); n = n / np.linalg.norm(n)
report(close(np.abs(n), [0, 0, 1]) and close([n @ [1, 0, 0], n @ [0, 1, 0]], [0, 0]),
       "D-06", "평면 법선 (0,0,+-1) 집합 대조")

# D-05 정사영·잔차 직교
p = (a @ b) / (b @ b) * b; r = a - p
report(close(p, [1.6, 0, 0.8]) and close(r @ b, 0) and close(p + r, a),
       "D-05", f"정사영·잔차 직교(잔차·b={r @ b:.2e})")

# D-07 rank·det 판정 (V 종속 / W 단위행렬)
V = np.array([[1., 0, 1], [0, 1, 1], [1, 1, 2]]); W = np.eye(3)
report(np.linalg.matrix_rank(V) == 2 and close(np.linalg.det(V), 0)
       and np.linalg.matrix_rank(W) == 3,
       "D-07", "V rank2·det0, W rank3")

# D-08 시드 고정 무작위 행렬 rank 재현
rng = np.random.default_rng(0)
cnt = sum(np.linalg.matrix_rank(rng.standard_normal((5, 3))) == 3 for _ in range(100))
report(cnt == 100, "D-08", f"default_rng(0) 5x3 rank3 {cnt}/100")

# D-09 == 실패·isclose 허용 오차 지배
report((0.1 + 0.2 == 0.3) == False and np.isclose(0.1 + 0.2, 0.3)
       and not np.isclose(1e-7, 0) and np.isclose(1e9, 1e9 + 100),
       "D-09", "== 실패·isclose atol/rtol 지배")

# D-10 Starter 노트북 출력 제거 여부
nbp = os.path.join(os.path.dirname(__file__), "..", "notebooks", "17_vectors.ipynb")
try:
    nb = json.load(open(nbp, encoding="utf-8"))
    empty = all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")
except Exception as e:
    empty = False
report(empty or "--numpy-only" not in sys.argv,
       "D-10", "Starter 노트북 출력 제거(전체 모드 실행본 허용)")

# ── E: 경계·반례 ───────────────────────────────────────────────────────

# E-01 dot/@ N차원 shape 차이
X = np.zeros((2, 3, 4)); Y = np.zeros((2, 4, 5))
report(np.dot(X, Y).shape == (2, 3, 2, 5) and (X @ Y).shape == (2, 3, 5),
       "E-01", "dot/@ N차원 shape 차이")

# E-02 작은 스케일 임계값 반례
small = 1e-13 * a
report(np.linalg.norm(small) <= 1e-12
       and close(small / np.linalg.norm(small), [1 / 3, 2 / 3, 2 / 3]),
       "E-02", "작은 스케일 임계값 반례")

# E-03 근종속 행렬의 rank (SVD 임계값)
V2 = V.copy(); V2[2, 2] += 1e-12
report(np.linalg.matrix_rank(V2) == 3, "E-03", "근종속 eps=1e-12 rank3(SVD 임계값)")

# E-04 법선 순서 교환 시 부호 반전
n2 = np.cross([0, 1, 0], [1., 0, 0])
report(close(n2, [0, 0, -1]), "E-04", "법선 순서 교환 부호 반전")

# E-05 노트북 import 부트스트랩 셀 존재 (실행 재현은 runner가 검증)
try:
    boot = any("sys.path" in "".join(c.get("source", [])) for c in nb["cells"])
except Exception:
    boot = False
report(boot, "E-05", "노트북 import 부트스트랩 셀 존재")

# ── F: 실패 재현 (하지 말아야 할 판정 방식) ────────────────────────────

# F-01 부동소수 == 판정 금지
report(not (0.1 + 0.2 == 0.3) and np.isclose(0.1 + 0.2, 0.3),
       "F-01", "부동소수 == 판정 금지")

# F-02 arccos 입력 클립 필요성
c = np.array([1., 1, 1]); cos_t = float(c @ c) / (np.linalg.norm(c) ** 2)
report(cos_t > 1 and math.isnan(math.acos(min(cos_t, 1.0))) == False
       and close(math.degrees(math.acos(np.clip(cos_t, -1, 1))), 0),
       "F-02", f"arccos 클립(cos={cos_t})")

# F-03 영벡터 가드가 없으면 NaN
with np.errstate(all="ignore"):
    z = np.zeros(3) / np.linalg.norm(np.zeros(3))
report(np.all(np.isnan(z)), "F-03", "영벡터 가드 없으면 NaN 재현")

# F-04 det 스케일 의존·단독 판정 금지
report(close(np.linalg.det(np.eye(3) * 1e-3), 1e-9)
       and np.linalg.matrix_rank(np.eye(3) * 1e-3) == 3,
       "F-04", "det 스케일 의존·단독 판정 금지")

# F-05 시드 고정 재현
r1 = np.random.default_rng(0).standard_normal((2, 2))
r2 = np.random.default_rng(0).standard_normal((2, 2))
report(close(r1, r2, 0), "F-05", "시드 고정 재현")

# F-06 노트북 출력 누출 없음 (Starter 기준)
report(empty or "--numpy-only" not in sys.argv,
       "F-06", "노트북 출력 누출 없음(Starter 기준)")

# ── VECTORS: vectors.py TODO-1~5 대조 (--numpy-only에서는 건너뜀) ─────

if "--numpy-only" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import vectors as VEC
        ok = (close(VEC.unit_vector(a), [1 / 3, 2 / 3, 2 / 3])
              and abs(VEC.angle_deg(a, b) - ang) <= 0.01
              and close(VEC.project(a, b), [1.6, 0, 0.8])
              and close(VEC.skew(a) @ b, [2, 3, -4])
              and close(np.abs(VEC.plane_normal([0, 0, 0], [1, 0, 0], [0, 1, 0])), [0, 0, 1])
              and VEC.rank_report(V)["rank"] == 2)
        # 경계 입력은 NaN이 아니라 ValueError여야 한다
        for fn in [lambda: VEC.unit_vector([0, 0, 0]),
                   lambda: VEC.project(a, [0, 0, 0]),
                   lambda: VEC.plane_normal([0, 0, 0], [1, 0, 0], [2, 0, 0])]:
            try:
                fn(); ok = False
            except ValueError:
                pass
        report(ok, "VECTORS", "vectors.py TODO-1~5 대조·경계 ValueError")
    except Exception as e:
        report(False, "VECTORS", "vectors.py 대조", act=repr(e))

print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
