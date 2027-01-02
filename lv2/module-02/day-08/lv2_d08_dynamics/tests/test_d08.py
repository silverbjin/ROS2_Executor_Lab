import math
from pathlib import Path
from core.quintic import quintic_state, quintic_peaks
from core.dynamics import gravity_torque, simulate_tracking
from core.analysis import analyze_tracking_csv


def test_quintic_endpoints():
    start = quintic_state(0.0, math.pi / 2, 2.0, 0.0)
    goal = quintic_state(0.0, math.pi / 2, 2.0, 2.0)
    assert abs(start[0]) < 1e-12 and abs(start[1]) < 1e-12
    assert abs(goal[0] - math.pi / 2) < 1e-12 and abs(goal[1]) < 1e-12


def test_quintic_peaks():
    velocity, acceleration = quintic_peaks(0.0, math.pi / 2, 2.0)
    assert abs(velocity - 15 * (math.pi / 2) / 16) < 1e-12
    assert acceleration > 0


def test_gravity_torque():
    assert abs(gravity_torque(0.0) - 1.0 * 9.81 * 0.25) < 1e-12
    assert abs(gravity_torque(math.pi / 2)) < 1e-12


def test_tracking_order():
    step = simulate_tracking("step", False)
    quintic = simulate_tracking("quintic", False)
    quintic_grav = simulate_tracking("quintic", True)
    assert quintic < step
    assert quintic_grav < quintic


def test_csv():
    path = Path(__file__).resolve().parents[1] / "data" / "fallback_tracking.csv"
    result = analyze_tracking_csv(path)
    assert result["rows"] > 0
    assert result["quintic_pid_grav"] < result["step_pid"]
