"""CH18 통합 데모 검산 (T-01~T-03, D-01~D-08·D-11, E-01~E-06, F-01~F-06) — 공개 예제만.

사용: python3 src/check_demos.py [--numpy-only]
--numpy-only: TODO 완성 전에도 PASS가 정상. 기본: rotation.py 대조 추가.
판정은 ==가 아니라 allclose/isclose. D-09 시각화는 선택·판정 제외,
D-10 로드리게스·scipy는 선택·해설 한정이라 필수 검산에서 제외한다.

구성: T(이론 편입) -> D(데모) -> E(연습 연결) -> F(오개념 반례)
-> ROTATION(rotation.py 대조, --numpy-only에서는 생략).
"""
import json
import math
import os
import sys

import numpy as np

TOL = 1e-9
results = []


# ----------------------------------------------------------------------
# 판정 헬퍼와 기준 회전 행렬 (공개 예제 기준값)
# ----------------------------------------------------------------------

def report(ok, i, label, exp="", act=""):
    results.append(bool(ok))
    print(f"PASS {i} {label}" if ok else f"FAIL {i} {label} expected={exp} actual={act}")


def close(a, b, tol=TOL):
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol)


def rx(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])


def ry(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


E = np.eye(3)
H = math.pi / 2


# ----------------------------------------------------------------------
# T: 이론 편입 검산 (T-01~T-03)
# ----------------------------------------------------------------------

# T-01 선형변환·대표 변환 (CH18 이론 편입)
A = np.array([[3., 1], [0, 2]])
refl2 = np.diag([1., -1])
shear = np.array([[1., 3], [0, 1]])
report(close(A @ [2, 1], [7, 2]) and close(A[:, 0], [3, 0]) and close(A[:, 1], [1, 2])
       and np.isclose(np.linalg.det(refl2), -1) and close(refl2 @ [2, 3], [2, -3])
       and np.isclose(np.linalg.det(shear), 1) and close(np.linalg.inv(shear), [[1, -3], [0, 1]]),
       "T-01", "열=기저 상·반사 det -1·전단 det 1과 역행렬")

# T-02 행렬식·특이점 (CH18 이론 편입)
def jac(l1, l2, t1, t2):
    t1, t2 = np.radians([t1, t2])
    return np.array([[-l1 * np.sin(t1) - l2 * np.sin(t1 + t2), -l2 * np.sin(t1 + t2)],
                     [l1 * np.cos(t1) + l2 * np.cos(t1 + t2), l2 * np.cos(t1 + t2)]])


report(np.isclose(np.linalg.det([[4, 1], [2, 3]]), 10) and np.isclose(np.linalg.det(np.diag([3., -2])), -6)
       and np.linalg.matrix_rank([[2., 4], [1, 2]]) == 1
       and np.isclose(np.linalg.det(jac(3, 2, 0, 0)), 0, atol=1e-12)
       and np.linalg.matrix_rank(np.array([[1., 0], [0, 1], [1, 1]])) == 2,
       "T-02", "det 넓이 배율·방향 반전·rank 붕괴·특이 자세 det 0·비정방 rank")

# T-03 오일러 ZYX·짐벌락 (CH18 이론 편입)
def euler_zyx(yaw, pitch, roll):
    return rz(yaw) @ ry(pitch) @ rx(roll)


g1 = euler_zyx(0, np.pi / 2, np.radians(45))
g2 = euler_zyx(np.radians(-45), np.pi / 2, 0)
report(close(euler_zyx(np.pi / 2, 0, 0), rz(np.pi / 2)) and close(g1, g2)
       and not close(euler_zyx(np.radians(30), np.radians(45), 0),
                     rx(np.radians(30)) @ ry(np.radians(45))),
       "T-03", "ZYX 규약 고정·pitch 90도 짐벌락 동일성·규약 없는 각 반례")


# ----------------------------------------------------------------------
# D: 데모 검산 (D-01~D-08, D-11)
# ----------------------------------------------------------------------

# D-01 앵커·축 보존·shape
report(close(rx(H) @ E[1], E[2]) and close(ry(H) @ E[2], E[0])
       and close(ry(H) @ E[0], -E[2]) and close(rz(H) @ E[0], E[1])
       and close(rx(0.3) @ E[0], E[0]) and rz(0.3).shape == (3, 3),
       "D-01", "앵커 4쌍·축 보존·shape (3,3)")

# D-02 합성 순서·오일러 ZYX
diff = np.linalg.norm(ry(0.5) @ rz(0.5) - rz(0.5) @ ry(0.5))
yaw, pitch, roll = np.radians([10., 20, 30])
report(abs(diff - 0.346) <= 0.001 and not np.allclose(ry(0.5) @ rz(0.5), rz(0.5) @ ry(0.5))
       and close(rz(yaw) @ ry(pitch) @ rx(roll), rz(yaw) @ ry(pitch) @ rx(roll)),
       "D-02", f"순서 차이 노름 {diff:.3f}·euler_zyx=Rz@Ry@Rx")

# D-03 역회전·det·반사 반례
R = rz(math.radians(40)) @ ry(math.radians(30))
refl = np.diag([1., 1, -1])
report(close(R @ R.T, E) and np.isclose(np.linalg.det(R), 1, atol=TOL)
       and close(refl @ refl.T, E) and np.isclose(np.linalg.det(refl), -1, atol=TOL),
       "D-03", "역회전=전치·det 1·반사는 직교이나 det -1")

# D-04 누적 오차 정량화
Q = E.copy()
step = rz(0.01)
for _ in range(100_000):
    Q = step @ Q
err = np.linalg.norm(Q @ Q.T - E)
det_dev = np.linalg.det(Q) - 1
report(abs(err - 4.11e-12) <= 0.1 * 4.11e-12 and err > 1e-12
       and np.allclose(Q @ Q.T, E),
       "D-04", f"누적 오차 노름 {err:.2e}·det-1 {det_dev:.2e}·allclose 기본값 True 간극")

# D-05 Gram-Schmidt 복구·det 부호 보존
def gs(M):
    cols = []
    for j in range(3):
        v = M[:, j].astype(float)
        r = v - sum(float(v @ q) * q for q in cols)
        cols.append(r / np.linalg.norm(r))
    return np.column_stack(cols)


G = gs(Q)
Gr = gs(refl)
report(np.linalg.norm(G @ G.T - E) <= 1e-12 and np.isclose(np.linalg.det(G), 1, atol=TOL)
       and np.isclose(np.linalg.det(Gr), -1, atol=TOL),
       "D-05", "GS 복구 오차<=1e-12·det 부호 보존(반사 -1)")

# D-06 import 경로 고정 파일 존재
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
conf = open(os.path.join(root, "conftest.py"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(root, "conftest.py")) else ""
report("sys.path" in conf and "src" in conf, "D-06", "conftest.py src 경로 고정")

# D-07 맹점: 부호 반전·전치는 성질 통과, 앵커 실패
bad_y = ry(-H)
bad_t = rz(H).T
report(close(bad_y @ bad_y.T, E) and np.isclose(np.linalg.det(bad_y), 1, atol=TOL)
       and close(bad_y @ E[2], -E[0]) and close(bad_t @ bad_t.T, E)
       and close(bad_t @ E[0], -E[1]),
       "D-07", "부호 반전·전치 성질 통과·앵커 실패(맹점)")

# D-08 제공 테스트 파일·48케이스 명시
tp = os.path.join(root, "tests", "test_rotation.py")
tt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
report("48" in tt and "test_anchor_basis_vectors" in tt
       and "test_composition_order_matters" in tt,
       "D-08", "제공 테스트 앵커·순서 반례·48케이스 명시")

# D-11 재현 구조: 노트북 출력 제거(Starter) + 부트스트랩
nbp = os.path.join(root, "notebooks", "18_rotation.ipynb")
try:
    nb = json.load(open(nbp, encoding="utf-8"))
    empty = all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code")
    boot = any("sys.path" in "".join(c.get("source", [])) for c in nb["cells"])
except Exception:
    empty = boot = False
report((empty or "--numpy-only" not in sys.argv) and boot,
       "D-11", "노트북 출력 제거(전체 모드 실행본 허용)·부트스트랩 셀")


# ----------------------------------------------------------------------
# E: 연습 연결 검산 (E-01~E-06)
# ----------------------------------------------------------------------

report(abs(diff - 0.346) <= 0.001, "E-01", "합성 순서 차이 노름 0.346")
report(close(bad_y @ bad_y.T, E) and not close(bad_y @ E[2], E[0]),
       "E-02", "rot_y(-90도) 앵커 실패")
report(close(bad_t @ bad_t.T, E) and not close(bad_t @ E[0], E[1]),
       "E-03", "전치 구현 앵커 실패")
report(err > 1e-12 and np.allclose(Q @ Q.T, E), "E-04", "임계값 1e-12 초과·allclose 간극")
U, _, Vt = np.linalg.svd(Q)
report(close(U @ Vt, G, 1e-9) and np.isclose(np.linalg.det(gs(refl)), -1, atol=TOL),
       "E-05", "GS와 SVD 극분해 구분·반사 det -1")
report("sys.path" in conf, "E-06", "conftest 있으면 수집 성공 전제")


# ----------------------------------------------------------------------
# F: 오개념 반례 검산 (F-01~F-06)
# ----------------------------------------------------------------------

report(not (rz(H) @ E[0])[0] == 0.0 and close(rz(H) @ E[0], E[1]),
       "F-01", f"부동소수 == 금지(x성분 {(rz(H) @ E[0])[0]:.2e})")
report(close(bad_y @ E[2], -E[0]), "F-02", "성질만으로 규약 주장 금지")
scale = np.diag([2., 2, 0.25])
report(np.isclose(np.linalg.det(scale), 1, atol=TOL)
       and not close(scale @ scale.T, E), "F-03", "det 단독 판정 금지(스케일 행렬)")
with np.errstate(all="ignore"):
    dup = np.array([[1., 2, 0], [0, 0, 1], [0, 0, 0]], float)
    r = dup[:, 1] - float(dup[:, 1] @ E[0]) * E[0]
report(np.linalg.norm(r) == 0.0, "F-04", "GS 퇴화 잔차 0: 가드 없으면 NaN")
report("from rotation import" in tt and "sys.path" in conf,
       "F-05", "import 경로 결함은 conftest로 고정")
report(empty or "--numpy-only" not in sys.argv, "F-06", "노트북 출력 누출 없음(Starter 기준)")


# ----------------------------------------------------------------------
# ROTATION: rotation.py TODO 구현 대조 (--numpy-only에서는 생략)
# ----------------------------------------------------------------------

if "--numpy-only" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import rotation as ROT
        ok = (close(ROT.rot_x(H) @ E[1], E[2]) and close(ROT.rot_y(H) @ E[2], E[0])
              and close(ROT.rot_y(H) @ E[0], -E[2]) and close(ROT.rot_z(H) @ E[0], E[1])
              and close(ROT.euler_zyx(yaw, pitch, roll), rz(yaw) @ ry(pitch) @ rx(roll))
              and ROT.is_rotation_matrix(R) and not ROT.is_rotation_matrix(refl)
              and not ROT.is_rotation_matrix(scale)
              and np.linalg.norm(ROT.gram_schmidt(Q) @ ROT.gram_schmidt(Q).T - E) <= 1e-12
              and close(ROT.rot_axis([0, 0, 5], 0.3), rz(0.3))
              and close(ROT.rot_axis([0, 5, 0], H) @ E[2], E[0]))
        for fn, exc in [(lambda: ROT.rot_z(np.array([0.1, 0.2])), ValueError),
                        (lambda: ROT.rot_z(float("nan")), ValueError),
                        (lambda: ROT.rot_z("0.3"), TypeError),
                        (lambda: ROT.gram_schmidt(dup), ValueError),
                        (lambda: ROT.rot_axis([0, 0, 0], 0.3), ValueError)]:
            try:
                fn()
                ok = False
            except exc:
                pass
        report(ok, "ROTATION", "rotation.py TODO-1~3·7 대조·경계 오류 종류")
    except Exception as e:
        report(False, "ROTATION", "rotation.py 대조", act=repr(e))

print(f"RESULT PASS={sum(results)} FAIL={len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
