import math
from pathlib import Path
from core.jacobian import forward_velocity, inverse_velocity, dls_velocity, jacobian
from core.singularity import sigma_min, manipulability, singularity_alarm
from core.analysis import analyze_joint_states_csv


def test_velocity_roundtrip():
    joint = (0.5, -0.5)
    cartesian = forward_velocity(0.4, -0.7, joint)
    recovered = inverse_velocity(0.4, -0.7, cartesian)
    assert abs(recovered[0] - joint[0]) < 1e-9
    assert abs(recovered[1] - joint[1]) < 1e-9


def test_singular_posture():
    assert sigma_min(0.0, 0.0) < 1e-9
    assert manipulability(0.0, 0.0) < 1e-9
    assert singularity_alarm(0.0, 0.01)
    assert not singularity_alarm(0.0, 1.5)


def test_dls_limits_blowup():
    near = (0.0, 0.01)
    raw = inverse_velocity(*near, (0.1, 0.0))
    damped = dls_velocity(*near, (0.1, 0.0), damping=0.05)
    assert math.hypot(*damped) < math.hypot(*raw)


def test_manipulability_formula():
    theta1, theta2 = 0.3, 0.9
    expected = abs(0.30 * 0.25 * math.sin(theta2))
    assert abs(manipulability(theta1, theta2) - expected) < 1e-12


def test_csv():
    path = Path(__file__).resolve().parents[1] / "data" / "fallback_joint_states.csv"
    result = analyze_joint_states_csv(path)
    assert result["rows"] > 0
    assert result["alarm_rows"] > 0
