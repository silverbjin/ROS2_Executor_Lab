import csv
from pathlib import Path

from analysis.analyze_log import analyze_log_csv


def write_log(tmp_path: Path) -> Path:
    path = tmp_path / "log.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["time_s", "event", "pwm_duty", "goal_deg", "present_deg"]
        )
        writer.writeheader()
        writer.writerow({"time_s": 0.0, "event": "button_event", "pwm_duty": "", "goal_deg": "", "present_deg": ""})
        writer.writerow({"time_s": 1.0, "event": "", "pwm_duty": 0.25, "goal_deg": 30.0, "present_deg": 28.0})
        writer.writerow({"time_s": 2.0, "event": "button_event", "pwm_duty": 0.75, "goal_deg": -30.0, "present_deg": -27.0})
    return path


def test_analyze_log_metrics(tmp_path):
    result = analyze_log_csv(write_log(tmp_path))
    assert result["button_events"] == 2
    assert result["mean_duty"] == 0.5
    assert result["max_position_error_deg"] == 3.0
    assert result["rows"] == 3


def test_fallback_log():
    path = Path(__file__).resolve().parents[1] / "analysis" / "fallback_log.csv"
    result = analyze_log_csv(path)
    assert result["rows"] > 0
    assert result["button_events"] >= 1
