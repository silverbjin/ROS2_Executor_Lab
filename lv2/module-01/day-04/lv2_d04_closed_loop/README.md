# LV2-D04 외부 PID 폐루프와 ROS 2 연동 실습

모듈 ① D04(7강+8강), 55장·480분, 성취도 10·11이다.

## 순서

1. `core/controller.py` — 속도 PID와 watchdog (TODO 1~2)
2. `core/analysis.py` — 계단 지표와 외란 복구 (TODO 3~4, 6)
3. `sketches/d04_external_pid` — OpenCR 외부 PID 펌웨어 골격
4. ROS 2 브리지 패키지 — 토픽 목표값 제한·전달 (TODO 5)

기본 경로는 Pi ROS 2 브리지다. micro-ROS는 스파이크 통과 시 선택 심화다.
통신 단절 watchdog과 토크 차단 안전 정지를 먼저 확인한다.
ROS 실행이 막히면 `data/fallback_closed_loop.csv`로 분석한다.
