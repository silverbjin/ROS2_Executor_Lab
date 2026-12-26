"""강의 공개 예제 판정값만 출력한다(연습문제 답 수치 없음)."""
import math
import numpy as np
def mk(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T
Rz = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
Ry = np.array([[0., 0, 1], [0, 1, 0], [-1, 0, 0]])
Ta = mk(Rz, (1, 0, 0)); Tb = mk(Ry, (0, 0, 1))
print('chain anchor', (Ta @ Tb @ [1, 0, 0, 1])[:3],
      'reversed', (Tb @ Ta @ [1, 0, 0, 1])[:3])
