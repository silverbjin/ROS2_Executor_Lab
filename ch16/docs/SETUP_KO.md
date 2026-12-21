# CH16 환경 준비 (학생·강사 공용)

- 기준: Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12 + C++17,
  Bash. 합성 데이터만 사용하며 실제 로봇·센서는 쓰지 않는다.
  `cmd_synth`를 실장비에 연결하지 않는다.
- 필요한 패키지: colcon, ros-jazzy-rclpy, ros-jazzy-std-msgs,
  ros-jazzy-geometry-msgs, ros-jazzy-visualization-msgs,
  ros-jazzy-launch-ros, ros-jazzy-tf2-ros, ros-jazzy-rosbag2,
  ros-jazzy-ament-cmake-gtest. Jazzy 데스크톱 설치에는 대부분
  포함돼 있다. RViz2·rqt는 현장 검증용이다.
- 취득 파일: `CH16_Jazzy_Lab_WS.zip`(ch16_ws Starter만 포함).
  압축을 풀면 `~/ch16_ws`가 된다.
- 터미널마다 `cd ~/ch16_ws && source tools/env.sh`를 실행한다.
  env.sh는 Jazzy와 설치 경로를 불러오고 ROS_DOMAIN_ID 기본값을
  정한다. 같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해
  source 전에 export하고 모든 터미널에 동일하게 설정한다.
- 빌드: `bash tools/check.sh`(ROS 없이 단위 테스트),
  `bash tools/build.sh`(colcon build --symlink-install, 패키지 2개).
- 종료: 각 노드와 launch는 Ctrl+C(SIGINT)로 끈다. 잔류
  프로세스를 남기지 않는다.
- 검증 범위: 위 절차는 ROS 2 Jazzy 컨테이너 CI에서 빌드·실행이
  확인됐다. 실제 학생 PC 재현과 GUI 화면 표시는 현장에서
  확인한다.
