# CH11 실습 결과 및 증거 제출 템플릿 R02 (학생용)
실제 내 결과만 작성. 원문 퀴즈 전문/강사용 답안·타인의 개인 경로/자격정보 제출 금지. 참고값과 본인 관측을 구분.
## A. 기본 제출 — 실습 중 작성 (필수)
아래 표가 학생의 기본 학습 보고서입니다. 실험을 진행하면서 한 줄씩 채우고, 종료 5분에 파일 확인과 제출을 합니다. 표의 빈칸에 과거 측정값을 내 값으로 옮기지 않습니다. §B는 상세 증거 참조/심화 분석 양식입니다. §A의 각 항목에서 원본 파일명과 §B의 필요한 행을 참조해도 됩니다. 필수 실행 및 관측·기록·원본 보존·해시·안전 검수 계약을 줄이는 것은 아닙니다.
### A1. 환경 및 준비
- 이름 또는 수강 ID(강사 요구 범위), Starter SHA/해시, 환경 및 build/gate/admission 로그 파일:
- CH11 / RUNROOT 구분과 본인의 환경(제출 시 불필요한 개인 경로 마스킹):
### A2. 학습 관측 기록
| 실습 | 내 예상 | 실제 관측/rc 및 파일 | 결과가 나온 이유/복구 | 상태 |
|---|---|---|---|---|
| B00 | | | | |
| L1 Server CLI | | | | |
| L1 Async Client | | | | |
| L1 미발견/복구 | | | | |
| L2 과거 실측 분석 | | | | |
| L3 Python 정상 | | | | |
| L3 Python 취소 시도 | | | | |
| L3 C++ 동일 Goal 취소 | | | | |
| L4 변경/실제 적용 | | | | |
| L4 거부/기존값 유지 | | | | |
| L5 선택/필수 보완 | | | | |
| B06 종료 | | | | |
각 상태는 PASS_SCOPE/FAIL/HOLD/NOT_RUN 중 근거에 맞게 작성. UNKNOWN은 취소 전달/응답 등 관측하지 못한 사건에 사용합니다. 예시(다른 업무의 설명용): 예상=서버에서 응답, 실제=응답 미관측/rc 기록, 의미=근거 부족, 상태=NOT_RUN 또는 FAIL(실행 여부에 따라). 성공을 추정하지 않습니다.
### A3. 기본 자기 설명 (짧게)
- L1: 요청과 응답 객체는 누가 언제 처리하며, Future는 언제 완료되는가?
- L2: Server 반환 뒤에도 대기가 발생할 수 있는 이유는? 제공 사건표로 설명(§B3).
- L3: 내 Goal의 수락/취소 응답/최종 상태의 관측 근거는? Python과 C++를 분리(§B4).
- L4: 저장값과 계산값을 따로 확인해야 하는 이유는? 같은 프로세스 증거(§B5).
- L5 수행 시 요구조건과 선택 근거(§B6). 미수행이면 보완한 필수 항목 기록.
### A4. 제출 확인
원본 코드는 수정한 TODO 3개 파일, diff 또는 변경 증거. 로그는 B00/L1~4/종료 admission 및 본인 Goal/Parameter 관측 파일 포함. §B7 원문 퀴즈 독립 답안 5개, §B8 종료·해시 및 제한 사항 작성. 원본과 제출 사본을 구분하고 승인된 파일만 제출.
## B. 상세 증거 및 심화 분석
아래 기존 표의 필수 관측값은 원본 파일 또는 참조로 제출해야 합니다. 추가 지연 계산, 프로세스 identity 세부 분석, Trace 구조 해설은 심화 학습입니다(단 L2의 원래 시간차 계산, L3 동일 UUID, L4 same process 및 최소 표본, 안전·종료 검사는 필수 유지). 기본 보고서와 같은 내용을 두 번 쓰지 말고 파일명/행 참조로 연결합니다. 채점 기준과 가산점은 확정되지 않았습니다.

### B1. 환경 및 실행
- 수강 식별자(강사 요구 범위만):
- Starter 고정 Git SHA / SHA256SUMS 검증 결과 / 공개 clone 경로:
- OS / ROS_DISTRO / RMW / domain / discovery / namespace:
- build 로그 / gate 3개 rc / pre-admission:
- 실습일 / run_id / 사용한 터미널:
|구간|가설/예상|내 명령 및 rc|내 관측값/파일|판정 및 이유|
|---|---|---|---|---|
|B00|||||
|L1-A CLI|||||
|L1-B async|||||
|L1-B 미발견|||||
|L1-B 복구|||||
|L2 historical analysis|||||
|L3-A normal|||||
|L3-A attempt|||||
|L3-B C++|||||
|L4 정상|||||
|L4 거부 보완|||||
|L5 선택/보완|||||
|B06|||||
PASS_SCOPE/FAIL/HOLD/NOT_RUN 및 이유. EXPECTED/HISTORICAL/OWN_MEASURED/DESIGN_ONLY 라벨.

### B2. TODO 및 Service
|파일/TODO|변경행/이유|diff 파일|빌드 및 결과|
|---|---|---|---|
|add_server S1/S2||||
|add_client C1/C2/C3||||
|control_node P1/P2/P3||||
|case|입력|server request_seq/response|client request_tag/future_done 또는 CLI|rc|trace 파일|
|---|---|---|---|---|---|
|CLI||||||
|Async||||||
|부재||||||
|복구||||||
미발견 wait_start→not_ready 경과(계산 근거), no-send 여부, response timeout과의 차이:
### B3. L2 과거 실측 분석
|모드|관측점/원점|경과 ms(기존)|계산/의미|
|---|---|---|---|
|Blocking||||
|Async||||
|External||||
서버 반환·callback 반환·Future 완료 간격:
원문 구독 callback 동기 대기 인과 설명:
별도 main spin과 callback 내부 처리의 차이:
P08 WAIT_KITCHEN→FAULT / 이후 kitchen_end 의미와 한계:
### B4. L3 내 Goal 증거
|구분|Python normal|Python Ctrl+C attempt|C++ exact CancelGoal|
|---|---|---|---|
|정확 서버/타입 및 준비 증거||||
|Accepted UUID(본인 것)||||
|Feedback 수/접두 수열||||
|취소 시도/명령/시각||||
|취소 request UUID 16개/response return_code/goals_canceling||||
|Observer 동일 UUID status/순서||||
|Goal terminal / Result||||
|Goal CLI rc / Cancel CLI rc||||
|증거 파일명 / 미관측 이유||||
요청·수락·종료는 별도. 모르는 전달/응답은 UNKNOWN. 자연 완료는 취소 성공 아님. Owner UUID 사용 금지. 실제 물리 정지 증거가 아닌 이유:
### B5. L4 같은 process의 설정/계산
|단계|set 의미상 결과/rc|get 값|applied 실제 값/표본 수|PID/start_ticks/run_id|파일|
|---|---|---|---|---|---|
|before||||||
|after||||||
|reject/retained||||||
타입/범위/Timer/저장과 적용의 차이:
### B6. L5 선택 또는 필수 보완
|기능|입력/출력|응답·진행·취소·설정 요구|패턴/이유|실패/대안|
|---|---|---|---|---|
|배터리 조회|||||
|청소 시작|||||
|지도 저장|||||
|흡입 세기|||||
|특정 방 청소|||||
선택 미수행 또는 보완 항목:
### B7. 원문 퀴즈(권한 있는 원문에서 직접 독립 풀이, 각2점)
Q1:
Q2:
Q3:
Q4:
Q5:
### B8. 종료·증거 보존
- A/B/C/D의 소유 프로세스 종료 및 post-admission rc:
- 실패/복구/미실행/제한:
- 내가 입증한 것과 입증하지 못한 것:
- 다음 보완:
실험 원본 RUNROOT는 보존. 승인된 필요한 로그·diff·결과 문서만 별도 제출 폴더로 복사(개인 경로 등은 제출 사본에서만 마스킹하고 마스킹 여부 기록, 원본 변조 금지). 본인 Goal UUID는 해당 증거 상관 확인에 필요한 경우 강사에게만 제출. 전체 Private clone, 토큰, 다른 학생/Owner 로그는 금지.
~~~bash
export SUBMIT="$(mktemp -d "$HOME/ch11-submit-XXXXXX")"
printf '%s\n' "$SUBMIT"
~~~
선별 파일을 SUBMIT에 복사하고 보고서 저장 후, 파일명/내용 확인:
~~~bash
(cd "$SUBMIT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS && sha256sum -c SHA256SUMS)
~~~
빈 폴더에서 실행하지 않음. 제출 후 강사의 피드백으로 실패 원인과 보완 항목을 확인합니다.

### 심화 질문 (추가 분석, 정답 없음)
- L1: Request tag와 DDS의 실제 요청 식별자를 왜 구별하는가?
- L2: 관측점이 다른 시간 수치를 성능 배율로 비교하면 어떤 오류가 생기는가?
- L3: 취소 수락 이후에도 자연 완료가 가능한 이유는 무엇인가?
- L4: 저장값이 변경됐어도 계산값이 바뀌지 않을 가능성과 확인 방법은?
