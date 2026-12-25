"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch19_ws", "src"))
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
check("det[[2,1],[1,3]]=5, rank[[1,1],[2,2]]=1",
      abs(rules.det([[2,1],[1,3]]) - 5) < 1e-9
      and rules.rank([[1,1],[2,2]]) == 1)
check("is_rotation Rz90 True",
      rules.is_rotation([[0.,-1,0],[1,0,0],[0,0,1]]))
check("is_rotation 반사 det=-1 False",
      not rules.is_rotation([[0.,1,0],[1,0,0],[0,0,1]]))
RZ90 = [[0.,-1,0],[1,0,0],[0,0,1]]
for fn, args in [(rules.make_T,(RZ90,[1,0,0])),
                 (rules.apply_T_AB,([[1.,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],[1,0,0],1)),
                 (rules.compose_T_AB_T_BC,([[1.,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],[[1.,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]])),
                 (rules.inverse_T_AB,([[1.,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],)),
                 (rules.classify_solution,([[1,1],[2,2]],[3,6])),
                 (rules.gauss_eliminate,([[2.,1],[1,2]],[5,5])),
                 (rules.least_squares_line,([0,1,2],[1,3,5]))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
