"""LAB 01 기본 3개 + LAB 02 확장 13개. ROS 2 없이 실행."""
import pytest
from robot_utils.safety import compute_stop_distance


def test_stop_distance_zero_speed():
    assert compute_stop_distance(0.0) == 0.0


def test_stop_distance_increases_with_speed():
    assert compute_stop_distance(2.0) > compute_stop_distance(1.0)


def test_stop_distance_formula():
    assert compute_stop_distance(1.0) == pytest.approx(1.0 / 3.0, abs=1e-6)


@pytest.mark.parametrize("v,decel,expected", [
    (0.0, 1.5, 0.0), (1.0, 1.5, 1.0 / 3.0),
    (2.0, 2.0, 1.0), (4.0, 2.0, 4.0),
])
def test_formula_cases(v, decel, expected):
    assert compute_stop_distance(v, decel) == pytest.approx(expected)


@pytest.mark.parametrize("v,decel", [
    (-1.0, 1.5), (1.0, 0.0), (1.0, -1.0),
    (float("nan"), 1.5), (float("inf"), 1.5),
    (1.0, float("nan")), (1.0, float("inf")),
])
def test_invalid_input(v, decel):
    with pytest.raises(ValueError):
        compute_stop_distance(v, decel)


def test_speed_doubled():
    assert compute_stop_distance(2.0) == pytest.approx(
        4.0 * compute_stop_distance(1.0))


def test_deceleration_doubled():
    assert compute_stop_distance(2.0, 2.0) == pytest.approx(
        compute_stop_distance(2.0, 1.0) / 2.0)
