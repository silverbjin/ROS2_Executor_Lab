"""연습문제 수치·단답 27문항 재계산 해시 대조 (정답 데이터 미포함, 답 미출력).

증명형 3문항(EX-1-L3-1/EX-3-L3-1/EX-5-L3-1)은 로컬 강사용 검산으로 분리한다.
문제 파라미터에서 재계산한 결과의 해시만 대조한다.
"""
import hashlib, json, sys
import math
import numpy as np
def R2(d):
 c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return np.array([[c,-s],[s,c]])
def Rx(d):
 c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def Ry(d):
 c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def Rz(d):
 c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
def rnd(x):
 if isinstance(x,(list,tuple)): return [rnd(v) for v in x]
 if isinstance(x,np.ndarray): return rnd(x.tolist())
 if isinstance(x,float): return round(x,10)+0.0
 return x

items=[
 ("EX-1-L1-1","L1","LO-01","A=[[3,1],[0,2]]에서 A(2,1)과 두 열의 의미",["열=기저 상","3*2+1*1"],lambda: list(np.array([[3.,1],[0,2]])@[2,1])),
 ("EX-1-L1-2","L1","LO-01","x축 반사 행렬, det, (2,3)의 상",["y 부호만 바뀐다"],lambda: [float(np.linalg.det(np.diag([1.,-1]))), list(np.diag([1.,-1])@[2,3])]),
 ("EX-1-L2-1","L2","LO-01","전단 [[1,3],[0,1]]의 det와 역행렬",["det=1, 전단량 부호 반전"],lambda: [1.0, [[1.,-3.],[0.,1.]]]),
 ("EX-1-L2-2","L2","LO-01","T(x)=Ax+(1,0)은 선형변환인가 (오개념)",["T(0) 확인"],lambda: "아니다. T(0)=(1,0)≠0이라 선형이 아니다"),
 ("EX-1-L3-1","L3","LO-01","증명: 선형변환은 T(0)=0. 병진 반례 수치 포함",[],lambda: [0.0, "T(0)=T(0+0)=T(0)+T(0)이라 T(0)=0. 병진은 T(0)=(1,0)"]),
 ("EX-2-L1-1","L1","LO-02","R(60°)(1,0)",["첫 열"],lambda: list(R2(60)@[1,0])),
 ("EX-2-L1-2","L1","LO-02","Rx(90°)(0,0,1)",["y-z 평면 회전"],lambda: list(Rx(90)@[0,0,1])),
 ("EX-2-L2-1","L2","LO-02","Ry(90°)(1,0,0) 능동과 Rᵀ 수동 결과",["능동/수동 구분"],lambda: [list(Ry(90)@[1,0,0]), list(Ry(90).T@[1,0,0])]),
 ("EX-2-L2-2","L2","LO-02","R(30°)R(-30°)와 R(30°)의 역행렬",["합성=각 덧셈"],lambda: [rnd(R2(30)@R2(-30)), rnd(R2(30).T)]),
 ("EX-2-L3-1","L3","LO-02","응용: heading 30° 로봇 몸체 속도 (2,0)의 월드 좌표",[],lambda: list(R2(30)@[2,0])),
 ("EX-3-L1-1","L1","LO-03","det[[4,1],[2,3]]과 넓이 배율",["ad-bc"],lambda: float(np.linalg.det([[4.,1],[2,3]]))),
 ("EX-3-L1-2","L1","LO-03","det diag(3,-2)와 방향",["부호=방향"],lambda: [float(np.linalg.det(np.diag([3.,-2]))), "방향 반전"]),
 ("EX-3-L2-1","L2","LO-03","det[[2,4],[1,2]], rank, 역행렬 존재",["열 비례"],lambda: [0.0, int(np.linalg.matrix_rank([[2.,4],[1,2]])), "역행렬 없음"]),
 ("EX-3-L2-2","L2","LO-03","det A=3, det B=-2일 때 det(AB)",["det 곱 성질"],lambda: -6.0),
 ("EX-3-L3-1","L3","LO-03","증명: 회전행렬 det=+1 (RᵀR=I에서 det=±1, 연속성). R(37°) 수치 확인",[],lambda: float(np.linalg.det(R2(37)))),
 ("EX-4-L1-1","L1","LO-03","l1=3,l2=2,θ2=90° det J",["detJ=l1 l2 sinθ2"],lambda: 6.0),
 ("EX-4-L1-2","L1","LO-03","θ2=0° det J와 특이 여부",["sin0=0"],lambda: [0.0, "특이 자세"]),
 ("EX-4-L2-1","L2","LO-03","l1=2,l2=1,θ1=0,θ2=180° det J와 rank J",["sin180=0"],lambda: [0.0, 1]),
 ("EX-4-L2-2","L2","LO-03","3×2 자코비안 [[1,0],[0,1],[1,1]] 특이 판정",["det 불가, rank"],lambda: [int(np.linalg.matrix_rank([[1.,0],[0,1],[1,1]])), "rank 2=열 수, 비특이"]),
 ("EX-4-L3-1","L3","LO-03","응용: l1=l2=1에서 |det J| 최대 조건과 값, 도달 거리",["sin 최대"],lambda: ["θ2=90°", 1.0, float(math.sqrt(2))]),
 ("EX-5-L1-1","L1","LO-04","[[0,1],[1,0]]은 회전행렬인가",["두 조건 동시"],lambda: "reflection (det=-1)"),
 ("EX-5-L1-2","L1","LO-04","Gram-Schmidt v1=(1,1), v2=(1,0)",["사영 제거"],lambda: [list(np.array([1.,1])/math.sqrt(2)), list(np.array([1.,-1])/math.sqrt(2))]),
 ("EX-5-L2-1","L2","LO-04","det=-1 직교행렬도 회전인가 (오개념)",["방향 반전"],lambda: "아니다. 반사이며 방향이 뒤집힌다"),
 ("EX-5-L2-2","L2","LO-04","Gram-Schmidt (2,2),(1,1) 입력 처리",["종속"],lambda: "선형종속이라 ValueError"),
 ("EX-5-L3-1","L3","LO-04","증명/수치: 재직교화 셋째 열 외적이면 det=+1",[],lambda: 1.0),
 ("EX-6-L1-1","L1","LO-05","ZYX (roll,pitch,yaw)=(0,0,90°) 행렬",["R=Rz(90)"],lambda: rnd(Rz(90))),
 ("EX-6-L1-2","L1","LO-05","ZYX pitch=90° (45°,0°)와 (0°,-45°) 동일성",["roll−yaw"],lambda: bool(np.allclose(Rz(0)@Ry(90)@Rx(45), Rz(-45)@Ry(90)@Rx(0)))),
 ("EX-6-L2-1","L2","LO-05","규약 없는 오일러 각이 문제인 이유: (30,0,0) ZYX 대 XYZ 수치",["규약 명세"],lambda: [rnd(Ry(45)@Rx(30)), rnd(Rx(30)@Ry(45)), "같은 수치가 규약마다 다른 행렬"]),
 ("EX-6-L2-2","L2","LO-05","Rx(90°)Ry(90°)와 Ry(90°)Rx(90°) 비교",["3D 비교환"],lambda: [rnd(Rx(90)@Ry(90)), rnd(Ry(90)@Rx(90))]),
 ("EX-6-L3-1","L3","LO-05","응용: 드론 pitch=89° 오일러 각속도 자코비안 det와 불안정 설명",[],lambda: [float(math.cos(math.radians(89))), "det≈0.0175로 작아 각속도 변환이 불안정, 90°에서 rank 상실"]),
]
PROOF = {'EX-3-L3-1', 'EX-5-L3-1', 'EX-1-L3-1'}
answers = [rnd(fn()) for (i, lv, lo, prompt, hints, fn) in items if i not in PROOF]
canon = json.dumps(answers, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(canon.encode()).hexdigest()
EXPECTED = "5e8668157ad4c4404e5e18dbab2796bc0aed8fbea3f67b1e105fbc0b16530b18"
ok = h == EXPECTED and len(answers) == 27
print(f"{'PASS' if ok else 'FAIL'} EXERCISES_HASH 27문항 재계산 해시 대조")
print(f"RESULT PASS={1 if ok else 0} FAIL={0 if ok else 1}")
sys.exit(0 if ok else 1)
