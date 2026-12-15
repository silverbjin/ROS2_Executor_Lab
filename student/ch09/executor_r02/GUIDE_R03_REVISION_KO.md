# CH09 R02 학생 실습 가이드 R03 — 개정 원장
기준 main e145b5f6481199f8a804d50b44eeb51808463a69; 이전 워크북 blob 095b463373b35c9331a6786247ce344e48a1b5bb. 기존 R02 패키지와 결과·QA 기록 보존.
변경: LAB00~05 180분 계약 유지. 터미널 A/B/C 환경, clone/build/log, 모드별 직접/자동 실행, JSONL 재계산 및 Worker 이벤트, Race/Future 시퀀스, TODO 편집/재빌드, 원문 퀴즈, 제출·복구를 워크북 자체에 수록. 기존 R12 참조와 신규 Owner 실측을 분리. 공개 Starter와 모든 실행 코드 미변경. 별도 강사용 정답 미게시.
Jazzy 문서 웹 페이지 접근 제한으로 공식 jazzy 브랜치 원문과 rclpy 소스를 확인했다. 신규 실습 리허설 및 신규 학생 PC NOT_RUN, 기존 Destroyable 경고 HOLD. 문서 개정 검수와 과거 런타임 검수 구분.

## R03 문서 명령 검수 (Owner WSL2 / Jazzy, 2026-12-15)
- 초안 고정 SHA 06909670547be2855c2f1ba6657b8c80ec8af6dc 클론: Bash 블록 33개 bash -n PASS; colcon 1 package 및 5 실행명 PASS. 메시지 echo 성공 후 기본 topic info Unknown topic, 직접 조회 2초에서도 재현. 최초/두 번째 검수 exit 1 보존. 정확 원인 미확정.
- 독립 도메인에서 node list 및 topic list -t 직접 조회 2초, topic info -v 직접 조회 5초 PASS. 해당 명령을 워크북에 반영하고 조회 실패와 데이터 수신 실패를 구분하도록 수정. 이 결과는 5초가 모든 PC의 발견을 보장한다는 의미가 아님.
- 신규 timer 5초: control_count 252, sensor_completed 102, max gap 20.534517ms, median 19.995473ms, exit 0. 서비스 list -t 및 async ros2 run: AddTwoInts 및 future_done 5, exit 0.
- 기존 Owner 7조건 원본 JSONL 및 summary를 별도 임시 폴더로 복사해 새 재계산 블록 실행: 최대 간격 7/7 일치. Worker 이벤트 sensor_start/end 63/63, worker_start/end 37/36, control_start 151, fresh 144, stale 7. 종료 중 미완료 worker 구간 1개, 데이터 해석 시 구분. 신규 7모드 재실행은 하지 않음.
- 기존 소스/실행기/Starter/런타임 QA 기록 변경 없음. 학생용 정답 별도 게시 없음. 가이드 전 과정 수동 실행·새 학생 PC·rqt_graph·180분 리허설 NOT_RUN. 기존 Destroyable HOLD 유지. 최종 검수 범위: 문서 및 확인한 명령 PASS_SCOPE.
