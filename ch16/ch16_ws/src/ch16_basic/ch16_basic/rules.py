"""ROS-independent rules for CH16 (unit-testable without rclpy).

P03 contract section 4: compute_stop_distance(v, decel) = v^2 / (2*decel).
v is a speed magnitude (m/s), decel a deceleration magnitude (m/s^2).
Negative speed, decel <= 0, NaN and infinity are input errors; they are
never silently repaired with abs() or returned as infinity.
"""
import math


def compute_stop_distance(v, decel):
    if not (math.isfinite(v) and math.isfinite(decel)):
        raise ValueError("v and decel must be finite")
    if v < 0:
        raise ValueError("v is a speed magnitude and must be >= 0")
    if decel <= 0:
        raise ValueError("decel is a deceleration magnitude and must be > 0")
    return v * v / (2.0 * decel)


def marker_display_reasons(scale, alpha, frame_id, expected_frame="map"):
    """Return the list of reasons a marker would not be visible (F-02)."""
    reasons = []
    if scale <= 0:
        reasons.append("scale_zero")
    if alpha <= 0:
        reasons.append("alpha_zero")
    if frame_id != expected_frame:
        reasons.append("frame_mismatch")
    return reasons


def marker_display_ok(scale, alpha, frame_id, expected_frame="map"):
    return not marker_display_reasons(scale, alpha, frame_id, expected_frame)
