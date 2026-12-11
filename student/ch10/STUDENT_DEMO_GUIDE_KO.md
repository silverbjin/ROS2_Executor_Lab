# Ch10 학생용 데모 가이드 R01 — 보고, 예측하고, 검증하기
P08-R02 S01~S51 연계. [환경·클론·빌드](SETUP_KO.md)의 1~4절을 완료한 뒤 실행한다. 이미 B00을 수행했다면 클론과 빌드를 반복하지 않는다. 새 Bash 터미널마다 SETUP 3절의 실제 REPO/CH10/RUNROOT/REPO_SHA와 ROS 환경을 복원하고 overlay를 source한다.

## 1. 데모와 실습의 연결
| ID | 강의 | 관찰 목표 | 실행 경계 |
|---|---|---|---|
| E01 | S02~05, S12 | 실제 서빙 로봇의 UI→Controller→Bridge, 센서 역방향 | 기존 소스·설정 기반 강의 도식, 신규 Gazebo 실행 아님 |
| E02 | S06~09, S30~32 | 독립 노드, 재시작, 다중 구독 | B01/B02 완성 후 수동 또는 runner |
| E03 | S20~27, S38~42 | Twist 발행·수신과 CLI 장애 | B01/B02 완성 후 |
| E04 | S33~37 | C++→Python 상호운용 | C++ 독해 필수, 실제 실행 선택 |
| E05 | S43~48 | 원문 Twist 지연과 별도 Int64 순번 진단 | Q00/Q01은 TODO 전에도 실행 가능 |
| E06 | S28~29 | 기존 D04/D06 콜백 처리 | 과거 검수 증거를 강의에서 읽음 |
기존 P08의 명령 타입은 TwistStamped, 교육용 /ch10/lesson/cmd_vel은 Twist이다. 서로 연결하지 않는다. Topic은 논리 채널, History는 endpoint 보관 정책이다. 기존 로봇에 추가 관찰자를 연결하지 않는다.

## 2. 제공된 순번 데모 (선택, B00 이후)
전용 domain94/LOCALHOST, 시뮬레이터/로봇/다른 실험이 없는 상태. 수동 노드와 runner를 동시에 실행하지 않는다. 결과 디렉터리는 미존재해야 한다.
~~~bash
source "$CH10/ws/install/setup.bash"
bash "$CH10/tools/preflight.sh"
python3 "$CH10/tools/admit.py"
export CH10_SOURCE_SHA="$REPO_SHA"
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-q00" Q00
echo $?
python3 "$CH10/tools/verify_evidence.py" Q00 "$RUNROOT/demo-q00"
echo $?
cat "$RUNROOT/demo-q00/independent_report.json"
~~~
각 rc0 및 overall PASS 확인. Q00은 20Hz 목표로 순번 1~200을 발행하고 수신 지연 없음, reader depth10. 발행 종료 이후 5초 관측. 기존 참고 결과 200/200은 내 실행값이 아니다. Q01은 reader depth1과 0.3초 콜백 지연:
~~~bash
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-q01" Q01
python3 "$CH10/tools/verify_evidence.py" Q01 "$RUNROOT/demo-q01"
~~~
Q00/Q01은 depth와 delay가 함께 바뀌므로 depth만의 인과 비교가 아니다. Q02(depth10, 0.3초) 추가 선택. Q03(depth1, 지연0)까지 전체 4조건 반복은 강사 기존 검수, 학생 필수 아님. 관측 종료까지 미관측 순번은 DDS 패킷 유실로 단정하지 않는다.

## 3. 학생 TODO 완료 후 통신 데모
실습 가이드 B01/B02를 먼저 작성·빌드한다. NOT_READY/NotImplementedError는 해당 TODO가 남았다는 의미. 모든 수동 실험 종료 및 admission 성공 후:
~~~bash
source "$CH10/ws/install/setup.bash"
python3 "$CH10/tools/admit.py"
export CH10_SOURCE_SHA="$REPO_SHA"
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-python" python
python3 "$CH10/tools/verify_evidence.py" python "$RUNROOT/demo-python"
cat "$RUNROOT/demo-python/echo.log"
cat "$RUNROOT/demo-python/hz.log"
~~~
실측 참조 P04: 고정 10초 관측창 발행·수신·완료 200/200/200, 약 19.999Hz, linear.x 0.2, angular.z 0.1. CLI hz는 별도 관찰 구독자의 수신율이며 발행 측 수치와 구별한다. runner는 CH10_QUIET=1로 trace를 사용하므로 B02의 수동 콘솔 로그도 직접 검수해야 한다.
선택 실행: 아래 각 case마다 runner와 verify를 순서대로 실행하고 하나가 종료된 뒤 다음을 진행한다. 이미 필수 수동 실습에서 증거를 얻었다면 반복하지 않는다.
~~~bash
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-restart" restart
python3 "$CH10/tools/verify_evidence.py" restart "$RUNROOT/demo-restart"
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-fanout" fanout
python3 "$CH10/tools/verify_evidence.py" fanout "$RUNROOT/demo-fanout"
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-cli" cli
python3 "$CH10/tools/verify_evidence.py" cli "$RUNROOT/demo-cli"
python3 "$CH10/tools/run_demo.py" "$RUNROOT/demo-cpp" cpp
python3 "$CH10/tools/verify_evidence.py" cpp "$RUNROOT/demo-cpp"
~~~
E04에서 두 언어의 동일 인터페이스 사용을 확인한다. 성능 우열 비교는 아니다. E05 원문 Twist 지연은 완성된 노드의 twist_slow case로 별도 실행 가능. 순번 없는 Twist와 Int64 결과를 같은 메시지의 유실로 연결하지 않는다.

## 4. 결과 읽기
receipt.json은 runner의 검사·종료 정보, phases.json은 관측 경계/graph, publisher.jsonl과 subscriber_b.jsonl은 실제 이벤트, independent_report.json은 별도 재계산·원본 해시이다. run ID가 다른 자료를 하나의 결과처럼 합치지 않는다. 출력 파일이 존재하면 -r02처럼 새로운 디렉터리를 사용한다. 종료 코드/실패 로그를 보존한다. 기존 결과는 참고값, 본인 결과는 본인 증거로 구분한다.
다음 단계: [학생 실습 가이드](STUDENT_LAB_GUIDE_KO.md)의 B00~B06에서 직접 작성·디버깅·제출한다.
