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
