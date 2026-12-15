# CH09 R02 훈련생용 상세 실습 워크북 — 가이드 R03
ROS 2 Executor & Concurrency Architecture | Ubuntu 24.04 / ROS 2 Jazzy | 2026-12-15
**대상:** ROS 2와 Linux 터미널이 익숙하지 않은 훈련생부터 전공자까지.
**범위:** 기존 검수된 독립 패키지 `ch09_executor_lab` 사용. Gazebo와 실제 로봇 연결 없음. 강의 R02 E01~E32와 연계하며, 이번 R03은 문서 개정 번호이지 소스 코드 신규 버전이 아니다.

## 0. 실습에서 무엇을 배우는가?
서빙 로봇의 센서 처리에 80ms가 걸리고 제어는 20ms마다 실행하고 싶다고 가정한다. 통신은 잘 되어도 실행이 늦어질 수 있다. 이 실습은 문자열 메시지와 sleep으로 해당 문제를 작게 재현한다. 실제 카메라 추론이나 모터 안전을 검증하는 것이 아니다.
- 통신 확인 → 실행 간격 측정 → 실행 구조 변경 → 공유 상태 보호 → 비동기 응답 처리 → 증거로 검증.
- 기본 과제는 모두 실행하고 설명한다. 심화 항목은 필수 완료 후 선택한다.
- 먼저 예측을 쓰고, 명령을 실행하고, 관찰한 로그를 저장하고, 원인을 설명한다. 숫자를 참조값에 맞춰 적지 않는다.

| LAB | 시간 | 강의 | 완료 증거 |
|---|---:|---|---|
| LAB00 |25분|E01~E03|빌드, 실행명 5개, 단위 테스트 3개|
| LAB01 |20분|E04~E06|Graph, echo, hz, timer JSONL|
| LAB02 |55분|E07~E21|7조건 로그, 실행 간격·중첩 분석|
| LAB03 |35분|E22~E29|Race/Lock, 서비스 3조건|
| LAB04 |25분|E20~E25|학생 코드 diff, student 결과|
| LAB05 |20분|E30~E32|보고서, 퀴즈, 미실행 기록|
| 합계 |180분|||

최초 Ubuntu/ROS 설치는 사전 준비 시간이다. 기존 R12 Gazebo 180분 실습과 이 워크북 180분을 중복 필수로 하지 않는다. 180분은 운영 계획이며 전체 리허설은 NOT_RUN이다.

### 0.1 용어부터 확인
| 용어 | 이 실습에서 의미 |
|---|---|
| Node | ROS 기능 단위. talker와 observer는 각각 별도 노드 |
| Topic | 이름 있는 데이터 통신 경로. /ch09_r02/topic |
| Message | 전달하는 데이터. std_msgs/msg/String |
| Callback | 메시지 수신, Timer 등 준비된 작업에 대응해 실행하는 함수 |
| Executor | 준비된 작업을 처리하는 실행기 |
| Thread | 실행 자원. Callback Group 하나에 고정 Thread가 배정되는 것은 아님 |
| Callback Group | 동시 실행 허용 여부를 관리하는 규칙 |
| Future | 비동기 요청의 완료/결과를 나타내는 객체 |
| JSONL | 한 줄에 JSON 객체 하나씩 기록하는 로그 형식 |
| Freshness / TTL | 이 예제에서는 수신 시각 기준 데이터의 유효 여부 / 허용 나이 |
| 20ms / 50Hz | 0.02초마다 한 번 실행하는 목표, 실제 실행 간격 보장 아님 |

### 0.2 코드 전체 지도
```text
talker.py  -- String --> /ch09_r02/topic
                             |
                      observer.py
                      listener_callback
                             |
                 (mode에 따라 sleep/Worker)
                             |
control timer --> control_callback --> events.jsonl
                                      --> metrics.py --> summary.json

race.py: 두 Python 스레드의 공유 상태 실험
service.py: 별도 server <--> client의 요청/응답
student_task.py: 학생이 수정할 Group 설계 과제
```
이 그림은 교육용 데이터·실행 구조이다. Executor는 Topic을 대신하는 통신 채널이 아니다. observer의 Timer는 센서 수신 때만 호출되는 함수가 아니라 독립적으로 준비되는 작업이다.

---

## LAB00 — 환경 준비, 클론, 빌드 (25분)
### 00-1. 어떤 창에 입력해야 하는가?
Windows PowerShell에서 아래 명령으로 WSL 배포판을 확인한다.
```powershell
wsl --list --verbose
```
Ubuntu 24.04 배포판이 있고 VERSION 2인지 확인. 배포판 이름은 PC마다 다르다. Windows에서 실행할 명령은 위 한 줄뿐이다. 아래부터 Ubuntu Bash에서 실행한다. Ubuntu가 설치되지 않았다면 [WSL 공식 설치](https://learn.microsoft.com/windows/wsl/install), Jazzy가 없다면 [Jazzy Ubuntu 설치](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)를 사전 과제로 완료한다. 기존 배포판 삭제/재설치 금지.

터미널 A/B/C는 서로 다른 Ubuntu 셸이다. 탭을 새로 열고 같은 배포판인지 확인한다. 프롬프트의 사용자명, 호스트명, 달러 기호는 입력하지 않는다. 명령이 끝나면 프롬프트가 돌아온다. 계속 동작하는 talker/server/echo/hz는 정상적으로 프롬프트가 돌아오지 않으므로 다른 터미널에서 작업한다. 종료할 때는 해당 창에서 Ctrl+C. 터미널 창을 닫는 대신 정상 종료를 우선한다.

```bash
cat /etc/os-release
uname -r
python3 --version
test -f /opt/ros/jazzy/setup.bash && echo JAZZY_SETUP_EXISTS
```
Ubuntu VERSION_ID="24.04", Jazzy setup 파일 존재를 확인한다. 다른 배포판이면 이 워크북 환경과 다르다. 파일이 없으면 다음 빌드를 하지 않는다.

### 00-2. 최초 1회: 필수 패키지
```bash
sudo apt update
sudo apt install -y git nano python3-colcon-common-extensions \
    ros-jazzy-example-interfaces ros-jazzy-std-msgs
source /opt/ros/jazzy/setup.bash
echo "$ROS_DISTRO"
command -v colcon
command -v ros2
```
sudo 비밀번호 입력 중 문자가 표시되지 않는 것은 정상이다. ROS_DISTRO는 jazzy. 패키지 설치가 실패하면 오류 원문을 강사에게 전달하고 중단한다. 기존 apt 저장소를 임의 변경하지 않는다. ROS setup은 현재 셸에만 적용된다. 다른 작업공간을 자동 source하는 .bashrc가 있다면 새 깨끗한 셸에서 Jazzy와 이 실습만 source한다.

### 00-3. 최초 1회: Git clone
```bash
mkdir -p ~/ch09_r02_ws/src
cd ~/ch09_r02_ws/src
git clone --branch main https://github.com/silverbjin/ROS2_Executor_Lab.git
cd ROS2_Executor_Lab
git status --short
git rev-parse HEAD
ls student/ch09/executor_r02
```
mkdir -p는 폴더 생성, cd는 이동, git clone은 원격 소스 복제, rev-parse는 현재 기준 커밋 식별자 확인이다. 이미 같은 폴더가 있으면 clone을 반복하지 않는다. 기존 작업을 확인하고 강사와 기준 SHA를 일치시킨다. 수정 내용이 있으면 reset/checkout으로 덮어쓰지 않는다. 새 복제본을 사용하거나 기존 변경사항을 별도 보존한다.

이번 문서는 검수 기준 main `e145b5f6481199f8a804d50b44eeb51808463a69`의 코드에 대응한다. 문서만 개정된 이후 main SHA는 다를 수 있으므로 자신이 실제로 clone한 SHA를 제출한다. 강사가 특정 SHA를 지정한 경우 별도 깨끗한 clone에서만 git checkout --detach로 맞춘다.

### 00-4. 결과 폴더 준비와 빌드
다음 블록을 동일 Ubuntu 터미널에서 실행한다. 매 수업/재검수 세션에 한 번 새 결과 폴더를 만든다. 기존 결과는 덮어쓰지 않는다.
```bash
export WS="$HOME/ch09_r02_ws"
export REPO="$WS/src/ROS2_Executor_Lab"
export LAB="$REPO/student/ch09/executor_r02"
export RUN="$(mktemp -d "$HOME/ch09-r02-results.XXXXXX")"
printf '%s\n' "$RUN" > "$WS/.ch09_run_path"
git -C "$REPO" rev-parse HEAD | tee "$RUN/source_sha.txt"
git -C "$REPO" status --short | tee "$RUN/source_status.txt"
source /opt/ros/jazzy/setup.bash
cd "$WS"
colcon build --base-paths "$LAB/ch09_executor_lab" \
  --packages-select ch09_executor_lab --symlink-install \
  2>&1 | tee "$RUN/build.log"
echo "BUILD_EXIT=${PIPESTATUS[0]}"
```
빌드 종료 코드 0과 Summary: 1 package finished를 확인한 다음 진행한다. tee는 화면 출력과 파일 저장을 동시에 한다. PIPESTATUS[0]은 직전 파이프라인의 첫 명령 종료 코드이므로 다른 명령보다 먼저 읽는다. colcon은 지정한 패키지를 설치 공간에 등록한다. --symlink-install은 개발 작업을 쉽게 하지만 코드 수정 후 아래 빌드 절차를 다시 수행한다.
```bash
source "$WS/install/setup.bash"
ros2 pkg prefix ch09_executor_lab
ros2 pkg executables ch09_executor_lab | tee "$RUN/executables.txt"
cd "$LAB/ch09_executor_lab"
python3 -m unittest discover -s test -v 2>&1 | tee "$RUN/unit_tests.log"
echo "TEST_EXIT=${PIPESTATUS[0]}"
```
예상: prefix가 이번 workspace install 경로 아래이며 다음 실행명이 표시된다.
```text
ch09_executor_lab client
ch09_executor_lab observer
ch09_executor_lab race
ch09_executor_lab server
ch09_executor_lab talker
```
단위 테스트는 test_empty, test_metrics, test_race 3개, OK 및 exit 0을 확인한다. 이는 Python 계측·상태 실험 검증이지 DDS 통신 검증이 아니다.

### 00-5. 모든 터미널 A/B/C 공통 설정 (새 창마다)
```bash
export WS="$HOME/ch09_r02_ws"
export REPO="$WS/src/ROS2_Executor_Lab"
export LAB="$REPO/student/ch09/executor_r02"
export RUN="$(cat "$WS/.ch09_run_path")"
source /opt/ros/jazzy/setup.bash
source "$WS/install/setup.bash"
# 73은 예시. 강사가 지정한 동일 값으로 A/B/C 모두 변경
export ROS_DOMAIN_ID=73
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_STATIC_PEERS
printf 'ROS=%s DOMAIN=%s DISCOVERY=%s\n' "$ROS_DISTRO" "$ROS_DOMAIN_ID" "$ROS_AUTOMATIC_DISCOVERY_RANGE"
printf 'RUN=%s\n' "$RUN"
ros2 pkg prefix ch09_executor_lab
```
같은 PC/WSL 내부의 DDS 실습을 가정한다. LOCALHOST는 탐색 범위를 로컬로 제한한다. rmw_zenoh는 이 환경변수를 지원하지 않으므로 해당 환경이면 강사와 확인한다. 서로 다른 도메인의 노드는 일반적으로 만나지 않는다. A/B/C의 DOMAIN 및 RUN 값이 같은지 확인한다. .bashrc에 영구 설정하지 않는다. 이 실습 중 기존 Gazebo나 다른 Ch09 데모는 동시에 실행하지 않는다.
**완료 조건:** SHA, build.log, executables.txt, unit_tests.log 저장. echo BUILD_EXIT/TEST_EXIT 0. RUN 경로를 기억한다.

---

## LAB01 — 통신과 Callback 실행은 다르다 (20분)
관련 장표 E04~E06. 예측: 발행자를 종료하면 구독자도 종료될까? Timer는 메시지가 도착할 때만 실행될까?

### 01-1. Publisher 시작
터미널 A (공통 설정 후):
```bash
ros2 run ch09_executor_lab talker --period 0.5
```
이 코드는 콘솔에 메시지를 매번 출력하지 않는다. 프롬프트가 돌아오지 않는 것만으로 오류라고 판단하지 않는다. 터미널 B에서 메시지 도착을 확인한다.
```bash
ros2 topic echo /ch09_r02/topic | tee "$RUN/graph_echo.log"
```
예상 출력 형식(숫자는 실행 시점마다 다름):
```text
data: 'Hello World: 3'
---
data: 'Hello World: 4'
---
```
최소 3개 메시지를 관찰한다. Publisher는 문자열 데이터만 발행하며 Subscriber의 Python 함수를 직접 호출하지 않는다.

터미널 C (B는 실행 유지):
```bash
ros2 node list --no-daemon --spin-time 2 | tee "$RUN/graph_nodes.txt"
ros2 topic list -t --no-daemon --spin-time 2 | tee "$RUN/graph_topics.txt"
ros2 topic info /ch09_r02/topic -v --no-daemon --spin-time 5 | tee "$RUN/graph_info.txt"
ros2 topic hz /ch09_r02/topic | tee "$RUN/graph_hz.log"
```
talker 노드 /ch09_r02_talker 및 /ch09_r02/topic을 찾는다. CLI 구독 노드 이름은 환경에 따라 다르다. topic list -t에서 String 타입을 확인하고 topic info에서 publisher/subscriber 수 및 QoS 정보를 확인한다. QoS 출력 중 History(Depth)가 UNKNOWN일 수 있다. --no-daemon은 기존 CLI daemon을 이용하지 않고 직접 탐색하며, --spin-time은 탐색 정보를 얻기 위한 대기 관련 옵션이다. 이 옵션이 Callback 실행시간을 제어하는 것은 아니다. Unknown topic이 나오더라도 echo가 수신된다면 통신 전체를 실패로 단정하지 않는다. A가 살아 있는지 확인하고 잠시 후 info를 다시 실행한다. 반복 실패 시 출력과 echo 증거를 보존하고 해당 CLI 조회만 FAIL로 기록한다. hz 출력은 약 2Hz가 목표(0.5초당 한 번), 오차는 있을 수 있다. hz는 CLI가 받은 메시지 빈도이며 제어 Callback 주기가 아니다. C의 hz만 Ctrl+C. A의 talker를 Ctrl+C 하고 B의 echo가 살아 있으면서 신규 메시지가 멈추는지 관찰한다. C에서 node/topic 목록을 다시 저장하고 B를 Ctrl+C 한다.
```bash
ros2 node list --no-daemon --spin-time 2 | tee "$RUN/graph_nodes_after.txt"
ros2 topic list -t --no-daemon --spin-time 2 | tee "$RUN/graph_topics_after.txt"
```
Discovery 갱신까지 지연될 수 있다. 구독자가 남아 있으면 Topic 이름이 유지될 수 있으므로 Topic이 사라져야만 성공이라는 조건을 두지 않는다.

선택: WSLg와 rqt_graph가 이미 설치된 경우 A를 다시 실행하고 B에서 echo를 유지한 채 C에서 rqt_graph를 실행한다. 노드와 Topic 연결을 관찰하고 종료한다. GUI 설치/실행 문제는 CLI 과제 합격과 분리한다. Graph는 Callback 실행 순서나 지연을 보여주지 않는다.

### 01-2. 기존 코드에 Timer가 등록된 위치 읽기
```bash
cd "$LAB/ch09_executor_lab/ch09_executor_lab"
grep -nE 'class |create_publisher|create_timer|timer_callback|publish\(' talker.py
grep -nE 'create_subscription|create_timer|control_callback|listener_callback' observer.py
```
파일을 nano로 읽거나 VS Code가 설치된 경우 열어본다. 이 단계에서는 수정하지 않는다.

| 실제 코드 | 의미 |
|---|---|
| talker의 create_publisher(String, '/ch09_r02/topic', 10) | 타입·토픽·QoS depth 지정 |
| talker의 create_timer(period, self.timer_callback) | 주기 작업 등록 |
| self.pub.publish(msg) | 메시지 전달 |
| observer의 create_subscription(...) | 메시지 수신 시 처리할 함수 등록 |
| observer의 create_timer(period, self.control_callback, ...) | 독립적인 제어 타이머 등록 |

10은 QoS history depth 인자이지 10Hz가 아니다. Timer의 period는 초 단위. create_timer는 전용 Python Thread를 생성하는 명령이 아니다. 실제 실행은 Executor와 Group에 의해 처리된다.

### 01-3. 50Hz 목표 Timer를 실제 실행
A: `ros2 run ch09_executor_lab talker --period 0.05` (실습용 센서 목표 20Hz).
B:
```bash
ros2 run ch09_executor_lab observer --mode timer --seconds 5 \
  --control-period 0.02 --out "$RUN/timer_basic.jsonl" \
  2>&1 | tee "$RUN/timer_basic.log"
echo "OBSERVER_EXIT=${PIPESTATUS[0]}"
cat "$RUN/timer_basic.summary.json"
head -n 6 "$RUN/timer_basic.jsonl"
```
observer는 publisher discovery를 최대 5초 기다린 뒤 관찰 루프를 실행하고 자동 종료한다. timer 모드에서는 센서 Callback에 sleep이 없다. control_count와 sensor_completed가 양수인지, 간격이 기록되었는지 확인한다. 관찰 5초에서 250회/100회는 목표 주기에 따른 산술 예시일 뿐 보장된 횟수가 아니다. shutdown까지 진행 중인 작업이 포함될 수 있다. A Ctrl+C.

**제출:** graph_*.txt/log, timer_basic.*. 통신이 정상이라는 증거 1개와 제어 실행이 정상이라는 증거 1개를 별도로 설명한다.

---

## LAB02 — Blocking, Worker, Callback Group 비교 (55분)
관련 장표 E07~E21. 이 실습의 핵심은 지연을 느끼는 것이 아니라 **원인과 증거를 연결하는 것**이다.
### 02-1. 실행 전 조건 비교와 예측
| mode | Executor | 센서 지연 모사 | Group/실행 경계 |
|---|---|---|---|
| timer | Single | 없음 | 기본 그룹 |
| single | Single | 80ms | 기본 그룹 |
| short | Single | 없음 | 기본 그룹(부하 제거 대조) |
| worker | Single + 별도 Worker | Worker에서 80ms | ROS Callback은 짧게 요청 전달 |
| default | Multi 4 | 80ms | 센서/제어가 같은 기본 그룹 |
| split | Multi 4 | 80ms | 센서/제어의 그룹 분리 |
| reentrant | Multi 4 | 80ms | 센서는 재진입, 제어는 상호 배타 |

실험 변수는 실행기, 그룹 및 처리 방식이다. 발행 목표 50ms, 제어 목표 20ms, 지연 80ms, 관찰시간 5초를 고정한다. timer와 short는 현재 구현에서 모두 sleep을 하지 않는 대조군이므로 별도 성능 개선 단계로 과장하지 않는다.
각 행에서 긴 간격 가능 여부, sensor와 control 중첩 여부를 실행 전 자신의 말로 예측한다.

### 02-2. Blocking 한 조건을 손으로 실행
A: `ros2 run ch09_executor_lab talker --period 0.05`
B:
```bash
ros2 run ch09_executor_lab observer --mode single --delay 0.08 \
  --control-period 0.02 --seconds 5 --out "$RUN/single_manual.jsonl" \
  2>&1 | tee "$RUN/single_manual.log"
echo "SINGLE_EXIT=${PIPESTATUS[0]}"
cat "$RUN/single_manual.summary.json"
```
A를 Ctrl+C 한다. observer.py의 listener_callback은 sensor_start 기록 후 sleep을 하고 sensor_end를 기록한다. time.sleep은 CPU 연산 성능을 측정하는 함수가 아니라 대기 시간을 모사한다. 단일 Executor에서는 센서 Callback이 반환될 때까지 같은 실행기의 다른 Callback 실행이 지연된다.
그 결과 최대 제어 간격이 목표 20ms보다 커질 수 있다. 모든 간격이 정확히 80ms가 되는 것은 아니다. 타이머 실행 순서, DDS 도착, 시스템 부하에 따라 값은 달라진다.

### 02-3. 동일 조건으로 7모드 실행
A/B의 이전 실행을 모두 종료했는지 확인한다. C 하나만 사용한다. run_matrix.sh는 각 모드마다 별도 talker 프로세스를 시작하고 observer를 실행한 뒤 해당 talker를 정리한다. 실행 중 외부 talker를 추가로 켜지 않는다.
```bash
mkdir -p "$RUN/matrix"
CH09_SECONDS=5 bash "$LAB/run_matrix.sh" "$RUN/matrix" \
  2>&1 | tee "$RUN/matrix_console.log"
echo "MATRIX_EXIT=${PIPESTATUS[0]}"
ls -1 "$RUN/matrix"
```
종료 코드 0을 확인한다. 각 모드에는 .jsonl, .summary.json, .log, .pub.log가 있다. 7개 summary가 모두 생성되어야 한다. 0이 아니면 runner가 해당 실패에서 중단될 수 있으므로 이후 파일이 없다고 해서 만들어내지 않는다. 상세 진단은 7절 참조. 재실행은 새 디렉터리에서 수행하여 기존 실패 증거를 보존한다.
```bash
cat "$RUN/matrix/single.summary.json"
cat "$RUN/matrix/default.summary.json"
cat "$RUN/matrix/split.summary.json"
```

### 02-4. JSONL을 읽는 법
```bash
head -n 12 "$RUN/matrix/split.jsonl"
grep '"event": "sensor_start"' "$RUN/matrix/split.jsonl" | head -n 3
grep '"event": "control_start"' "$RUN/matrix/split.jsonl" | head -n 3
```
다음은 이해를 위한 가상 로그(실측 아님)이다.
```json
{"event":"sensor_start","t_ns":1000000000,"id":7,"thread":101}
{"event":"control_start","t_ns":1020000000,"id":-1,"thread":202}
{"event":"control_end","t_ns":1020100000,"id":-1,"thread":202}
{"event":"control_start","t_ns":1040000000,"id":-1,"thread":202}
{"event":"sensor_end","t_ns":1080000000,"id":7,"thread":101}
```
- event: 어떤 기록인지. start/end는 함수의 계측 지점.
- t_ns: perf_counter_ns() 단조 시계 값. 날짜/벽시계가 아니며 같은 실행 내 차이를 계산.
- id: observer 내부 센서 작업 번호. 발행자의 Hello World 숫자와 동일하다고 가정하지 않는다. 제어 기록 등은 -1.
- thread: Python 스레드 식별값. 다른 실행과 비교하거나 Callback Group의 ID로 해석하지 않는다.
예시에서 제어 시작 간격은 (1,040,000,000 - 1,020,000,000)/1,000,000 = 20ms. 센서 작업 구간 안에 제어 시작이 있으므로 sensor/control 중첩 관찰 증거가 된다. 시작 시각 간격은 Callback 실행시간이나 센서→모터 end-to-end 지연과 다르다.

### 02-5. summary 필드 해설
| 필드 | 읽는 방법 |
|---|---|
| control_count | control_start 기록 수 |
| sensor_completed | 동일 id의 sensor_start/end가 모두 있는 구간 수 |
| max_control_gap_ms | 정렬한 연속 control_start 사이 최대 간격 |
| median_control_gap_ms | 같은 간격들의 중앙값 |
| sensor_windows_with_control | 구간 내부에 control_start가 한 번 이상 있는 센서 구간 수. 제어 횟수가 아님 |
| sensor_overlap_pairs | 양의 시간으로 겹친 센서 구간 쌍 수. 메시지 개수나 스레드 개수가 아님 |
| worker_coalesced | Worker가 가져가기 전 대기 요청을 새 요청으로 덮어쓴 횟수 |
| delay_s / control_period_s | 설정한 모사 지연 / 목표 제어 주기(초) |

max/median이 null이면 충분한 간격 표본이 없다는 의미. max만으로 주기 안정성을 결론짓지 말고 중앙값과 표본 수, 관찰시간을 함께 본다. 로그 저장은 최대 20,000 이벤트의 deque이므로 설정 범위를 벗어난 장기 계측에 일반화하지 않는다.

Python으로 자신의 로그에서 비교표와 최대 간격을 다시 계산한다. 표준 라이브러리만 사용한다. C에서 실행.
```bash
python3 - "$RUN/matrix" <<'PY' | tee "$RUN/metrics_check.txt"
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
modes = ['timer','single','short','worker','default','split','reentrant']
print('mode | controls | sensors | max_ms | median_ms | overlap_windows | pairs | coalesced')
for mode in modes:
    p = root / (mode + '.summary.json')
    if not p.exists():
        print(mode, 'MISSING')
        continue
    s = json.loads(p.read_text())
    print(mode, s['control_count'], s['sensor_completed'],
          s['max_control_gap_ms'], s['median_control_gap_ms'],
          s['sensor_windows_with_control'], s['sensor_overlap_pairs'],
          s['worker_coalesced'], sep=' | ')
    events = [json.loads(x) for x in (root / (mode + '.jsonl')).read_text().splitlines()]
    starts = sorted(x['t_ns'] for x in events if x['event']=='control_start')
    gaps = [(b-a)/1_000_000 for a,b in zip(starts, starts[1:])]
    calculated = max(gaps) if gaps else None
    print('  recomputed max:', calculated,
          'matches summary:', calculated == s['max_control_gap_ms'])
PY
```
matches summary: True는 계측 결과의 재계산 일치이지 해당 실행 구조가 요구사항을 만족했다는 뜻이 아니다. MISSING, null, 실행 실패는 별도로 기록한다.

### 02-6. 다섯 가지 실무 질문과 코드 연결
소스 위치 확인:
```bash
cd "$LAB/ch09_executor_lab/ch09_executor_lab"
grep -nE 'def (listener_callback|worker_loop|control_callback|event|finish|main)|time.sleep|MultiThreadedExecutor|SingleThreadedExecutor|callback_group|coalesced|350_000_000' observer.py
grep -nE 'def summarize|gaps|windows|pairs' metrics.py
```
**Single vs Short (E07~11):** 긴 작업을 없애면 지연이 줄어들 수 있지만 실제 제품에서는 필요한 인지 기능을 삭제할 수 없다. Short는 부하 제거 대조군이다. 두 결과의 max, median, control_count를 비교하고 실제 서비스에서 무엇을 보존해야 할지 적는다.
**Worker (E12~15):** 센서 Callback은 요청을 pending에 기록하고 wake.set()으로 별도 Worker에게 알린다. Worker가 요청을 가져가 stop.wait(delay)로 처리 시간을 모사하고 result에 저장한다. 독립 제어 Timer는 결과가 존재하고 수신 기준 나이가 350ms 이하이면 fresh, 아니면 stale을 기록한다. 실제 제동 명령은 없다. 350ms는 교육용 예시이다. pending에는 최신 미처리 요청 하나만 남으며 coalesced는 그 덮어쓰기 횟수이다. 이는 DDS의 모든 유실을 측정한 값이 아니다.
```bash
python3 - "$RUN/matrix/worker.jsonl" <<'PY' | tee "$RUN/worker_event_counts.txt"
import json, sys
from collections import Counter
events = [json.loads(x) for x in open(sys.argv[1])]
counts = Counter(x['event'] for x in events)
for name in ('sensor_start','sensor_end','worker_start','worker_end','control_start','fresh','stale'):
    print(name, counts[name])
PY
```
Worker에서 sensor_windows_with_control이 0인 것은 ROS 센서 전달 Callback이 짧기 때문일 수 있다. 실제 무거운 처리 구간은 worker_start/end로 구분한다. fresh/stale은 제어 판단 기록이지 물리 안전 인증이 아니다. Python GIL 및 CPU 연산·공유 자원 경합으로 실제 추론 처리량은 다를 수 있다.

**Multi Default vs Split (E16~21):** 스레드 수가 같아도 Group의 실행 허용 규칙이 다르다. 두 조건의 sensor_windows_with_control을 확인한다. 같은 상호 배타 그룹은 동시 실행이 제한되며 다른 그룹은 가용 스레드가 있다면 동시 실행 가능하다. Group마다 고정된 스레드가 할당되지 않는다.

**Reentrant (E19~21):** 동일 센서 작업의 여러 인스턴스가 겹칠 수 있다. sensor_overlap_pairs를 확인하고 왜 공유 상태 보호를 검토해야 하는지 쓴다. 겹침이 없다면 발행 간격, 작업시간, 스레드 상황을 확인한다. Reentrant가 Split보다 빨라야 한다는 합격 조건은 없다.

**계측 해석 (E09/E21):** 목표 20ms 대비 관측 최대/중앙값, 중첩, 표본 수를 함께 해석한다. 예컨대 최대 간격 감소율은 (기준-개선)/기준×100이며 기준과 개선은 같은 지표·조건이어야 한다. 절대 숫자를 고정된 합격 기준으로 삼지 않는다.

### 02-7. 기존 검수값과 나의 값 비교
다음은 [R02 Owner 실측 기록](RUNTIME_QA_KO.md)의 2026-12-15 단회 참조값이다. 발행 50ms/모사 80ms/제어 20ms, 관찰 3초(학생 기본 5초). 소수 둘째 자리 반올림. 본인 결과를 대신하지 않는다.
| 조건 | 최대 간격(ms) | 제어 수 | 센서 완료 | 센서 중 제어 | 센서 중첩 쌍 |
|---|---:|---:|---:|---:|---:|
| timer |20.72|151|62|0|0|
| single |88.44|39|37|0|0|
| short |20.41|151|62|0|0|
| worker |20.32|151|63|0|0|
| default |111.75|35|33|0|0|
| split |45.82|149|33|33|0|
| reentrant |98.05|143|62|61|74|
Worker coalesced 25회. Reentrant의 최대 간격이 Split보다 컸지만 중앙값은 약 20ms였다. 동시성을 많이 허용할수록 최대 지연이 항상 감소하는 것이 아님을 관찰한 사례이지 특정 원인이 입증된 것은 아니다.
기존 D05 91.21/23.99ms와 D06/D07 546.90/58.04/535.20/73.02/67.78ms는 [R12](../STUDENT_LAB_GUIDE_KO.md)의 다른 실험이다. 신규 observer의 control_start 간격과 기존 publish-after 기록 간격을 동일 지표로 합치지 않는다.

**완료 조건:** 7모드 결과 파일, 최대 간격 재계산, Single/Short 및 Default/Split 비교 설명, Worker와 Reentrant 위험 설명. 실행은 완료했으나 동시성 관찰이 기대와 다르면 차이를 기록하고 FAIL/추가 검토로 표시한다. 반복 실행 결과를 선택적으로 숨기지 않는다.
**선택 심화:** 관찰시간이나 발행 간격·delay 중 하나만 바꿔 별도 결과 폴더에서 동일 조건끼리 비교한다. 입력 허용 범위는 --help 및 observer.py에서 확인한다. 측정 조건을 반드시 기록한다.

---

## LAB03 — 공유 상태와 서비스 응답 처리 (35분)
관련 E22~E29. 먼저 모든 talker/observer가 종료됐는지 확인한다.
### 03-1. Race / Lock
C:
```bash
ros2 run ch09_executor_lab race --mode race 2>&1 | tee "$RUN/race.log"
echo "RACE_EXIT=${PIPESTATUS[0]}"
ros2 run ch09_executor_lab race --mode lock 2>&1 | tee "$RUN/lock.log"
echo "LOCK_EXIT=${PIPESTATUS[0]}"
```
예상 출력(기존 실제 QA와 일치):
```text
{"mode": "race", "state": [1, 10]}
{"mode": "lock", "state": [2, 20]}
```
공유 상태는 처리 횟수 n과 합계 total의 쌍이다. 작업 하나가 (n+1,total+10)을 적용한다. 보호가 없다면 둘 다 초기 (0,0)을 읽고, 각각 (1,10)을 기록하므로 갱신 하나를 잃는다. race.py는 Barrier로 두 읽기 시점을 통제한다. Lock 모드는 읽기·계산·쓰기 전체를 with lock으로 감싼다. 서로 다른 접근자도 동일 Lock을 사용해야 한다. 이 실험은 Python 스레드의 결정적 순서 모사이며 실제 ROS Callback Group 동작을 측정한 것은 아니다.
```bash
nl -ba "$LAB/ch09_executor_lab/ch09_executor_lab/race.py"
```
Barrier가 wait하는 위치, Lock 범위를 찾는다. 두 스레드 실행을 시간 순서로 그리고 임계 구역을 표시한다. 단순히 '멀티스레드는 위험하다'가 아니라 어떤 데이터에 어떤 동시 접근이 발생했는지 설명한다.

### 03-2. 서버를 준비하고 서비스 이름 확인
A:
```bash
ros2 run ch09_executor_lab server 2>&1 | tee "$RUN/server.log"
```
C:
```bash
ros2 service list -t --no-daemon --spin-time 2 | tee "$RUN/services.txt"
grep -F '/ch09_r02/add_two_ints' "$RUN/services.txt" | tee "$RUN/service_type.txt"
```
서비스 이름 /ch09_r02/add_two_ints, 타입 example_interfaces/srv/AddTwoInts를 확인한다. 보이지 않으면 Discovery와 Domain 설정을 확인한다. 서버는 요청을 받을 때까지 조용할 수 있다.

### 03-3. 세 가지 Client 모드 실행
A의 서버를 유지하면서 B에서 각각 순서대로 실행한다.
```bash
ros2 run ch09_executor_lab client --mode external 2>&1 | tee "$RUN/service_external.log"
echo "EXTERNAL_EXIT=${PIPESTATUS[0]}"
ros2 run ch09_executor_lab client --mode blocking 2>&1 | tee "$RUN/service_blocking.log"
echo "BLOCKING_EXIT=${PIPESTATUS[0]}"
ros2 run ch09_executor_lab client --mode async 2>&1 | tee "$RUN/service_async.log"
echo "ASYNC_EXIT=${PIPESTATUS[0]}"
```
각 요청은 2+3을 계산한다. 예상 Client 출력(Owner QA에서 관찰):
```text
external: future_done 5

blocking:
request_sent
blocking_wait_end False
callback_return
future_done 5

async:
request_sent
callback_return
future_done 5
```
external: call_async 후 Timer Callback 밖에서 ex.spin_until_future_complete로 작업을 처리하며 결과를 확인.
blocking: Timer와 Client가 기본 상호 배타 그룹에 속한다. Timer가 요청을 보낸 뒤 done.wait(.6)으로 대기하면 응답 처리 실행 자격이 제한된다. False는 0.6초 내 Event가 설정되지 않았음을 의미한다. Timer가 반환하면 Future 처리 기회가 생긴다. 서버 실패라는 의미가 아니다.
async: Timer가 요청을 보낸 뒤 완료 Callback을 등록하고 즉시 반환한다. Future 처리 기회가 생긴다. 실무에서는 중복 요청, timeout, 예외 및 상태 동기화도 설계한다.
서버와 Client의 출력은 별도 프로세스 로그이며 단일 시계로 정밀 비교한 증거가 아니다. blocking은 제한시간 실험으로 무한 교착을 실행하지 않는다. `spin_once(timeout_sec=.05)`는 실행할 작업을 기다리는 제한 관련 인자이며 이미 시작된 Callback을 50ms에 강제 중단하는 기능이 아니다.

```bash
grep -nE 'wait_for_service|call_async|spin_until_future_complete|add_done_callback|done.wait|timer.cancel|spin_once|future_done' \
  "$LAB/ch09_executor_lab/ch09_executor_lab/service.py"
```
각 키워드의 역할을 파일에서 직접 찾는다. Timer cancel은 이 예제에서 요청을 한 번만 발생시키기 위한 설계다. A에서 Ctrl+C. 
**완료 조건:** 두 Race 결과, 서비스 타입, Client 로그 3개 및 서버 로그, blocking과 async의 차이 설명. 비정상 결과가 나오면 실제 로그를 제출한다.

---

## LAB04 — 직접 코드를 수정하여 동시성 설계 (25분)
관련 E20~25. 기존 참조 구현은 수정하지 않고 학생용 TODO 파일만 수정한다. 이 과제는 문법 암기보다 실행 구조 선택의 이유와 결과 검증을 평가한다.

### 04-1. 안전한 작업 브랜치와 수정 파일 확인
모든 실습 프로세스를 종료하고 C에서 실행.
```bash
cd "$REPO"
git status --short
git switch -c "student/ch09-r02-work-$(date +%Y%m%d-%H%M%S)"
export TASK="student/ch09/executor_r02/ch09_executor_lab/ch09_executor_lab/student_task.py"
cat "$TASK"
```
이미 수정한 파일이 있으면 새 세션 시작 전에 보존한다. 공개 저장소에 학생 작업을 push하지 않는다. 최초 파일의 groups(node)는 NotImplementedError를 발생시키는 의도적 Starter다. 오류 문구에 LAB03 TODO라고 나와도 이번 워크북에서 수정 단계는 LAB04이다. 코드를 고치지 않고 실행하면 정상 완료하지 않는 것이 의도다.

### 04-2. 요구사항을 읽고 설계
groups(node)는 observer에서 호출되며 반환한 첫 번째 객체가 sensor_group, 두 번째 객체가 control_group으로 등록된다. 요구사항:
1. 센서 작업 자체의 중첩을 제한한다.
2. 제어 작업 자체의 중첩을 제한한다.
3. 센서와 제어 사이의 동시 실행을 허용한다(실제 중첩은 실행 자원에 의존).
4. 기존 observer.py, metrics.py, sleep, 주기 및 측정 코드 변경 금지.

힌트: MutuallyExclusive와 Reentrant 중 자기 중첩을 제한하는 정책은 무엇인가? 같은 그룹 객체를 반환하면 두 종류가 동시에 실행될 수 있는가? 그룹 객체의 수명은 observer 멤버에 저장된다. 관련 클래스의 import와 함수 반환 규약을 살펴보고 본인이 선택한다. 참조 모드 split은 동작 비교용으로 공개되어 있으며, 학생은 자신의 TODO 구현 및 선택 근거를 제출한다. 이 문서에는 완성 TODO 코드나 강사용 채점 정답을 별도 수록하지 않는다.
```bash
nano "$TASK"
```
nano에서 방향키로 이동하여 편집한다. 들여쓰기는 공백 4칸. Ctrl+O, Enter로 저장, Ctrl+X로 종료. Python 대소문자를 정확히 입력한다. 코드를 전부 지우기보다 기존 함수 정의와 주석을 기준으로 수정한다.
```bash
python3 -m py_compile "$TASK"
echo "SYNTAX_EXIT=$?"
git diff HEAD -- "$TASK" | tee "$RUN/student.diff"
git diff --name-only HEAD
git status --short
```
Syntax exit 0은 문법 통과이지 올바른 그룹 동작을 보장하지 않는다. 변경 대상이 TODO 파일인지 확인한다. __pycache__는 제출하지 않는다.

### 04-3. 다시 빌드 및 동일 조건 비교
```bash
cd "$WS"
colcon build --base-paths "$LAB/ch09_executor_lab" \
  --packages-select ch09_executor_lab --symlink-install \
  2>&1 | tee "$RUN/student_build.log"
echo "STUDENT_BUILD_EXIT=${PIPESTATUS[0]}"
source "$WS/install/setup.bash"
```
빌드 성공 이후 A/B 새 터미널에 공통 설정을 다시 적용한다.
A: `ros2 run ch09_executor_lab talker --period 0.05`
B:
```bash
ros2 run ch09_executor_lab observer --mode student --delay 0.08 \
  --control-period 0.02 --seconds 5 --out "$RUN/student.jsonl" \
  2>&1 | tee "$RUN/student.log"
echo "STUDENT_EXIT=${PIPESTATUS[0]}"
cat "$RUN/student.summary.json"
cat "$RUN/matrix/split.summary.json"
```
A Ctrl+C. 정상 결과 판단: exit 0, sensor_completed > 0, control_count >= 2, 센서/제어 중첩 관찰, 센서 자체 overlap pairs 0. 관찰이 없으면 실행시간/부하/그룹 구성 확인 후 다른 파일명으로 재실행한다. 제어 자체 중첩을 제한한 근거는 선택한 Group의 규칙과 코드로 설명한다. 기존 summary의 sensor_overlap_pairs는 제어 중첩 측정값이 아니다. student와 split은 동일한 설정에서 비교하지만 수치 일치를 요구하지 않는다. 공개 Starter를 고친 상태를 원격 main에 올리지 않는다.

**제출:** student.diff, student_build.log, student.jsonl, student.summary.json, student.log 및 설계 이유(동시 실행을 허용/제한하는 대상과 그 이유).
선택 심화: 동일한 결과 포맷으로 조건을 한 가지 바꾸고 왜 실행 간격이 달라졌는지 분석한다.

---

## LAB05 — 결과 해석과 제출 (20분)
### 05-1. 증거를 정리
```bash
cp -n "$LAB/RESULT_TEMPLATE_KO.md" "$RUN/RESULT.md"
nano "$RUN/RESULT.md"
find "$RUN" -maxdepth 2 -type f | sort
```
RESULT.md에 기준 SHA, 환경, 각 조건의 자기 실측값, 계산 예, 실패/미실행 및 원인 설명을 작성한다. cp -n은 기존 결과 양식을 덮어쓰지 않기 위한 옵션이다. 학생의 원본 로그·diff를 유지한다. 화면 캡처는 보조 자료일 뿐 수치를 대신하지 않는다.

### 05-2. 미니 퀴즈 (원문 E31, 각 2점/총 10점)
1. ROS 2 Node를 가장 정확하게 설명한 것은? ① 하나의 파일 ② 하나의 일을 담당하는 실행 단위 ③ 메시지의 형식 ④ 통신 채널의 이름
2. spin()이 하는 일을 한 문장으로 설명한다.
3. SingleThreadedExecutor에서 한 Callback이 2초간 sleep하면 어떻게 되는가?
4. MultiThreadedExecutor 사용 시 새로 생기는 위험과 대응 수단은?
5. 참/거짓: 하나의 프로세스에는 하나의 노드만 존재할 수 있다.
강의 내용을 참고하되 자신의 설명으로 작성한다.

### 05-3. 제출 체크
| 항목 | 제출 확인 |
|---|---|
| 설치/빌드 | source_sha.txt, build.log, executables.txt, unit_tests.log |
| Graph/Timer | graph_* 및 timer_basic.* |
| Executor | matrix/ 7조건, matrix_console.log, metrics_check.txt, worker_event_counts.txt |
| Race/Service | race.log, lock.log, 서비스 3로그, server.log |
| TODO | student.diff, student_build.log, student.jsonl, student.summary.json, student.log |
| 보고서 | RESULT.md, E31 답안, FAIL/NOT_RUN 설명 |
강사가 지정한 제출 방식으로 RUN 디렉터리를 전달한다. 선택적으로 로그 폴더 전체를 압축:
```bash
tar -czf "$RUN.tar.gz" -C "$(dirname "$RUN")" "$(basename "$RUN")"
ls -lh "$RUN.tar.gz"
```
토큰/비밀번호/개인정보가 로그에 없는지 확인한다. 실습 결과는 제출용 100점 기준 예시(실행 증거 30, 코드 변경 25, 계측 해석 25, 자기 설명 20)이며 강의 미니 퀴즈 10점은 별도 문항이다.
E30 P08 실제 서빙 로봇 적용은 기존 [R12 LAB05](../STUDENT_LAB_GUIDE_KO.md)의 취득·실행 절차를 따르는 선택 실습이다. 이 패키지는 상태 머신 운행 성공이나 실제 로봇의 안전을 주장하지 않는다.

---

## 7. 장애 해결 — 오류가 발생하면 무엇부터 확인하나?
오류를 숨기거나 다른 학생의 결과를 복사하지 않는다. 실패한 명령, 종료 코드, 출력, SHA, 환경을 기록하고 다음 단계로 넘어갈 수 있는지 판단한다.

| 증상 | 우선 진단 및 복구 |
|---|---|
| ros2: command not found | Jazzy setup 파일 존재 및 source 확인. 다른 ROS 배포판을 임의 설치하지 않는다. |
| colcon: command not found | LAB00 apt 설치 확인 |
| Package 'ch09_executor_lab' not found | 이번 workspace 빌드 성공/overlay source 및 ros2 pkg prefix 확인 |
| clone destination already exists | 기존 저장소 git status 확인. 삭제/reset 금지. 새 복제본 또는 보존 후 진행 |
| No module named rclpy | Ubuntu 시스템 Python 및 ROS setup 확인. 임의 pip 설치/가상환경 교체 금지 |
| Unknown topic (echo 수신은 정상) | A가 살아 있는지 확인하고 topic list -t와 topic info --no-daemon --spin-time 5 재시도. 탐색 조회 실패와 메시지 수신 실패를 구분. |
| Topic echo 무출력 | A talker 실행 확인, 동일 Domain/Discovery, topic info -v로 타입 및 publisher 확인 |
| NO_EVIDENCE: publisher discovery timeout | 발행자 0개일 수 있음. A/환경 재확인. 다른 Domain에서 들어오는 노드를 결과로 쓰지 않는다. |
| NO_EVIDENCE: check publisher/domain | 센서 완료 0 또는 제어 기록 2 미만. 해당 로그 실패 보존, 조건별 실행 재시도 |
| matrix 중간 종료 | matrix_console.log와 해당 모드 .pub.log/.log를 확인. 이전 talker 종료 후 새 결과 폴더에서 재실행 |
| server unavailable | 서버 A와 service list -t, Domain 확인 |
| NotImplementedError / LAB03 TODO | LAB04 student 모드의 의도된 Starter. 코드 수정·빌드 후 실행 |
| SyntaxError / IndentationError | 오류의 파일/행, 공백 4칸, 콜론·괄호 확인 후 py_compile |
| 결과값이 참조값과 다름 | 동일 조건·측정 경계·표본 수를 확인. 값 조작 금지. Reentrant 우위 보장 없음 |
| cannot use Destroyable because destruction was requested | 기존 Owner 검수에서도 종료 경고 관찰. exit 0 및 결과 확인과 무경고 종료를 분리. 비정상 종료/누락이면 FAIL. 원인 미확정 HOLD |
| rqt_graph 실행 안 됨 | GUI 선택 항목. CLI로 필수 관찰 수행; GUI는 NOT_RUN 기록 |

진단 명령:
```bash
printf 'ROS=%s DOMAIN=%s DISCOVERY=%s\n' "$ROS_DISTRO" "$ROS_DOMAIN_ID" "$ROS_AUTOMATIC_DISCOVERY_RANGE"
ros2 pkg prefix ch09_executor_lab
ros2 node list --no-daemon --spin-time 2
ros2 topic list -t --no-daemon --spin-time 2
ros2 topic info /ch09_r02/topic -v --no-daemon --spin-time 5
ros2 service list -t --no-daemon --spin-time 2
git -C "$REPO" status --short
```
Topic이 없는 상태에서 topic info 오류가 나올 수 있다. 자신의 실행 프로세스는 해당 터미널 Ctrl+C로 종료한다. 다른 ROS 사용자나 로봇의 프로세스를 pkill로 일괄 종료하지 않는다. 환경/소스 문제의 원인을 확인할 수 없으면 강사에게 증거와 함께 문의한다.

## 8. 검수 근거 및 공식 참고 자료
- [학생 데모 가이드](STUDENT_DEMO_GUIDE_KO.md): 시연용 빠른 실행 경로.
- [실제 Owner WSL2 검수](RUNTIME_QA_KO.md): 7모드 및 3서비스, TODO 적용 실행 범위 한정 통과. 3초 조건, 종료 경고 HOLD, 신규 학생 PC/GUI/전체 리허설 NOT_RUN.
- [ROS 2 Jazzy Callback Groups 공식 원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/How-To-Guides/Using-callback-groups.rst)
- [Jazzy Executors 구현](https://github.com/ros2/rclpy/blob/jazzy/rclpy/rclpy/executors.py)
- [Jazzy Dynamic Discovery 공식 원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Tutorials/Advanced/Improved-Dynamic-Discovery.rst)
- [기존 Gazebo R12 실습](../STUDENT_LAB_GUIDE_KO.md).
가이드 R03의 새 분석 블록은 기존 Owner 원본 로그에서 최대 간격 7/7 일치로 확인했으며, 새 5초 Timer 및 Async smoke 검수도 완료했다. 전체 수업 리허설은 수행하지 않았다. 상세 범위는 [개정 원장](GUIDE_R03_REVISION_KO.md) 참조.
이 문서의 예상 출력과 설명용 가상 JSONL, 기존 실측 및 자신의 실측을 구분한다. 문서 개선은 기존 실행 코드/안전 조건을 변경하지 않는다.
