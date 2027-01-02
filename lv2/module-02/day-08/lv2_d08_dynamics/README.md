# LV2-D08 동역학·Quintic 궤적·PID 추종 실습

모듈 ② D08(12강+15강), 55장·480분, 성취도 15·16·19·20.
판정 모델은 L1=0.30m·L2=0.25m 평면 2링크 팔과 단진자 시뮬레이터다.

## 순서

1. `core/quintic.py` — Quintic 궤적 (TODO 1~2)
2. `core/dynamics.py` — 중력 토크·PID+중력 보상·추종 시뮬레이션 (TODO 3~5)
3. ROS 2 추종 노드 골격, 제공 CSV 분석 (TODO 6)

실제 관절 명령은 하지 않는다. ROS 실행이 막히면 제공 CSV로 분석한다.
