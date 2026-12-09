# Executor Lab — Owner 기술 검수 종료 및 사용자 인수 준비

## 기준 및 결과
- Runtime PIN: 871f2cc1782e0f748bbe5f51acd6afb484281a35
- CI R02: Run 48262917393, Job 148161042681, Artifact 16263823149. 17/17 단위 테스트, 36 비교 실행(35 ACK + 1 의도된 no-spin TIMEOUT), Future 1회 PASS. SHA256 87a752a8c93f4f3fd109157eb50efcf8b126351dfb17b4de362fb0077b1e96f0. R01 소스 전송 오류 보존.
- Owner Ubuntu 24.04, ROS 2 Jazzy, Python 3.12.3, WSL2 kernel 6.18.40.1-microsoft-standard-WSL2, DISPLAY=:0, WAYLAND_DISPLAY=wayland-0. 고정 PIN 및 11개 소스 해시 확인.
- Job job_40d4cdc37d6f (2026-12-09 18:42:41~18:43:04 KST, exit 0): WSLg GUI 3/3, unit 17/17 PASS.
- Job job_8e9d9ee10823 (18:43:49~18:45:07 KST, exit 0): Linux 홈 별도 checkout, spin 4회(1 expected TIMEOUT), application 8회, work 2회, Future 1회, matplotlib 그래프 생성 PASS. 기존 pybind11 metadata 경고 보존.
- Job job_aa7baa8ec7ed (18:48:41~18:49:05 KST, exit 0): WSLg GUI 창 캡처 3/3 PASS. QA helper commit d9d6f9f622a3415634b2610e6aaede810451e2ee, CSV 기록 이후 창 캡처, 런타임 코드 변경 없음.
- Owner 총 20 비교 실행: 19 ACK + 1 의도된 TIMEOUT, Future 1회.

## WSLg GUI 원본 (각 1회)
| 조건 | STOP→ACK ms | STOP→Callback ms | 가상 이동 px | 가상 경계 |
|---|---:|---:|---:|---|
| single | 2738.199 | 2737.519 | 657.9 | 초과 |
| default | 2738.484 | 2735.388 | 659.2 | 초과 |
| split | 11.748 | 1.139 | 58.8 | 미초과 |

별도 캡처 반복: 2734.915 / 2761.057 / 11.820 ms. 화면 표시 2734.9 / 2761.1 / 11.8 ms와 CSV 일치. 자동 RUN 버튼 invoke 확인; 사람 직접 클릭은 미검수.

## 학생용 대표 실습
- spin_once 외부 sleep 0 / 0.5s: 2748.174 / 3252.649ms (AI 3초, 각 1회).
- 응용 split (2회): ACK 11.248 / 5.117ms; 제어 max 59.301ms, 센서 max 109.722ms.
- 응용 offload (2회): ACK 0.907 / 0.833ms; 제어 max 50.348ms, 센서 max 100.494ms.
- single/default 관측 제어 max 3022.692 / 3044.150ms; 일부 timer 표본 없음 보존.
- work: wait 1.344ms / CPU 11.645ms; 그래프 생성 PASS. Future 응답 성공, Timer 로그 5개.
- 교육용 응용 목표 ACK 중앙값 <=250ms, 제어 관측 max <=150ms, 센서 관측 max <=250ms. Owner split/offload 관측 결과 충족. CI split 제어 max 158.212ms의 목표 미충족도 보존. CI 실행 PASS와 모든 성능 목표 충족은 별개.
- 소표본, AI sleep/CPU 모사, 가상 이동 거리. 실제 모터 정지 및 하드 실시간 보장 아님.

## 원본 보존
[evidence/owner-r02-evidence.zip](../evidence/owner-r02-evidence.zip), 120040 bytes; SHA256 c06581824ca611e8bc2e3877885019be093e1deab5eb832e565532f9a0ae18a6; Git blob a900f67edf5ae6c382c50c8d28dfb8eef40b116d. Host zipfile -t PASS, 전송 후 Git blob 동일 확인. GUI CSV, reader CSV 및 그래프, Future 로그, 캡처 PNG 세 장과 캡처 CSV 포함. 개인 PC 경로를 포함한 원격 실행 출력 전문 대신 실습 데이터와 프로그램 로그만 게시.

## 인수 범위
CI 및 실제 WSLg 자동 검수와 대표 실습 PASS. 사용자 직접 RUN/창 종료/Ctrl+C 체감, 실제 강의 리허설 및 투사, 신규 학생 PC에서 전체 실습, 원본 Notion 대조 NOT_RUN/HOLD. 사용자 승인 전 최종 인수 완료 선언 금지. 공개 브랜치에는 강사용 지도서/PPTX를 임의 게시하지 않음. main 미병합. 권한 변경/유료 자원 생성 없음.
State: READY_USER_SCOPE_ACCEPTANCE.

승인 예시: CI R02 및 Owner WSLg 자동 검수와 교육 자료의 범위 한정 인수를 승인합니다. 수동 시연, 실제 강의 리허설, 신규 학생 PC 및 원본 Notion 대조 미검수는 보존합니다.
