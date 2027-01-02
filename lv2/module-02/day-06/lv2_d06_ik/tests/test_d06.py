import math
from pathlib import Path
from core.ik import analytic_ik, cosine_d, fk, newton_raphson_ik
from core.jacobian import analytic_jacobian, numeric_jacobian
from core.analysis import analyze_targets_csv


def test_analytic_ik_roundtrip():
    solutions = analytic_ik(0.35, 0.20)
    assert len(solutions) == 2
    for theta1, theta2 in solutions:
        x, y = fk(theta1, theta2)
        assert math.hypot(x - 0.35, y - 0.20) < 1e-9
    assert solutions[0][1] > 0 > solutions[1][1]


def test_unreachable():
    assert cosine_d(0.60, 0.0) > 1.0
    assert analytic_ik(0.60, 0.0) == []


def test_newton_raphson():
    theta1, theta2, error = newton_raphson_ik(0.35, 0.20, (0.2, 0.2))
    assert error < 1e-9


def test_jacobian_cross_check():
    analytic = analytic_jacobian(0.4, -0.7)
    numeric = numeric_jacobian(0.4, -0.7)
    for i in range(2):
        for j in range(2):
            assert abs(analytic[i][j] - numeric[i][j]) < 1e-6


def test_csv():
    path = Path(__file__).resolve().parents[1] / "data" / "fallback_targets.csv"
    result = analyze_targets_csv(path)
    assert result["rows"] > 0
    assert result["max_roundtrip_error"] < 1e-9
