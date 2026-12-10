# Ch09 V2 실습 워크북 — ROS 2 Executor와 서빙 로봇
180분 / LAB00~05 / R08 S01~49 연계. 학생용 가이드 R11; 신규 PC 및 시간 실증 전.
## 학습 목표와 운영
계산 그래프·이벤트 실행·제어 지연·동시성 문제를 실제 코드와 로그로 설명한다. 모든 학생은 같은 필수 다운로드→검사→빌드→실행→수정→재실행→제출 경로를 경험한다. 가이드형은 제공 힌트, 심화형은 추가 분석을 적용한다. 실패 시 로그를 보존하고 기존 참조 결과로 학습을 계속하되 학생 실제 실행을 PASS로 기록하지 않는다.
시뮬레이션 전용. 실물 로봇과 네트워크 연결 금지. 한 번에 한 simulator/launch. guard, TTL, 속도, timeout 수정 금지. WSL2 Ubuntu 24.04, ROS 2 Jazzy, Harmonic, WSLg/NVIDIA GPU 서버 및 software GUI 전제. OS/ROS/의존성 설치는 수업 전 완료해야 한다. 설치 목록은 신규 학생 환경에서 아직 검증되지 않았다.
## LAB00 | 클론·검사·빌드 | 35분 | S01/S47/S48
[공통 환경·클론·빌드 가이드](SETUP_KO.md)를 1-1부터 순서대로 진행한다. 사전 환경 설치는 수업 전에 완료한다. 수업 5분 사전 퀴즈(압축 해제 후 assessment/STUDENT_QUIZ_KO.md), 10분 clone/ZIP hash/추출, 10분 preflight 및 계약 테스트, 10분 native 빌드. CH09/RUNROOT 값을 기록한다. ZIP 검증, local Git 3개, 26개 테스트, ELF native_probe, 로그를 제출한다. 중간 실패 시 원인을 기록하고 강사에게 문의한다.
## LAB01 | 메시지가 안 들어온다 | 25분 | S03~12, EX01/02
5분 runner 준비, 10분 통신/Graph, 10분 구독자 추가·종료 비교.
```bash
cd "$CH09/sources/d01_d02"
python3 gazebo_demo/p07_01/run_demo.py "$RUNROOT/lab01" --software-gui
```
receipt.json checks, chatter_hz.log, nodes.log, topics.log, events.jsonl 확인. 원본 runner 종료 및 잔류 확인 후 별도 수동 세션. 모든 터미널에서 같은 환경을 설정한다. 데모 가이드에서 동일 경로를 이미 실행했다면 receipt를 재사용하고 baseline을 다시 실행하지 않는다.
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
# A, B, C 각 별도 터미널
ros2 run demo_nodes_cpp talker
ros2 run demo_nodes_cpp listener
ros2 run demo_nodes_py listener --ros-args -r __node:=listener_py
# D 관찰 터미널
ros2 node list
ros2 topic list -t
ros2 topic info /chatter -v
ros2 topic echo /chatter --once
ros2 topic hz /chatter
# hz 종료 후 별도 실행
rqt_graph
```
예상: I heard, /chatter pub1/sub2(관측 도구 제외), C 종료 후 1/1, A 종료 후 listener는 남되 새 메시지 없음. Ctrl+C로 자기 노드 종료. Audit 포함 runner 수와 수동 세션 수 구분. rqt 종료 -11 기존 HOLD 보존. 심화: type/QoS/domain 가설. 제출: 전후 Graph/CLI와 receipt, 이유.
## LAB02 | 센서 데이터는 있지만 Callback 0 | 20분 | S13~20
```bash
cd "$CH09/sources/d03_d09"
LP_NUM_THREADS=2 python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d03" --software-gui --stages d03
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d04" --software-gui --stages d04
```
D03은 software GUI 렌더러 스레드를 LP_NUM_THREADS=2로 제한한다. 기존 R10의 기본 GUI 조건은 2회 장애물 도달 제한시간 실패, LP2 조건은 1회 합격했다. 안전 guard/TTL/속도/9초 검수 제한 변경 없음. 원인 단정 또는 신규 PC 보장 아님. D03 구독 제거→freshness 정지→복구; D04 audit만 등록 vs passive 추가. lab02-d03/sensor/d03 및 lab02-d04/stationary/d04 events.jsonl, summary.json, receipt.json. 기존 참조 D03 정착 326.50ms, D04 0→3, 빈 spin_once .1s 약100.29ms. 학생 수치와 구별. 별도 교육용 시뮬레이터에서만 ros2 topic echo /scan --once, ros2 topic hz /scan 관찰; 기존 runner에 관측 부하 추가 금지. 미실행은 기록. D05 참조 직접/worker 91.21→23.99ms, count40→160, coalesced31; 80ms sleep 모사(실제 AI 아님). 심화: timeout은 readiness 대기, callback 실행 제한 아님. 제출: no_spin/with_spin, D03 이벤트 및 정지 경계.
## LAB03 | 제어 간격 지연 | 40분 | S18~33, EX03/04
예측5/기준 실행15/수정·재실행15/해석5분.
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03" --software-gui --stages d06-single d06-short d07-default d07-split d07-reentrant
python3 "$CH09/exercises/analyze_lab03.py" "$RUNROOT/lab03/stationary"
mkdir -p "$RUNROOT/exercises"
cp "$CH09/exercises/student_impl.py" "$RUNROOT/exercises/student_impl.py"
# nano "$RUNROOT/exercises/student_impl.py" 실행 후 scan_group(node, mode), scan_delay(delay) TODO 구현
# Ctrl+O, Enter, Ctrl+X로 저장/종료 (다른 편집기 사용 가능)
git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab03-copy"
python3 "$CH09/apply_stationary_exercise.py" "$RUNROOT/lab03-copy" "$RUNROOT/exercises/student_impl.py"
cd "$RUNROOT/lab03-copy"
git diff > "$RUNROOT/lab03.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab03-student.sha256"
python3 -m compileall -q gazebo_demo
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03-modified" --software-gui --stages d06-short d07-split
```
힌트: mode 기본/새 MutuallyExclusive/Reentrant, delay=0이면 sleep 생략. update_pair는 LAB04까지 미구현 가능, D08 실행 금지. d06_d07.py, zero only. 기존 조건별 1회 참조:
|조건|max gap ms|control count|control overlap/4|scan pair|
|---|---:|---:|---:|---:|
|Single|530.45|30|0|0|
|Short|59.23|66|0|0|
|Multi default|520.18|30|0|0|
|Split|65.54|66|4|0|
|Reentrant|60.86|66|4|4|
목표50ms 보장 아님. D06 0.5s/50ms와 P05 2s/20ms 구별. 원본 시작/종료/tid 및 엄격한 내부 중첩, gap(연속 publish-after), count, 두 해결안 설명, diff·새 파일 해시·receipt 제출. 심화: Notebook/표준 Python 분석, group과 thread 1:1 아님.
## LAB04 | 공유 상태 갱신 손실·서비스 대기 | 25분 | S34~41
기준10/수정10/해석5분.
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04" --software-gui --stages d08-race d08-lock d09-blocking d09-async
# nano "$RUNROOT/exercises/student_impl.py" 실행 후 update_pair(state) 구현, 저장
git clone --local "$CH09/sources/d03_d09" "$RUNROOT/lab04-copy"
python3 "$CH09/apply_stationary_exercise.py" "$RUNROOT/lab04-copy" "$RUNROOT/exercises/student_impl.py"
cd "$RUNROOT/lab04-copy"
git diff > "$RUNROOT/lab04.diff"
sha256sum gazebo_demo/p07/student_impl.py > "$RUNROOT/lab04-student.sha256"
python3 -m compileall -q gazebo_demo
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04-modified" --software-gui --stages d08-race d08-lock
```
힌트: 두 필드 증가, lock은 호출자 d08.py에서 보호. 기준 race (1,10), lock(2,20). D09 server_return→blocking timeout(.6s)→callback_return→future_done, async는 callback 반환 후 완료. 무한 교착 아님. external variant 별도 분석 선택, 시작/종료 경계가 달라 latency 단순 배수 금지. 제출: 상태·이벤트 순서·timeout·diff·학생 해석.
## LAB05 | 통합 운행 장애 분석 | 35분 | S42~49
구조/명령10, 실행15, 퀴즈·제출10분.
```bash
cd "$CH09/sources/p08"
python3 -m gazebo_demo.p08.run_owner "$RUNROOT/lab05" --table T01 --scenario normal --diagnostic --light-visual --compact-gui --loopback-udp
```
기대 자동 UI: IDLE→WAIT_KITCHEN→READY→TO_TABLE→AT_TABLE→RETURN_HOME→COMPLETE. receipt.json pass, controller/summary.json, controller/ui 로그, native.csv 확인. 실제 시뮬레이션이며 물리 장비 아님. 실패 시 guard 우회 금지. R12 기존 11/11 범위, 정상6회 왕복 중앙값55.304s, Native sim/wall 중앙값84.647%; 학생 결과 아님. D10 30/10Hz 참조 age360.49ms, gap391.77→263.31ms, 후보3/3; 통제된 인과 확정 아님. STOP→terminal13.763ms와 STOP→zero 및 물리 정지 구별. 새 학생 PC 및 수동 UI 미검수.
제출: 아래 명령으로 결과 템플릿을 복사하여 작성하고 퀴즈 답안(각2점), 실험 원본 로그/해시/diff, 한계 및 잔류 확인을 함께 제출한다.
```bash
cp "$CH09/assessment/RESULT_TEMPLATE.md" "$RUNROOT/RESULT_REPORT.md"
nano "$RUNROOT/RESULT_REPORT.md"
# 강사가 안내한 제출 경로로 RUNROOT 내 본인 증거만 제출
```
 실무 보고서는 퀴즈와 별도 평가(재현/원인/수정/증거/제한). 180분 실제 리허설 미검수.
## 장애 해결과 복구
preflight 실패: 해당 환경/패키지/빌드 원인 기록, 강사 사전 환경 안내. 원본 실행 rc!=0: receipt/error, stderr, source.sha256 보존. `ps -eo pid,comm,args`로 본 실험 프로세스만 확인. 전체 프로세스 강제 종료/보안 정책 변경 금지. 잔류 시 다음 실습 보류. 출력 경로 재사용 금지. 실제 미실행·실패는 NOT_RUN/FAIL로 남긴다.
## 실행 경로 유의사항
실습 결과는 모두 RUNROOT 아래에 생성된다. 같은 이름의 디렉터리가 이미 있으면 명령을 다시 실행하지 말고 기존 결과를 사용하거나 새 suffix를 선택한다. 원본 source snapshot을 직접 수정하지 말고 LAB03/04 별도 local clone만 사용한다. 학생용 Notebook은 exercises에서 실행하며 LAB03 stationary 절대 경로를 입력한다. matplotlib/Jupyter는 선택, 표준 Python analyze_lab03.py는 필수 분석에 충분하다. 종료 후 자신의 Gazebo/ROS 프로세스 잔류 여부를 점검한다.
## 공식 참고
https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html
https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html
https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html
