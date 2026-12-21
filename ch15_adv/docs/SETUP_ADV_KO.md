# CH15 선택 심화 환경 준비 (학생·강사 공용)

- 기준: Native Ubuntu 24.04, ROS 2 Jazzy, Python 3.12 + C++17, Bash.
  합성 데이터만 사용하며 실제 로봇·센서·Nav2 본체는 쓰지 않는다
  (lifecycle 매니저 패턴만 모사). 본편 CH15 실습 Standard 이상을
  마친 학생을 전제로 한다.
- 필요한 패키지: colcon, ros-jazzy-ros-base, ros-jazzy-rclpy,
  ros-jazzy-rclcpp, ros-jazzy-rclcpp-components,
  ros-jazzy-composition, ros-jazzy-lifecycle-msgs,
  ros-jazzy-launch-ros. 설치 명령은
  STUDENT_ADV_LAB_GUIDE_KO.md 1절 블록에 들어 있다. 위 조합은
  Lab CI 컨테이너에서 apt 설치·실행이 확인됐다.
- 취득 파일: `CH15_Jazzy_Adv_Lab_WS.zip`(ch15_adv_ws Starter만
  포함, Solution 제외). 압축을 풀면 `~/ch15_adv_ws`가 된다.
- 터미널마다 `cd ~/ch15_adv_ws && source tools/env.sh`를 실행한다.
  env.sh는 Jazzy와 설치 경로를 불러오고 `ROS_DOMAIN_ID` 기본값
  55와 `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`를 설정한다.
  본편 실습과 발견이 섞이지 않게 분리한 값이다. 같은 PC에 여러
  조가 있으면 조별로 도메인 ID를 정해 양쪽 터미널에 동일하게
  설정한 뒤 env.sh를 다시 불러온다.
- 빌드: `bash tools/check.sh`(ROS 없이 단위 테스트 13개),
  `bash tools/build.sh`(colcon build --symlink-install, 4패키지).
- 파라미터 YAML은 `src/ch15_adv_launch/config/`에 있다. params-file을
  여러 개 주면 뒤 파일이 이기며, rclpy에서는 CLI `-p`보다
  params-file이 우선 적용됨을 CI 실측으로 확인했다.
- 종료: 각 노드는 Ctrl+C(SIGINT)로 끈다. 매니저·검사기는
  `RESULT`/`SMOKE`/`PERF` 줄을 남긴다. 잔류 프로세스를 남기지 않는다.
- 검증 범위: 위 절차는 ROS 2 Jazzy 컨테이너 CI에서 빌드·실행이
  확인됐다(실행 #36: 전 항목 PASS, Docker/deb 생성 HOLD). 실제 학생 PC 재현과
  실물 로봇 부팅·현장 배포는 NOT_RUN이다.

## 후속 갱신 (2026-12-21, HOLD 축소)

- deb 생성·설치·실행은 Lab CI 실행 #56
  (https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50778263917,
  전 LAB 항목 PASS + deb PASS)에서 검증돼 HOLD가 해소됐다.
- 남은 HOLD는 Docker 이미지 빌드·실행뿐이다. CI 컨테이너에
  Docker 데몬과 네임스페이스 권한이 없어 호스트(학생 PC·현장
  장비) 검증이 필요하다. Dockerfile 구성요소(베이스 이미지
  `ros:jazzy-ros-base`, deb 설치 경로)는 검증된 상태다.
- 위 본문의 "Docker/deb HOLD" 서술은 이 갱신으로 대체된다.
  과거 실행 기록은 이력으로 보존한다.
