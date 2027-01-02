# LV2-D03 PID와 센서 측정 실습

모듈 ① D03(3강+6강), 55장·480분, 성취도 4·5·9이다.

## 순서

1. `core/pid.py` — 이산화 PID와 anti-windup (TODO 1~2)
2. `core/sensor.py` — ADC 환산, 엔코더 환산, 필터 (TODO 3~5)
3. `core/analysis.py` — 로그 지표 (TODO 6)
4. ROS 2 패키지 `ros2_ws/src/lv2_d03_pid_ros` — PID 노드와 플랜트 노드

PID는 시뮬레이션·ROS 2 노드로 검증한다. 실제 Dynamixel 폐루프는 D04에서 수행한다.
ROS 실행이 막히면 `data/fallback_sensor.csv`로 분석 게이트를 수행한다.
