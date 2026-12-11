# 1. 공통 환경·클론·빌드 가이드 (Ch09 R11 소스 / R12 문서)
처음 터미널을 사용한다면 [초심자 터미널 보조 가이드](BEGINNER_TERMINAL_KO.md)를 먼저 확인한다. 각 명령 성공 후 다음 단계로 이동하고, 이미 수행한 클론/추출은 반복하지 않는다.
Ubuntu 24.04 WSL2 + ROS 2 Jazzy + Gazebo Harmonic + TurtleBot3 Waffle Pi. GPU 서버(d3d12/NVIDIA), software GUI 기준. 실물 로봇 사용 금지. 동일 PC에서 한 번에 한 실험만 실행한다. **새 학생 PC에서 처음 설치하는 전 과정은 미검수**이며 기존 환경은 삭제하거나 변경하지 않는다.

## 1-1. 수업 전 Windows/Ubuntu 준비
Windows PowerShell에서 확인한다.
```powershell
wsl --status
wsl --list --verbose
```
Ubuntu-24.04가 없다면 Windows의 WSL 설치 지침(https://learn.microsoft.com/windows/wsl/install)에 따라 설치한다. 예: `wsl --install -d Ubuntu-24.04` (관리자 권한/재부팅이 필요할 수 있음). 기존 배포판이 있으면 재설치하지 않는다. WSL2 및 WSLg를 지원하는 Windows/GPU 드라이버를 준비한다. Ubuntu 터미널에서:
```bash
cat /etc/os-release
echo "$DISPLAY"
command -v git
command -v python3
```
OS가 Ubuntu 24.04이고 DISPLAY가 비어 있지 않아야 한다. ROS 미설치 시 공식 Jazzy Ubuntu deb 설치 절차 https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html 에서 apt 저장소 설정 및 desktop 설치를 먼저 완료한다. Harmonic은 Jazzy와 맞는 공식 ROS Gazebo 패키지를 사용한다(https://gazebosim.org/docs/harmonic/ros_installation/). Classic/Humble 패키지를 섞지 않는다. 이미 설치되어 있으면 다음 후보 의존성 중 누락된 것만 설치한다. 설치 후보 목록은 preflight 계약에 기반하며 깨끗한 PC 설치 실증은 별도이다.
```bash
sudo apt update
sudo apt install git unzip build-essential pkg-config python3-tk x11-utils x11-apps file \
  ros-jazzy-demo-nodes-cpp ros-jazzy-demo-nodes-py ros-jazzy-rqt-graph \
  ros-jazzy-ros-gz ros-jazzy-rmw-fastrtps-cpp \
  ros-jazzy-gz-transport-vendor ros-jazzy-gz-msgs-vendor
apt-cache policy ros-jazzy-turtlebot3-gazebo
```
apt 후보가 존재할 때 `sudo apt install ros-jazzy-turtlebot3-gazebo`. 후보가 없거나 모델 경로가 다르면 강사와 함께 Jazzy용 공식 TurtleBot3 설치 문서(https://emanual.robotis.com/docs/en/platform/turtlebot3/simulation/)를 확인한다. 원본 실행기는 /opt/ros/jazzy/share/turtlebot3_gazebo/models 경로를 요구한다. overlay만 설치했다고 같은 조건이라 판단하지 않는다. 임의 심볼릭 링크/전역 GPU 설정 변경으로 우회하지 않는다.

## 1-2. 공개 저장소 클론, 패키지 검증, 추출
Ubuntu 터미널에서 아래를 순서대로 실행한다. 기존 디렉터리가 있으면 새 이름을 선택한다. 수업 중 새 terminal을 열면 ROS 환경 및 CH09/RUNROOT를 다시 설정한다.
```bash
cd "$HOME"
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git ch09-executor-lab
cd ch09-executor-lab
git switch main
git rev-parse HEAD
export REPO="$PWD"
cd "$REPO/student/ch09"
sha256sum -c SHA256SUMS
export CH09="$(mktemp -d "$HOME/ch09-student-r11-XXXXXX")"
export RUNROOT="$(mktemp -d "$HOME/ch09-results-XXXXXX")"
unzip Ch09_Executor_Student_V2_R11.zip -d "$CH09"
cd "$CH09"
printf 'CH09=%s\nRUNROOT=%s\n' "$CH09" "$RUNROOT"
```
ZIP SHA256은 `218166c39eea790d70f0b7a674ff7fa2ae859b19cc3587d50c4f6981b5d620d0`. OK가 아니면 중단한다. ZIP을 저장소 안에 풀지 않는다. 각 스냅샷의 upstream SHA는 SOURCE_MANIFEST.json에서 확인한다. 로컬 초기 commit과는 다르다.

## 1-3. 환경, 테스트, 실제 빌드
```bash
set +u
source /opt/ros/jazzy/setup.bash
set -o pipefail
cd "$CH09"
bash preflight.sh 2>&1 | tee "$RUNROOT/preflight.log"
bash offline_qa.sh 2>&1 | tee "$RUNROOT/offline.log"
cd "$CH09/sources/p08"
mkdir -p "$RUNROOT/build"
pkg-config --exists gz-transport13 gz-msgs10
g++ -O2 gazebo_demo/p08/native_probe.cc \
  -o "$RUNROOT/build/native_probe" \
  $(pkg-config --cflags --libs gz-transport13 gz-msgs10)
test -x "$RUNROOT/build/native_probe"
file "$RUNROOT/build/native_probe" | tee "$RUNROOT/build/file.log"
```
각 명령의 종료코드 0 확인 후 다음 명령으로 이동한다. 기대: PREFLIGHT_PASS, PACKAGE_SHA256_PASS, local Git 3개, 26개 unittest, OFFLINE_CONTRACT_PASS, ELF 실행 파일. compileall은 Python 구문검사이고 g++가 실제 C++ 빌드이다. 이 데모는 ament/colcon 패키지가 아니므로 colcon build를 요구하지 않는다. P08 --diagnostic은 실행 결과 폴더에 별도의 native probe를 빌드한다. `AMENT_TRACE_SETUP_FILES: unbound variable`가 발생하면 set +u 후 ROS setup을 불러온다. pkg-config 실패는 vendor 라이브러리/ROS 환경을 점검한다.

## 1-4. 실행과 종료
실험 시작 전 `ps -eo pid,comm,args`로 기존 gz sim/ros2 launch가 없는지 확인한다. 실물 네트워크 연결 금지, 실행기 내부의 LOCALHOST/Domain/partition 유지. 원본 guard/TTL/속도/timeout 변경 금지. runner의 첫 인자는 새 결과 디렉터리(존재하지 않아야 함). 종료코드와 receipt.json 확인, 실패 로그 보존. 기존 종료 -11은 진단 이력이나 실행 중 crash/잔류는 실패이다. 다른 프로세스를 일괄 강제 종료하지 않는다. 종료 후 같은 프로세스 목록에서 자신이 실행한 실험의 잔류 여부 확인. 실패 시 다음 실험을 무조건 시작하지 않는다.

다음: [학생 데모 가이드](STUDENT_DEMO_GUIDE_KO.md), [180분 학생 실습 가이드](STUDENT_LAB_GUIDE_KO.md). ZIP 내부 워크북은 원본 명령 참고용이며, 저장소 clone 방식은 본 가이드를 우선한다.
