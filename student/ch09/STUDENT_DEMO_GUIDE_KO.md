# Ch09 학생용 데모 가이드 — 실제 서빙 로봇 시뮬레이션
먼저 [공통 환경·클론·빌드](SETUP_KO.md) 1-1~1-4를 완료한다. CH09/RUNROOT 환경변수를 유지한다. 동일 실험은 한 번만 실행하고 실습과 중복되는 결과는 재사용한다. 데모는 강사가 보여주거나 학생이 직접 따라 하는 관찰 실험이며 실제 로봇을 제어하지 않는다.

## D01/D02 — 주문 통신과 노드 결합 (S03~12 / LAB01)
```bash
cd "$CH09/sources/d01_d02"
python3 gazebo_demo/p07_01/run_demo.py "$RUNROOT/lab01" --software-gui
cat "$RUNROOT/lab01/receipt.json"
cat "$RUNROOT/lab01/nodes.log"
cat "$RUNROOT/lab01/chatter_hz.log"
```
Gazebo, rqt 및 CLI를 관찰한다. nodes.py: 주문 발행, controller 구독 및 속도 명령, monitor 추가/제거. Talker 제거 후 listener는 살아 있어도 새 메시지는 없다. receipt checks와 events.jsonl로 확인한다. 실행 후 수동 CLI 실험은 LAB01에서 별도 세션으로 수행한다.

## D03/D04 — 센서와 Executor (S13~20 / LAB02)
```bash
cd "$CH09/sources/d03_d09"
LP_NUM_THREADS=2 python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d03" --software-gui --stages d03
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab02-d04" --software-gui --stages d04
cat "$RUNROOT/lab02-d03/receipt.json"
cat "$RUNROOT/lab02-d04/receipt.json"
```
d03_d04.py: scan 구독 해제 시 freshness guard로 0 명령/정지, 복구 후 장애물 정지. D04에서 passive 노드 등록 전 callback 0, 등록 후 3; 빈 spin_once 대기 약 100ms(참고). D03 LP2는 software GUI 부하 제한이며 안전 계약 변경 아님. 기본 GUI 두 번 실패 후 LP2 한 번 성공한 조건, 모든 PC 성공 보장 아님.

## D05 — 작업 분리 (선택 시연 S18~20)
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/demo-d05" --software-gui --stages d05-direct d05-worker
```
d05.py에서 80ms sleep 인지 모사와 20ms 제어, worker 및 최신 요청 병합의 효과를 비교한다. 실제 AI 추론 아님. 기존 참조 직접/worker 최대 제어 gap 91.21/23.99ms. 현재 학생 측정은 별도.

## D06/D07 — Single/Multi/Group (S21~33 / LAB03)
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab03" --software-gui --stages d06-single d06-short d07-default d07-split d07-reentrant
python3 "$CH09/exercises/analyze_lab03.py" "$RUNROOT/lab03/stationary"
```
d06_d07.py: 0.5초 scan 작업과 50ms 제어 타이머, 정지 실험(0 속도 명령). Default 그룹은 Multi4에서도 직렬화될 수 있다. Split 그룹은 다른 callback의 겹침을 허용하며 Reentrant는 같은 callback 작업 간에도 겹침 가능. 실제 로그 ns/tid/task와 scan_start/end를 비교한다. 제어 gap은 publish-after 간격이지 deadline/물리 정지 시간이 아니다. LAB03에서 TODO를 수정한다.

## D08/D09 — 동시성 및 서비스 Future (S34~41 / LAB04)
```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner "$RUNROOT/lab04" --software-gui --stages d08-race d08-lock d09-blocking d09-async
```
d08.py: 두 callback의 read-modify-write와 mutex 보호 범위를 비교한다. 기준 상태 Race (1,10), Lock (2,20). d09.py: 같은 group에서 bounded blocking timeout과 callback 반환 후 future_done을 관찰한다. async는 기다리는 callback을 점유하지 않는다. 무한 교착을 재현하는 것이 아니다. 선택 external 실행은 별도 결과 경로 `"$RUNROOT/demo-d09-external"` 및 `--stages d09-external`을 사용한다.

## P08 — 주문→도착→복귀 (S42~49 / LAB05)
```bash
cd "$CH09/sources/p08"
python3 -m gazebo_demo.p08.run_owner "$RUNROOT/lab05" --table T01 --scenario normal --diagnostic --light-visual --compact-gui --loopback-udp
cat "$RUNROOT/lab05/receipt.json"
cat "$RUNROOT/lab05/controller/summary.json"
wc -l "$RUNROOT/lab05/native.csv"
```
order_ui.py 주문, controller.py 상태 머신과 센서/worker/제어, contract.py 안전 조건, native_probe.cc Gazebo Transport 계측. 자동 UI 주문으로 WAIT_KITCHEN→READY→TO_TABLE→AT_TABLE→RETURN_HOME→COMPLETE를 관찰한다. receipt pass 및 summary pass_가 참이고 정상 COMPLETE인지 확인한다. native.csv, controller/events.jsonl, ui/events.jsonl 제출. 수동 UI나 연속 viewport 캡처는 미검수. D00(P05 2초 STOP 사례)/D10(센서 부하)은 학생 ZIP에 실행 프로파일이 없으므로 강의 참조 사례로만 분석한다. 임의로 최신 경로를 섞어 실행하지 않는다.

## 실패 및 다음 단계
실행 결과 폴더가 있으면 덮어쓰지 말고 새 이름으로 재실행한다. PASS/FAIL/NOT_RUN과 rc를 기록한다. 같은 실습의 baseline 결과가 이미 있으면 다시 실행하지 않고 [학생 실습 가이드](STUDENT_LAB_GUIDE_KO.md)에서 수정·분석을 수행한다. 신규 학생 PC 전체 실증 및 수업시간 리허설은 미수행이다.
