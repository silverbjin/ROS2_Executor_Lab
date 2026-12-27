"""강의 공개 예제 판정값만 출력한다(연습문제 답 수치 없음)."""
import math

import numpy as np

H = math.pi / 2

# 90도 앵커 행렬 (공개 예제)
Rz = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
Ry = np.array([[0., 0, 1], [0, 1, 0], [-1, 0, 0]])
print('Rz90 e_x', Rz @ [1, 0, 0], 'Ry90 e_z', Ry @ [0, 0, 1])


def ry(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


def rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


# 합성 순서 차이 노름 (공개 예제)
print('order diff norm', np.linalg.norm(ry(0.5) @ rz(0.5) - rz(0.5) @ ry(0.5)))
