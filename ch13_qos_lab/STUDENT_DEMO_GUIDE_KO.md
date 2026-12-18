# CH13 학생 데모 조작 카드 (승인 후 사용)
먼저 SETUP_KO.md의 승인 및 빌드 조건을 충족한다. 여기서는 입력 조건과 조작 순서만 제공하며 예상 정답은 스스로 기록한다. 모든 case에서 새 out, 종료 후 다음 case. 각 명령은 collector 프롬프트에 **한 줄씩** 입력한다. 여러 줄 파이프 입력 금지. 최초 예측 및 명령 목록은 시작 전에 준비한다(전체 deadline: D01 100초, D02 35초, 복구 65초, D03 45초; 생각·입력 시간 포함). 공통 시작 shell:
```bash
cd "${LAB:?}" || exit 1
: "${APPROVED_SOURCE:?}"; : "${ROS_DOMAIN_ID:?}"; : "${RUNROOT:?}"
run_case() {
  local case_id="$1"; shift
  local out="$RUNROOT/$case_id-$(date +%s%N)"
  printf 'out=%s\n' "$out"
  python3 common/tools/collect.py --case "$case_id" --policy-dir "$PWD/starter" --out "$out" --domain "$ROS_DOMAIN_ID" --interactive --source-id "$APPROVED_SOURCE" "$@"
}
```
한 명령이 처리되어 다음 프롬프트가 나오면 다음 입력. PHASE 전에 역할 START/STOP, END 전에 역할 변경 금지. PHASE는 안정적인 graph 및 로컬 정책 관측을 요청한다. SNAPSHOT 추가 가능. SEND는 살아 있는 publisher가 있을 때만. ID는 comma로 연결, 공백 금지. QUIT 후 cleanup/manifest를 확인한다.

## B01 기준 관측
`run_case D01-P` 입력 후 아래를 한 줄씩. 이것은 승인 코드의 기본 publisher/subscriber 관측이며 공식 검수의 재실행이나 별도 talker/listener 패키지가 아니다.
```text
START publisher
START subscriber
PHASE baseline
SEND 1,2
OBSERVE 3
END
QUIT
```
명령과 실제 graph, match, publish_after, callback_entry/end를 비교. 학생 기준 관측 실패는 B02 진입 전 강사에게 알린다.

## B02 L1 두 시작 순서
`run_case D01-P` (첫 역할 publisher), `run_case D01-S` (첫 역할 subscriber). 각 case에서 먼저 지정 역할만 START, PHASE first / OBSERVE 0.2 / END. 그 다음 반대 역할 START. 공통 나머지 순서:
```text
PHASE initial
SEND 1,2,3,4,5
OBSERVE 3
END
STOP publisher
PHASE writer_off
OBSERVE 2
END
START publisher
PHASE writer_back
SEND 101,102,103,104,105
OBSERVE 3
END
STOP subscriber
PHASE reader_off
SEND 151,152,153,154,155
OBSERVE 3
END
START subscriber
PHASE reader_back
SEND 201,202,203,204,205
OBSERVE 3
END
QUIT
```
writer_off에는 SEND 없음. 복귀 및 reader_off 별도 SEND. 각 phase에서 상대 PID와 start token, graph, match, 발행 및 콜백의 차이를 기록한다.

## B04 L2 단일 Reliability
각각 `run_case D02-RR`, `run_case D02-RB`, `run_case D02-BR`, `run_case D02-BB`. R=RELIABLE, BE=BEST_EFFORT, 첫 글자 제공/둘째 요청. scan 타입, 명시적 V / depth 5, 동일 환경. 한 case마다:
```text
START publisher
START subscriber
PHASE initial
SEND 1,2,3,4,5,6,7,8,9,10
OBSERVE 3
END
QUIT
```
별도 TODO 변형: 본인 구현 완료 및 강사 안내 후 `run_case D02-BR --selection reliability` (동일 조작). case 입력과 requested 및 actual 값 비교; fixed case와 다른 실험이다.

### 원래 프로파일 비교/복구 (별도)
`run_case D02-REC`; publisher는 sensor profile, subscriber는 정수 10 API → 복구 시 sensor profile. Reliability만 변경되는 통제 실험이 아님. 동일 writer 보존.
```text
START publisher
START subscriber
PHASE initial
SEND 1,2,3,4,5,6,7,8,9,10
OBSERVE 3
END
STOP subscriber
PHASE reader_off
OBSERVE 0.2
END
RECOVER
START subscriber
PHASE recovery
SEND 101,102,103,104,105,106,107,108,109,110
OBSERVE 3
END
QUIT
```
복구 case에서 --selection 사용 금지.

## B06 L3 Durability
각각 `run_case D03-TT`, `run_case D03-TV`, `run_case D03-VT`, `run_case D03-VV`. T=TRANSIENT_LOCAL, V=VOLATILE. R / depth 5 / seq 타입 고정. H=1,2,3, N=101,102,103; 동일 writer 유지. late_join 단계는 신규 SEND 없음.
```text
START publisher
PHASE history
SEND_HISTORY 1,2,3
OBSERVE 2
END
START subscriber
PHASE late_join
OBSERVE 3
END
PHASE new
SEND_NEW 101,102,103
OBSERVE 3
END
QUIT
```
TODO 변형은 구현 후 별도 `run_case D03-VV --selection durability`, 같은 순서로 비교; 이 옵션은 writer/reader 양쪽 선택을 적용한다. 고정 4조합 결과와 혼합 금지.

## 결과 읽기와 복구
```bash
find "$RUNROOT" -maxdepth 2 -type f -name manifest.json
# 아래에서 실제 out 경로를 입력
read -r -p '확인할 out 절대경로: ' OUT
test -f "$OUT/manifest.json" && python3 -m json.tool "$OUT/manifest.json"
test -f "$OUT/cleanup.json" && python3 -m json.tool "$OUT/cleanup.json"
grep -hE '"(publish_after|callback_entry|callback_end|matched|incompatible_qos|endpoint_created|graph_stable)"' "$OUT"/events/*.jsonl
```
로그가 없으면 UNKNOWN/NOT_RUN 사유 기록. 매칭은 수신 보장이 아니며 publish 호출 반환은 callback 완료가 아니다. timeout이면 새 out으로만 재시도(전용 환경 확인 후). role already live이면 조작 순서 확인; writer 없음이면 SEND 금지. TODO 미구현은 exercise_incomplete/오류로 기록. 정상 정리는 QUIT, 실패 시 본인 collector Ctrl+C 후 cleanup 확인; 다른 사람 프로세스/ROS daemon 전체 삭제 금지. 재시도 전 잔류 여부를 강사에게 알린다. 파일명과 로그는 RESULT_TEMPLATE_KO.md에 연결한다.
