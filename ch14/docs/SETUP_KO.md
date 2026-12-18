# CH14 환경 준비 (학생·강사 공용)

- 기준: Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12, Bash.
  합성 데이터만 사용하며 실제 로봇·센서·Gazebo는 쓰지 않는다.
- 필요한 패키지: colcon, ros-jazzy-ros-base, ros-jazzy-rclpy,
  ros-jazzy-geometry-msgs, ros-jazzy-tf2-ros, ros-jazzy-tf2-tools.
  설치 명령은 STUDENT_LAB_GUIDE_KO.md 1절 블록에 들어 있다.
- 취득 파일: `CH14_Jazzy_Lab_WS.zip`(ch14_ws Starter만 포함).
  압축을 풀면 `~/ch14_ws`가 된다.
- 터미널마다 `cd ~/ch14_ws && source tools/env.sh`를 실행한다.
  env.sh는 Jazzy와 설치 경로를 불러오고 `ROS_DOMAIN_ID` 기본값
  14와 `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`를 설정한다.
  같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해 양쪽
  터미널에 동일하게 설정한 뒤 env.sh를 다시 불러온다.
- 빌드: `bash tools/check.sh`(ROS 없이 단위 테스트 8개),
  `bash tools/build.sh`(colcon build --symlink-install).
- 종료: 각 노드는 Ctrl+C(SIGINT)로 끈다. broadcaster는
  `DONE tree_broadcaster`를 출력한다. 잔류 프로세스를 남기지
  않는다.
- 검증 범위: 위 절차는 ROS 2 Jazzy 컨테이너 CI에서 빌드·실행이
  확인됐다. 실제 학생 PC 재현과 GUI 데모는 NOT_RUN이다.
