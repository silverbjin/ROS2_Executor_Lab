# CH12 학생용 데모·실행 관측 가이드
P11 R01 · 승인된 학생 공개판 (P10 교정 반영) · Ubuntu 24.04 WSL2 / ROS 2 Jazzy. 학생 PC·수동 경로·수업 리허설 NOT_RUN. 출력 예시는 기대값이며 실제 관측은 직접 기록한다.
## 1. 공통 실행 계약
manual 경로는 실제 소스 정적 대조, 학생 PC·수동 실행 NOT_RUN. SETUP 5절로 모든 셸을 먼저 준비. A/C 필수, A/B 선택, D-runtime 관측; 편집 D는 underlay. 신규 case는 절대경로 RUNROOT 아래 새 이름, 기존 root 덮어쓰기 금지. rc/보고서 파일은 case 외부 RUNROOT에 보존(Manifest FILE_SET 위반 방지).
Runner prepare=환경/실행 식별/빈 Graph, launch=허용 role·argv/실행파일/PID/start_ticks 기록; Publisher wrapper=active_monitor; finalize=종료/post Graph/raw manifest; verifier=독립 데이터 판정. -- 뒤 명령은 exact argv이며 단독 실행 금지. --case는 강사용 auto 전용. 
**시간:** echo timeout 20초, observer wait25초, startup graph10초, reader readiness12초, case27초. C/B 시작 즉시 A로 전환. start receipt는 Discovery 완료 아님. 모든 변수/창을 미리 준비. 실패 시 새 root, 시간 임의 증가/Token 생성/allowlist 완화 금지.
## 2. B05B 필수 Python EMPTY
### 2.1 D-runtime: full preflight 및 prepare

~~~bash
cd "$CH12"
bash tools/preflight.sh
echo "$?"
~~~

~~~bash
cd "$CH12"
python3 tools/admit.py --phase empty
echo "$?"
export CASE_DIR="$RUNROOT/manual-empty"
export FIXTURE=EMPTY
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
test ! -e "$CASE_DIR" && test ! -L "$CASE_DIR"
echo "$?"
python3 tools/run_demo.py prepare --mode student-py --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-prepare.rc"
echo "$rc"
cat "$CASE_DIR/env.json"
~~~
각 rc0, env.json case/mode/domain/source_sha 확인. A/C 모두 실행 전에 변수 설정:
~~~bash
export CASE_DIR="$RUNROOT/manual-empty"
export FIXTURE=EMPTY
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
~~~
### 2.2 C: echo 시작
아래 전체 argv를 그대로 사용하고 즉시 A로 이동.
~~~bash
python3 tools/run_demo.py launch --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE" --role echo -- ros2 topic echo /ch12/lesson/obstacles my_interfaces/msg/ObstacleArray --once --timeout 20 --full-length --no-daemon --spin-time 1.0 --qos-history keep_last --qos-depth 10 --qos-reliability reliable --qos-durability volatile
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-echo-wrapper.rc"
echo "$rc"
test "$rc" -eq 0
~~~
### 2.3 A: Publisher 시작
수신 시작 기록 및 미종료 여부 최대 약2초 확인. 실제 발행 허가는 Runner/Publisher 조건에 의해 결정.
~~~bash
for i in {1..20}; do
  test -s "$CASE_DIR/role-echo.start.json" && break
  sleep 0.1
done
if test -s "$CASE_DIR/role-echo.start.json" && test ! -e "$CASE_DIR/role-echo.end.json"; then
  python3 tools/run_demo.py launch --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE" --role py_pub -- ros2 run ch12_interface_py obstacle_publisher
  rc=$?
  printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-py_pub-wrapper.rc"
  echo "$rc"
  test "$rc" -eq 0
else
  echo "HOLD: 수신 시작 기록 없음 또는 이미 종료"
  false
fi
~~~
C는 종료 후 YAML 출력, A는 stdout이 없을 수 있음. 두 창 rc0 기대. 실패/timeout은 원본 보존, 다음 case 전 종료 확인.
### 2.4 D-runtime: 두 종료 기록 및 finalize/verify

~~~bash
cat "$CASE_DIR/role-py_pub.end.json"
cat "$CASE_DIR/role-echo.end.json"
cat "$CASE_DIR/echo.stdout"
grep -c '"event": "publish_after"' "$CASE_DIR/py_pub.jsonl"
~~~
end rc0/signals=[]/alive=false, pub_after 3개 기대. YAML count0/빈 배열/Header, 실제 stamp 기록. 두 역할 정상 종료 확인 후 finalize/verify. finalize rc0이 아니면 verify 실행 금지.
~~~bash
python3 tools/run_demo.py finalize --out "$CASE_DIR" --source-sha "$SOURCE_SHA"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-finalize.rc"
echo "$rc"
if [[ "$rc" -eq 0 ]]; then
  python3 tools/verify_evidence.py --mode student-py --run-root "$CASE_DIR" --source-sha "$SOURCE_SHA"
  rc=$?
  printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-verify.rc"
  cat "$CASE_DIR/independent_report.json"
  echo "$rc"
  test "$rc" -eq 0
else
  echo "FAIL: finalize 실패, 독립 검증 미실행"
  false
fi
~~~
기대 PASS_SCOPE mode student-py case EMPTY pub3/sub0/echo1. echo --once는 한 발행과 stamp/payload 일치이지 모든 발행 수신을 의미하지 않는다.
## 3. MULTI 및 offline negative
EMPTY 완료/종료 후 D-runtime 새 root:
~~~bash
cd "$CH12"
python3 tools/admit.py --phase empty
echo "$?"
export CASE_DIR="$RUNROOT/manual-multi"
export FIXTURE=MULTI
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
test ! -e "$CASE_DIR" && test ! -L "$CASE_DIR"
echo "$?"
python3 tools/run_demo.py prepare --mode student-py --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-prepare.rc"
echo "$rc"
cat "$CASE_DIR/env.json"
~~~
A/C 각각 변수 변경:
~~~bash
export CASE_DIR="$RUNROOT/manual-multi"
export FIXTURE=MULTI
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
~~~
2.2 C→2.3 A→2.4 D를 동일 수행. count3, 세 항목 xyz/radius/confidence 실제 비교. stamp/frame/count exact, position abs≤1e-9 m, radius/confidence abs≤1e-6. pub3/sub0/echo1 기대. 
Offline BAD_COUNT, 모든 역할 종료 뒤 D-runtime:
~~~bash
python3 tools/admit.py --phase empty
echo "$?"
test ! -e "$RUNROOT/bad-count.json"
echo "$?"
python3 tools/verify_evidence.py --negative bad-count --out "$RUNROOT/bad-count.json"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/bad-count.rc"
cat "$RUNROOT/bad-count.json"
echo "$rc"
~~~
기대 rc2/status EXPECTED_REJECT/reason COUNT_MISMATCH, 실제 Topic으로 오류값을 보내지 않는다. 두 case와 negative 및 종료 확인이 필수 Gate.
## 4. B06 C++ 선택 EMPTY/MULTI
S02 승인/빌드 후 A/B/D-runtime 새 overlay. C echo/Python Publisher 없음. D-runtime:
~~~bash
bash tools/preflight.sh
echo "$?"
ros2 pkg prefix ch12_interface_cpp
~~~

~~~bash
cd "$CH12"
python3 tools/admit.py --phase empty
echo "$?"
export CASE_DIR="$RUNROOT/manual-cpp-empty"
export FIXTURE=EMPTY
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
test ! -e "$CASE_DIR" && test ! -L "$CASE_DIR"
echo "$?"
python3 tools/run_demo.py prepare --mode student-cpp --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-prepare.rc"
echo "$rc"
cat "$CASE_DIR/env.json"
~~~
A/B 각각 변수 설정:
~~~bash
export CASE_DIR="$RUNROOT/manual-cpp-empty"
export FIXTURE=EMPTY
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
~~~
B 먼저:
~~~bash
python3 tools/run_demo.py launch --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE" --role py_sub -- ros2 run ch12_interface_py obstacle_subscriber
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-py_sub-wrapper.rc"
echo "$rc"
test "$rc" -eq 0
~~~
A 즉시:
~~~bash
for i in {1..20}; do
  test -s "$CASE_DIR/role-py_sub.start.json" && break
  sleep 0.1
done
if test -s "$CASE_DIR/role-py_sub.start.json" && test ! -e "$CASE_DIR/role-py_sub.end.json"; then
  python3 tools/run_demo.py launch --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE" --role cpp_pub -- ros2 run ch12_interface_cpp obstacle_publisher_cpp
  rc=$?
  printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-cpp_pub-wrapper.rc"
  echo "$rc"
  test "$rc" -eq 0
else
  echo "HOLD: 수신 시작 기록 없음 또는 이미 종료"
  false
fi
~~~
D 두 역할 종료 후:
~~~bash
cat "$CASE_DIR/role-cpp_pub.end.json"
cat "$CASE_DIR/role-py_sub.end.json"
cat "$CASE_DIR/role-cpp_pub.start.json"
grep -c '"event":"publish_after"' "$CASE_DIR/cpp_pub.jsonl"
grep -c '"event": "callback_end"' "$CASE_DIR/py_sub.jsonl"
~~~
ELF, end rc0/signals=[]/alive=false, 세 표본씩. 독립 verifier가 내용/시각 확인. 두 역할 정상 종료 후:
~~~bash
python3 tools/run_demo.py finalize --out "$CASE_DIR" --source-sha "$SOURCE_SHA"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-finalize.rc"
echo "$rc"
if [[ "$rc" -eq 0 ]]; then
  python3 tools/verify_evidence.py --mode student-cpp --run-root "$CASE_DIR" --source-sha "$SOURCE_SHA"
  rc=$?
  printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-verify.rc"
  cat "$CASE_DIR/independent_report.json"
  echo "$rc"
  test "$rc" -eq 0
else
  echo "FAIL: finalize 실패, 독립 검증 미실행"
  false
fi
~~~
기대 pub3/sub3/echo0. MULTI는 D에서 신규 case:
~~~bash
cd "$CH12"
python3 tools/admit.py --phase empty
echo "$?"
export CASE_DIR="$RUNROOT/manual-cpp-multi"
export FIXTURE=MULTI
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
test ! -e "$CASE_DIR" && test ! -L "$CASE_DIR"
echo "$?"
python3 tools/run_demo.py prepare --mode student-cpp --out "$CASE_DIR" --source-sha "$SOURCE_SHA" --fixture "$FIXTURE"
rc=$?
printf '%s\n' "$rc" > "$RUNROOT/$(basename "$CASE_DIR")-prepare.rc"
echo "$rc"
cat "$CASE_DIR/env.json"
~~~
A/B 각각:
~~~bash
export CASE_DIR="$RUNROOT/manual-cpp-multi"
export FIXTURE=MULTI
printf '%s\n' "$CASE_DIR" "$FIXTURE" "$SOURCE_SHA"
~~~
B→A→D 순서 반복. 선택 미수행 NOT_RUN, 필수 복구 우선.
## 5. 오류 및 정상/실패 판단
| 현상 | 확인·복구 |
|---|---|
| prepare rc4/DENIED | 새 root/원본 SHA/환경/empty graph; 기존 run 보존 |
| DENIED argv/mode | -- 앞 role/fixture/source, -- 뒤 exact tail; mode 확인 |
| NOT_READY | TODO 완료/빌드/prefix; Gate 제거 금지 |
| GRAPH_ADMISSION_TIMEOUT/DISCOVERY_TIMEOUT | role start, 실행 순서, 동일 환경, graph_startup; 임의 token 금지 |
| UNKNOWN_NODE/TOPIC/ENDPOINT/QOS | 기존 작업/환경/role 충돌; 중단·문의, allowlist 완화 금지 |
| echo 비어 있음 | echo.stderr/end 및 publish trace; rc0 단독 합격 아님 |
| COUNT_MISMATCH/RANGE/HEADER/STAMP_ORDER | build_message/validate/이전 stamp 및 해당 TODO |
| missing end/process alive | 자신의 wrapper Ctrl+C, bounded cleanup 확인; receipt 위조 금지 |
| HASH_MISMATCH/FILE_SET | raw case 변경/추가 확인, 새 case 사용 |
| verifier FAIL | independent_report 이유, actual payload/graph/종료 대조 |
재시도 예: manual-empty가 실패하면 D-runtime prepare와 A/C 변수 설정의 경로를 모두 manual-empty-r02로 변경한다. FIXTURE=EMPTY 및 SOURCE_SHA는 그대로 유지하며 이전 case 및 wrapper rc 파일은 수정하지 않는다. C++은 A/B에서 동일하게 맞춘다. BAD_COUNT 재검사는 기존 bad-count.json/.rc를 덮어쓰지 않고 두 출력 경로와 확인 경로를 모두 bad-count-r02로 변경한다. 정상 종료는 3회/drain. 오류 중단은 FAIL/HOLD 기록. 다른 프로세스/daemon 종료 금지. 모든 역할 종료 뒤 admit --phase empty 및 RESULT_TEMPLATE 기록. raw case 내부 변경 금지.
