# LV2-D07 Jacobian 속도와 특이점 실습

모듈 ② D07(11강+14강 뒷부분), 55장·480분, 성취도 14·18.
판정 모델은 L1=0.30m·L2=0.25m 평면 2링크 팔이다.

## 순서

1. `core/jacobian.py` — 속도 변환 두 방향 (TODO 1~2), DLS (TODO 5)
2. `core/singularity.py` — sigma_min·조작성·경보 (TODO 3~4)
3. ROS 2 경보 노드 골격, 제공 CSV 분석 (TODO 6)

실제 관절 명령은 하지 않는다. ROS 실행이 막히면 제공 CSV로 분석한다.
