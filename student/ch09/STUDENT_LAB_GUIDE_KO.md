# Ch09 V2 학생 실습 가이드 R12 — 처음 배우는 ROS 2 Executor
> 소스는 기존 검수된 R11 ZIP 그대로 사용합니다. 문서만 R12로 개정했습니다. Ubuntu 24.04 WSL2 / ROS 2 Jazzy / Gazebo Harmonic, 시뮬레이션 전용. 실제 로봇과 연결하지 않습니다.

## 0. 수업에서 해결할 문제
식당의 서빙 로봇이 주문을 받고 움직입니다. 그런데 센서 정보를 처리하는 동안 정지 명령이 늦어지고, 여러 일을 동시에 처리하면 주문 상태가 잘못 기록됩니다. 이 문제를 순서대로 해결하는 것이 오늘의 실습입니다.

| 시간 | 실습 | 해결할 질문 | 강의 연결 |
|---:|---|---|---|
|35분|LAB00|소스를 어떻게 받아 실행할 수 있게 만드는가?|S01, S47~48|
|25분|LAB01|서로 다른 프로그램이 어떻게 데이터를 주고받는가?|S03~12, EX01/02|
|20분|LAB02|센서는 살아 있는데 왜 내 함수는 실행되지 않는가?|S13~20|
|40분|LAB03|왜 센서 작업이 제어 명령을 늦추는가?|S18~33, EX03/04|
|25분|LAB04|동시 실행과 응답 대기에서 어떤 문제가 생기는가?|S34~41|
|35분|LAB05|배운 원리가 하나의 로봇에서 어떻게 동작하는가?|S42~49|

합계 180분. 환경 최초 설치는 사전 준비. 각 실습의 **필수** 절차를 우선 수행하고, **심화**는 빠른 학습자만 진행합니다. 시간은 계획이며 실제 전체 수업 리허설은 아직 수행하지 않았습니다. 각 실습은 예측 → 실행 → 관찰 → 코드 읽기/수정 → 설명 → 제출의 순서입니다. 성공 숫자를 복사하는 것이 아니라 본인 로그에서 이유를 찾아야 합니다.

## 0-1. 실습 전에 알아둘 네 가지
- Node: 로봇의 업무 담당자. 하나의 프로그램에 여러 노드가 있을 수 있습니다.
- Topic: 데이터를 전달하는 이름 있는 통신 경로. Publisher는 발행, Subscriber는 수신을 등록합니다. Message는 전달하는 데이터의 형식입니다.
- Callback: 메시지 도착이나 타이머 같은 조건에서 실행하도록 등록한 함수. Executor는 등록된 노드에서 실행 가능한 일을 골라 실행합니다.
- Callback Group: 동시에 실행해도 되는 일을 제한하는 규칙. Thread는 실제 실행 자원입니다. 그룹마다 전용 스레드가 생기는 것은 아닙니다.

그림은 개념도입니다. 모든 데이터가 하나의 Python 큐를 지나거나 모든 작업이 FIFO로 처리된다는 의미가 아닙니다.

```mermaid
flowchart LR
 A[Gazebo 센서] -->|Gazebo Transport| B[ROS-Gazebo Bridge]
 B -->|ROS Topic /scan| C[구독 데이터]
 D[50ms 타이머 준비] --> E[Executor]
 C --> E
 E -->|그룹 규칙과 실행 자원| F[scan callback]
 E -->|그룹 규칙과 실행 자원| G[control callback]
 G -->|/cmd_vel| B
 B --> H[Gazebo 로봇]
 F --> I[실험 로그]
 G --> I
```
D06/07에서는 센서 콜백의 부하를 sleep으로 모사하고 제어는 0 속도만 발행합니다. 통합 P08의 상세 동작과는 구분합니다.

## 0-2. 터미널 사용법 (처음이라면 필독)
[환경 구축 가이드](SETUP_KO.md)와 [초심자 터미널 보조 가이드](BEGINNER_TERMINAL_KO.md)를 참고합니다. 아래 명령은 Windows PowerShell이 아닌 Ubuntu Bash에 입력합니다. 한 코드 블록 안 명령은 위에서부터 한 줄씩 실행하고, 에러가 나오면 다음 줄로 넘어가지 않습니다. 명령 앞에 보이는 프롬프트는 입력하지 않습니다. `$CH09`는 소스 경로, `$RUNROOT`는 본인 결과 경로를 가리킵니다. 새 터미널에서는 환경을 복원해야 합니다. 실험 결과 디렉터리를 재사용하지 않으며, 실행 중인 실험을 동시에 띄우지 않습니다.

---

## LAB00. 다운로드에서 빌드까지 (35분)
**실무 문제:** 팀원이 전달한 소스를 받았는데 내 PC에서도 동일한 코드인지, 실행 가능한지 모릅니다.

### 00-1. 클론과 압축 해제 (10분)
먼저 [환경 구축 가이드 1-1](SETUP_KO.md)로 설치를 준비합니다. 기존 설치를 삭제하지 않습니다. 다음은 새 디렉터리에서 실행하는 필수 경로입니다. 이미 가이드를 따라 클론/추출했다면 다시 하지 않고 해당 경로를 사용합니다.
```bash
cd "$HOME"
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git ch09-executor-lab
cd ch09-executor-lab
git switch main
git rev-parse HEAD
export REPO="$PWD"
cd "$REPO/student/ch09"
sha256sum -c SHA256SUMS
```
예상 출력: `Ch09_Executor_Student_V2_R11.zip: OK`. git clone은 원격 파일과 Git 이력을 내려받습니다. switch main은 기본 개발 결과를 선택합니다. rev-parse는 현재 버전의 식별자입니다. sha256sum은 ZIP 내용이 바뀌었는지 검사합니다. OK가 아니면 중단합니다.
```bash
export CH09="$(mktemp -d "$HOME/ch09-student-r11-XXXXXX")"
export RUNROOT="$(mktemp -d "$HOME/ch09-results-XXXXXX")"
unzip Ch09_Executor_Student_V2_R11.zip -d "$CH09"
cd "$CH09"
printf 'CH09=%s\nRUNROOT=%s\n' "$CH09" "$RUNROOT"
ls
```
mktemp는 충돌 없는 새 폴더를 만듭니다. unzip은 그 안에 소스를 풀고, export는 현재 터미널의 환경변수를 저장합니다. 두 경로를 기록합니다. ls에서 sources, exercises, assessment, preflight.sh, offline_qa.sh, SOURCE_MANIFEST.json이 보여야 합니다.

| 폴더/파일 | 역할 |
|---|---|
| sources/d01_d02 | 통신과 노드 실험 |
| sources/d03_d09 | 센서, spin, 그룹, Race, Future 실험 |
| sources/p08 | 통합 로봇과 native 계측 |
| exercises | 학생 TODO, 로그 분석 프로그램, Notebook |
| assessment | 퀴즈 및 제출 양식 |
| SOURCE_MANIFEST.json | 원본 소스의 버전과 해시 |
| SHA256SUMS | 추출 파일 내용 확인용 해시 |

### 00-2. 환경과 코드 확인 (10분)
```bash
set +u
source /opt/ros/jazzy/setup.bash
set -o pipefail
cd "$CH09"
bash preflight.sh 2>&1 | tee "$RUNROOT/preflight.log"
echo $?
```
source는 현재 셸에서 ROS 명령과 라이브러리를 사용할 수 있게 합니다. preflight는 설치 여부를 확인하지 설치를 자동 수행하지 않습니다. tee는 화면 출력과 파일 저장을 동시에 합니다. echo $?는 바로 앞 명령의 종료코드이며 0이 성공입니다. PREFLIGHT_PASS와 0 확인 후 다음 단계.
```bash
bash offline_qa.sh 2>&1 | tee "$RUNROOT/offline.log"
echo $?
```
예상: PACKAGE_SHA256_PASS, 독립 로컬 Git 3개, 테스트 7+10+9=26개 OK, OFFLINE_CONTRACT_PASS. Python compileall은 문법 오류를 발견하고 unittest는 정해진 코드 계약을 확인합니다. 아직 Gazebo를 실행한 것은 아닙니다. upstream SHA(원본)와 local SHA(추출 후 만든 커밋)는 달라도 정상입니다.

### 00-3. 실제 C++ 빌드 (10분)
```bash
cd "$CH09/sources/p08"
mkdir -p "$RUNROOT/build"
pkg-config --exists gz-transport13 gz-msgs10
echo $?
```
pkg-config는 설치된 C++ 라이브러리의 컴파일 정보를 찾습니다. 0이면 다음을 실행합니다.
```bash
g++ -O2 gazebo_demo/p08/native_probe.cc -o "$RUNROOT/build/native_probe" $(pkg-config --cflags --libs gz-transport13 gz-msgs10)
echo $?
test -x "$RUNROOT/build/native_probe"
echo $?
file "$RUNROOT/build/native_probe"
```
g++는 C++ 소스를 실행 파일로 변환합니다. -O2는 최적화, -o는 출력 위치, pkg-config 결과는 헤더/링크 옵션입니다. 예상: 두 종료코드 0과 ELF 64-bit 실행 파일. 성공 시 g++가 아무 메시지를 출력하지 않아도 정상입니다. native_probe는 Gazebo 상태를 계측하는 프로그램이지 로봇 제어기가 아닙니다. P08 runner는 자체 결과 폴더에 별도로 빌드합니다. 이 패키지는 ament/colcon 구조가 아니므로 colcon build를 하지 않습니다.

### 00-4. 확인·제출 (5분)
퀴즈 파일 `assessment/STUDENT_QUIZ_KO.md`를 읽고 현재 알고 있는 답을 메모합니다. 제출용 양식은 아래처럼 미리 만듭니다.
```bash
cp "$CH09/assessment/RESULT_TEMPLATE.md" "$RUNROOT/RESULT_REPORT.md"
nano "$RUNROOT/RESULT_REPORT.md"
```
Ctrl+O → Enter → Ctrl+X로 저장합니다. 제출: clone SHA, ZIP 확인, preflight/offline 로그, 빌드 종료코드, file 결과. 질문: 소스 다운로드 성공과 실제 실행 성공이 왜 다른가?
**완료 조건:** 환경 PASS, 26개 테스트, ELF 생성. 실패는 FAIL 또는 NOT_RUN으로 기록하고 강사에게 알립니다.

---

## LAB01. 서로 다른 프로그램의 통신 (25분)
**실무 문제:** 주문 발행 프로그램은 켜져 있는데 로봇이 메시지를 받지 못합니다. 통신 경로부터 확인합니다.

### 01-1. 자동 데모 (5분)
예측: 발행자가 종료되면 구독자 프로그램도 종료될까요?
```bash
cd "$CH09/sources/d01_d02"
python3 gazebo_demo/p07_01/run_demo.py "$RUNROOT/lab01" --software-gui
echo $?
cat "$RUNROOT/lab01/receipt.json"
ls "$RUNROOT/lab01"
```
이미 데모 가이드에서 실행했다면 같은 결과를 읽습니다. runner는 Gazebo와 ROS 프로세스를 준비하고 통신과 정지 조건을 검사한 뒤 종료합니다. GUI가 닫힐 때까지 기다리고 receipt의 checks를 확인합니다. 기존 Owner 결과는 16개 검사 통과입니다. 다음 수동 실습 전에 잔류 여부 확인.

### 01-2. 네 개의 터미널로 직접 확인 (10분)
터미널을 A, B, C, D 네 개로 엽니다. **아래 환경 명령을 네 터미널 각각에서** 실행합니다. A의 프로그램이 실행 중이면 프롬프트가 돌아오지 않는 것이 정상입니다. A에서 다음 명령을 이어 치지 말고 B로 이동합니다.
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
```
A (C++ 발행자):
```bash
ros2 run demo_nodes_cpp talker
```
B (C++ 구독자):
```bash
ros2 run demo_nodes_cpp listener
```
C (Python 구독자, 이름 변경):
```bash
ros2 run demo_nodes_py listener --ros-args -r __node:=listener_py
```
D (관찰용):
```bash
ros2 node list
ros2 topic list -t
ros2 topic info /chatter -v
ros2 topic echo /chatter --once
ros2 topic hz /chatter
```
예상 출력 예: A에서 Publishing: Hello World, B/C에서 I heard, D에서 /talker, /listener, /listener_py 및 /chatter [std_msgs/msg/String]. 발견까지 시간이 걸릴 수 있습니다. hz는 계속 표시되므로 몇 개 샘플 확인 후 Ctrl+C로 종료합니다. echo도 관찰용 subscriber이므로 info의 구독자 수는 관찰 도구 종료 후 비교합니다. hz 값은 수신 측 측정치이며 발행 설정값과 꼭 같지 않습니다.

```mermaid
flowchart LR
 A[C++ talker] --> T[/chatter · String/]
 T --> B[C++ listener]
 T --> C[Python listener]
```
언어가 달라도 동일 topic 이름, 호환 메시지 형식과 QoS, discovery 환경이면 통신할 수 있습니다. ROS Graph는 데이터 연결을 보여주지만 callback이 제때 실행되는지까지 보여주지는 않습니다.

### 01-3. 연결 변화 관찰 (10분)
D에서 `rqt_graph` 실행. /chatter가 보이도록 필터를 조정하고 refresh합니다. 화면을 기록한 후 D의 rqt를 종료합니다. C에서 Ctrl+C로 Python 구독자만 종료하고 D에서 `ros2 topic info /chatter -v` 재실행. 관찰 도구 제외 기준 pub1/sub2→pub1/sub1. A에서 Ctrl+C로 talker 종료 후 D에서 `ros2 node list`를 다시 확인합니다. B는 살아 있지만 새 메시지가 들어오지 않아야 합니다. 마지막에 B와 D의 관찰 프로세스도 종료합니다.

| 관찰 | 내 결과 |
|---|---|
| A/B/C 실행 중 발행·구독 수 | |
| C 종료 후 발행·구독 수 | |
| A 종료 후 B 생존 여부 / 새 메시지 여부 | |

**제출:** 자동 receipt, 전후 CLI/Graph 기록, 위 표, 서로 다른 언어가 통신하는 이유. **심화:** 이름, 타입, QoS, ROS_DOMAIN_ID 중 하나가 불일치하면 어떻게 진단할지 설명. 실제 통신 설정을 임의 변경하지 않습니다. rqt 종료 -11 기존 진단 이력은 별도 보존.

---

## LAB02. 센서는 살아 있지만 Callback이 실행되지 않는다 (20분)
**실무 문제:** 센서 메시지가 전달되는 것처럼 보이는데 로봇이 최신 데이터에 반응하지 않습니다.

### 02-1. D03 — 센서 최신성 (약 10분)
```bash
cd "$CH09/sources/d03_d09"
LP_NUM_THREADS=2 python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d03" --software-gui --stages d03
echo $?
cat "$RUNROOT/lab02-d03/receipt.json"
cat "$RUNROOT/lab02-d03/sensor/d03/summary.json"
grep -E 'scan_disconnected|freshness_stop|scan_reconnected|obstacle_stop' "$RUNROOT/lab02-d03/sensor/d03/events.jsonl"
```
코드 읽기: `gazebo_demo/p07/d03_d04.py`의 Guard. connect()는 /scan 구독을 등록하고 on_scan()은 앞쪽 거리와 시간 정보를 갱신합니다. control()은 타이머가 준비될 때 safe_speed() 결과를 발행합니다. d03()은 구독 해제→freshness 정지→재연결→장애물 정지 순으로 실험합니다.

```mermaid
flowchart LR
 A[scan callback] --> B[거리와 수신 시간 저장]
 B --> C[control callback]
 D[odom 최신성] --> C
 C --> E{안전 조건 충족?}
 E -->|예| F[허용 속도]
 E -->|아니오| G[0 속도 명령]
```
Freshness는 데이터가 지금도 유효한지를 판단하는 개념입니다. 구독이 끊겼다면 마지막 거리 값이 안전해 보이더라도 계속 움직이면 안 됩니다. 기존 검수에서 LP2 조건으로 정지 거리 1.04853m, 속도 0 확인. 기본 GUI 두 차례 실패 후 LP2 한 번 성공했으며 원인 확정은 아닙니다. LP_NUM_THREADS=2는 software GUI 스레드 제한, safety guard/TTL/속도/9초 제한시간은 그대로입니다. 실패하면 원본 receipt를 보존하고 강사와 확인합니다.

### 02-2. D04 — 노드 등록과 spin (약 10분)
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d04" --software-gui --stages d04
echo $?
cat "$RUNROOT/lab02-d04/stationary/d04/summary.json"
grep -E 'no_spin|spin_enabled' "$RUNROOT/lab02-d04/stationary/d04/events.jsonl"
```
코드의 Passive 클래스는 create_subscription()으로 콜백 cb를 등록합니다. 그러나 처음에는 Audit만 executor에 추가하고 Passive를 추가하지 않습니다. Audit은 실제 센서 데이터를 계속 받습니다. Passive의 callback count는 0입니다. ex.add_node(n) 이후 callback이 실행되어 3 이상에 도달합니다. 빈 executor의 spin_once(timeout_sec=.1)은 준비된 일이 없을 때 대기하는 예이며 약 100ms입니다. timeout은 실행 중인 callback을 100ms에 강제로 종료하는 기능이 아닙니다.

| 확인 | 내 결과 |
|---|---|
| no_spin / audit_delta | |
| with_spin | |
| empty_wait_ms | |
| D03 freshness_stop / obstacle_stop | |

**제출:** 두 summary, 이벤트, 센서 발행과 callback 실행이 다른 이유. **심화:** D05 직접/worker는 80ms 인지 모사와 20ms 제어 비교(기존 91.21→23.99ms); 실제 AI 처리 성능이 아님. 데모 가이드 선택 활동. runner 중 추가 CLI 계측을 붙이지 않습니다.

---

## LAB03. 긴 작업이 제어 타이머를 방해한다 (40분)
**실무 문제:** 50ms마다 로봇 제어를 수행하도록 설정했는데 센서 계산 때문에 실제 간격이 0.5초를 넘습니다.

### 03-1. 가설 (5분)
50ms = 0.05초 = 초당 20번 목표. scan 함수가 0.5초 동안 대기하면 같은 실행 자원을 점유하는 동안 제어는 얼마나 기다릴까요? Multi4로 바꾸기만 하면 해결될까요? 결과를 보기 전에 본인 예측을 씁니다.
```text
Single:       scan [==========] control |
Multi default: scan [==========] control |  (같은 그룹)
Multi split:  scan [==========]
              control | | | | | | | | |     (가능한 동시 실행)
```
개념도이며 실제 스케줄링 보장은 아닙니다. 기존 P05 STOP 2초/20ms 사례와 이 D06 0.5초/50ms 정지 실험을 구분합니다.

### 03-2. 기준 실행 및 데이터 확인 (15분)
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03" --software-gui --stages d06-single d06-short d07-default d07-split d07-reentrant
echo $?
cat "$RUNROOT/lab03/receipt.json"
python3 "$CH09/exercises/analyze_lab03.py" "$RUNROOT/lab03/stationary"
```
--stages는 실행할 실험 조건을 지정합니다. 로봇이 정지해 보이는 것이 정상입니다. 0 속도 명령을 사용해 실행기 지연만 비교합니다. 분석기는 5개 원본 로그의 시간(ns)을 읽어 제어 기록 수와 최대 간격, 중첩을 출력합니다. 예시(기존 Owner R10, 본인 측정 아님):
| 조건 | 실행기/그룹 | gap(ms) | count | control overlap/4 | scan pairs |
|---|---|---:|---:|---:|---:|
| Single | Single, default |546.90|29|0|0|
| Short | Single, 지연 없음 |58.04|66|0|0|
| Multi Default | Multi4, default |535.20|28|0|0|
| Split | Multi4, 별도 상호배제 그룹 |73.02|66|4|0|
| Reentrant | Multi4, scan 재진입 그룹 |67.78|66|4|3|

코드 읽기:
```bash
cd "$CH09/sources/d03_d09"
grep -nE 'create_subscription|create_timer|callback_group|def scan|def control|Executor' gazebo_demo/p07/d06_d07.py
```
create_subscription은 /scan 수신과 scan 함수를 연결합니다. create_timer(.05, self.control, ...)는 50ms 타이머를 등록합니다. callback_group은 동시에 실행할 수 있는지 제한합니다. scan()은 최대 4회 sleep을 모사하고 시작/끝을 기록합니다. control()은 0 명령을 보내고 그 직후 기록합니다. Single은 실행 스레드 하나, Multi4는 실행 스레드 4개 설정입니다. 기본 그룹은 MutuallyExclusive라 같은 그룹의 작업끼리 겹칠 수 없습니다. 별도 그룹은 동시 실행을 허용하고 Reentrant는 동일 scan 작업끼리도 겹칠 수 있습니다.

```bash
head -n 5 "$RUNROOT/lab03/stationary/d07-split/events.jsonl"
grep -E 'scan_start|scan_end' "$RUNROOT/lab03/stationary/d07-split/events.jsonl"
```
ns는 단조 시계 나노초, tid는 기록한 스레드 ID, task는 scan 작업 번호. 예를 들어 두 control ns가 1,000,000,000 및 1,060,000,000이면 간격은 60,000,000 / 1,000,000 = 60ms입니다. 최대 gap은 연속 control publish-after 기록의 최대 간격이지 callback 시작 간격/물리 정지 시간은 아닙니다. control_overlap은 scan 시작과 종료 사이(경계 제외)에 control이 하나 이상 있는 scan 작업의 수, scan_pairs는 서로 겹친 scan 작업 쌍 수입니다.

### 03-3. 학생 코드 수정 (15분)
원본 runtime을 바로 수정하지 않습니다. 먼저 TODO 파일을 복사합니다.
```bash
mkdir -p "$RUNROOT/exercises"
cp "$CH09/exercises/student_impl.py" "$RUNROOT/exercises/student_impl.py"
nano "$RUNROOT/exercises/student_impl.py"
```
nano에서 보이는 세 함수 중 이번에는 scan_group(node, mode), scan_delay(delay) 두 개를 구현합니다. ZIP 주석의 LAB 번호는 이전 버전이므로 **현재 가이드의 LAB03/04 순서를 따릅니다.** update_pair는 LAB04에서 작성합니다. NotImplementedError는 아직 함수가 구현되지 않았다는 표시입니다.

| 함수 | 입력 | 작성할 동작 |
|---|---|---|
| scan_group | node, mode 문자열 | split이면 새 MutuallyExclusiveCallbackGroup, reentrant이면 새 ReentrantCallbackGroup, 그 외 기본 그룹 반환 |
| scan_delay | 초 단위 delay | 양수일 때만 time.sleep(delay); 0이면 호출하지 않음 |
| update_pair | 두 값의 튜플 | LAB04 전까지 미구현 가능 |

힌트: Python 파일 상단에 `import time`, `from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup`가 필요합니다. 조건식 if/elif/else와 return을 사용합니다. 들여쓰기는 공백 4개. 예: if mode == "split": 다음 줄에서 적절한 그룹 객체를 반환하는 방식. 완성된 답을 복사하지 않고 조건별로 직접 작성합니다. Ctrl+O, Enter, Ctrl+X로 저장합니다.
```bash
python3 -m py_compile "$RUNROOT/exercises/student_impl.py"
git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab03-copy"
python3 "$CH09/apply_stationary_exercise.py" "$RUNROOT/lab03-copy" "$RUNROOT/exercises/student_impl.py"
cd "$RUNROOT/lab03-copy"
git status --short
git diff > "$RUNROOT/lab03.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab03-student.sha256"
python3 -m compileall -q gazebo_demo
```
py_compile은 수정 파일의 문법 검사(함수 정답 검사 아님). git clone --local은 원본과 별도의 수정용 사본을 만듭니다. 어댑터는 원본 해시와 clean Git을 확인하고 해당 runtime에 학생 함수를 연결합니다. git diff는 기존 파일의 변경, 신규 student_impl.py는 별도 해시로 보관합니다. 수정한 사본에서만 두 조건을 다시 실행합니다.
```bash
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03-modified" --software-gui --stages d06-short d07-split
echo $?
cat "$RUNROOT/lab03-modified/receipt.json"
cat "$RUNROOT/lab03-modified/stationary/d06-short/summary.json"
cat "$RUNROOT/lab03-modified/stationary/d07-split/summary.json"
```
5조건 전용 analyze_lab03.py는 수정본 2조건 디렉터리에 사용하지 않습니다. update_pair 미구현 상태에서 D08 실행 금지. 실패 시 수정한 파일/원래 receipt를 보존하고, 재시도는 새 local clone과 새 결과 경로를 사용합니다.

### 03-4. 해석 (5분)
| 내 조건 | max gap ms | count | control overlap | scan pairs |
|---|---|---|---|---|
| Single | | | | |
| Short | | | | |
| Multi Default | | | | |
| Split | | | | |
| Reentrant | | | | |
| 수정 Short | | | | |
| 수정 Split | | | | |
질문: Multi Default가 Single과 비슷한 이유? Short와 Split은 서로 다른 어떤 문제를 해결하는가? Reentrant에서 공유 상태를 보호해야 하는 이유? 50ms 목표를 실시간 보장으로 부를 수 없는 이유?
**제출:** 본인 표, 원본 5조건 및 수정 2조건 receipt, diff, 신규 파일 해시, 해석. **심화:** [Notebook/로그 분석 보조 가이드](TRACE_ANALYSIS_KO.md). 기존 기준과 동일한 수치를 요구하지 않습니다.

---

## LAB04. 동시에 처리하면 상태가 손상되고 응답이 지연된다 (25분)
**실무 문제:** 주문 두 건을 동시에 등록했는데 한 건만 기록되거나 서비스 응답이 왔는데 제어 코드가 계속 기다립니다.

### 04-1. Race 및 Future 기준 실행 (10분)
예측: (0,0)에서 두 함수가 각각 첫 값을 1, 둘째 값을 10 증가시키면 기대 결과는? 두 함수가 동시에 (0,0)을 읽으면?
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04" --software-gui --stages d08-race d08-lock d09-blocking d09-async
echo $?
cat "$RUNROOT/lab04/receipt.json"
cat "$RUNROOT/lab04/stationary/d08-race/summary.json"
cat "$RUNROOT/lab04/stationary/d08-lock/summary.json"
```
d08.py는 두 별도 그룹과 두 timer를 사용합니다. barrier는 두 callback의 실험 시점을 맞추는 도구입니다. Race는 두 작업이 같은 이전 값을 읽어 갱신 손실이 발생하도록 구성했습니다.
| 순서 | 작업 A | 작업 B |
|---|---|---|
|1| (0,0) 읽기 | (0,0) 읽기 |
|2| (1,10) 계산 | (1,10) 계산 |
|3| (1,10) 쓰기 | (1,10) 쓰기 |
기대 (2,20), Race 실제 (1,10). Lock은 읽기→계산→쓰기를 하나의 보호 구역으로 만들어 두 번째 작업이 첫 작업의 갱신을 읽게 합니다. Race 결과 (1,10)는 이 장애를 재현하기 위한 계약 PASS이지 정상 제품 결과가 아닙니다.

```bash
grep -E '"read"|"write"' "$RUNROOT/lab04/stationary/d08-race/events.jsonl"
grep -E '"read"|"write"' "$RUNROOT/lab04/stationary/d08-lock/events.jsonl"
grep -E 'callback_start|server_received|server_return|blocking_wait_end|callback_return|future_done' "$RUNROOT/lab04/stationary/d09-blocking/events.jsonl"
grep -E 'callback_start|server_received|server_return|callback_return|future_done' "$RUNROOT/lab04/stationary/d09-async/events.jsonl"
```
d09.py의 Kitchen 서버와 Client는 별도 executor에서 실행됩니다. Client timer와 service client는 같은 기본 그룹입니다. call_async는 요청을 보내고 Future(나중에 완료될 결과의 객체)를 돌려줍니다. blocking 조건은 done.wait(.6)으로 콜백 안에서 대기하여 같은 그룹의 응답 처리 기회를 막습니다. 서버는 응답을 반환해도 클라이언트 Future 처리가 늦어집니다. 0.6초 timeout으로 콜백이 돌아온 이후 완료됩니다. async 조건은 기다리지 않고 반환하여 응답 처리가 가능해집니다.

```mermaid
sequenceDiagram
 participant C as Client callback
 participant S as Kitchen server
 participant E as Client executor
 C->>S: call_async
 S-->>E: 응답 반환
 Note over C,E: blocking 조건: 같은 그룹 점유, 최대 0.6초 대기
 C-->>E: callback_return
 E->>E: 응답 처리와 future_done
```
개념 시퀀스는 blocking 조건입니다. async의 server_return과 callback_return 상대 순서는 실행마다 달라질 수 있습니다. 두 조건 모두 callback_return 이후 future_done을 확인합니다. 무한 교착을 만들지 않는 제한시간 실험입니다.

### 04-2. update_pair 구현 및 재실행 (10분)
LAB03에서 작성한 파일을 재사용합니다. LAB03을 못 끝냈다면 강사의 도움으로 먼저 두 함수를 완성합니다.
```bash
nano "$RUNROOT/exercises/student_impl.py"
```
update_pair(state)에서 두 값을 분리하고 첫 값 +1, 둘째 +10의 새 튜플을 반환하는 함수를 작성합니다. 이 함수 안에 별도 lock이나 barrier를 추가하지 않습니다. 호출자인 d08.py에서 critical section을 보호합니다. 저장 후:
```bash
python3 -m py_compile "$RUNROOT/exercises/student_impl.py"
git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab04-copy"
python3 "$CH09/apply_stationary_exercise.py" "$RUNROOT/lab04-copy" "$RUNROOT/exercises/student_impl.py"
cd "$RUNROOT/lab04-copy"
git diff > "$RUNROOT/lab04.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab04-student.sha256"
python3 -m compileall -q gazebo_demo
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04-modified" --software-gui --stages d08-race d08-lock
echo $?
cat "$RUNROOT/lab04-modified/receipt.json"
cat "$RUNROOT/lab04-modified/stationary/d08-race/summary.json"
cat "$RUNROOT/lab04-modified/stationary/d08-lock/summary.json"
```

### 04-3. 해석 (5분)
| 조건 | 내 상태/timeout | 이유 |
|---|---|---|
| Race 원본/수정 | | |
| Lock 원본/수정 | | |
| Blocking | | |
| Async | | |
**제출:** 원본/수정 receipt, read/write 순서, Future 관련 이벤트 순서, diff, hash, 위 표. 질문: update_pair의 덧셈을 고치는 것만으로 race가 해결되지 않는 이유? 서버 응답 반환과 Future 완료는 어떻게 다른가? **심화:** 외부 대기 방식 d09-external은 선택 실행, 시작/종료 측정 경계가 달라 단순 속도 비교 금지.

---

## LAB05. 서빙 로봇 통합 운행 (35분)
**실무 문제:** 주문, 주방 응답, 이동, 센서 안전, UI가 동시에 동작해야 합니다. 각각의 역할을 구분하여 문제가 생긴 곳을 찾습니다.

### 05-1. 아키텍처 읽기 (10분)
```mermaid
flowchart LR
 U[주문 UI] --> C[Controller]
 C --> K[주방 서비스]
 K -->|응답| C
 G[Gazebo] <-->|센서/속도| B[Bridge]
 B <-->|/scan /odom /cmd_vel| C
 C -->|상태| U
 G --> N[Native probe]
 N --> L[계측 CSV]
 C --> E[이벤트 로그]
```
개념도이며 실제 group, worker, service 세부 실행 구조는 강의 S43 참조. order_ui.py는 주문/UI, controller.py는 상태 전이와 센서·제어, contract.py는 실행 계약, scene.py는 시뮬레이션 장면, native_probe.cc는 Gazebo Transport 계측입니다. Executor는 준비된 콜백의 실행을 담당하며 상태 머신은 주문의 현재 단계와 전이 규칙을 담당합니다.

### 05-2. 자동 운행 (15분)
```bash
cd "$CH09/sources/p08"
python3 -m gazebo_demo.p08.run_owner "$RUNROOT/lab05" --table T01 --scenario normal --diagnostic --light-visual --compact-gui --loopback-udp
echo $?
```
--table T01은 목표 테이블, --scenario normal은 정상 시나리오, --diagnostic은 native 계측, --light-visual 및 --compact-gui는 교육용 경량 화면, --loopback-udp는 해당 실행의 로컬 DDS 통신 프로파일입니다. 다른 프로파일로 바꾸지 않습니다. 자동 UI이므로 학생이 동시에 버튼을 누를 필요가 없습니다. 수동 UI는 별도 미검수입니다. 화면이 닫힌 뒤 다음을 확인합니다.
```bash
cat "$RUNROOT/lab05/receipt.json"
cat "$RUNROOT/lab05/controller/summary.json"
head -n 3 "$RUNROOT/lab05/native.csv"
wc -l "$RUNROOT/lab05/native.csv"
grep -E 'WAIT_KITCHEN|READY|TO_TABLE|AT_TABLE|RETURN_HOME|COMPLETE' "$RUNROOT/lab05/controller/events.jsonl" | head -n 20
```
예상 정상 흐름: IDLE → WAIT_KITCHEN → READY → TO_TABLE → AT_TABLE → RETURN_HOME → COMPLETE. summary의 state COMPLETE 및 pass_ true, receipt 성공 여부를 확인합니다. wc -l은 헤더 포함 줄 수이며 실제 샘플 수와 다를 수 있습니다. 기존 Owner R10 T01 COMPLETE, control 3397 기록, native.csv 1164행은 참조이지 내 결과가 아닙니다. 기존 R12 정상 6회 왕복 중앙값 55.304초, sim/wall 중앙값 84.647%는 기존 비교값. STOP→terminal 13.763ms는 물리 정지 시간이 아닙니다. D10의 camera 30/10Hz는 강의 참조만(원본 전체 실행 프로파일 미포함), 통제 인과 확정 아님. 새 Gazebo 캡처 실패 및 server -11 진단 이력은 보존됩니다.

### 05-3. 제출 및 정리 (10분)
```bash
cd "$RUNROOT"
ls
nano "$RUNROOT/RESULT_REPORT.md"
ps -eo pid,comm,args
```
본인 실험의 잔류 gz sim/ros2 launch를 확인합니다. 다른 사용자 프로그램을 종료하지 않습니다. 잔류가 있으면 강사에게 보고하고 이후 실험 보류. 퀴즈 5문항 답안은 별도 파일로 기록합니다. 보고서에는 가설, 명령/rc, 증거 경로, 결과 해석, 수정 diff·신규 파일 hash, FAIL/NOT_RUN 및 이유를 씁니다. 제출 경로는 강사 안내에 따르며 인증정보나 개인정보를 포함하지 않습니다.
**완료 조건:** 정상 COMPLETE, 증거 제출, 종료 확인. 실패하면 있는 로그로 원인을 설명하되 성공으로 쓰지 않습니다.

## 전체 정리: 실습 후 스스로 설명하기
1. 통신이 연결된 것과 callback이 실행되는 것은 왜 다른가?
2. Single/Multi와 Callback Group의 역할은 각각 무엇인가?
3. 긴 callback을 짧게 만드는 방법과 별도 그룹으로 나누는 방법의 차이는?
4. Race를 예방하는 lock의 범위와 Future 응답 처리 지연의 이유는?
5. 통합 로봇 장애가 발생했을 때 어느 로그부터 확인할 것인가?

평가: 미니퀴즈 5문항 10점, 실무 보고서는 예측/실행 증거/코드 변경/해석을 별도로 평가합니다. **공통 필수 경로는 180분 계획**이며 심화 활동은 선택입니다. 신규 학생 PC 설치/전체 시간 리허설/수동 UI 미검수. 기존 R11 소스·실행 검수 범위만 계승합니다.
## 공식 참고
- [ROS 2 Jazzy Executors](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html)
- [Using Callback Groups](https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html)
- [Understanding topics](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html)
- [rclpy execution and callbacks](https://docs.ros.org/en/jazzy/p/rclpy/api/execution_and_callbacks.html)
