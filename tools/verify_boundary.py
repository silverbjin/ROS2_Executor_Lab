"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch18_ws", "src"))
import rules
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
try:
    rules.det([[1,2],[3,4],[5,6]]); check("비정방 det ValueError", False)
except ValueError:
    check("비정방 det ValueError", True)
try:
    rules.matvec([[1,2]],[1,2,3]); check("shape 불일치 ValueError", False)
except ValueError:
    check("shape 불일치 ValueError", True)
check("det[[2,1],[1,3]]=5", abs(rules.det([[2,1],[1,3]]) - 5) < 1e-9)
check("detJ θ2=90° =2", abs(rules.det(rules.jacobian_2link(2,1,30,90)) - 2) < 1e-9)
check("detJ θ2=0° ≈0 허용 오차", abs(rules.det(rules.jacobian_2link(2,1,30,0))) < 1e-9)
for fn, args in [(rules.rot2d,(90,)),(rules.rot_x,(90,)),(rules.rot_y,(90,)),
                 (rules.rot_z,(90,)),(rules.is_rotation,([[0.,1],[1,0]],)),
                 (rules.gram_schmidt_2d,([3.,1],[1.,2])),
                 (rules.reorthonormalize_3d,([[1.,0,0],[0,1,0],[0,0,1]],)),
                 (rules.euler_zyx_deg,(30,90,0))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
