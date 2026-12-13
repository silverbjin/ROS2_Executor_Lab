# CH12 학생 실습 가이드 — 비전공 초심자 상세판
P11 R01 · 승인된 학생 공개판 (P10 교정 반영) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy. 학생 PC·수동 경로·수업 리허설 NOT_RUN. 출력 예시는 기대값이며 실제 관측은 직접 기록한다.
## 0. 목표와 흐름
정의→생성/설치→실제 통신→독립 확인. A Publisher→RMW/DDS→C echo(필수) 또는 B Python Subscriber(선택). D 편집/빌드, D-runtime prepare/finalize/verify. 합성 데이터만. SetGain/MoveTo는 정의·생성까지만. 
| 교시 | 블록 | 분 | 수행 |
|---|---|---:|---|
| 1 | B00 | 15 | 환경 및 Starter 취득/검사 |
| 1 | B01 | 15 | L01 인터페이스 패키지 뼈대 만들기 |
| 1 | B02 | 30 | L02 Obstacle/ObstacleArray 정의 및 생성 |
| 2 | B03 | 20 | L03 SetGain.srv 정의 및 생성 |
| 2 | B04 | 15 | LO02 보완 MoveTo.action 정의 및 생성 |
| 2 | B05A | 25 | L04 Python Publisher 적응 및 소비자 빌드 |
| 3 | B05B | 25 | L04 발행·echo·데이터 정합성 확인 |
| 3 | B06 | 20 | L05 선택 심화 또는 필수 보완 |
| 3 | B07 | 15 | 평가·기본 제출·종료 |
160분 필수·공통 +20분 선택/필수 복구. 예측→작성→실행→관측→설명. H1→H2→H3 순으로 도움 요청.
## B00 — 환경·Starter (15분)
SETUP 1~3절, S00 승인/해시/6파일, D underlay/domain96/LOCALHOST/PREFLIGHT_OK/empty. 증거: 환경·manifest·로그·rc. 충돌/묶음 없음 HOLD; 다른 작업 중지 금지. 왜 아직 소비자를 빌드하지 않는가?
## B01 — 패키지 생성 I01 (15분, L01)
B00 rc0. D underlay. 새 패키지 뼈대 생성:
~~~bash
cd "$CH12/ws/src"
test ! -e my_interfaces
echo "$?"
capture B01-create ros2 pkg create my_interfaces --build-type ament_cmake --package-format 3
cd my_interfaces
mkdir -p msg srv action
ls -la
cat package.xml
cat CMakeLists.txt
cp package.xml "$RUNROOT/B01-original-package.xml"
cp CMakeLists.txt "$RUNROOT/B01-original-CMakeLists.txt"
nano package.xml
nano CMakeLists.txt
diff -u "$RUNROOT/B01-original-package.xml" package.xml
~~~
rc0 생성, diff rc1 변경 있음. manifest=패키지 이름/버전/설명/담당자/라이선스/의존성; CMake=빌드 설정. 교육용 담당자, 학생이 작성하는 my_interfaces의 license는 LicenseRef-Publication-Pending으로 실습하며, 학생 저작물의 공개 라이선스는 별도 권리 확인 없이 확정하지 않는다. 제공된 소스의 라이선스는 LICENSE.md와 단계별 고지를 따른다. 미완성 파일 등록 금지. B02부터 실제 빌드. 제출: tree/metadata diff/분리 이유.
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| I01 | 공유 계약만 들어갈 패키지는? | package.xml buildtool/exec/group/depend | package creation→dep categories→validate location; no complete file |
## B02 — Message 정의/등록 I02–I04 (30분, L02)

~~~bash
cd "$CH12/ws/src/my_interfaces"
nano msg/Obstacle.msg
nano msg/ObstacleArray.msg
nano package.xml
nano CMakeLists.txt
~~~
정의는 '타입 이름' 순서. 독립 예시 Reading.msg에 float32 temperature. 완성 선언은 직접 작성.
- Obstacle: position은 geometry_msgs의 Point(xyz), radius는 32bit float(m, 비음수), confidence는 32bit float(0~1) 순서.
- ObstacleArray: std_msgs의 Header(header), 같은 패키지 Obstacle 가변 목록(obstacles), 부호 있는 32bit 정수(count) 순서. count는 길이와 일치해야 함, nearest_dist 없음.
- package.xml: ament_cmake/rosidl_default_generators buildtool, rosidl_default_runtime exec, geometry_msgs/std_msgs depend, rosidl_interface_packages group. CMake find_package 및 rosidl_generate_interfaces에 완성된 두 msg만, DEPENDENCIES 중첩 참조 패키지, ament_export_dependencies/ament_package. 기존 ament_package 중복 금지.
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| I02 | 위치와 크기와 신뢰도를 어떻게 구별? | msg/Obstacle.msg, field/type/units | reuse Point→scalar fields, type/field order reference lecture |
| I03 | 한 객체와 목록의 차이는? | msg/ObstacleArray.msg, same-package nesting | header→array→count; compare actual count to list size |
| I04 | 정의가 있는데 show가 안 되는 이유? | rosidl_generate_interfaces, nested dependencies | find generator→register complete files→build→source→show |
D underlay에서 build→subshell source→show. 먼저 build rc0인지 확인.
~~~bash
cd "$CH12/ws"
capture B02-build timeout 90s colcon build --packages-select my_interfaces &&
( source install/setup.bash &&
  capture B02-show-Obstacle ros2 interface show my_interfaces/msg/Obstacle &&
  capture B02-show-ObstacleArray ros2 interface show my_interfaces/msg/ObstacleArray &&
  ros2 pkg prefix my_interfaces )
~~~
모두 rc0, prefix 내 install/my_interfaces. show의 중첩 들여쓰기/주석은 최상위 선언과 구분. 오류면 첫 build error→파일명/타입→등록/의존→source 순서. timeout 실패. 제출: build/show/diff, 배열 길이와 count 의미.
## B03 — Service 정의 및 생성 I05 (20분, L03)
B02 완료. 요청 kp/ki/kd(각 32bit float), 응답 success(bool), message(string), 구분자 --- 한 개. 실제 PID 적용/서버 호출 없음. manifest service_msgs 및 CMake find_package·완료 srv 등록 추가; 기존 두 msg와 중첩 DEPENDENCIES 유지.
~~~bash
cd "$CH12/ws/src/my_interfaces"
nano srv/SetGain.srv
nano package.xml
nano CMakeLists.txt
~~~
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| I05 | 요청과 응답의 주체는? | srv/SetGain.srv, separator, dependency | request→separator→response→register/build/show |

~~~bash
cd "$CH12/ws"
capture B03-build timeout 90s colcon build --packages-select my_interfaces &&
( source install/setup.bash &&
  capture B03-show-Obstacle ros2 interface show my_interfaces/msg/Obstacle &&
  capture B03-show-ObstacleArray ros2 interface show my_interfaces/msg/ObstacleArray &&
  capture B03-show-SetGain ros2 interface show my_interfaces/srv/SetGain &&
  ros2 pkg prefix my_interfaces )
~~~
rc0·요청/응답 구획 확인. 오류 시 구분자/타입/등록/의존. 제출: show, build, diff. 정의가 PID를 변경하는가?
## B04 — Action 정의 및 생성 I06 (15분, 필수 보완)
B03 완료. Goal target은 geometry_msgs Pose, Result success(bool), Feedback progress(32bit float), --- 두 개. Pose는 Header 없음; 좌표계/진행 의미 별도 계약. 실제 이동/서버 실행 없음. action_msgs 의존/find_package 및 완료 action 등록.
~~~bash
cd "$CH12/ws/src/my_interfaces"
nano action/MoveTo.action
nano package.xml
nano CMakeLists.txt
~~~
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| I06 | Goal/Result/Feedback의 차이는? | action/MoveTo.action, separators, dependencies | Goal→Result→Feedback→register/build/show |

~~~bash
cd "$CH12/ws"
capture B04-build timeout 90s colcon build --packages-select my_interfaces &&
( source install/setup.bash &&
  capture B04-show-Obstacle ros2 interface show my_interfaces/msg/Obstacle &&
  capture B04-show-ObstacleArray ros2 interface show my_interfaces/msg/ObstacleArray &&
  capture B04-show-SetGain ros2 interface show my_interfaces/srv/SetGain &&
  capture B04-show-MoveTo ros2 interface show my_interfaces/action/MoveTo &&
  ros2 pkg prefix my_interfaces )
~~~
네 show가 맞을 때 강사 승인으로 S01 요청. Type Probe는 강사용; 학생 필수 아님. 구획 순서가 실행 시간 순서인가?
## B05A — Python Publisher 적응 P01–P04 (25분, L04)
SETUP 4절 S01만 추가. D underlay. 원본 READY=False 상태에서 의도된 NOT_READY 검사(실제 발행 아님).
~~~bash
cd "$CH12/ws"
capture B05A-starter-build timeout 120s colcon build --packages-select my_interfaces ch12_interface_py &&
grep -x 'READY=False' src/ch12_interface_py/ch12_interface_py/obstacle_publisher.py &&
( source install/setup.bash &&
  ros2 pkg prefix ch12_interface_py &&
  python3 -c 'import ch12_interface_py.obstacle_publisher as p; assert p.READY is False' &&
  test ! -e "$RUNROOT/B05A-gate.log" && test ! -e "$RUNROOT/B05A-gate.rc" &&
  { capture B05A-gate ros2 run ch12_interface_py obstacle_publisher
    rc=$?
    test "$rc" -eq 1 && grep -F NOT_READY "$RUNROOT/B05A-gate.log"; } )
~~~
원본 READY=False 확인 후만 실행, 새 B05A-gate.log 및 .rc에 기록된 실제 rc1/NOT_READY만 정상. 이미 로그가 있으면 Gate를 재실행하지 않는다. 재확인이 필요하면 capture 라벨과 해당 grep 로그명·존재 검사 두 경로를 동일한 새 이름(예: B05A-gate-r02)으로 바꾸고 기존 증거를 보존한다. 이후 실제 실행은 wrapper 사용. 

~~~bash
cd "$CH12/ws/src/ch12_interface_py"
cat setup.py
cat package.xml
cp ch12_interface_py/obstacle_publisher.py "$RUNROOT/B05A-starter-original.py"
nano ch12_interface_py/obstacle_publisher.py
~~~
| TODO | 책임 |
|---|---|
| P01 | READY 조건 안 생성된 두 클래스 import |
| P02 | __init__ typed publisher(TOPIC,qos) 및 .1초 readiness_poll 등록 |
| P03 | build_message(self): 새 목록 객체, Header clock/FRAME, expected(self.case)에서 항목 생성/추가, count/반환 |
| P04 | tick: token 유지, 객체 구성·payload·validate·Header stamp 증가 검사, publish 전후 Trace, 제공 3회/2초 종료 유지; 완료 뒤 READY |
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| P01 | 기존 Twist 대신 무엇을 import? | module import and generated class name | generated package→namespace→type; no full line |
| P02 | 타이머는 무엇을 호출? | __init__ typed publisher, readiness_poll 등록; 제공 코드가 tick 등록 | type/topic/qos→endpoint→readiness_poll 함수 참조 |
| P03 | count만 정하면 배열이 생기는가? | build_message, Obstacle, fixture data; provided validation | instantiate→populate nested objects→set count→validate |
| P04 | 발행과 수신은 같은 사건인가? | tick publish, supplied trace, NOT_READY gate | construct→validate→publish→after; gate removed only after I01–I06/P01–P04 checks |
fixture.py expected(case)는 입력 목록, payload(msg)는 dict, validate(d,case)는 의미 검사와 stamp tuple 반환. provided readiness_poll이 token 및 reader 3회 확인 뒤 tick 등록, 직접 호출/우회 금지. stamp와 trace monotonic_ns는 별개. NotImplementedError는 해당 구현으로 교체, guard/trace/finish 및 종료를 삭제하지 않는다.

~~~bash
diff -u "$RUNROOT/B05A-starter-original.py" ch12_interface_py/obstacle_publisher.py
grep -n 'NotImplementedError' ch12_interface_py/obstacle_publisher.py
python3 -c 'import ast,pathlib; ast.parse(pathlib.Path("ch12_interface_py/obstacle_publisher.py").read_text()); print("PY_SYNTAX_OK")'
~~~
grep rc1은 미구현 예외 문자열 없음, 기능 합격 아님. 강사 확인 후 READY=True로 변경하고 저장.
~~~bash
cd "$CH12/ws"
capture B05A-complete-build timeout 120s colcon build --packages-select my_interfaces ch12_interface_py &&
( source install/setup.bash &&
  ros2 pkg prefix ch12_interface_py &&
  python3 -c 'import ch12_interface_py.obstacle_publisher as p; print("READY",p.READY); assert p.READY' )
find src -type f -print0 | sort -z | xargs -0 sha256sum > "$RUNROOT/B05A-source-files.sha256"
diff -u "$RUNROOT/B05A-starter-original.py" src/ch12_interface_py/ch12_interface_py/obstacle_publisher.py > "$RUNROOT/B05A-student.diff"
~~~
READY True/build/import rc0은 실행 진입 조건, 통신 합격 아님. 실패 시 overlay/prefix/setup.py/저장 및 재빌드 확인. source hash/diff는 학생 편집 증거.
## B05B — Python EMPTY/MULTI + offline negative P05 (25분, L04)
STUDENT_DEMO_GUIDE 1~3절. A/C/D-runtime 준비→EMPTY prepare→C echo→A publish→두 end 확인→finalize→verify. MULTI 새 root 반복. 각 case pub3/echo1/sub0, EMPTY count0/MULTI count3, echo stamp/payload 일치. sub0은 별도 B 없음. BAD_COUNT offline rc2 EXPECTED_REJECT, 잘못된 데이터 publish 금지. 두 case PASS_SCOPE 및 negative/종료 뒤 선택 허가. 
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| P05 | 실제로 수신했는가? | CLI echo, provided verifier | echo YAML→field/count/header→match stamp→cleanup |
## B06 — 선택 C++→Python 또는 필수 복구 (20분, L05)
B05B 필수 완료자만 SETUP 4절 S02. 미완료는 S02 미제공·복구. 제공 C++ 수정 과제 아님.

~~~bash
cd "$CH12/ws"
capture B06-build timeout 120s colcon build --packages-select my_interfaces ch12_interface_py ch12_interface_cpp &&
( source install/setup.bash && ros2 pkg prefix ch12_interface_cpp )
find src -type f -print0 | sort -z | xargs -0 sha256sum > "$RUNROOT/B06-source-files.sha256"
~~~
새 실행 셸 source 후 STUDENT_DEMO_GUIDE 4절 B→A→D. EMPTY/MULTI 각 pub3/sub3/echo0. Python Publisher/C echo 동시 실행 금지. 선택 미실행 NOT_RUN; 필수 복구 증거 제출.
| TODO | H1 질문 | H2 위치 | H3 부분 흐름 |
|---|---|---|---|
| TODO-X01 | 두 언어의 객체 표현이 같아야 하는가? | generated header/import, C++ tick, Python on_message | source→sub start→cpp pub→sample match→shutdown |
## B07 — 독립 평가·제출·종료 (15분)
7분 RESULT_TEMPLATE Q01~05 각2점 총10점, 8분 자기 증거/코드 diff/오류와 종료. 합격선·가중치 미확정. D-runtime에서 모든 역할 종료 후:
~~~bash
cd "$CH12"
python3 tools/admit.py --phase empty > "$RUNROOT/B07-final-graph.json" 2> "$RUNROOT/B07-final-graph.stderr"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/B07-final-graph.rc"
cat "$RUNROOT/B07-final-graph.json"
echo "$rc"
~~~
rc0 허용 probe/built-in만. 남은 본인 wrapper에서 Ctrl+C 요청 및 end 확인, 불명 identity HOLD. 외부 pkill/killall/daemon stop 금지. 실패/미수행을 숨기지 않는다.
