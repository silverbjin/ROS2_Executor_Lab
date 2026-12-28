# CH14 TF2 좌표 변환 실습 워크스페이스 (C++판)

ROS 2 Jazzy / Ubuntu 24.04, C++17 / rclcpp. Python판 `ch14_ws`와
노드·토픽·출력 계약이 동일하며, Python 코드와 비교하며 C++ 문법을
학습하도록 주석을 달았다. 각 파일 상단에 Python 원본 경로가 있다.

## 빠른 시작

```bash
bash tools/check.sh        # colcon 빌드 + gtest
bash tools/build.sh
source tools/env.sh
ros2 run ch14_basic tree_broadcaster --mode fixed --x 1 --y 2 --yaw-deg 90
# 다른 터미널에서
source tools/env.sh
ros2 run ch14_basic point_lookup --target map --source lidar_link --px 2.3 --py 0
ros2 run tf2_ros tf2_echo map lidar_link
```

기대 결과는 Python판과 같다: `RESULT target=map source=lidar_link x=1.00 y=4.60`.

## TODO 힌트와 AI튜터

학생 과제 TODO-1~3은 `src/ch14_basic/src/student_exercise.cpp`에 있다. 각 TODO 옆 주석에 기본 힌트(방향만)와 관련 슬라이드 위치를 적어 두었다. 막히면 워크스페이스 루트의 `AI튜터_활용안내.md`를 AI 챗봇에 붙여넣고 힌트 2회를 거쳐 학습하라.
