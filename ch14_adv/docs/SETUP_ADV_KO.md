# CH14 선택 심화 환경 준비 (학생·강사 공용)

- 기준: Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12, Bash.
  합성 데이터만 사용하며 실제 로봇·센서·Gazebo는 쓰지 않는다.
  본편 CH14 실습 환경을 마친 학생을 전제로 한다.
- 필요한 패키지: colcon, ros-jazzy-ros-base, ros-jazzy-rclpy,
  ros-jazzy-geometry-msgs, ros-jazzy-sensor-msgs, ros-jazzy-tf2-ros,
  ros-jazzy-tf2-tools, ros-jazzy-robot-state-publisher,
  ros-jazzy-launch-ros, ros-jazzy-rosbag2, ros-jazzy-ros2bag,
  ros-jazzy-rosbag2-storage-default-plugins.
  설치 명령은 STUDENT_ADV_LAB_GUIDE_KO.md 1절 블록에 들어 있다.
  위 패키지 목록은 Lab CI 컨테이너에서 apt 설치·실행이 확인된
  조합이다.
- 취득 파일: `CH14_Jazzy_Adv_Lab_WS.zip`(ch14_adv_ws Starter만
  포함, Solution 제외). 압축을 풀면 `~/ch14_adv_ws`가 된다.
- 터미널마다 `cd ~/ch14_adv_ws && source tools/env.sh`를 실행한다.
  env.sh는 Jazzy와 설치 경로를 불러오고 `ROS_DOMAIN_ID` 기본값
  24와 `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`를 설정한다.
  본편 실습(도메인 14)과 발견이 섞이지 않게 분리한 값이다.
  같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해 양쪽
  터미널에 동일하게 설정한 뒤 env.sh를 다시 불러온다.
- 빌드: `bash tools/check.sh`(ROS 없이 단위 테스트 15개),
  `bash tools/build.sh`(colcon build --symlink-install, 4패키지).
- bag 기록: `bash tools/record_bag.sh adv_bag`은 Ctrl+C로 종료해야
  metadata.yaml이 확정된다. 재생은 `bash tools/play_bag.sh adv_bag`
  (--clock 포함)이며, 조회 노드는 use_sim_time을 맞춰야 한다.
- 종료: 각 노드는 Ctrl+C(SIGINT)로 끈다. 방송 노드는
  `DONE ...` 출력을 남긴다. 잔류 프로세스를 남기지 않는다.
- 검증 범위: 위 절차는 ROS 2 Jazzy 컨테이너 CI에서 빌드·실행이
  확인됐다. 실제 학생 PC 재현과 GUI(RViz2) 표시는 NOT_RUN이다.
