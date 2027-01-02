import math
from core.pid import PID
from core.sensor import adc_to_voltage, encoder_angle_deg, encoder_rpm, moving_average, ema
from core.analysis import analyze_sensor_csv
from pathlib import Path


def test_pid_reduces_error():
    pid = PID(kp=2.0, ki=1.0, kd=0.1, dt=0.01)
    y = 0.0
    for _ in range(500):
        u = pid.step(1.0, y)
        y += 0.01 * (-y + u)
    assert abs(1.0 - y) < 0.05


def test_anti_windup_limits_integral():
    pid = PID(kp=1.0, ki=10.0, kd=0.0, dt=0.1, output_min=-1.0, output_max=1.0)
    for _ in range(100):
        pid.step(10.0, 0.0)
    assert pid.integral < 5.0


def test_adc_and_encoder():
    assert math.isclose(adc_to_voltage(4095), 3.3)
    assert math.isclose(encoder_angle_deg(1024), 90.0)
    assert math.isclose(encoder_rpm(4096, 1.0), 60.0)


def test_filters():
    assert moving_average([1.0, 3.0], 2) == [1.0, 2.0]
    assert ema([0.0, 10.0], 0.5) == [0.0, 5.0]


def test_fallback_csv():
    path = Path(__file__).resolve().parents[1] / "data" / "fallback_sensor.csv"
    result = analyze_sensor_csv(path)
    assert result["rows"] > 0
    assert result["max_angle_deg"] > 0
