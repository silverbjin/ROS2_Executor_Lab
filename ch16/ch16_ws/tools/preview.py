#!/usr/bin/env python3
"""Print contract judgement values without ROS (preview only)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "ch16_basic"))
from ch16_basic.rules import compute_stop_distance, marker_display_reasons

for v, decel in [(2.0, 2.0), (3.0, 1.5), (0.0, 2.0)]:
    print(f"stop_distance v={v} decel={decel} -> {compute_stop_distance(v, decel)}")
print("marker scale=0 reasons:", marker_display_reasons(0.0, 1.0, "map"))
print("marker normal reasons:", marker_display_reasons(0.5, 1.0, "map"))
