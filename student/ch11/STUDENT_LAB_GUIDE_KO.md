# CH11 학생용 초심자 실습 가이드 R02
학생용 공개본. P08 S01~S50 / 180분 / Ubuntu 24.04 WSL2 + Jazzy. 먼저 SETUP_KO.md 완료. SETUP의 공개 고정 SHA 취득 및 해시 검증이 완료되지 않으면 실행 HOLD. 신규 학생 PC와 실제 수업 시간 검수 NOT_RUN. 기존 측정은 참고이며 자신의 실행값이 아닙니다.

| 교시 | 구간 | 시간 | 장표 |
|---|---|---:|---|
|1|B00 환경|20|S01–03,S13,S30|
|1|L1-A Server/CLI 및 Client 초안|40|S09–17|
|2|L1-B Client 완료/검증|10|S14–18|
|2|L2 Executor 분석|20|S19–24|
|2|L3-A Python Action|30|S26–35|
|3|L3-B C++ 취소|10|S34–38|
|3|L4 Parameter|30|S41–46|
|3|L5 선택 또는 필수 보완|15|S47–48|
|3|B06 제출·종료|5|S49–50|
60+60+60=180분, 필수/공통165+선택/보완15. 최초 설치·휴식 제외. 휴식 중 서버 방치 금지. 시간은 설계값.
## 학습 경로와 시간 사용법
각 L1~L5는 LEVEL 1 개념 이해 → LEVEL 2 핵심 수행 → LEVEL 3 실무 응용 순서입니다. 표의 180분은 유지합니다. 개념·명령 참고표는 강의 중 또는 사전 복습, 실습에서는 체크포인트 중심으로 읽습니다. L1-A에 C1~C3 초안을 반드시 시작하여 L1-B 10분의 작업 부담을 줄입니다. 숙련자는 H1에서 바로 작성, 처음 배우는 학생은 H1→H2→H3 순서로 확인합니다. 미완료 시 L5 15분을 필수 보완에 우선 사용하고, 부족하면 NOT_RUN/HOLD와 차단 원인을 제출합니다. 시간을 맞추려고 guard, timeout, 동일 UUID 검증, 종료 검사를 생략하지 않습니다. 실제 학생 소요 시간은 검수되지 않았습니다.
**명령 카드 공통 규칙**: 직전 터미널 표시와 실행 조건 → 명령 한 줄 → rc 및 예상 출력 → 의미 → 실패 시 진단 순서. 한 블록의 모든 줄을 무조건 붙여넣지 않습니다. 로그 경로는 본인 RUNROOT입니다. 예시 로그는 설명용으로 필요한 필드만 표시하며 실제 파일이나 과거 실측 원본이 아닙니다. 기본 제출은 RESULT_TEMPLATE §A, 상세 증거는 §B. 원본 로그/코드/해시/종료 계약은 그대로 보존합니다.

## 0. 공통 개념과 작업법
~~~text
Service: B Client -> Request -> A Server callback
         B Executor <- Response <- A callback return
         B Future 완료 -> 결과 확인
Action:  B Goal CLI <-> A official Action Server
         C Observer <- status (Goal UUID별)
         D CancelGoal CLI -> A (C++에서만)
Parameter: C set -> A validation -> node parameter store
           A timer -> 현재값 조회 -> 계산 -> trace
~~~
Node=통신 기능의 구성 단위, endpoint=이름/타입에 연결된 통신 객체, Callback=사건에 따라 Executor가 실행하는 함수, Future=아직 결과가 없을 수 있는 핸들. Executor는 준비된 작업 실행을 관리하며 DDS 전달 자체와 다릅니다. Parameter는 노드별 설정, 실제 적용은 읽고 계산하는 코드에 의존합니다. 
A 서버/설정, B Client/Goal, C Observer/CLI, D 편집/빌드/취소. SETUP 3절로 모든 창의 CH11/RUNROOT/overlay/domain95/LOCALHOST를 동일하게 설정. 문제→예측→개념→TODO→실행→관측→장애→자기 설명. H1 질문→H2 위치/API→H3 강사 제한 도움. 모든 단계의 명령과 rc 기록. 명령 실패 시 후속 실행 중단. 본인 프로세스만 종료, 타인 프로세스/daemon 강제 종료 금지. 매 시나리오 전후 D의 admission 실행:
~~~bash
timeout --signal=TERM --kill-after=2s 12s python3 "$CH11/tools/admit.py"
echo $?
~~~
probe만 있는 graph와 rc0 필요. 각 실행 로그는 새 파일명. 아래 수동 절차는 P04 자동검수의 수동 후보이며 P09에서 실행한 것이 아닙니다.

### 먼저 알아야 하는 Python 객체 (LEVEL 1, 사전 복습)
| 용어 | 짧은 설명 | Starter에서 찾기 |
|---|---|---|
| class | 객체를 만드는 정의 | AddServer, ControlNode |
| instance / self | 생성된 객체 / 현재 객체 자신 | self.trace는 해당 노드의 기록 객체 |
| __init__ | 객체 생성 시 초기화 | super().__init__으로 Node 초기화 |
| 함수와 인수 | 입력을 받아 업무 수행 | on_request(self,request,response) |
| 속성 | 객체 안의 값/참조 | request.a, response.sum |
| 함수 참조 | 나중에 호출할 함수 자체 | self.on_request (괄호 없음) |
| 함수 호출 | 지금 실행 | self.on_request(...) (인수가 필요) |
| return | 호출자에게 값/객체를 돌려줌 | Callback은 Response 객체 반환 |
| raise | 예외를 발생시켜 실행 중단 | Starter의 미작성 TODO 표시 |
비유 코드(Ch11 정답 아님):
~~~python
class Bell:
    def ring(self, sound):
        return sound

bell = Bell()
handler = bell.ring
# handler는 함수 참조; handler("ding")은 지금 호출
~~~
Node는 통신 기능을 제공하는 객체, 프로세스는 실행 중인 프로그램, Executor는 실행할 준비가 된 작업을 호출하는 실행 관리 주체입니다. Node와 Executor가 데이터를 직접 교환하는 두 원격 서버라는 뜻은 아닙니다. DDS/RMW는 전달 경로, callback group은 실행 가능 조건을 관리합니다. 
**기본 확인**: 함수 참조와 호출의 차이, Request와 Response가 별개 객체인 이유를 자신의 말로 설명하세요. 자세한 Linux 명령 의미 및 nano 저장/종료는 SETUP 참고표.

## 1. L1-A — Service Server와 CLI (40분)
### 1.1 문제와 예측
주방 준비 여부를 묻는 것처럼 한 요청에 한 응답이 필요합니다. 이번에는 공식 AddTwoInts로 정수 두 개의 합을 관측합니다. D:
~~~bash
ros2 interface show example_interfaces/srv/AddTwoInts
~~~
separator 위 a,b는 Request, 아래 sum은 Response. 모두 int64. 합이 표현 범위 안이어야 하며 [-1000,1000]은 제공 Python Client 입력 제한이지 서버 전체의 overflow 방어는 아닙니다. 입력 3,4의 결과를 먼저 예측.
### LEVEL 1 — 주방에 한 가지 업무를 요청하기
서빙 로봇이 "음식 준비됐나요?"라고 주방에 묻는 업무를 생각해 보세요. 주방의 처리 함수가 준비 상태를 확인하고 응답합니다. 실제 P08은 같은 Controller 안에 Trigger Client/Server가 별도 그룹으로 구성되며, 아래 AddTwoInts는 서로 다른 실행 프로그램의 독립 숫자 예제입니다.
~~~text
C CLI 또는 B Python Client            A Server
    Request(a,b) ─── DDS/RMW ────→  Service 등록 객체
                                     ↓ Executor가 준비된 callback 실행
                                   on_request(request,response)
                                     ↓ 업무 계산 및 Response 반환
    Response(sum) ←─ DDS/RMW ─────  Server 응답 전달
    Client Executor 처리 → 결과 확인
~~~
| 입력 | 처리 | 출력 |
|---|---|---|
| 요청의 정수 a,b | Server callback에서 합 계산 | Response.sum |
| Service 타입/이름/함수 참조 | Node에 등록 | Service 객체 |
Client/Server는 같은 이름과 타입 계약을 사용합니다. 서비스 요청을 등록하는 함수와 요청 도착 후 업무를 처리하는 함수가 다릅니다. 공식 인터페이스의 구분선 위/아래를 보고 입력/출력 필드를 손으로 표시해 보세요.

### 1.2 S1/S2 작성
D:
~~~bash
cd "$CH11/ws/src/ch11_comm_py/ch11_comm_py"
cp add_server.py "$RUNROOT/add_server.before.py"
nano add_server.py
~~~
| TODO | 위치 | 작성·관측 계약 |
|---|---|---|
|S1|AddServer.__init__|공식 type, 고정 SERVICE, callback 함수 참조로 등록; 서버 내부 request_seq 초기0; ready event fields.service|
|S2|on_request(self,request,response)|요청마다 순번 증가; request_received(request_seq,a,b); 합을 Response의 정해진 필드에 저장; response_return(같은 request_seq,sum); Response 반환|
create_service(srv_type,srv_name,callback)은 서비스 객체 등록 API. callback 참조와 함수 호출 결과를 구분. Request/Response는 서로 다른 객체. Trace.emit(event,**fields)는 제공 로그 함수. 순번은 서버 내부이며 DDS wire request ID가 아닙니다. H1 누가 callback을 실행하는가? H2 .srv와 함수 signature 비교. H3 S11/S12 입력·출력 도식 복기.
S1/S2의 raise를 실제 작성 코드로 대체한 뒤 TODO_READY=True. guard/Trace/lifecycle 보존. D에서 재빌드:
~~~bash
cd "$CH11/ws"
timeout --signal=TERM --kill-after=5s 300s colcon build --symlink-install --packages-select ch11_comm_py 2>&1 | tee "$RUNROOT/build-l1a.txt"
echo "build rc=$PIPESTATUS"
source "$CH11/ws/install/setup.bash"
diff -u "$RUNROOT/add_server.before.py" "$CH11/ws/src/ch11_comm_py/ch11_comm_py/add_server.py" > "$RUNROOT/add_server.diff"
~~~
diff rc1은 변경이 있다는 뜻. A/B/C도 overlay 재-source. build rc0 아닐 때 첫 오류 수정 후 새 로그로 재시도.
### LEVEL 2 — S1/S2 단계별 힌트와 중간 검토
| TODO | H1 생각하기 | H2 API/위치 | H3 빈칸 설계 (정답 아님) |
|---|---|---|---|
| S1 | 요청이 오면 누가 무엇을 호출? | __init__의 Trace 다음, create_service(srv_type,srv_name,callback) | self.<등록객체> = self.create_service(?, ?, ?) ; 순번 초기값 및 ready 기록 위치 표시 |
| S2 | 두 숫자는 어느 객체에 있고 결과는 어디에 저장? | on_request 내부, request 속성 / response 속성 / return | 요청 기록 → 계산 → 결과 필드 지정 → 반환 기록 → 반환할 객체 ? |
create_service는 통신 객체를 반환하며 callback을 그 자리에서 실행하지 않습니다. Trace.emit은 사건 이름과 키워드 필드를 받습니다. ready는 등록 완료 후, request_received는 계산 전, response_return은 반환 직전에 기록합니다. server의 request_seq와 Trace의 seq는 서로 다른 값입니다. 
**중간 체크 L1-A-1 (실행 전)**: S1/S2 두 raise만 대체했는가? 함수 참조를 전달했는가? response를 반환하도록 작성했는가? 필수 Trace 필드가 있는가? 그 뒤에만 TODO_READY=True. nano Ctrl+O→Enter→Ctrl+X, 빌드 rc0 확인. 완성 코드 제공 없음.
**실행 조건**: D admission rc0, A/B/C/D 동일 domain/namespace/overlay. 정상 서버는 A에서 프롬프트가 돌아오지 않고 대기합니다. A ready 확인 후 C로 이동합니다.

### 1.3 CLI 왕복
D admission 후 A:
~~~bash
CH11_RUN_ID=l1-cli CH11_CASE_ID=V02-A CH11_TRACE="$RUNROOT/l1-cli-server.jsonl" timeout --signal=TERM --kill-after=2s 180s ros2 run ch11_comm_py add_server --ros-args -r __ns:=/ch11/lesson
echo "server rc=$?"
~~~
A ready event 확인. C:
~~~bash
ros2 service list --help
ros2 service list -t --no-daemon --spin-time 2.0
timeout --signal=TERM --kill-after=2s 12s ros2 service call /ch11/lesson/add_two_ints example_interfaces/srv/AddTwoInts '{a: 3, b: 4}' 2>&1 | tee "$RUNROOT/l1-cli.txt"
echo "cli rc=$PIPESTATUS"
~~~
조회 옵션 설치 help 확인; 이름/타입 일치 및 다른 작업 없음 확인. YAML 작은따옴표로 한 인자 전달. 예상 sum7, 기존 P04 M02A 실제7 rc0. D에서 cat "$RUNROOT/l1-cli-server.jsonl": ready→request_received→response_return, 같은 순번 및 입력·결과. A Ctrl+C 한 번, shutdown 확인, D admission.
**중간 체크 L1-A-2 (CLI 관측)** — 교육용 예상 출력 일부:
~~~text
response:
example_interfaces.srv.AddTwoInts_Response(sum=7)
~~~
실제 표시 형식은 설치 CLI에 따라 다를 수 있습니다. A의 JSONL은 한 줄에 하나의 사건입니다. 아래는 필드 일부만 표시한 설명용 예시:
~~~text
ready             fields.service=/ch11/lesson/add_two_ints
request_received  fields.request_seq=1, a=3, b=4
response_return   fields.request_seq=1, sum=7
shutdown          (A 정상 종료 후)
~~~
A의 반환 기록만으로 C의 수신을 입증하지 못합니다. C sum과 rc 및 A의 같은 요청 순번을 같이 대조합니다. **실패 분기**: service list에 이름이 없다면 A가 ready인지, type/domain/namespace가 같은지 확인하고 요청 전송을 중단; 다른 서비스에 임의 요청 금지. NOT_READY라면 S1/S2와 flag, 예외라면 남은 raise/들여쓰기/Trace 필드 확인. 
기본 질문: callback은 등록 순간 실행되는가? 심화: 서버 순번이 DDS 요청 ID와 같지 않은 이유는 무엇인가?

### 1.4 Client 초안
D에서 아래로 원본을 먼저 보존하고 C1/C2/C3 초안을 작성합니다.
~~~bash
cd "$CH11/ws/src/ch11_comm_py/ch11_comm_py"
cp add_client.py "$RUNROOT/add_client.before.py"
nano add_client.py
~~~
request_once(node,executor,trace,a,b)의 C1/C2/C3를 읽고 작성 시작. 제공 main은 argv 파싱, 범위 검사, init, Node/Executor, finally cleanup을 처리합니다. 직접 다시 작성하지 않습니다. 교시 경계에서는 A/B/C 종료, 초안 저장, 진행 기록.

### L1-A 마무리: C1~C3 정상 경로 먼저 설계 (LEVEL 1)
주문 번호표처럼 Future는 나중에 완료 상태와 결과를 확인할 수 있는 핸들입니다. 번호표를 받는 순간 결과가 있는 것은 아닙니다. 비동기 요청이 새 스레드를 만든다고 가정하지 않습니다.
~~~text
독립 main (B)
  제공 Node + SingleThreadedExecutor → add_node
    request_once(...)
       Client 생성 → 발견 확인
       Request 객체 구성 → call_async → Future (pending)
       Executor가 응답 처리 작업 수행
       Future 완료 → 정상/예외/취소 확인 → Response 조회
  제공 finally → shutdown/close/destroy
~~~
정상 경로를 종이에 먼저 그린 뒤 C1/C2/C3의 실패 분기까지 작성합니다. 부분 코드를 만들었다고 실행 gate를 열지 않습니다. 다음 교시에 모든 TODO가 완료되어야 실행할 수 있습니다.

## 2. L1-B — Async Client 완료 및 검증 (10분)
D:
~~~bash
cd "$CH11/ws/src/ch11_comm_py/ch11_comm_py"
test -f "$RUNROOT/add_client.before.py" || cp add_client.py "$RUNROOT/add_client.before.py"
nano add_client.py
~~~
| TODO | API와 의미 | 계약 |
|---|---|---|
|C1|create_client, wait_for_service(5s), Request 필드|wait_start(service); 미발견 not_ready/rc2/no send|
|C2|call_async→Future; 독립 main Executor bounded spin(5s)|request_sent(request_tag=1,a,b)|
|C3|done/cancelled/exception/result; 미완료 pending 제거와 Future 정리|response_timeout(tag1)/rc3; future_error(tag1)/rc4; future_done(tag1,sum)/rc0|
제공 main의 입력 오류 rc5. Response None도 rc4. request_once는 executor.add_node 이후 호출. 이미 실행 중인 callback 내부 중첩 spin 금지. 비동기 호출은 새 스레드 생성 보장이 아니며 Future 취소가 서버 업무 중단을 보장하지 않습니다. H1 Future/Response는 각각 언제 생기는가? H2 S14–17 반환 객체 확인. H3 요청·대기·완료·실패 흐름 그림. C1~3 작성, raise 제거, TODO_READY=True, L1-A 재빌드/source/diff 절차(새 build-l1b.txt). 
### LEVEL 2 — C1~C3 API 해설과 힌트
| API | 입력/반환 | 호출 주체와 시점 |
|---|---|---|
| Node.create_client | 타입, 이름 → Client | B의 request_once 시작 |
| wait_for_service | timeout_sec → bool | 요청 전, 발견 확인 |
| 인터페이스 Request() | 빈 요청 객체 | 발견 성공 후 필드 채움 |
| call_async | Request → Future | 요청 전송 |
| executor.spin_until_future_complete | Future, timeout_sec → None | 이미 등록된 노드의 독립 main |
| done/cancelled/exception/result | 각각 상태/예외/결과 | 완료 여부를 먼저 점검 |
| remove_pending_request / cancel | Future 정리 | 미완료 시 로컬 정리, 서버 취소 아님 |
| TODO | H1 | H2 | H3 (부분 흐름만) |
|---|---|---|---|
| C1 | 서버 없이 보내도 되는가? | create_client/wait_for_service, Request | 발견 실패 → not_ready → 종료; 성공 → 입력 필드 |
| C2 | Future는 언제 만들어지는가? | call_async 및 독립 main executor | 전송 → request_sent → 최대 5초 완료 대기 |
| C3 | 대기 종료=결과 성공인가? | Future 상태와 pending 정리 API | 미완료 / 취소·예외·None / 정상의 세 분기, rc 표 대조 |
코드 작성 순서: 정상 흐름 읽기 → 실패 조건 분기 → Trace/rc 계약 → raise 제거 → TODO_READY. 호출의 반환값을 추측해 사용하지 않습니다. C3에서 완료되지 않은 Future의 결과를 꺼내지 않습니다. H3는 완성 코드를 제공하지 않습니다. build가 통과해도 실행 증거는 별도입니다.
**실행 조건**: 모든 C TODO 완료, 정상 build/source, D admission, A ready. B는 한 번 요청 후 끝나는 프로그램입니다.

### 2.1 정상
D admission 후 A:
~~~bash
CH11_RUN_ID=l1-async CH11_CASE_ID=V02-B CH11_TRACE="$RUNROOT/l1-async-server.jsonl" timeout --signal=TERM --kill-after=2s 180s ros2 run ch11_comm_py add_server --ros-args -r __ns:=/ch11/lesson
echo "server rc=$?"
~~~
A ready 확인 후 B:
~~~bash
CH11_RUN_ID=l1-async CH11_CASE_ID=V02-B CH11_TRACE="$RUNROOT/l1-async-client.jsonl" timeout --signal=TERM --kill-after=2s 12s ros2 run ch11_comm_py add_client -2 5 --ros-args -r __ns:=/ch11/lesson 2>&1 | tee "$RUNROOT/l1-async.txt"
echo "client rc=$PIPESTATUS"
~~~
기대3 / P04 실제 future_done sum3 rc0. A/B 입력쌍 대조. A 종료 및 D admission. 
**중간 체크 L1-B-1**: A request_received(-2,5)와 response_return(sum=3), B request_sent(tag=1,-2,5)와 future_done(tag=1,sum=3), rc0을 확인합니다. tag는 교육용 내부 식별자이지 DDS wire ID가 아닙니다. B stdout은 Trace JSON이며 결과만 별도 print한다고 가정하지 않습니다. B가 완료되어도 A는 대기 중이므로 A만 Ctrl+C 후 admission. 
### LEVEL 3 — 장애와 복구를 구분
서버 미발견은 요청을 보내기 전 실패이고, 응답 timeout은 보낸 뒤 결과를 기다리다 실패하는 경우입니다. 제공 main의 입력 오류와도 다릅니다.
| 관측 | 입력/조건 | 예상 rc | 의미 |
|---|---|---|---|
| 정상 | -2,5 / A 준비 | 0 | Future 결과 확인 |
| 미발견 | 3,4 / 빈 graph | 2 | request_sent 없어야 함 |
| 응답 미완료 | 전송 이후 5초 제한 | 3 | 코드 계약만, 실제 유발 NOT_RUN |
| Future 오류 | 예외/취소/None | 4 | 코드 계약, 신규 유발 안 함 |
| 입력 오류 | 범위/파싱 오류 | 5 | 제공 main 계약 |
5초는 Client 발견 또는 응답 대기의 각 설정값, outer12초는 프로그램 전체 제한입니다. 기존 실측 5.012714511초를 그대로 요구하지 않습니다. 아래 부재와 복구는 다른 RUNROOT 파일, 새로운 서버/요청입니다.

### 2.2 미발견/복구
서버 없음/빈 graph에서 B:
~~~bash
CH11_RUN_ID=l1-absence CH11_CASE_ID=V02-C CH11_TRACE="$RUNROOT/l1-absent-client.jsonl" timeout --signal=TERM --kill-after=2s 12s ros2 run ch11_comm_py add_client 3 4 --ros-args -r __ns:=/ch11/lesson 2>&1 | tee "$RUNROOT/l1-absent.txt"
echo "absent rc=$PIPESTATUS"
~~~
rc2, wait_start→not_ready, request_sent 없음. 설정5s, P04 5.012714511s, 자동검수 허용5.5s, outer12s. rc3 실제 유발 NOT_RUN; 고의 지연 서버 제작 금지.
D admission 후 A:
~~~bash
CH11_RUN_ID=l1-recovery CH11_CASE_ID=V02-C CH11_TRACE="$RUNROOT/l1-recovery-server.jsonl" timeout --signal=TERM --kill-after=2s 180s ros2 run ch11_comm_py add_server --ros-args -r __ns:=/ch11/lesson
echo "server rc=$?"
~~~
A ready 확인 후 B:
~~~bash
CH11_RUN_ID=l1-recovery CH11_CASE_ID=V02-C CH11_TRACE="$RUNROOT/l1-recovery-client.jsonl" timeout --signal=TERM --kill-after=2s 12s ros2 run ch11_comm_py add_client 3 4 --ros-args -r __ns:=/ch11/lesson 2>&1 | tee "$RUNROOT/l1-recovery.txt"
echo "recovery rc=$PIPESTATUS"
~~~
기대7, 실제 요청/응답·Future 완료와 rc 기록. A 종료 D admission. 시간이 부족하면 L5 보완.
| 장애 | 확인 및 복구 |
|---|---|
|NOT_READY rc1|TODO 및 flag, overlay 경로|
|NotImplementedError|남은 raise 위치|
|rc2|서버 ready/name/type/domain/namespace; 의도한 부재인지|
|rc3/4|Future/예외/로그; 무한 반복 금지|
|DENIED|환경 및 graph 충돌, 타인 종료 금지|
|FileExistsError|Trace 새 파일명, 기존 로그 보존|
제출: diff, CLI/async/부재/복구 입력·출력·rc·Trace·shutdown/admission. 자기 설명: A 반환 후 B Future 완료에 필요한 실행은?

**중간 체크 L1-B-2**: 부재에서는 wait_start→not_ready, request_sent 없음, rc2. 복구에서는 A ready 이후 동일 입력 3,4로 새 요청을 보내고 sum7/rc0. 실패와 복구의 기록을 모두 보존합니다. 기본 질문: 발견 실패와 응답 timeout의 차이? 심화: local Future cancel이 원격 업무 중단을 보장하지 않는 이유?

## 3. L2 — 기존 실측 분석 (20분)
원문: 구독 callback 안의 동기 대기. 실제 Ch09 D09: Timer/Client 같은 default MutuallyExclusive group, MTE4, 별도 Kitchen/SingleThreadedExecutor, call_async 후 Event.wait(.6) 제한 대기. 실제 무한 deadlock/Client.call 실행 아님.
|모드|이벤트|개별 시작 기준 ms|
|---|---|---:|
|Blocking|callback_start|0|
|Blocking|server_received|0.994073|
|Blocking|server_return|1.406342|
|Blocking|blocking_wait_end(timeout)|602.938193|
|Blocking|callback_return|603.595984|
|Blocking|future_done|616.227681|
|Async|callback_return|0.275030|
|Async|server_received / server_return|2.237041 / 3.746048|
|Async|future_done|13.989150|
|External|server_received / server_return|13.118219 / 13.221496|
|External|external_done|15.134929|
H04 기존 정제 데이터; 각1회, 다른 시작점/관측점. 서버 반환은 Client 네트워크 수신 시각 아님. 일반 속도 배율 아님. 작성: Blocking의 반환/완료 차이 계산, 그룹 점유와 실행 가능 조건 그림, callback 내부 async 후 반환과 독립 main bounded spin 비교, 원문 구독 동기 대기와 실험 차이. H1 서버 반환했는가? H2 callback_return/future_done 순서. H3 S19–22 그룹 경계.
P08 H02: WAIT_KITCHEN→FAULT service_timeout 1518.749245ms, 이후 kitchen_end. 다른 receipt 1517.659ms는 별도 시작점. control()은 elapsed>1.5 먼저, elif future.done() 이후. 동시에 참이면 어떻게 되는지 설명. 늦은 서버 반환만으로 Client 수신/READY/물리 정지를 판정하지 않습니다. 제출은 HISTORICAL_ANALYSIS, 신규 실행 금지.

### L2 LEVEL 1 → 2 → 3 학습 카드
**개념**: 네 개의 작업자가 있어도 하나의 회의실 열쇠(같은 MutuallyExclusive group)를 점유한 작업이 반환하지 않으면 같은 그룹의 다른 작업은 실행할 수 없습니다. 실제 응답 처리는 Executor가 수행하며 아래 그림은 D09의 제약을 단순화한 것입니다.
~~~text
MTE4: 여러 worker
        └── 같은 ME group (동시에 한 실행)
            Timer callback ─ Event.wait(.6) ── 반환
                 │ 기다림                 │ 실행 허용
                 └── 응답 처리 필요 ←─────┘
별도 Kitchen executor: 요청 처리, server_return (별도 그룹/노드)
~~~
**핵심 분석**: 기존 H04 Blocking 이벤트 시간축(ms, 간격은 축척 아님)
~~~text
0            1.406342             602.938193  603.595984    616.227681
callback     server_return        wait_end    cb_return     future_done
start        (수신 시각 아님)     timeout
~~~
두 사건 간 경과는 뒤 시각−앞 시각입니다. 우선 서버 반환과 callback 반환의 순서를 확인한 뒤, 제공 표에서 학생이 직접 계산합니다. 답안 숫자는 강사용 Solution에만 둡니다. H1 어떤 작업이 그룹 실행 권한을 가지고 있는가? H2 S19~22와 이벤트 이름 대조. H3 "A가 기다리는 조건은 B가 실행되어야 만족된다"는 형태로 인과 관계를 그리되, B의 실행 제약을 빈칸에 채웁니다.
**실무 응용**: Async는 callback 반환 이후 완료 처리 가능, External은 실행 중 callback 밖 독립 main에서 대기. 두 관측점이 다르므로 속도 우열 일반화 금지. 원문의 무한 데드락 개념과 실제 제한 대기를 구분. P08 H02와 S24를 별도로 읽고 timeout 후 늦은 반환의 업무 상태를 스스로 판단합니다. 기본 질문: 서버 반환=Future 완료인가? 심화: 다른 callback group을 사용하면 어떤 공유 데이터 보호가 필요한가?

## 4. L3-A — 공식 Python Action (30분)
Goal 수락/거부, UUID, 선택 Feedback, terminal/Result, cancel request/accept/terminal 구분. D admission, 설치 확인:
~~~bash
ros2 pkg executables action_tutorials_py
ros2 pkg executables action_tutorials_cpp
ros2 interface show action_tutorials_interfaces/action/Fibonacci
ros2 topic info --help
ros2 topic echo --help
ros2 action send_goal --help
~~~
order int32, sequence/partial_sequence int32[]. example_interfaces/action/Fibonacci와 다른 타입. order8 수열 예측.
### LEVEL 1 — 장기 작업의 데이터 계약
주방 준비 요청과 달리 특정 테이블까지 이동하는 작업은 목표, 진행, 최종 상태, 취소가 필요할 수 있습니다. P08의 기존 상태 머신은 실제 Action이 아니며 이번에는 공식 Fibonacci 예제로 이 계약만 관측합니다.
~~~text
B Goal CLI ↔ SendGoal service ↔ A Server (request: UUID+goal / response: accept+stamp)
B Goal CLI ← Feedback topic ──── A (0회 이상)
B Goal CLI ↔ GetResult service ↔ A (terminal + result)
C Observer ← Status topic ────── A (UUID별)
D Cancel CLI ─ CancelGoal service → A (L3-B만)
~~~
| 데이터 | 입력/출력 | 의미 |
|---|---|---|
| Goal 요청 | order와 Client가 생성한 UUID | 업무 요청과 추적 ID |
| SendGoal 응답 | accepted, stamp | 수락 여부와 수락 시각; UUID는 원래 요청의 식별자 |
| Feedback | partial_sequence | 진행 스냅샷 |
| Result | sequence 및 terminal status | 종료 시 결과 |
| CancelGoal | 특정 UUID, stamp / response | 취소 요청 및 수락 목록 |
| Status | Goal UUID, status 값 | 개별 업무 상태 |
3 Service/2 Topic 내부 채널은 S29. 수락 거부는 상태 머신 진입 전; ACCEPTED/EXECUTING에서 취소 수락 가능; CANCELING이 반드시 CANCELED로 끝난다고 가정하지 않음. GoalStatus의 1 ACCEPTED, 2 EXECUTING, 3 CANCELING, 4 SUCCEEDED, 5 CANCELED, 6 ABORTED. 
**LEVEL 2 운영 준비**: A/B/C/D 명령을 각각 미리 복사할 위치에 준비하되 아직 실행하지 않음. D admission→A 서버→D probe→C Observer→D readiness→B Goal. probe/로그 파싱 블록은 제공 운영 절차이며 Python 구현 과제가 아닙니다. 정상 서버와 Observer는 서로 다른 창에서 계속 실행됩니다. 
H1 목표와 결과는 같은 데이터인가? H2 공식 interface show의 두 구분선을 확인. H3 Goal/Feedback/Result 데이터 칸을 먼저 그린 뒤 예측 수열을 기록.

### 4.1 Python 정상
A:
~~~bash
timeout --signal=TERM --kill-after=2s 180s ros2 run action_tutorials_py fibonacci_action_server --ros-args -r __ns:=/ch11/lesson
echo "server rc=$?"
~~~
D에서 A만 실행 중일 때 기존 admit의 graph probe 재사용(새 교육 노드 개발 아님):
~~~bash
timeout --signal=TERM --kill-after=2s 8s python3 - "$CH11/tools" <<'PY'
import sys,time,json
sys.path.insert(0,sys.argv[1])
from admit import snapshot,safe,Node,rclpy,check_env
check_env()
rclpy.init()
n=Node('ch11_admission_probe',enable_rosout=False)
try:
    time.sleep(2)
    s=snapshot(n)
    safe(s,{('ch11_admission_probe','/'),('fibonacci_action_server','/ch11/lesson')})
    name='/ch11/lesson/fibonacci'
    typ='action_tutorials_interfaces/action/Fibonacci'
    assert [name,[typ]] in s['actions']
    assert sum(1 for _,_,a in s['servers'] if any(x[0]==name for x in a))==1
    print(json.dumps(s))
finally:
    n.destroy_node()
    rclpy.try_shutdown()
PY
~~~
rc0 이후 C(Observer 먼저):
~~~bash
timeout --signal=TERM --kill-after=2s 35s ros2 topic echo /ch11/lesson/fibonacci/_action/status action_msgs/msg/GoalStatusArray --qos-reliability reliable --qos-durability transient_local --no-daemon > "$RUNROOT/py-normal-status.yaml" 2> "$RUNROOT/py-normal-observer.err"
echo "observer rc=$?"
~~~
D:
~~~bash
ros2 topic info /ch11/lesson/fibonacci/_action/status -v --no-daemon --spin-time 2.0
~~~
설치 help 확인, status publisher1 및 관측 subscriber≥1과 의도한 endpoint 확인. D 조회 종료 후 B:
~~~bash
timeout --foreground --signal=TERM --kill-after=2s 25s ros2 action send_goal /ch11/lesson/fibonacci action_tutorials_interfaces/action/Fibonacci '{order: 8}' --feedback --timeout 15 2>&1 | tee "$RUNROOT/py-normal-goal.txt"
echo "goal rc=$PIPESTATUS"
~~~
CLI 내부 timeout15와 외부25s 구분. Accepted UUID, Feedback prefix, Result, SUCCEEDED와 C 동일 UUID status4 확인. P04 실제 Feedback7, Result [0,1,1,2,3,5,8,13,21], rc0. 마지막 Feedback ≠ Result. C YAML uuid 숫자16개를 bytes(list).hex()로 비교. C/A 종료 D admission.
**중간 체크 L3-A-1**: B에서 accepted와 UUID, 진행 Feedback, 최종 Result 및 SUCCEEDED를 찾고 C의 같은 UUID status4를 확인. 설명용 정상 출력의 핵심:
~~~text
Goal accepted with ID: (내 32자리 hex UUID)
Feedback: ... (partial_sequence)
Result: ... (sequence)
Goal finished with status: SUCCEEDED
~~~
UUID는 작업을 구별하는 16 bytes입니다. C의 YAML에서는 16개 숫자로 나타납니다. 32자리 hex와 16개 정수는 같은 바이트를 다른 형식으로 표현할 수 있습니다. 정확한 값은 자신의 실행에서 읽고 기록합니다. D probe에서 rc가 다르거나 status publisher/subscriber 준비가 확인되지 않으면 B를 실행하지 않습니다. 
**LEVEL 3**: 정상 실행과 취소 시도를 별개 목표로 나눕니다. Ctrl+C는 B에만 보냅니다. 실제 P04의 Python CLI 오류가 곧 취소 거부 응답은 아닙니다. 화면에 결과가 안 보이면 지정 파일의 내용을 확인합니다.

### 4.2 별도 Python 취소 시도
A에서 4.1 Python 서버 명령으로 새 기동, D에서 같은 probe 실행. C:
~~~bash
timeout --signal=TERM --kill-after=2s 35s ros2 topic echo /ch11/lesson/fibonacci/_action/status action_msgs/msg/GoalStatusArray --qos-reliability reliable --qos-durability transient_local --no-daemon > "$RUNROOT/py-attempt-status.yaml" 2> "$RUNROOT/py-attempt-observer.err"
echo "observer rc=$?"
~~~
D에서 4.1 status topic info로 readiness 확인. B:
~~~bash
timeout --foreground --signal=TERM --kill-after=2s 25s ros2 action send_goal /ch11/lesson/fibonacci action_tutorials_interfaces/action/Fibonacci '{order: 8}' --feedback --timeout 15 > "$RUNROOT/py-attempt-goal.txt" 2>&1
echo "attempt rc=$?"
~~~
D에서 파일 생성 후 timeout 12s tail -n +1 -f "$RUNROOT/py-attempt-goal.txt" 로 Accepted/Feedback 확인. 그 직후 **B 창만 Ctrl+C 한 번**. A/C 유지하고 동일 UUID terminal 관측, 25s/35s cap 안에 증거 없으면 UNKNOWN/NOT_RUN. 터미널 wrapper의 실제 SIGINT 전달은 수동 NOT_RUN. P04 실제 Canceling goal..., Executor is already spinning, rc1, observer SUCCEEDED4, 취소 전달·응답 UNKNOWN. 공식 default reject 정책은 정적 사실, 실제 거부 응답 증거 아님. 내 실행 결과 그대로 기록. C/A 종료, D admission. 교시 경계 정리.

**중간 체크 L3-A-2**: B Ctrl+C 시도 여부와 rc/오류를 기록, C는 같은 UUID의 실제 terminal을 읽습니다. 취소 응답이 없으면 UNKNOWN; 자연 완료는 취소 성공이 아닙니다. 기본 질문: Goal 수락과 완료의 차이? 심화: Python CLI의 오류와 공식 Server의 default 취소 정책은 어떻게 다른 증거인가?

## 5. L3-B — 공식 C++ 동일 Goal 취소 (10분)
Python 전부 종료 및 D admission 후 A:
~~~bash
timeout --signal=TERM --kill-after=2s 180s ros2 run action_tutorials_cpp fibonacci_action_server --ros-args -r __ns:=/ch11/lesson
echo "server rc=$?"
~~~
4.1과 동일한 D direct probe 성공 후 C:
~~~bash
timeout --signal=TERM --kill-after=2s 35s ros2 topic echo /ch11/lesson/fibonacci/_action/status action_msgs/msg/GoalStatusArray --qos-reliability reliable --qos-durability transient_local --no-daemon > "$RUNROOT/cpp-status.yaml" 2> "$RUNROOT/cpp-observer.err"
echo "observer rc=$?"
~~~
D에서 4.1 readiness 및 다음 명령 확인:
~~~bash
ros2 service list -t --include-hidden-services --no-daemon --spin-time 2.0
ros2 interface show action_msgs/srv/CancelGoal
~~~
/ch11/lesson/fibonacci/_action/cancel_goal 및 action_msgs/srv/CancelGoal 확인. 
### L3-B LEVEL 1/2 — 숨겨진 채널과 취소 계약
CancelGoal은 Action 내부의 숨겨진 Service이므로 일반 목록에 보이지 않을 수 있습니다. 위 D 조회에서 --include-hidden-services를 사용합니다. 공식 Jazzy ros2service list 구현에서 해당 옵션을 확인했습니다. 예상 목록의 필요한 한 줄(설명용):
~~~text
/ch11/lesson/fibonacci/_action/cancel_goal [action_msgs/srv/CancelGoal]
~~~
타입이 다르거나 미발견이면 호출하지 말고 서버/namespace/graph/CLI 옵션을 확인합니다. 서비스가 발견됐다는 사실만으로 특정 Goal 취소가 가능하다고 단정하지 않습니다.
**시간 관리**: C의 35초 제한과 D/B의 시간 제한은 기존 그대로입니다. D readiness 및 hidden service 조회는 신속히 수행하고 D 블록과 B Goal 명령을 사전에 준비합니다. C가 먼저 종료되었거나 준비가 불확실하면 Goal을 보내지 말고 본인 시나리오를 정리해 새 로그로 재준비합니다. 학생 10분/실제 CLI timing은 NOT_RUN.
UUID 예(개념만): hex 두 자리 00은 byte 값 0, 0a는 10. 실제 요청은 현재 유효한 nonzero UUID 16개 전체가 필요합니다. 예시 값을 붙여넣지 않습니다. H1 왜 특정 Goal을 지정해야 하나? H2 accepted ID와 status_list를 대조. H3 32자리 hex를 16개 byte로 바꾸는 규칙을 설명. 
다음 긴 블록은 **제공 운영 절차(복사 실행 대상, 코드 작성 대상 아님)** 입니다. 로그 파서 자체의 정규표현식/YAML/JSON 설명은 심화 읽기. 모든 보호 조건과 timeout은 유지합니다.

### 5.1 현재 UUID 변환과 요청
order8은 짧아 수동 복사 도중 자연 완료 race 가능. D의 아래 블록을 먼저 실행하고 즉시 B에서 Goal 전송. 새 파일만 사용, cpp-goal.txt/cpp-cancel-request.json이 이미 있으면 중단하여 새 실험 경로 선택. C status는 이번 새 서버의 새 파일이어야 함. D의 코드는 기존 CLI를 위한 로그 읽기/JSON 데이터 준비이며 ROS 노드 추가가 아닙니다.
~~~bash
if [ ! -e "$RUNROOT/cpp-goal.txt" ] && [ ! -e "$RUNROOT/cpp-cancel-request.json" ] && timeout 16s python3 - "$RUNROOT/cpp-goal.txt" "$RUNROOT/cpp-status.yaml" > "$RUNROOT/cpp-cancel-request.json" <<'PY'
import sys,re,time,json,yaml
from pathlib import Path
g,s=map(Path,sys.argv[1:])
end=time.monotonic()+14
while time.monotonic()<end:
    if not g.exists() or not s.exists():
        time.sleep(.1); continue
    log=g.read_text(errors='replace')
    if 'Goal finished with status:' in log:
        raise SystemExit('STOP: goal already terminal')
    ids=re.findall(r'Goal accepted with ID: ([0-9a-fA-F]{32})',log)
    if len(ids)!=1 or 'Feedback:' not in log:
        time.sleep(.1); continue
    uid=bytes.fromhex(ids[0])
    if len(uid)!=16 or not any(uid):
        raise SystemExit('STOP: invalid/zero UUID')
    blocks=s.read_text(errors='replace').split('---')[:-1]
    if not blocks:
        time.sleep(.1); continue
    try:
        doc=yaml.safe_load(blocks[-1])
        active=[]
        for st in (doc or {}).get('status_list',[]):
            if st['status'] in (1,2,3):
                active.append((bytes(st['goal_info']['goal_id']['uuid']),st['status']))
    except (yaml.YAMLError,TypeError,ValueError,KeyError,AttributeError):
        time.sleep(.1); continue
    if active==[(uid,2)]:
        print(json.dumps({'goal_info':{'goal_id':{'uuid':list(uid)},'stamp':{'sec':0,'nanosec':0}}}))
        raise SystemExit(0)
    time.sleep(.1)
raise SystemExit('STOP: no unique current executing goal observed')
PY
then
    cat "$RUNROOT/cpp-cancel-request.json"
    timeout --signal=TERM --kill-after=2s 8s ros2 service call /ch11/lesson/fibonacci/_action/cancel_goal action_msgs/srv/CancelGoal "$(cat "$RUNROOT/cpp-cancel-request.json")" 2>&1 | tee "$RUNROOT/cpp-cancel.txt"
    echo "cancel cli rc=$PIPESTATUS"
else
    echo 'STOP: no cancel call sent'
fi
~~~
B (D 대기 중 즉시):
~~~bash
timeout --foreground --signal=TERM --kill-after=2s 25s ros2 action send_goal /ch11/lesson/fibonacci action_tutorials_interfaces/action/Fibonacci '{order: 8}' --feedback --timeout 15 2>&1 | tee "$RUNROOT/cpp-goal.txt"
echo "goal rc=$PIPESTATUS"
~~~
bytes.fromhex: 32 hex→16 bytes, list→uint8 숫자, zero stamp는 지정 nonzero UUID만 대상으로 삼기 위한 조건. 현재 자신의 유일한 실행 중 Goal, 새 로그만 사용. Owner UUID/이전 Goal/zero UUID/전체 취소 금지. 관측 지연 및 자연 완료 race 여전히 가능; 새 수동 helper는 P09 실제 실행 NOT_RUN. STOP 시 취소 전송하지 말고 기록.
### LEVEL 3 — 보조 명령의 의미 (심화 읽기, 새 구현 없음)
| 단계 | 처리하는 데이터 | 안전 조건 |
|---|---|---|
| 읽기 | 현재 B 로그와 C의 완결 YAML | 새 파일, 이미 종료된 Goal 차단 |
| 변환 | accepted ID 32자리 hex | 16 bytes, nonzero |
| 확인 | latest 완결 status_list | 동일 유일 EXECUTING Goal |
| 요청 | JSON을 표준 CancelGoal CLI 입력으로 | 지정 UUID만, stamp0 |
| 결과 | response/status/terminal/result | 실제 증거로 별도 판정 |
D 블록 STOP 또는 시간 초과 시 CancelGoal 호출이 생략됩니다. 응답 지연과 자연 완료 경합은 완전히 제거되지 않습니다. 실제 실행 결과가 다르면 기록하고 정리한 뒤 L5 보완을 사용합니다. 임의 UUID, 이전 Goal, 전체 취소 금지. 
예상 성공 관측(설명용): return_code=0, goals_canceling에 내 UUID, C status5, B CANCELED 및 부분 sequence. P04 기존 실제 수열은 아래 참고이며 학생 결과가 동일할 필요는 없습니다.

### 5.2 검수
(1) B accepted UUID와 D request 16개 일치. (2) response return_code0, goals_canceling 동일 UUID 하나(리스트/array 표기 가능). (3) C 동일 UUID status5 CANCELED(2/3/5 관측 기록, status3 미관측만으로 실패 확정 아님). (4) B terminal CANCELED, Result 접두 수열 길이2~9와 rc. P04 실제 Feedback4, 2→3→5, Result [0,1,1,2,3,5], 양 CLI rc0; 학생 결과는 취소 시점에 따라 다름. return_code0만으로 성공 판정 금지. SUCCEEDED/ABORTED/응답 누락은 성공 취소 아님. C/A 종료 및 D admission. L5에서 제한적 보완 가능, 반복 무한 요청 금지. 질문: 두 예제의 비교가 언어 자체의 성능 검수인가? 물리 정지 증거인가?

기본 질문: return_code0만으로 종료 성공을 판정할 수 있는가? 심화: 취소 응답과 status의 관측 순서가 달라질 수 있는 이유, 물리 안전 검증을 분리해야 하는 이유를 설명합니다.

## 6. L4 — Parameter 저장·적용·거부 (30분)
### L4 LEVEL 1 → 2 → 3 해설 및 중간 결과
**개념**: 같은 주문량이라도 로봇의 허용 속도 설정이 바뀌면 제어 코드의 계산 결과가 달라져야 합니다. 이번 노드는 실제 구동이 없는 계산 예제입니다.
~~~text
C set 요청 → A validate(parameters)
            ├ 거부 → 기존 저장값 유지
            └ 수락 → Parameter Store 갱신
별도 0.5초 Timer → tick() → 현재값 조회 → 제한 계산 → Trace
~~~
| API | 입력/반환 | 시점 |
|---|---|---|
| declare_parameter | 이름, 초기값 → Parameter | 초기화 |
| add_on_set_parameters_callback | 검증 함수 참조 → None (등록 자체가 역할) | 초기화 |
| create_timer | 주기, callback → Timer | 초기화 |
| validate | 제안된 Parameter 목록 → SetParametersResult | 변경 전 검증 |
| get_parameter | 이름 → Parameter | tick에서 매번 조회 |
| .value | Parameter의 값 | 조회 후 계산 |
| Trace.emit | 사건/필드 | 계산 후 기록 |
| TODO | H1 | H2 | H3 (정답 제외) |
|---|---|---|---|
| P1 | 값의 선언과 검증은 언제? | __init__에서 declare/register/timer | 초기값 → 검증 함수 참조 → Timer 함수 참조 → ready |
| P2 | 변경 후 값을 어디서 읽나? | tick의 get_parameter와 .value | 초기화 시 한 번이 아닌 tick마다 현재값 읽기 |
| P3 | 원하는 값과 제한 값 중 어떤 값이 출력? | desired, 현재 제한, applied Trace | 입력 두 값 → 제한 계산 → 필드 세 개 기록 |
제공 validate의 조건/타입/범위/use_sim_time 보호를 바꾸지 않습니다. 초기 출력부터 정상 변경, 거부 순으로 실행; 각 CLI 명령 위치 C, 노드는 A, 기록은 D. 

desired1.0과 max_speed0.8→0.5. 물리 속도 명령 아님. D:
~~~bash
cd "$CH11/ws/src/ch11_comm_py/ch11_comm_py"
cp control_node.py "$RUNROOT/control_node.before.py"
nano control_node.py
~~~
|TODO|API|계약|
|---|---|---|
|P1|declare_parameter, add_on_set_parameters_callback, create_timer|double max_speed0.8, validate 등록, 0.5초 설정 주기, ready|
|P2|get_parameter(name).value|매 tick 현재값 읽기|
|P3|제한 계산/Trace.emit|desired1.0과 현재 제한의 출력, applied(max_speed,desired,output)|
제공 validate finite double[0,1], use_sim_time false 정책 보존. 거부 분기에 rejected(name,value 문자열) Trace 기록 추가 가능(강사용 자동 verifier 호환에는 필요, 정책 변경 아님). H1 저장 성공만으로 계산 성공인가? H2 S41–45 store/read 분리. H3 전/후/거부 표. TODO 완료 및 raise 제거, flag True, D build/source/diff(새 build-l4.txt). D admission, A:
~~~bash
CH11_RUN_ID=l4 CH11_CASE_ID=V08-A CH11_TRACE="$RUNROOT/l4-control.jsonl" timeout --signal=TERM --kill-after=2s 240s ros2 run ch11_comm_py control_node --ros-args -r __ns:=/ch11/lesson
echo "control rc=$?"
~~~
A ready/applied. C:
~~~bash
NODE=/ch11/lesson/control_node
timeout --signal=TERM --kill-after=2s 8s ros2 param list --no-daemon --spin-time 2.0 "$NODE" 2>&1 | tee "$RUNROOT/l4-list.txt"
echo "list rc=$PIPESTATUS"
timeout --signal=TERM --kill-after=2s 8s ros2 param get --no-daemon --spin-time 2.0 --timeout 5 "$NODE" max_speed 2>&1 | tee "$RUNROOT/l4-before.txt"
echo "get rc=$PIPESTATUS"
sleep 1.2
timeout --signal=TERM --kill-after=2s 8s ros2 param set --no-daemon --spin-time 2.0 --timeout 5 "$NODE" max_speed 0.5 2>&1 | tee "$RUNROOT/l4-set.txt"
echo "set rc=$PIPESTATUS"
sleep 1.2
timeout --signal=TERM --kill-after=2s 8s ros2 param get --no-daemon --spin-time 2.0 --timeout 5 "$NODE" max_speed 2>&1 | tee "$RUNROOT/l4-after.txt"
echo "get rc=$PIPESTATUS"
~~~
한 명령씩 검증. get0.8→Set parameter successful→get0.5, same PID/start_ticks/run_id applied 전후 각≥2개. P04 2/6 표본. A 재기동·재빌드 금지. Validation 거부 관측(P04 engineering gate, 이번 가이드의 학습 활동에 포함; 미완료 시 L5 보완, 원문 필수 평가 기준 자체를 확대하지 않음):
~~~bash
timeout --signal=TERM --kill-after=2s 8s ros2 param set --no-daemon --spin-time 2.0 --timeout 5 "$NODE" max_speed 1.5 2>&1 | tee "$RUNROOT/l4-reject.txt"
echo "reject rc=$PIPESTATUS"
sleep 1.2
timeout --signal=TERM --kill-after=2s 8s ros2 param get --no-daemon --spin-time 2.0 --timeout 5 "$NODE" max_speed 2>&1 | tee "$RUNROOT/l4-retained.txt"
echo "get rc=$PIPESTATUS"
~~~
semantic Setting parameter failed, get0.5, 이후 applied0.5≥2개. 기존 P04 6 표본 및 거부에도 CLI rc0. D grep applied/rejected, PID/start_ticks 대조. Node not found: source/name/domain/graph/CLI discovery options. 저장값 바뀌고 계산값 안 바뀌면 tick의 현재값 조회 확인. 0.5초는 설정 주기, 실제 보장 아님. A Ctrl+C, D admission. 제출 diff, CLI, same-process trace, 해석.
**중간 결과 확인표** (예상, P04 기존과 일치하는 값; 실제 표본은 학생 기록)
| 단계 | get | applied | 결과 의미 |
|---|---|---|---|
| 초기 | 0.8 | 0.8 | 초기값을 tick이 읽음 |
| 0.5 요청 수락 | 0.5 | 0.5 | 같은 프로세스가 변경값을 읽음 |
| 1.5 요청 거부 | 0.5 | 0.5 | 기존 저장/계산값 유지 |
예상 CLI 문구: Double value is: 0.8 / Set parameter successful / Setting parameter failed... (설치에 따라 문구 다름). 의미상 성공/거부와 CLI rc는 별도. get 성공만으로 applied를 입증하지 못합니다. PID/start_ticks/run_id를 파일에서 대조. 정상 변경 전후 및 거부 후 최소 관측 2개씩 확보(기존 2/6/6은 참고). 
**실무 응용**: 값이 저장됐는데 계산이 안 바뀌면 tick에서 매번 읽는지 확인. 실패 시 원본 로그를 보존하고 동일 프로세스 검증 계약을 다시 만족하는 새 시나리오를 사용. 질문: 저장 성공과 적용 성공을 어떻게 구별할까? 심화: Timer의 설정 주기와 실제 실행 시각은 왜 다를까?

## 7. L5 선택/보완 (15분)
먼저 L1~L4 미완료 보완. 완료했으면 배터리 조회, 청소 시작, 지도 저장, 흡입 세기, 특정 방 청소의 입출력·응답·진행/취소·실패·설정 요구를 정의하고 패턴/근거/대안을 직접 표로 설계. 구현 없음. H1 요구 변화? H2 S07 선택 기준. H3 반례 한 가지. 정답 제공 없음.
### L5 LEVEL 1/2/3 — 설계만 하는 업무
개념: 기능 이름이 아니라 요구사항으로 통신을 선택합니다. 핵심: 각 기능의 입력·출력·응답 필요·장기 진행·취소·설정 여부를 표로 채웁니다. 응용: 한 가지 요구가 바뀌었을 때 대안 패턴과 실패 처리를 설명합니다. H1 결과가 꼭 필요한가? H2 S07/S47 판단 기준. H3 기능 하나의 요구를 바꿔 다시 판단. 다섯 기능의 정답 매핑은 제공하지 않습니다. 기본 질문: 요구에 따라 선택이 달라질 수 있는 이유? 심화: 한 업무에서 여러 통신을 함께 쓰는 경우? L1~L4 보완이 우선입니다.

## 8. B06 제출/종료 (5분)
A/B/C 및 observer 종료, D admission 로그 저장. 잔류 발견 시 FAIL/HOLD와 이유; 타인 종료 금지. RESULT_TEMPLATE_KO.md §A 기본 제출 작성, §B 심화 증거는 파일 참조 및 필요한 분석을 별도로 정리합니다. 원본 로그, 안전/종료·해시 계약 및 필수 관측은 생략하지 않습니다. 권한 있는 원문 퀴즈 5문항(각2점) 독립 답안 및 실습 증거 제출. 기존 참고값/예상값/내 실측을 분리. SHA256 manifest는 제출 템플릿 참고. PASS_SCOPE/FAIL/HOLD/NOT_RUN과 이유. 다음 단계 강사 피드백에서 실패 원인과 보완 항목 확인.

## 공식 참고 자료 (수업 전/후 복습)
- [Python Service/Client Jazzy](https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Service-And-Client.html): 객체 및 callback, 독립 main async/spin.
- [Callback Groups](https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html): 동일 그룹 실행 제약.
- [ROS 2 Action 설계](https://design.ros2.org/articles/actions.html): 채널/UUID/상태.
- [Jazzy service list 소스](https://github.com/ros2/ros2cli/blob/jazzy/ros2service/ros2service/verb/list.py): hidden service 옵션.
- [Python Parameter Jazzy](https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Using-Parameters-In-A-Class-Python.html): 선언 및 Timer 조회.
공식 예제의 완성 코드를 복사 제출하지 않고 Starter의 TODO와 관측 계약을 충족합니다. 공식 설명은 개념 참고이며 P04 실제 관측값과 구분합니다.
