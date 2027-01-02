import math
from pathlib import Path
from core.controller import VelocityPID, watchdog_expired, clamp_goal
from core.analysis import step_metrics, recovery_time, analyze_closed_loop_csv


def test_velocity_pid_tracks():
    pid = VelocityPID(kp=2.0, ki=1.0, kd=0.05, dt=0.01)
    y = 0.0
    for _ in range(600):
        u = pid.step(10.0, y)
        y += 0.01 * (-y + u)
    assert abs(10.0 - y) < 0.5


def test_watchdog_and_clamp():
    assert watchdog_expired(1.0, 1.6, 0.5)
    assert not watchdog_expired(1.0, 1.4, 0.5)
    assert clamp_goal(50.0, 30.0) == 30.0
    assert clamp_goal(-50.0, 30.0) == -30.0


def test_step_metrics():
    times = [i * 0.1 for i in range(51)]
    values = [10.0 * (1 - math.exp(-t)) for t in times]
    result = step_metrics(times, values, 10.0)
    assert result["overshoot_percent"] == 0.0
    assert result["settling_time"] is not None


def test_recovery_and_csv():
    times = [i * 0.1 for i in range(61)]
    values = [10.0] * 30 + [7.0, 8.0, 9.0, 9.6] + [10.0] * 27
    assert recovery_time(times, values, 10.0, 3.0) is not None
    path = Path(__file__).resolve().parents[1] / "data" / "fallback_closed_loop.csv"
    result = analyze_closed_loop_csv(path)
    assert result["rows"] > 0
