"""강의 공개 예제 판정값만 출력한다(연습문제 답 수치 없음)."""
import math

import numpy as np

H = math.pi / 2
Rz = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])

# 동차 변환 두 개: Ta는 회전+이동, Tt는 이동만
Ta = np.eye(4)
Ta[:3, :3] = Rz
Ta[:3, 3] = [1, 0, 0]
Tt = np.eye(4)
Tt[:3, 3] = [0, 2, 0]
print('point', Ta @ [1, 0, 0, 1], 'direction', Ta @ [1, 0, 0, 0])
print('composition translations', (Ta @ Tt)[:3, 3], (Tt @ Ta)[:3, 3],
      'diff norm', np.linalg.norm(Ta @ Tt - Tt @ Ta))
