# Ch10 환경·클론·빌드 가이드 R02 (초심자 상세판)
P08-R02 S17~S19 / B00. Ubuntu 24.04 WSL2, ROS 2 Jazzy. 이번 장은 시뮬레이터 없는 독립 Topic 통신이며 GPU/GUI/Gazebo 설치는 필수 아님. 최초 OS/ROS 설치와 휴식은 180분 외 사전 준비. 신규 PC 초기 설치는 NOT_RUN.

## 0. Windows와 Ubuntu 구별
Windows PowerShell은 WSL 배포판 상태 확인용입니다. 아래 Linux 명령은 Ubuntu Bash에서 실행합니다. ROS 프로그램은 Ubuntu 쪽에서 실행하며 이번 실습은 Gazebo/GPU가 필요하지 않습니다. 신규 설치는 수업 전 준비입니다.

## 1. 사전 환경
Windows PowerShell에서 wsl --status 및 wsl --list --verbose로 Ubuntu-24.04와 VERSION 2 확인. 미설치 시 https://learn.microsoft.com/windows/wsl/install 참고. 기존 배포판 삭제 금지. Ubuntu Bash에서:
~~~bash
cat /etc/os-release
command -v git
command -v python3
test -f /opt/ros/jazzy/setup.bash
echo $?
~~~
24.04와 마지막 rc0 확인. ROS 미설치 시 https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html 공식 설치 절차를 수업 전에 수행. Git, colcon, C++ compiler, rclpy/rclcpp, geometry_msgs/std_msgs 및 ros2 CLI 필요. 누락 시 강사에게 apt 오류와 버전 전달; Humble/Jazzy 혼용 금지.

## 2. 클론 및 사본
Bash에서 명령을 한 줄씩 실행한다. 이미 같은 폴더가 있으면 새 이름을 선택. 에러 시 다음 단계 중단.
~~~bash
cd "$HOME"
git clone --branch main https://github.com/silverbjin/ROS2_Executor_Lab.git ch10-executor-lab
cd ch10-executor-lab
git status --short
export REPO="$PWD"
export REPO_SHA="$(git rev-parse HEAD)"
git rev-parse HEAD
ls "$REPO/student/ch10"
export CH10="$(mktemp -d "$HOME/ch10-work-r01-XXXXXX")"
export RUNROOT="$(mktemp -d "$HOME/ch10-results-r01-XXXXXX")"
cp -a "$REPO/student/ch10/ws" "$REPO/student/ch10/tools" "$CH10/"
printf '%s\n' "$REPO_SHA" > "$RUNROOT/source_commit.txt"
printf 'CH10=%s\nRUNROOT=%s\n' "$CH10" "$RUNROOT"
~~~
강사가 고정 SHA를 제공하면 복사 전에 그 SHA로 checkout하고 REPO_SHA를 기록한다. 원본 clone은 보존. mktemp는 매번 다른 폴더를 만든다. 새 터미널마다 다시 실행하지 않는다. 실제 CH10/RUNROOT/REPO/REPO_SHA를 메모한다.

### 경로가 네 종류인 이유
| 변수 | 역할 |
|---|---|
| REPO | 원본 복제본(수정 금지) |
| REPO_SHA | 소스 버전 |
| CH10 | 편집·빌드하는 작업 사본 |
| RUNROOT | 실행 결과 및 제출 |
export는 현재 Bash와 자식 프로세스에 값을 전달합니다. 새 탭이 기존 export를 공유한다고 가정하지 않습니다. 새 창에서 mktemp를 다시 실행하면 다른 폴더를 보게 됩니다. D에서 아래 값을 확인해 모든 창에 동일하게 설정합니다.

~~~bash
printf 'REPO=%s\nREPO_SHA=%s\nCH10=%s\nRUNROOT=%s\n' "$REPO" "$REPO_SHA" "$CH10" "$RUNROOT"
ls "$CH10/ws/src"
cat "$RUNROOT/source_commit.txt"
~~~


## 3. 터미널 환경
A=발행자, B=구독자, C=두 번째 구독자, D=관찰·편집. 새 터미널마다 아래 네 export의 예시 경로를 2절에서 얻은 자신의 실제 값으로 바꾼 뒤 실행한다.
~~~bash
export REPO="$HOME/ch10-executor-lab"
export REPO_SHA="$(git -C "$REPO" rev-parse HEAD)"
# 아래 두 값은 실제 출력으로 바꾼다
export CH10="/home/사용자/ch10-work-r01-실제문자"
export RUNROOT="/home/사용자/ch10-results-r01-실제문자"
set +u
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=94 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY ROS_STATIC_PEERS CH10_TRACE CH10_QUIET CH10_RUN_ID
set -o pipefail
test -d "$CH10/ws/src" && test -d "$RUNROOT"
echo $?
~~~
예시의 한글 사용자/실제문자를 그대로 복사하지 말고 자신의 경로로 바꿉니다. 각 창에서 아래 값을 확인합니다.

~~~bash
printf '%s\n' "$REPO" "$REPO_SHA" "$CH10" "$RUNROOT"
echo "$ROS_DISTRO $ROS_DOMAIN_ID $ROS_AUTOMATIC_DISCOVERY_RANGE"
command -v ros2
~~~

jazzy 94 LOCALHOST 및 실제 ROS 경로를 확인합니다. 잘못된 값으로 실행하지 않습니다. domain은 발견/통신 그룹 구분이며 LOCALHOST는 보안 경계가 아닙니다.

경로 test가 0인지 확인. 빌드 후 각 터미널에서 source "$CH10/ws/install/setup.bash" 실행. ROS 기본 환경은 underlay, 설치된 실습 패키지는 overlay. 새 터미널에서는 둘 다 필요.
실물 로봇/외부 제어망 연결 금지. 다른 Ch09/로봇/시뮬레이터 작업이 없는 전용 환경에서 domain94 사용. LOCALHOST는 보안 경계가 아니다. 다른 작업과 충돌하면 중단하고 강사 보고. 실제 /cmd_vel로 remap 금지.
~~~bash
bash "$CH10/tools/preflight.sh" 2>&1 | tee "$RUNROOT/preflight.log"
echo $?
python3 "$CH10/tools/admit.py" 2>&1 | tee "$RUNROOT/admission.log"
echo $?
~~~
preflight는 설치 및 시뮬레이터 프로세스 점검, admit는 빈 graph 및 /cmd_vel endpoint의 제한된 관찰. rc0과 ADMITTED 확인. 실행 중인 본인 노드가 있어도 admit를 호출하지 않는다.

## 4. 실제 빌드
~~~bash
cd "$CH10/ws"
ls src
find src -maxdepth 3 -type f | sort
colcon build --event-handlers console_direct+ 2>&1 | tee "$RUNROOT/b00-build.log"
echo $?
source install/setup.bash
ros2 pkg executables ch10_topic_py | tee "$RUNROOT/b00-python-executables.txt"
ros2 pkg executables ch10_topic_cpp | tee "$RUNROOT/b00-cpp-executables.txt"
~~~
rc0 및 두 패키지, Python 4개(velocity_publisher, velocity_subscriber, sequence_publisher, sequence_subscriber), C++ 1개(velocity_publisher_cpp) 확인. 빌드 실패 시 source/run 중단. C++는 제공된 읽기용 코드의 빌드이며 학생이 C++를 작성할 의무는 없다.
| 파일 | 역할 |
|---|---|
| package.xml | 패키지와 의존성 |
| setup.py/setup.cfg/resource | Python entry point, install 경로, 패키지 검색 |
| ch10_topic_py/*.py | 학생 작성 노드 및 제공 계측 |
| CMakeLists.txt/src/*.cpp | C++ 비교 |
| build/install/log | colcon 결과 |
| tools | 격리 점검·runner·독립 검수·발행율 계산 |
빌드 성공과 TODO 완성은 다르다. B01/B02 최초 run의 NOT_READY는 의도된 상태다.

## 5. 초심자 터미널 및 복구
pwd는 현재 위치, ls는 목록, cd는 폴더 이동, cat은 내용 출력, nano는 편집(Ctrl+O→Enter 저장, Ctrl+X 종료). Ctrl+C는 해당 터미널 전경 프로그램 종료. 실행 중 프롬프트가 안 돌아오는 것은 정상. tee는 화면 및 파일에 출력하며 pipefail로 앞 명령의 실패를 전달. echo $?는 직전 종료 코드. 명령 앞 프롬프트는 입력하지 않는다.
| 오류 | 확인/조치 |
|---|---|
| ros2 없음 | 새 Bash에서 ROS setup source; 미설치면 공식 설치 |
| package/executable not found | 빌드 rc, install/source, pkg executables |
| NOT_READY | 학생 TODO 완성 후 rebuild/source |
| SyntaxError | 오류 행, 들여쓰기, py_compile |
| DENIED/unsafe | domain/range/충돌 확인, guard 제거 금지 |
| FileExistsError | 새 결과·trace 경로 사용 |
| 수신 없음 | node list→topic list -t→info -v→bounded echo/hz |
| 종료 잔류 | 본인 Ctrl+C, 잔류 시 강사 보고; 전역 kill 금지 |
### 오류가 발생했을 때
1. 어느 창의 어느 명령인지, 실제 오류를 기록합니다.
2. pwd, 네 변수, ROS 배포판과 domain/range를 확인합니다.
3. 빌드 오류는 마지막 Summary뿐 아니라 처음 오류 행을 확인합니다.
4. 노드가 없으면 빌드/overlay, 노드가 있으면 이름/타입/QoS/발견/콜백을 순서대로 확인합니다.
5. 기존 결과를 보존하고 새 경로에 재시도합니다. 위험 조건은 중단하고 강사에게 보고합니다.

실패/미실행은 FAIL/NOT_RUN으로 기록. 기존 참조 수치를 자신의 결과로 제출하지 않는다.

다음 단계: [학생 데모](STUDENT_DEMO_GUIDE_KO.md) 및 [실습 B00~B06](STUDENT_LAB_GUIDE_KO.md).
