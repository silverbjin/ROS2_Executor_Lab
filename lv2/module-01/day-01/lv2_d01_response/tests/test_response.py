import numpy as np
import pytest

from core.analysis import analyze_log_csv
from core.response import first_order_step, response_metrics, second_order_step


def test_first_order_shape_and_start():
    time = np.linspace(0.0, 4.0, 401)
    response = first_order_step(time, gain=1.4, tau=0.8)
    assert response.shape == time.shape
    assert response[0] == pytest.approx(0.0)
    assert response[-1] > response[len(response) // 2]


def test_second_order_reaches_reference_region():
    time = np.linspace(0.0, 8.0, 1601)
    response = second_order_step(time, omega_n=1.8, zeta=0.55)
    assert response[0] == pytest.approx(0.0)
    assert abs(response[-1] - 1.0) < 0.01


def test_response_metrics_keys():
    time = np.linspace(0.0, 8.0, 1601)
    response = second_order_step(time, omega_n=1.8, zeta=0.55)
    metrics = response_metrics(time, response)
    assert set(metrics) == {
        "rise_time", "overshoot_percent", "peak_time",
        "settling_time", "steady_state_error",
    }


def test_fallback_csv_analysis():
    result = analyze_log_csv("data/fallback_response.csv")
    assert result["samples"] > 100
    assert result["trend"] in {"settled", "oscillating_or_unsettled", "diverging"}


def test_invalid_time_is_rejected():
    with pytest.raises(ValueError):
        first_order_step(np.array([0.0, 0.0]), gain=1.4, tau=0.8)
