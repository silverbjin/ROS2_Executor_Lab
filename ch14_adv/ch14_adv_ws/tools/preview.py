#!/usr/bin/env python3
"""ROS 없이 LAB-A3/A5 기대값을 미리 본다. 실행값과 대조하는 손계산 기준이다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src/ch14_adv_calib'))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src/ch14_adv_fleet'))
from ch14_adv_calib.rules import predicted_error_m, YAW_ERROR_RAD, OBSTACLE_DISTANCE_M
from ch14_adv_fleet.rules import stamp_yaw_error_rad, OMEGA_RAD_S, STAMP_WAIT_S

print(f'LAB-A3 yaw error {YAW_ERROR_RAD} rad at {OBSTACLE_DISTANCE_M} m '
      f'-> predicted error {predicted_error_m():.3f} m')
print(f'LAB-A5 omega {OMEGA_RAD_S} rad/s, wait {STAMP_WAIT_S} s '
      f'-> yaw diff {stamp_yaw_error_rad():.3f} rad')
