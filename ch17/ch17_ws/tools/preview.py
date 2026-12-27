"""기준 벡터 쌍 a·b의 내적·외적·정사영 미리보기 (손 계산 대조용)."""
import numpy as np

a = np.array([1., 2, 2]); b = np.array([2., 0, 1])
print('a.b', a @ b, 'cross', np.cross(a, b), 'proj', (a @ b) / (b @ b) * b)
