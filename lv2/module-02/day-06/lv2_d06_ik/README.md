# LV2-D06 역기구학 IK 실습

모듈 ② D06(10강+14강 앞부분), 55장·480분, 성취도 13과 18 일부.
판정 모델은 L1=0.30m·L2=0.25m 평면 2링크 팔이다.

## 순서

1. `core/ik.py` — 해석적 IK와 도달 판정 (TODO 1~2), NR 반복 (TODO 5)
2. `core/jacobian.py` — 해석적·수치 Jacobian (TODO 3~4)
3. ROS 2 IK 노드 골격, 제공 CSV 왕복 검증 (TODO 6)

실제 관절 명령은 하지 않는다. ROS 실행이 막히면 제공 CSV로 분석한다.
