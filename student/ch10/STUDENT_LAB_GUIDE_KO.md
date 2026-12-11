# Ch10 학생 실습 가이드 R01 — 처음부터 직접 만드는 ROS 2 Topic 통신
기준 P08-R02 S01~S51, 총 180분. 실제 서빙 로봇을 변경하는 대신 독립 교육용 데이터 생산자와 소비자를 만들어 통신 장애를 해결합니다. Ubuntu 24.04 WSL2 + Jazzy. 비전공자도 따라갈 수 있도록 한 단계마다 실행 결과를 확인합니다. 모든 실습은 같은 전용 PC의 domain94/LOCALHOST에서 수행하며 기존 로봇·Gazebo·Ch09와 동시에 실행하지 않습니다. 물리 로봇과 연결하거나 실제 /cmd_vel로 remap하지 않습니다.

| 교시 | 실습 | 시간 | 연결 장표 | 결과 |
|---|---|---:|---|---|
| 1 | B00 환경/클론/빌드 | 20 | S17~19 | 내 workspace와 실행명 |
| 1 | B01 발행자 | 40 | S20~24 | 20Hz 목표와 실제 payload/발행율 |
| 2 | B02 구독 및 재시작 | 35 | S25~31 | 같은 구독자에서 중단/회복 |
| 2 | B03 다중 구독 | 25 | S07, S30~32 | 1:1→1:2→1:1 |
| 3 | B04 CLI 장애 | 25 | S38~42 | 이름 오류의 증거 및 수정 |
| 3 | B05 비교/적응 | 25 | S33~37, S43~48 | C++ 독해10 + 선택/복구15 |
| 3 | B06 제출 | 10 | S49~51 | 퀴즈·증거·종료 |
60+60+60분 계획. 최초 환경 설치와 휴식은 별도이며 실제 전체 시간 리허설 NOT_RUN. 165분 필수 + 15분 선택/보완. L01~L04 필수, L05 선택. 실습이 막히면 오류를 기록하고 H1→H2→H3 힌트를 사용합니다. 기존 성공 수치를 복사하는 것이 아니라 본인 코드/로그로 확인합니다.

## B00 — 내 작업 공간 준비(20분)
1. [SETUP_KO.md](SETUP_KO.md) 1~2절: Ubuntu/Jazzy 확인, 공개 저장소 clone, SHA 기록, 별도 CH10 작업사본과 RUNROOT 생성. 원본 clone을 수정하지 않습니다. 이미 설치/클론을 마쳤으면 반복하지 않습니다.
2. SETUP 3절: D 터미널에서 실제 경로/ROS 환경을 설정하고 preflight, admit 통과. 다른 ROS 실행이 보이면 중단합니다.
3. SETUP 4절: colcon build, overlay source, Python 4개와 C++ 1개 실행명 확인. 실패 시 B01로 이동하지 않습니다.
4. 다음 명령으로 파일 위치를 읽습니다.
~~~bash
cd "$CH10/ws"
ls src/ch10_topic_py
cat src/ch10_topic_py/setup.py
cat src/ch10_topic_py/setup.cfg
cp "$REPO/student/ch10/RESULT_TEMPLATE_KO.md" "$RUNROOT/RESULT_REPORT.md"
~~~
setup.py의 console_scripts가 executable 이름과 Python main을 연결합니다. 소스가 있다고 ROS 환경에서 바로 실행되는 것은 아닙니다. 
D에서 다음을 실행합니다(아직 코드 미완성):
~~~bash
ros2 run ch10_topic_py velocity_publisher
echo $?
ros2 run ch10_topic_py velocity_subscriber
echo $?
~~~
각각 NOT_READY와 rc1 예상. 고장난 패키지가 아니라 작성해야 할 TODO가 남았다는 의미. 이 두 종료는 골격 계약의 성공이지만 실제 통신 성공은 아닙니다. 제출: source_commit.txt, preflight/admission, build 로그, 등록된 실행명, 의도된 미완성 상태 설명.

## B01 — 20Hz Publisher 작성(40분)
문제: 제어 명령을 일정 주기로 생성하는 프로그램이 필요합니다. 예측: 1초에 20번이면 주기는 몇 초인가? 메시지의 속도값과 발행율은 왜 다른가?
### 1. 작성 위치와 책임
D에서:
~~~bash
cd "$CH10/ws"
nano src/ch10_topic_py/ch10_topic_py/velocity_publisher.py
~~~
| TODO | 작성할 내용 | 힌트 |
|---|---|---|
| P1 | Twist 타입, TOPIC 이름, depth10으로 endpoint 생성 | Node의 create_publisher 반환 객체를 self.pub에 보관 |
| P2 | 0.05초 Timer와 tick 함수 등록 | create_timer의 두 번째 인자는 함수 참조; 괄호를 붙여 실행하지 않음 |
| P3 | 새 Twist의 전진 성분 0.2, z 회전 성분 0.1 설정 | linear/angular 아래 x/y/z 필드, 나머지 기본 0 |
| P4 | 등록된 endpoint로 msg를 발행 | publisher 객체의 publish 메서드; 해당 NotImplementedError를 실제 동작으로 교체 |
| P5 | 위 4단계 완료 후 main의 NOT_READY gate 제거 | 제공된 run_node 호출과 guard/trace는 유지 |
H1: 생성자에서 통신 도구와 타이머를 등록하고 tick에서 메시지를 만든다. H2: S21~S23에서 입력 인자 및 함수 참조를 찾는다. H3: 다른 String 예제의 객체→데이터 필드→발행 흐름을 Twist로 옮긴다. 정답 전체를 복사하지 않는다. Trace의 publish_after는 실제 publish 호출 다음에 남겨야 한다. guard와 run_node, topic 이름을 변경하지 않는다. nano 저장 Ctrl+O, Enter, Ctrl+X.
~~~bash
python3 -m py_compile src/ch10_topic_py/ch10_topic_py/velocity_publisher.py
diff -u "$REPO/student/ch10/ws/src/ch10_topic_py/ch10_topic_py/velocity_publisher.py" src/ch10_topic_py/ch10_topic_py/velocity_publisher.py > "$RUNROOT/b01.diff"
colcon build --packages-select ch10_topic_py 2>&1 | tee "$RUNROOT/b01-build.log"
echo $?
source install/setup.bash
~~~
diff의 rc1은 차이가 있다는 의미. py_compile은 문법 검사이지 통신 검수 아님. 빌드 rc0 확인. A/D 각 터미널에서 SETUP 3절 환경 및 overlay source. 
### 2. 실행 및 관찰
A에서만 아래 명령 실행:
~~~bash
CH10_RUN_ID=b01 CH10_TRACE="$RUNROOT/b01-publisher.jsonl" ros2 run ch10_topic_py velocity_publisher
~~~
A는 실행 상태로 두고 D에서:
~~~bash
ros2 node list
ros2 topic list -t
# Discovery가 수렴할 때까지 최대 10회 확인 (약 10초 + CLI 실행 시간).
for attempt in $(seq 1 10); do
  ros2 topic info /ch10/lesson/cmd_vel -v > "$RUNROOT/b01-info-$attempt.txt" 2>&1
  cat "$RUNROOT/b01-info-$attempt.txt"
  if grep -q 'Publisher count: 1' "$RUNROOT/b01-info-$attempt.txt"; then break; fi
  sleep 1
done
# Publisher count: 1이 확인되지 않으면 아래 echo/hz로 이동하지 않는다.
timeout -s INT 10s ros2 topic echo /ch10/lesson/cmd_vel --once | tee "$RUNROOT/b01-echo.txt"
timeout -s INT 12s ros2 topic hz /ch10/lesson/cmd_vel --wall-time | tee "$RUNROOT/b01-hz.txt"
~~~
최초 `Unknown topic`은 discovery/CLI graph 초기 수렴 중에도 발생할 수 있다. A의 프로세스가 살아 있고 발행 trace가 증가하는지 먼저 확인한 뒤 위 제한된 재확인을 수행한다. 끝까지 발견되지 않으면 A/D의 domain·LOCALHOST·overlay 및 프로세스 로그를 확인하고 FAIL로 기록한다. 재시도는 새 trace/출력 이름을 사용한다. `Unknown topic`을 무조건 정상으로 판정하거나 guard를 제거하지 않는다.

echo의 기대값은 linear.x 0.2, angular.z 0.1, 나머지 네 값 0. hz의 average rate가 약20. 제한시간 도달 rc124는 wrapper의 의미이며 샘플이 없으면 성공 아님. echo/hz는 관찰용 구독자를 추가하므로 graph count 측정 시 종료한다. 
A에서 Ctrl+C로 종료, D에서:
~~~bash
python3 "$CH10/tools/publisher_stats.py" "$RUNROOT/b01-publisher.jsonl" | tee "$RUNROOT/b01-stats.json"
echo $?
head -n 2 "$RUNROOT/b01-publisher.jsonl"
~~~
새 trace 파일은 기존 파일을 덮어쓰지 않는다. 재시도는 b01-r02 등의 새 이름. 분석기는 실제 publish 반환 이벤트가 180개 이상인지, 동일 run/PID인지, payload와 단조시각 간격, 18~22Hz를 검사한다. 이는 관측 trace의 첫~마지막 발행 간격 기준이며 P04 runner의 고정 10초 측정창과 동일한 지표가 아니다. CLI hz는 수신율. 정확히 20.000Hz를 요구하지 않는다. 모두 종료한 전용 세션에서만 자신이 생성한 domain94 CLI daemon을 stop하고 빈 graph 확인:
~~~bash
ros2 daemon stop
python3 "$CH10/tools/admit.py"
~~~
공유/다른 작업의 daemon이라면 종료하지 말고 강사에게 보고. 제출: 코드 diff, build, echo, hz, stats/trace. 질문: tick을 생성자에서 한 번 호출하면 왜 주기적 실행이 되지 않는가?

## B02 — Subscriber 작성 및 발행자 재시작(35분)
문제: 발행자 재시작으로 소비 프로그램을 함께 종료해야 할까? 예상 답을 먼저 기록합니다. B01 완료 및 모든 A/D 관찰 종료 후 진행.
### 1. 코드 작성
~~~bash
cd "$CH10/ws"
nano src/ch10_topic_py/ch10_topic_py/velocity_subscriber.py
~~~
S1: create_subscription으로 Twist, TOPIC, on_cmd 함수 참조, depth 변수를 등록하고 객체를 self.sub에 보관. S2: on_cmd(msg)에서 제공된 trace/ordinal은 보존하고 CH10_QUIET가 1이 아닌 분기에 msg의 전진/회전 값을 단위와 함께 출력하는 logger 호출을 작성(해당 NotImplementedError 대체). S3: S1/S2 완료 후 main의 NOT_READY gate만 제거. H1: msg는 구독 콜백에 전달된 수신 메시지 객체이며 Node가 직접 tick을 호출하는 것이 아니다. H2: S26/S27 학생 예제의 callback 인자와 출력. H3: f-string에 숫자 필드 하나씩 넣어 확인. delay_s와 depth 검증 및 callback_entry/end는 그대로 유지.
~~~bash
python3 -m py_compile src/ch10_topic_py/ch10_topic_py/velocity_subscriber.py
diff -u "$REPO/student/ch10/ws/src/ch10_topic_py/ch10_topic_py/velocity_subscriber.py" src/ch10_topic_py/ch10_topic_py/velocity_subscriber.py > "$RUNROOT/b02.diff"
colcon build --packages-select ch10_topic_py 2>&1 | tee "$RUNROOT/b02-build.log"
echo $?
source install/setup.bash
~~~
B01 때의 A/B 터미널이 있더라도 새 overlay를 source. B의 콘솔 로그가 나오도록 CH10_QUIET를 unset.
### 2. 동일 구독자 유지
B:
~~~bash
CH10_RUN_ID=b02 CH10_TRACE="$RUNROOT/b02-sub.jsonl" ros2 run ch10_topic_py velocity_subscriber
~~~
A:
~~~bash
CH10_RUN_ID=b02 CH10_TRACE="$RUNROOT/b02-pub-before.jsonl" ros2 run ch10_topic_py velocity_publisher
~~~
D:
~~~bash
ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b02-before.txt"
head -n 1 "$RUNROOT/b02-sub.jsonl"
tail -n 2 "$RUNROOT/b02-sub.jsonl"
~~~
B 콘솔에 .2m/s/.1rad/s 표시 확인. trace의 pid를 기록한다. A만 Ctrl+C; B는 종료하지 않는다. D에서 info를 다시 확인하고 publisher0/subscriber1로 수렴한 뒤 1초 이상 신규 이벤트가 없는지 본다. 다음 명령 두 결과가 같아야 안정 구간으로 해석할 수 있다:
~~~bash
wc -l "$RUNROOT/b02-sub.jsonl"
sleep 2
wc -l "$RUNROOT/b02-sub.jsonl"
ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b02-during.txt"
~~~
잔여 callback/발견 지연이 있으면 안정화 후 새 기록; 10초 내 안정화 실패 시 FAIL. A에서 같은 publisher를 새 trace로 재시작:
~~~bash
CH10_RUN_ID=b02 CH10_TRACE="$RUNROOT/b02-pub-after.jsonl" ros2 run ch10_topic_py velocity_publisher
~~~
D에서 info 재확인, B에서 5개 이상 새 콜백 수신 및 동일 PID/프로세스 유지 기록.
~~~bash
ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b02-after.txt"
tail -n 12 "$RUNROOT/b02-sub.jsonl"
~~~
종료는 A, B 각각 Ctrl+C. 안정 구간 0과 재시작 뒤 수신 회복을 기록. 기존 P04는 5→0→6, 동일 PID 증거(그러나 OS 시작시간 미수집). 이번 수동 실행은 graph 수·실제 PID와 내 로그를 사용한다. 제출: diff, before/during/after, 콘솔 값, 동일 B 생존의 근거.

## B03 — 두 Subscriber가 같은 Topic을 읽는다(25분)
B02 성공 후 모든 기존 노드 종료, 본인 daemon 종료 및 admit. A/B/C/D 환경 동일. 새로운 trace 파일 사용. 예측: C가 메시지를 읽으면 B의 메시지가 사라질까?
A:
~~~bash
CH10_RUN_ID=b03 CH10_TRACE="$RUNROOT/b03-a.jsonl" ros2 run ch10_topic_py velocity_publisher
~~~
B:
~~~bash
CH10_RUN_ID=b03 CH10_TRACE="$RUNROOT/b03-b.jsonl" ros2 run ch10_topic_py velocity_subscriber --ros-args -r __node:=subscriber_b
~~~
D에서 ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b03-one.txt" 를 실행하고 1:1 기록. C:
~~~bash
CH10_RUN_ID=b03 CH10_TRACE="$RUNROOT/b03-c.jsonl" ros2 run ch10_topic_py velocity_subscriber --ros-args -r __node:=subscriber_c
~~~
D:
~~~bash
ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b03-two.txt"
wc -l "$RUNROOT/b03-b.jsonl" "$RUNROOT/b03-c.jsonl"
sleep 5
wc -l "$RUNROOT/b03-b.jsonl" "$RUNROOT/b03-c.jsonl"
~~~
1:2로 수렴한 상태에서 두 로그의 callback_entry가 늘어나는 것을 기록(각 5개 이상). wc의 줄 수는 entry/end가 모두 포함되어 수신 개수 자체가 아니다. 정확한 count:
~~~bash
grep -c '"event": "callback_entry"' "$RUNROOT/b03-b.jsonl"
grep -c '"event": "callback_entry"' "$RUNROOT/b03-c.jsonl"
~~~
C만 Ctrl+C; D에서 ros2 topic info /ch10/lesson/cmd_vel -v | tee "$RUNROOT/b03-after.txt" 로 1:1 확인 및 B의 수신이 지속되는지 기록. A/B 종료, 본인 daemon stop 및 admit. 코드 복제 없이 node 이름만 다르게 실행한 이유를 설명. echo/hz 종료 후 graph 수를 기록한다. P04 기존 B/C 5초 각99는 참조. 모든 메시지의 수신이 항상 같다는 보장은 아니다.

## B04 — CLI로 발행하고 이름 장애를 해결(25분)
별도 [CLI 장애 실습 가이드](B04_CLI_DEBUG_KO.md)의 정상→오류→복구 절차를 수행. B의 완성된 구독 노드를 유지하고 A의 publisher는 실행하지 않는다. CLI 자체가 Publisher이다. 실제 로봇 명령과 격리한다.

## B05 — C++ 독해 및 선택 실험(25분)
공통 10분: S33~37 및 실제 C++ 파일을 읽는다.
~~~bash
cd "$CH10/ws"
sed -n '1,65p' src/ch10_topic_cpp/src/velocity_publisher.cpp
cat src/ch10_topic_cpp/CMakeLists.txt
~~~
Node 상속, publisher 생성, 50ms wall timer/lambda와 tick, init/spin/shutdown을 Python과 각각 대응한다. 동일 토픽/타입/호환 QoS/발견 조건에서 상호운용 가능. 원문 C++는 .2/0이고 비교판은 .2/.1로 정규화. Python node clock과 C++ wall timer는 동일 개념이 아님. 실제 CPP 작성 필수 아님. 나머지 15분은 B01~B04 미완료를 먼저 복구; 완료한 학생은 [학생 데모 가이드](STUDENT_DEMO_GUIDE_KO.md) 2절 Q00/Q01을 선택. 추가 Q02 비교는 여유 있을 때만. 원문 Twist depth1/0.3초 지연은 twist_slow로 별도 선택; Int64와 같은 데이터 유실로 합치지 않는다. 4조건 12회 반복 의무 없음. 선택 미실행은 NOT_RUN이지 필수 실패 아님.
## B06 — 제출(10분)
B00~B05 각 실습 종료 직후 결과표와 증거 파일명을 한 행씩 기록한다. 마지막 10분에 처음부터 로그를 다시 수집하지 않는다. B06에서는 누락 확인·자기 설명·종료 및 제출에 집중한다.
D에서:
~~~bash
nano "$RUNROOT/RESULT_REPORT.md"
ls "$RUNROOT"
~~~
1) 자신의 소스/실행 결과와 원문 및 S51에 연결해 누가 무엇을 발행하고 어떤 콜백에서 소비하며 무엇으로 확인했는지 설명(4분).
2) 원문 Q01~Q05 독립 답안(각2점) 및 B00~B05 결과/실패/미실행과 코드 변경 이유 작성(3분).
3) 자신이 시작한 A/B/C/observer를 Ctrl+C로 종료하고 빈 graph 확인; 본인 전용 domain의 daemon만 정리. 다른 프로세스 종료 금지. 원본 로그/수정 diff와 보고서를 강사에게 제출(3분). 토큰/개인 경로/다른 사용자의 자료는 공유하지 않는다.
**완료 판단:** 자신의 증거와 설명을 구분한다. 빌드 성공/설정 성공/통신 성공은 별개. 수동 실습의 범위 한정 결과와 자동 검수 PASS를 구분한다. 자동 검수 실패 시 raw trace를 남기고 새 폴더로 다시 시도한다.
다음 단계: S51에서 학습 목표를 다시 설명하고, 제출 검토 이후 Ch11 Service/Action의 요청·응답과 상태 진행을 학습한다.
