# ROS 2 Executor Lab — 최종 사용자 승인 Receipt R02

- 승인일: 2026-12-09 (KST)
- Receipt ID: EXECUTOR_R02_USER_SCOPE_ACCEPTANCE_20261209
- 상태: USER_SCOPE_ACCEPTED / MAIN_MERGE_AUTHORIZED
- 저장소: silverbjin/ROS2_Executor_Lab
- 승인 대상 Runtime PIN: `871f2cc1782e0f748bbe5f51acd6afb484281a35`
- 기술 검수 증거 PIN: `3cb52239cc6d82caca46f9ef41b4462835669ec0`

## 1. 사용자 승인 원문

> CI R02 및 Owner WSLg 자동 검수와 교육 자료의 범위 한정 인수를 승인합니다. 기존 실패 이력 및 수동 시연, 실제 강의 리허설, 신규 학생 PC, 원본 Notion 대조 미검수 사항을 보존합니다. 최종 사용자 승인 Receipt 작성 및 main 병합을 진행하십시오.

## 2. 인수된 범위

| 항목 | 판정 | 증거 |
|---|---|---|
| CI R02 | PASS | Run 48262917393, Job 148161042681, 17/17 unit, 36 비교 실행(35 ACK, 1 의도된 TIMEOUT), Future 1회 |
| Owner WSLg | PASS | job_40d4cdc37d6f, GUI 3/3, unit 17/17 |
| Owner 대표 실습 | PASS | job_8e9d9ee10823, 14 비교 실행, Future 1회, CSV/그래프 |
| WSLg 창 캡처 | PASS | job_aa7baa8ec7ed, 3/3, 표시값과 CSV 일치 |
| 교육 자료 | 범위 한정 인수 | R02 60장 PPTX, 강사 스크립트, 3시간 실습 워크북, 지도서 및 인수용 패키지 |

실제 GUI 각 1회: Single 2738.199ms / Multi+기본 Group 2738.484ms / Multi+분리 Group 11.748ms. 별도 화면 캡처 반복은 2734.915 / 2761.057 / 11.820ms. 소표본이며 가상 STOP ACK 측정으로, 실제 모터 제동 및 hard real-time 안전 인증이 아니다.

## 3. 기존 이력 및 제한 보존

- R01 Run 48262583474: FAIL (원본 test 파일 전송 SHA256 불일치). R02 복구 후 PASS, 기존 실패 기록 유지.
- no_spin 의도된 TIMEOUT: CI 1회, Owner 1회. 통신 성공/실패의 단순 집계에서 구분.
- CI split 최대 ACK 151.531ms 및 응용 제어 최대 간격 158.212ms(교육 목표 150ms 초과), 차단 조건의 일부 Timer 표본 미관측, 기존 pybind11 metadata 경고 모두 보존.
- 사용자 직접 GUI RUN/창 종료/Ctrl+C 및 발표장 투사: NOT_RUN.
- 실제 7시간 강의 리허설: NOT_RUN.
- 신규 학생 PC 신규 설치 및 전체 실습 완주: NOT_RUN.
- 원본 Notion 요구사항 대조: HOLD (접근 권한 미확보).
- 이 승인으로 미검수 항목을 PASS 또는 실증 완료로 승격하지 않는다.

## 4. 증거 및 배포 경계

- [CI R02](https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/48262917393), Artifact 16263823149, SHA256 `87a752a8c93f4f3fd109157eb50efcf8b126351dfb17b4de362fb0077b1e96f0`. GitHub retention 2026-12-16 08:43:03 UTC, 사용자 인수용 ZIP에 기존 원본 보존.
- [Owner 기술 검수 원장](OWNER_R02_ACCEPTANCE_RECEIPT_KO.md)
- [Owner 원본 ZIP](../evidence/owner-r02-evidence.zip), SHA256 `c06581824ca611e8bc2e3877885019be093e1deab5eb832e565532f9a0ae18a6`, Git Blob `a900f67edf5ae6c382c50c8d28dfb8eef40b116d`.
- 사용자에게 제공된 교육 자료: ROS2_Executor_Lab_R02_Acceptance.zip, ROS2_Executor_Spin_R02_60slides.pptx, ROS2_Executor_Instructor_Script_R02.md, ROS2_Executor_Student_Workbook_R02.md, ROS2_Executor_Acceptance_Checklist_R02.md. 공개 저장소에 강사용 자료를 추가 게시하지 않는다.
- main 병합은 검증된 런타임 원본과 공개 증거 및 인수 문서로 한정한다. 검증 코드 수정, 유료 자원 생성, 불필요한 CI/Owner 재실행 금지.
- 최종 main 병합 SHA 및 종료 판정은 별도의 종료 원장에 기록한다.
