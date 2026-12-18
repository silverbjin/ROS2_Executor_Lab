# CH15 환경 준비 (학생·강사 공용)

- 기준: Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12 + C++17, Bash.
  합성 데이터만 사용하며 실제 로봇·센서·Gazebo는 쓰지 않는다.
- 필요한 패키지: colcon, ros-jazzy-rclpy, ros-jazzy-rclcpp,
  ros-jazzy-rclcpp-components, ros-jazzy-launch-ros, ros-jazzy-std-msgs,
  ros-jazzy-rosidl-default-generators. Jazzy 데스크톱 설치에는 대부분
  포함돼 있다. 설치 명령은 STUDENT_LAB_GUIDE_KO.md 1절을 따른다.
- 취득 파일: `CH15_Jazzy_Lab_WS.zip`(ch15_ws Starter만 포함).
  압축을 풀면 `~/ch15_ws`가 된다.
- 터미널마다 `cd ~/ch15_ws && source tools/env.sh`를 실행하고
  `export ROS_DOMAIN_ID=15`를 설정한다. env.sh는 Jazzy와 설치 경로를
  불러온다. 같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해 모든
  터미널에 동일하게 설정한다.
- 빌드: `bash tools/check.sh`(ROS 없이 단위 테스트 6개),
  `bash tools/build.sh`(colcon build --symlink-install, 패키지 3개).
- 종료: 각 노드와 launch는 Ctrl+C(SIGINT)로 끈다. 잔류 프로세스를
  남기지 않는다.
- 검증 범위: 위 절차는 ROS 2 Jazzy 컨테이너 CI에서 빌드·실행이
  확인됐다. 실제 학생 PC 재현은 NOT_RUN이다.
