# CH14 TF2 좌표 변환 실습 워크스페이스

ROS 2 Jazzy / Ubuntu 24.04 기준, 합성 데이터만 사용한다.
TF 트리(map -> odom -> base_link -> lidar/camera)를 방송하고,
lookup으로 센서 기준 점을 지도 기준으로 옮기며,
측정 시점과 현재 시점 변환의 차이를 잰다.

## 빠른 시작

```bash
bash tools/check.sh        # ROS 없이 규칙 테스트
bash tools/build.sh        # colcon 빌드
source tools/env.sh
ros2 run ch14_basic tree_broadcaster --mode fixed --x 1 --y 2 --yaw-deg 90
# 다른 터미널에서
source tools/env.sh
ros2 run ch14_basic point_lookup --target map --source lidar_link --px 2.3 --py 0
ros2 run tf2_ros tf2_echo map lidar_link
```

자세한 절차와 판정 기준은 실습 가이드(P09에서 제작)를 따른다.

## TODO 힌트와 AI튜터

학생 과제 TODO-1~3은 `src/ch14_basic/ch14_basic/student_exercise.py`에 있다. 각 TODO 옆 주석에 기본 힌트(방향만)와 관련 슬라이드 위치를 적어 두었다. 막히면 워크스페이스 루트의 `AI튜터_활용안내.md`를 AI 챗봇에 붙여넣고 힌트 2회를 거쳐 학습하라.
