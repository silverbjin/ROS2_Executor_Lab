#!/usr/bin/env python3
"""ROS 없이 기대 좌표를 미리 본다. 실행값과 대조하는 손계산 기준이다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src/ch14_basic'))
from ch14_basic.rules import expected_obstacle_in_map

for yaw in (0, 90, 180):
    x, y = expected_obstacle_in_map(1.0, 2.0, yaw)
    print(f'pose x=1 y=2 yaw={yaw:3d}deg -> obstacle in map x={x:.2f} y={y:.2f}')
