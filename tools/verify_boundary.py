"""경계 케이스 + Starter 스텁 상태 판정 (솔루션·정답 미포함)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ch17_ws", "src"))
import rules
results = []
def check(name, ok):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} BOUNDARY {name}")
try:
    rules.matmul([[1,2,3],[4,5,6]], [[1,2],[3,4]]); check("shape 불일치 ValueError", False)
except ValueError:
    check("shape 불일치 ValueError", True)
try:
    rules.add([1,2],[1,2,3]); check("차원 불일치 ValueError", False)
except ValueError:
    check("차원 불일치 ValueError", True)
for fn, args in [(rules.dot,([1],[1])),(rules.cross,([1,0,0],[0,1,0])),(rules.norm,([3,4],)),
                 (rules.angle_deg,([1,0],[0,1])),(rules.projection,([1,1],[1,0])),
                 (rules.skew,([1,2,3],)),(rules.decompose,([[1,2],[3,4]],)),
                 (rules.rank,([[1,0],[0,1]],)),(rules.classify_solution,([[1,0],[0,1]],[1,1]))]:
    try:
        fn(*args); check(f"Starter 스텁 {fn.__name__}", False)
    except NotImplementedError:
        check(f"Starter 스텁 {fn.__name__}", True)
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
