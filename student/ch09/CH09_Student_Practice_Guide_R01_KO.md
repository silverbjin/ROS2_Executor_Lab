# CH09 훈련생용 실습 가이드
ROS 2 Executor & Spin | 운영 개정 R01 | 2026-12-14 | 학생용

**실습 180분** · ROS 2 Jazzy / Ubuntu 24.04 WSL2 / Gazebo Harmonic · R11 소스 / R12 기존 가이드 기반. 실제 로봇과 연결하지 않는 교육용 시뮬레이션입니다. 코드와 실행 결과를 바탕으로 현상의 원인을 설명하는 것이 목표입니다.

## 01. 오늘 해결할 문제

식당 서빙 로봇에서 센서 처리 때문에 제어 명령이 늦어지고, 동시 실행 때문에 공유 상태가 잘못 갱신되며, 주방 서비스 응답이 처리되지 않는 문제가 발생합니다. 통신부터 확인하고 Executor 실행 정책을 선택한 뒤 통합 운행을 검증합니다.

| 시간 | 과제 | 결과물 |
|---|---|---|
| 35분 | LAB00 환경·소스 검증 및 C++ 빌드 | 설치/테스트 로그, ELF |
| 25분 | LAB01 ROS Graph와 통신 | CLI/Graph 전후 비교 |
| 20분 | LAB02 센서 최신성과 Spin | callback count, Guard 로그 |
| 40분 | LAB03 Executor/Callback Group | 5조건 비교, TODO 2조건 수정 실행 |
| 25분 | LAB04 Race/Mutex/Future | 이벤트 순서, TODO 수정 실행 |
| 35분 | LAB05 서빙 로봇 통합 | 상태 머신, receipt, native.csv |

모든 실습에서 예측 → 실행 → 관찰 → 해석 → 제출 순서를 따릅니다. 필수부터 진행하고 심화는 시간이 남을 때 합니다. 각 실습 시간은 수업 계획이며 최초 환경 설치는 사전 준비 사항입니다.

### 반드시 기억할 용어

Node는 ROS 기능 단위, Topic은 이름 있는 데이터 통신 경로, Callback은 조건이 만족되었을 때 실행하도록 등록한 함수입니다. Executor는 실행 가능한 작업을 선택하고 실행합니다. Callback Group은 동시 실행 허용 여부를 관리하며 Thread와 일대일 대응하지 않습니다. 데이터의 도착과 callback의 실행, 0 속도 명령과 실제 로봇 정착은 서로 다릅니다.

## 02. 수업 전 환경 준비

Windows PowerShell에서 `wsl --list --verbose`로 Ubuntu 24.04와 WSL2 여부를 확인합니다. Ubuntu가 없다면 [공식 WSL 설치 안내](https://learn.microsoft.com/windows/wsl/install)를 따릅니다. 기존 Ubuntu를 삭제하거나 재설치하지 않습니다. 다음부터는 Ubuntu Bash에서 실행합니다. 프롬프트의 `$` 기호는 입력하지 않습니다.

```bash
cat /etc/os-release
printf 'DISPLAY=%s\n' "$DISPLAY"
command -v git
command -v python3
test -r /opt/ros/jazzy/setup.bash && echo 'ROS Jazzy setup exists'
```

Jazzy 미설치 시 [공식 Ubuntu deb 설치](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html), Harmonic은 [공식 ROS-Gazebo 설치](https://gazebosim.org/docs/harmonic/ros_installation/)를 따릅니다. 설치된 환경이면 반복 설치하지 않습니다. 기존 R12 `SETUP_KO.md`의 추가 패키지 후보는 아래와 같습니다. ROS apt 저장소가 이미 구성되어 있다는 전제이며 새 PC 전체 설치는 아직 검수되지 않았습니다.

```bash
sudo apt update && sudo apt install -y git unzip build-essential pkg-config \
  python3-tk x11-utils x11-apps file ros-jazzy-demo-nodes-cpp \
  ros-jazzy-demo-nodes-py ros-jazzy-rqt-graph ros-jazzy-ros-gz \
  ros-jazzy-rmw-fastrtps-cpp ros-jazzy-gz-transport-vendor \
  ros-jazzy-gz-msgs-vendor
apt-cache policy ros-jazzy-turtlebot3-gazebo
```

`ros-jazzy-turtlebot3-gazebo`에 설치 후보가 표시되면 `sudo apt install ros-jazzy-turtlebot3-gazebo`를 실행합니다. 후보 없음/모델 경로 오류 시 강사에게 알리고 [TurtleBot3 공식 시뮬레이션 문서](https://emanual.robotis.com/docs/en/platform/turtlebot3/simulation/)를 함께 확인합니다. 원본 실행기는 `/opt/ros/jazzy/share/turtlebot3_gazebo/models`를 요구합니다. Humble/Classic 패키지 혼용, 전역 GPU 설정 또는 임의 심볼릭 링크로 우회하지 않습니다.

## LAB00. 다운로드에서 실제 빌드까지 (35분)

목표: 공개 배포 코드를 정확히 취득하고 원본 파일, 실행 환경, Python 코드 계약, C++ 빌드를 확인합니다. 이전에 성공한 동일 준비는 중복하지 않습니다.

### 00-1. 소스 취득 및 검사 (10분)

공개 저장소의 확인된 배포 형상은 `ba1e3b890b626eec171d7533f0d7b23ecf31d7c8`입니다. 강사가 다른 승인 SHA를 공지하면 아래 고정값을 임의 추정하지 말고 강사의 해당 형상 및 체크섬 안내를 따릅니다. 신규 실행용 폴더는 `mktemp`로 생성합니다.

```bash
bash <<'BASH'
set -eo pipefail
REPO=$(mktemp -d "$HOME/ch09-public-XXXXXX")
git clone --no-checkout https://github.com/silverbjin/ROS2_Executor_Lab.git "$REPO"
git -C "$REPO" checkout --detach ba1e3b890b626eec171d7533f0d7b23ecf31d7c8
cd "$REPO/student/ch09"
sha256sum -c SHA256SUMS
printf '%s  %s\n' \
  218166c39eea790d70f0b7a674ff7fa2ae859b19cc3587d50c4f6981b5d620d0 \
  Ch09_Executor_Student_V2_R11.zip | sha256sum -c -
CH09=$(mktemp -d "$HOME/ch09-student-r11-XXXXXX")
RUNROOT=$(mktemp -d "$HOME/ch09-results-XXXXXX")
unzip -q Ch09_Executor_Student_V2_R11.zip -d "$CH09"
git -C "$REPO" rev-parse HEAD > "$RUNROOT/public_sha.txt"
sha256sum Ch09_Executor_Student_V2_R11.zip > "$RUNROOT/zip_sha256.txt"
printf 'export REPO=%q\nexport CH09=%q\nexport RUNROOT=%q\n' \
  "$REPO" "$CH09" "$RUNROOT" > "$RUNROOT/session.env"
printf 'source %q\n' "$RUNROOT/session.env" > "$HOME/ch09_session_current.sh"
printf 'CH09=%s\nRUNROOT=%s\n' "$CH09" "$RUNROOT"
BASH
```

기대 출력: ZIP `OK` 두 번, CH09/RUNROOT 절대 경로. 오류 발생 시 다음 블록 실행 금지. `ch09_session_current.sh`는 이번 가이드에서 추가한 편의용 포인터이며 새 LAB00 성공 시 최신 세션을 가리킵니다. 기존 실행 결과는 삭제하지 않습니다. 다른 터미널에서 작업을 이어갈 때는 당시 `RUNROOT/session.env`의 경로를 직접 source하면 됩니다.

```bash
source "$HOME/ch09_session_current.sh"
printf 'CH09=%s\nRUNROOT=%s\n' "$CH09" "$RUNROOT"
ls "$CH09"
```

| 폴더 | 역할 |
|---|---|
| sources/d01_d02 | 통신·노드 실험 |
| sources/d03_d09 | 센서, spin, group, Race, Future |
| sources/p08 | 통합 로봇 및 native 계측 |
| exercises | 지정 TODO 및 분석 프로그램 |
| assessment | 퀴즈·제출 양식 |
| SOURCE_MANIFEST.json | 원본 버전 및 해시 |

### 00-2. 환경·테스트 (10분)

```bash
source "$HOME/ch09_session_current.sh"
set +u
source /opt/ros/jazzy/setup.bash
set -o pipefail
cd "$CH09"
bash preflight.sh 2>&1 | tee "$RUNROOT/preflight.log"
echo "preflight rc=$?"
```

`PREFLIGHT_PASS` 및 rc=0이면 다음을 실행합니다. preflight는 설치 프로그램이 아닙니다.

```bash
bash offline_qa.sh 2>&1 | tee "$RUNROOT/offline.log"
echo "offline rc=$?"
```

기대: PACKAGE_SHA256_PASS, local Git 3개, 7+10+9=26개 테스트 성공, OFFLINE_CONTRACT_PASS. 로컬 Git SHA와 원래 소스 SHA는 다를 수 있습니다. 이 단계는 코드 계약 확인이며 실제 Gazebo 운행 성공을 뜻하지 않습니다.

### 00-3. C++ 계측 프로그램 빌드 (10분)

```bash
cd "$CH09/sources/p08"
mkdir -p "$RUNROOT/build"
pkg-config --exists gz-transport13 gz-msgs10 && \
  g++ -O2 gazebo_demo/p08/native_probe.cc \
    -o "$RUNROOT/build/native_probe" \
    $(pkg-config --cflags --libs gz-transport13 gz-msgs10) && \
  test -x "$RUNROOT/build/native_probe" && \
  file "$RUNROOT/build/native_probe" | tee "$RUNROOT/build/file.log"
echo "native build rc=$?"
```

성공 시 ELF 실행 파일이 생성됩니다. `g++`는 실제 C++ 컴파일러이고 `pkg-config`는 헤더와 링크 옵션을 찾습니다. `native_probe`는 Gazebo 상태의 수동 계측기(passive observer)이며 로봇 제어기가 아닙니다. P08 실행기는 자기 결과 폴더에 별도로 빌드합니다. 이 패키지는 Python 직접 실행/계약 테스트 구조이므로 colcon build를 하지 않습니다.

### 00-4. 결과 양식 준비 (5분)

```bash
cp "$CH09/assessment/RESULT_TEMPLATE.md" "$RUNROOT/RESULT_REPORT.md"
cat "$RUNROOT/public_sha.txt"
cat "$RUNROOT/zip_sha256.txt"
nano "$RUNROOT/RESULT_REPORT.md"
```

nano: Ctrl+O → Enter → Ctrl+X로 저장/종료. 보고서에는 실제 결과만 기입합니다. LAB00 완료 기준: 승인 SHA와 ZIP 체크, preflight/offline PASS, ELF 생성. 하나라도 실패하면 FAIL 또는 NOT_RUN으로 기록하고 강사와 확인합니다.

## 03. 공통 실행 규칙 (LAB01~05)

새 Ubuntu 터미널에서는 `source "$HOME/ch09_session_current.sh"`, `set +u`, `source /opt/ros/jazzy/setup.bash`, `set -o pipefail`을 순서대로 실행합니다. 이미 같은 세션이면 생략합니다. 여러 세션을 만든 경우 해당 RUNROOT/session.env를 사용합니다.

매 실험 전후 `ps -eo pid,comm,args`에서 기존 `gz sim` 및 `ros2 launch`가 있는지 확인합니다. 동일 PC 한 번에 한 실험만 실행합니다. 모든 실행기는 새 결과 디렉터리를 요구합니다. 실패하면 결과를 삭제하지 말고 새 경로를 사용합니다. 원본 safety guard·TTL·속도·timeout, runner의 Domain 및 DDS 프로파일은 변경하지 않습니다. 프로그램 종료 뒤 바로 `echo $?`를 실행하면 종료코드를 볼 수 있습니다. 0만으로 결론 내리지 않고 receipt와 summary도 확인합니다.

## LAB01. ROS Graph와 통신 (25분)

예측: Publisher가 종료되면 Subscriber도 함께 종료될까요? C++과 Python은 메시지를 주고받을 수 있을까요?

### 01-1. 실제 데모 (5분)

```bash
cd "$CH09/sources/d01_d02"
python3 gazebo_demo/p07_01/run_demo.py "$RUNROOT/lab01" --software-gui
echo "rc=$?"
cat "$RUNROOT/lab01/receipt.json"
cat "$RUNROOT/lab01/nodes.log"
```

기존 참조 16개 검사 PASS. runner는 시뮬레이터와 통신 실험을 자동 준비/종료합니다. 수동 세션은 종료 확인 후에 시작합니다.

### 01-2. 직접 통신 확인 (10분)

Ubuntu 터미널 A/B/C/D 각각에 아래 세 줄을 실행합니다. 이 수동 실험만 Domain 89 사용, runner와 동시 실행 금지.

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
```

A: `ros2 run demo_nodes_cpp talker`

B: `ros2 run demo_nodes_cpp listener`

C: `ros2 run demo_nodes_py listener --ros-args -r __node:=listener_py`

D에서 아래 명령을 하나씩 실행합니다. hz는 지속 실행이므로 몇 개 샘플을 관찰한 뒤 Ctrl+C로 종료합니다.

```bash
ros2 node list
ros2 topic list -t
ros2 topic info /chatter -v
ros2 topic echo /chatter --once
ros2 topic hz /chatter
```

A의 발행 로그, B/C의 수신 로그, D의 /chatter 타입 `std_msgs/msg/String`을 확인합니다. 프로그램이 실행 중이라 프롬프트가 돌아오지 않는 것은 정상입니다. `echo`/`hz`도 관찰용 구독자이므로 종료 후 endpoint 수를 비교합니다.

### 01-3. 연결 변화 (10분)

D에서 `rqt_graph`를 실행해 /chatter 연결을 캡처한 뒤 닫습니다. C를 Ctrl+C로 종료하고 D에서 `ros2 topic info /chatter -v`로 비교합니다. A 종료 후 B의 생존 및 신규 수신 여부를 확인합니다. 마지막에 B 및 D의 관찰 도구를 종료합니다.

| 상황 | 내 관측 | 비교 기준(관찰 도구 제외) |
|---|---|---|
| A/B/C 동작 | ______ | pub1/sub2 |
| C 종료 | ______ | pub1/sub1 |
| A 종료 | ______ | pub0, B 생존 |

제출: 자동 receipt, 전후 CLI/Graph, 표, 동일 타입과 호환 QoS/Discovery가 필요한 이유. 심화: 수신이 없을 때 Domain→이름/타입→QoS→endpoint→callback 순서로 진단하는 이유를 설명합니다.

## LAB02. 데이터는 도착하지만 Callback은 실행되지 않는다 (20분)

예측: 센서 연결이 끊겨도 직전 거리 값이 충분하면 계속 움직여도 될까요? 노드가 발견되면 callback은 항상 실행될까요?

### 02-1. D03 센서 신선도 (10분)

```bash
cd "$CH09/sources/d03_d09"
LP_NUM_THREADS=2 python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/lab02-d03" --software-gui --stages d03
echo "rc=$?"
cat "$RUNROOT/lab02-d03/receipt.json"
cat "$RUNROOT/lab02-d03/sensor/d03/summary.json"
grep -E 'scan_disconnected|freshness_stop|scan_reconnected|obstacle_stop' \
  "$RUNROOT/lab02-d03/sensor/d03/events.jsonl"
```

`gazebo_demo/p07/d03_d04.py`에서 Guard.connect → on_scan → control → safe_speed를 찾습니다. scan 구독 해제 → 기존 데이터의 유효기간 만료 → 0 속도 → 정착 → 재연결 → 장애물 정지 흐름입니다. LP2는 기존 기본 GUI 두 번 실패 후 채택한 GUI 부하 제한 조건이며 인과 확정은 아닙니다. 기존 참조 장애물 거리 1.04853m, 속도 0. 자신의 결과와 구분합니다. 실패 시 TTL을 수정하지 않습니다.

### 02-2. D04 Executor 등록과 Spin (10분)

```bash
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/lab02-d04" --software-gui --stages d04
echo "rc=$?"
cat "$RUNROOT/lab02-d04/receipt.json"
cat "$RUNROOT/lab02-d04/stationary/d04/summary.json"
grep -E 'no_spin|spin_enabled|passive_callback' \
  "$RUNROOT/lab02-d04/stationary/d04/events.jsonl"
```

Passive 노드는 구독을 등록하지만 처음에는 Executor에 추가하지 않습니다. Audit은 이미 실행 중이므로 실제 scan 수신이 계속되는 것을 관찰할 수 있습니다. Passive 등록 전 callback 0, 이후 증가(기존 3회). 빈 Executor의 spin_once(.1)는 약 100ms 대기하는 기존 실험입니다. timeout은 준비된 일을 기다리는 제한이지 callback 처리시간 제한이 아닙니다.

| 관찰 | 내 결과 |
|---|---|
| D03 단절→정착 / 장애물 정착 | ______ |
| D04 등록 전/후 callback count | ______ |
| D04 빈 wait 시간 | ______ |

제출: 각각 receipt, 위 표, Guard와 Executor의 책임 차이. D05 작업 분리는 강의에서 direct/worker를 비교합니다. 기존 최대 gap 91.21/23.99ms는 80ms sleep 부하 모사 결과이지 실제 AI 성능이 아닙니다. 추가 실행은 강사 지시에 따릅니다.

## LAB03. 제어 지연을 분석하고 실행 정책을 수정한다 (40분)

예측: 0.5초 센서 작업이 진행 중이면 50ms 제어 callback은 실행될까요? 스레드 4개면 항상 해결될까요?

### 03-1. 원본 5조건 실행 (10분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03" \
  --software-gui --stages d06-single d06-short d07-default d07-split d07-reentrant
echo "rc=$?"
python3 "$CH09/exercises/analyze_lab03.py" "$RUNROOT/lab03/stationary"
cat "$RUNROOT/lab03/receipt.json"
```

5개 조건은 정지 상태의 0 속도 발행 실험입니다. `d06_d07.py`의 `ScanLoad`에서 group 생성 → subscription/timer 등록 → scan sleep → control → Executor 선택을 확인합니다.

### 03-2. 로그 읽기 (10분)

```bash
cat "$RUNROOT/lab03/stationary/d07-split/summary.json"
grep -E 'scan_start|scan_end|"control"' \
  "$RUNROOT/lab03/stationary/d07-split/events.jsonl" | head -n 20
```

ns는 단조 시계 나노초, tid는 스레드 ID, task는 scan 작업 번호입니다. 두 control 시각의 차이를 1,000,000으로 나누면 ms입니다. 예를 들어 1,000,000,000ns와 1,060,000,000ns 차이는 60ms입니다. 최대 gap은 연속 publish-after 기록 간 최대 간격입니다. overlap은 scan 시작·종료 사이에 control이 하나 이상 실행된 scan 작업 수, scan pairs는 서로 겹친 scan 작업 쌍 수입니다.

| 조건 | max gap(ms) 내 값 | count | overlap/4 | scan pairs |
|---|---|---|---|---|
| Single | ____ | ____ | ____ | ____ |
| Short | ____ | ____ | ____ | ____ |
| Multi Default | ____ | ____ | ____ | ____ |
| Split | ____ | ____ | ____ | ____ |
| Reentrant | ____ | ____ | ____ | ____ |

기대 관계: Single/Multi Default에서 긴 callback과 제어가 직렬화됩니다. Short는 긴 작업 자체를 제거, Split은 별도 그룹을 사용해 다른 callback의 동시 실행을 허용, Reentrant는 같은 그룹의 작업도 겹칠 수 있습니다. 수치는 환경별 차이가 있으며 50ms 보장이 아닙니다.

### 03-3. 지정 TODO 수정 (15분)

원본 runtime은 수정하지 않습니다. 편집 파일을 결과 폴더에 복사합니다. ZIP 주석의 과거 LAB 번호보다 현재 가이드의 LAB03/04 순서를 우선합니다.

```bash
mkdir -p "$RUNROOT/exercises"
cp "$CH09/exercises/student_impl.py" "$RUNROOT/exercises/student_impl.py"
nano "$RUNROOT/exercises/student_impl.py"
```

| 작성 함수 | 입력과 구현 목표 |
|---|---|
| scan_group(node, mode) | split: 별도 MutuallyExclusiveCallbackGroup, reentrant: ReentrantCallbackGroup, 나머지: 기본 group 반환 |
| scan_delay(delay) | delay가 양수일 때만 sleep 호출 |
| update_pair(state) | LAB04에서 작성, 지금은 미구현 가능 |

힌트: `import time`, `from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup`, if/elif/else와 return을 활용합니다. 들여쓰기는 공백 4개. NotImplementedError는 아직 작성되지 않은 함수임을 뜻합니다. 직접 작성 후 저장합니다.

```bash
python3 -m py_compile "$RUNROOT/exercises/student_impl.py" && \
  git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab03-copy" && \
  python3 "$CH09/apply_stationary_exercise.py" \
    "$RUNROOT/lab03-copy" "$RUNROOT/exercises/student_impl.py"
```

성공 시 다음 블록 실행. 어댑터가 학생 함수를 별도 사본에 연결합니다. 원본 Git과 safety 계약을 유지합니다.

```bash
cd "$RUNROOT/lab03-copy"
git status --short
git diff > "$RUNROOT/lab03.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab03-student.sha256"
python3 -m compileall -q gazebo_demo && \
  python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03-modified" \
    --software-gui --stages d06-short d07-split
echo "rc=$?"
cat "$RUNROOT/lab03-modified/receipt.json"
cat "$RUNROOT/lab03-modified/stationary/d06-short/summary.json"
cat "$RUNROOT/lab03-modified/stationary/d07-split/summary.json"
```

5조건 분석 프로그램은 수정본 2조건 폴더에 사용하지 않습니다. 수정본 실행 전 update_pair는 미완성 가능하지만 D08을 실행하지 않습니다. 재시도 시 새 local clone 및 새 결과 이름을 사용합니다.

### 03-4. 해석 (5분)

| 수정 조건 | max gap(ms) | count | overlap | scan pairs |
|---|---|---|---|---|
| Short | ____ | ____ | ____ | ____ |
| Split | ____ | ____ | ____ | ____ |

질문: Multi Default가 Single과 비슷한 이유는? Short와 Split의 차이는? Reentrant가 공유 상태를 보호해 주지 않는 이유는? 제출: 기준 5조건/수정 2조건 receipt, 두 표, diff, 신규 파일 해시, 해석. 심화: `TRACE_ANALYSIS_KO.md`와 기존 Notebook/로그 분석 활용.

## LAB04. Race Condition과 서비스 응답 (25분)

예측: 두 함수가 같은 상태 (0,0)을 읽고 각각 (+1,+10)을 적용하면 최종 상태가 어떻게 될까요?

### 04-1. 기준 실행 및 이벤트 관찰 (10분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04" \
  --software-gui --stages d08-race d08-lock d09-blocking d09-async
echo "rc=$?"
cat "$RUNROOT/lab04/receipt.json"
cat "$RUNROOT/lab04/stationary/d08-race/summary.json"
cat "$RUNROOT/lab04/stationary/d08-lock/summary.json"
```

```bash
grep -E '"read"|"write"' "$RUNROOT/lab04/stationary/d08-race/events.jsonl"
grep -E '"read"|"write"' "$RUNROOT/lab04/stationary/d08-lock/events.jsonl"
grep -E 'callback_start|server_return|blocking_wait_end|callback_return|future_done' \
  "$RUNROOT/lab04/stationary/d09-blocking/events.jsonl"
grep -E 'callback_start|server_return|callback_return|future_done' \
  "$RUNROOT/lab04/stationary/d09-async/events.jsonl"
```

`d08.py`: barrier로 읽는 시점을 맞추는 실험입니다. Race의 두 작업이 같은 값을 읽으면 갱신이 손실됩니다. Mutex는 read-modify-write 전체를 보호합니다. `d09.py`: 서버는 별도 Executor, 클라이언트 타이머와 service client는 동일 기본 그룹입니다. `call_async` 이후 `done.wait(.6)`을 callback 안에서 호출하면 응답 처리 기회가 막혀 제한시간 초과 후 callback이 반환됩니다. async 조건은 대기하지 않고 반환합니다. 서버 응답 반환과 Future 완료는 다른 사건입니다. 무한 교착 재현이 아닙니다.

### 04-2. update_pair 구현 및 재실행 (10분)

```bash
nano "$RUNROOT/exercises/student_impl.py"
```

LAB03의 두 함수를 유지합니다. `update_pair(state)`는 두 값을 분리한 후 첫 값 +1, 둘째 +10을 계산한 새로운 튜플을 반환하도록 작성합니다. 함수 내부에 lock이나 barrier를 추가하지 않습니다. 보호는 호출자인 d08.py의 critical section 책임입니다.

```bash
python3 -m py_compile "$RUNROOT/exercises/student_impl.py" && \
  git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab04-copy" && \
  python3 "$CH09/apply_stationary_exercise.py" \
    "$RUNROOT/lab04-copy" "$RUNROOT/exercises/student_impl.py"
```

```bash
cd "$RUNROOT/lab04-copy"
git diff > "$RUNROOT/lab04.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab04-student.sha256"
python3 -m compileall -q gazebo_demo && \
  python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04-modified" \
    --software-gui --stages d08-race d08-lock
echo "rc=$?"
cat "$RUNROOT/lab04-modified/receipt.json"
cat "$RUNROOT/lab04-modified/stationary/d08-race/summary.json"
cat "$RUNROOT/lab04-modified/stationary/d08-lock/summary.json"
```

### 04-3. 해석 (5분)

| 조건 | 내 값 또는 timeout | 원인 |
|---|---|---|
| Race 원본 / 수정 | ____ | ____ |
| Lock 원본 / 수정 | ____ | ____ |
| Blocking | ____ | ____ |
| Async | ____ | ____ |

제출: 원본/수정 receipt, read/write 순서, Future 이벤트 순서, diff/해시. Race 재현 성공은 제품 정상 상태가 아닙니다. 질문: update_pair의 계산만 바꿔서 Race를 해결할 수 없는 이유는? 심화: 강사 지시에 따라 d09-external을 새 경로로 실행하되 시작/종료 경계가 다르므로 속도 배수 비교는 하지 않습니다.

## LAB05. 서빙 로봇 통합 운행 (35분)

목표: 배운 통신, Executor, group, Worker, Future, 안전 Guard가 하나의 로봇에서 어떤 역할을 맡는지 확인합니다.

### 05-1. 아키텍처 읽기 (10분)

| 파일 | 책임 |
|---|---|
| order_ui.py | 주문·START/STOP·상태 UI |
| controller.py | 센서 snapshot, 서비스, Worker, 상태 머신, 제어 |
| contract.py | 경로 목표점·속도·신선도·거리 계약 |
| scene.py | 시뮬레이션 장면 |
| native_probe.cc | Gazebo Transport 계측 |

주문 UI → Controller → 주방 Service → 센서 준비 → 이동 명령 → Gazebo → 센서/상태 피드백. Native probe는 Gazebo를 관찰하고 CSV를 남깁니다. Executor는 준비된 callback을 실행하지만 주문 단계를 결정하지 않습니다. 상태 머신과 제어기가 그 책임을 담당합니다. P08은 교육용 목표점 기반 제어이며 Nav2 또는 실제 AI 추론 제품이 아닙니다.

### 05-2. 실제 자동 운행 (15분)

```bash
cd "$CH09/sources/p08"
python3 -m gazebo_demo.p08.run_owner "$RUNROOT/lab05" \
  --table T01 --scenario normal --diagnostic \
  --light-visual --compact-gui --loopback-udp
echo "rc=$?"
cat "$RUNROOT/lab05/receipt.json"
cat "$RUNROOT/lab05/controller/summary.json"
head -n 3 "$RUNROOT/lab05/native.csv"
wc -l "$RUNROOT/lab05/native.csv"
grep -E '"event": *"state"' "$RUNROOT/lab05/controller/events.jsonl"
```

T01은 목표 테이블, normal은 정상 시나리오, diagnostic은 native 계측, light-visual/compact-gui는 기존 화면 프로파일, loopback-udp는 로컬 DDS 프로파일입니다. 주문 UI 자동 실행 중 학생이 버튼을 누르거나 프로파일을 변경하지 않습니다.

기대 흐름: IDLE → WAIT_KITCHEN → READY → TO_TABLE → AT_TABLE → RETURN_HOME → COMPLETE. summary `state`가 COMPLETE이고 `pass_`가 true인지, receipt 성공 여부 및 종료를 확인합니다. 줄 수는 CSV 헤더 존재 여부 등 실제 샘플과 다를 수 있습니다. 기존 Owner R10의 control 3397 기록과 native.csv 1164행은 참조이며 내 결과가 아닙니다. STOPPED/FAULT는 상태 전이이며 물리 정지 완료와 다릅니다.

### 05-3. 결과 제출 및 종료 (10분)

```bash
cd "$RUNROOT"
ls
nano RESULT_REPORT.md
ps -eo pid,comm,args
```

실제 잔류 프로세스를 확인하고 다른 사용자의 프로세스를 종료하지 않습니다. `assessment/STUDENT_QUIZ_KO.md`를 읽고 5문항의 답을 별도 파일로 작성합니다. 결과 폴더 중 본인 실행 로그와 수정 파일만 강사 지정 제출처로 제공합니다. 인증정보·개인정보는 포함하지 않습니다.

## 04. 제출 체크리스트 및 자가 평가

| 과제 | 제출 파일/증거 | 상태 |
|---|---|---|
| LAB00 | public_sha.txt, zip_sha256.txt, preflight/offline, build/file.log | ____ |
| LAB01 | lab01/receipt.json, CLI/Graph 전후 기록 | ____ |
| LAB02 | lab02-d03/d04 receipt 및 summary/events | ____ |
| LAB03 | lab03 및 lab03-modified, lab03.diff/sha256 | ____ |
| LAB04 | lab04 및 lab04-modified, lab04.diff/sha256 | ____ |
| LAB05 | lab05/receipt.json, controller 및 ui/events, native.csv | ____ |
| 공통 | RESULT_REPORT.md, 퀴즈 답, FAIL/NOT_RUN 사유 | ____ |

상태 표기: PASS = 실제 수행 및 계약 확인, FAIL = 실행/검증 실패, NOT_RUN = 미수행. 강사 시연이나 참조 로그를 분석했어도 개인 실행 PASS로 쓰지 않습니다. 보고서 평가: 예측 20점, 실제 실행 증거 30점, 코드 변경 25점, 원인/한계 25점. 퀴즈 10점 별도. 수치 복사가 아닌 자신의 코드와 결과를 설명합니다.

## 05. 문제 해결과 공식 참고

| 상황 | 조치 |
|---|---|
| `AMENT_TRACE_SETUP_FILES: unbound variable` | `set +u` 후 ROS setup source |
| checksum FAIL | 추출하지 않고 강사에게 확인 |
| pkg-config / C++ 실패 | Jazzy 환경 및 공식 의존성 확인 |
| GUI·모델 오류 | DISPLAY, 모델 경로, runner log 확인 |
| 결과 디렉터리 존재 | 이전 결과 보존, 새 이름으로 실행 |
| D03 또는 P08 FAULT | receipt/summary/events 확인, TTL 변경 금지 |
| 실행 중 crash 또는 잔류 | 다음 실험 보류, 강사에게 PID/log 전달 |
| 종료 단계 server -11 | 기존 진단 이력, 실행 중 crash와 잔류는 실패 |

참고: [기존 R12 공개 학생 문서](https://github.com/silverbjin/ROS2_Executor_Lab/tree/ba1e3b890b626eec171d7533f0d7b23ecf31d7c8/student/ch09), [ROS 2 Jazzy Executors](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html), [Callback Groups](https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html). D00/D10은 강의용 참조 사례이며 학생 ZIP에는 해당 실행 프로파일이 없습니다. 신규 학생 PC 전체 설치, 6시간 실제 리허설, 수동 UI, 실제 로봇 운행은 미검수입니다. 본 운영 개정 문서의 신규 세션 편의 블록은 문법/경로 검토용이며 실제 WSL2 신규 실행 검수를 하지 않았습니다.
